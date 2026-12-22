# CHEFMAR — Squares Game (SPOJ)

<https://www.spoj.com/problems/CHEFMAR/>

## Problem

A plane holds `n` axis-aligned squares that never cross each other, though smaller squares can sit inside larger ones. Two players take turns picking an unpainted square and painting it together with every square inside it. The player with no move left loses, and Fat Tony moves first.

Find whether Fat Tony wins with best play from both sides. If so, report the smallest winning square index.

Input starts with `t`, the number of test cases. Each case gives `n`, then `n` lines of three integers `x y a` for the bottom-left corner and side length.

Squares are numbered `1` to `n` in input order. Output `Fat x` for the smallest winning first move `x`, or `Fit` if Fat Tony loses.

The table lists every constraint and judge limit.

| Item | Bound |
|---|---|
| Test cases `t` | `1 <= t <= 10` |
| Squares per case `n` | `1 <= n <= 50000` |
| Sum of `n` per file | `<= 250000` |
| Corners `x`, `y` | `|x|, |y| <= 10^8` |
| Side length `a` | `1 <= a < 10^8` |
| Judge limit | 1 s, 1536 MB, 50000 B source |

These bounds allow negative coordinates and nested chains of depth `50000`.

The sample input:

```
2
5
0 0 10
15 15 1
1 1 3
5 5 1
14 14 3
2
1 1 1
3 3 1
```

The sample output:

```
Fat 2
Fit
```

## Idea

Non-crossing squares nest like Russian dolls, so containment forms a forest where painting one square deletes that node and its whole subtree. That game is Green Hackenbush on a rooted forest, where each square acts as an edge hanging from its parent.

The algorithm sweeps a vertical line across the squares to find each square's parent in `O(log n)` time using a coordinate-compressed segment tree. It then computes every node's Grundy value (nim-heap equivalent) bottom-up and propagates a target Grundy value top-down to collect winning moves.

Each square costs `O(log n)` time to place in the forest and `O(1)` time in the game passes. A naive pairwise containment check costs `O(n^2)` time, and a direct game-tree search costs exponential time.

Takeaway: sweep-line nesting plus Green Hackenbush solves both the winner and the smallest winning move in `O(n log n)` time per case.

## Why It Works

1. Squares do not cross, so two squares are either disjoint or one lies inside the other.
2. Each square has at most one smallest enclosing square, its parent in a rooted forest.
3. Sort vertical sweep events by `x`, with exits before enters. Break enter ties by larger side first and exit ties by smaller side first, so every parent is active when its child enters.
4. Push each square's half-open `y` span `[y, y + a)` onto a segment tree. A point query at `y` then finds the smallest active enclosing square in `O(log n)` time.
5. Nested active squares share segment-tree nodes in strict LIFO (last-in, first-out) order, so popping on exit removes the exact square leaving the sweep line.
6. By the Colon Principle of Green Hackenbush, a node with children has Grundy value `1` plus the XOR of its children's Grundy values.
7. Fat Tony wins if and only if `totalXor` (the XOR of all roots' Grundy values) is nonzero.
8. Removing a node sets its subtree's Grundy value to `0`. A move reaches `totalXor = 0` when every ancestor stays positive and its `neededGrundy` value hits `0`.

The table defines every term used by the game passes.

| Term | Meaning |
|---|---|
| `compLow`, `compHigh` | compressed half-open `y` span `[y, y + a)` of a square |
| `parentId` | smallest enclosing square index, or `0` for a root |
| `traversalOrder` | BFS (breadth-first) order with parents before children |
| `grundy` | `1 +` XOR of children's `grundy` values |
| `totalXor` | XOR of `grundy` across all root squares |
| `neededGrundy` | value a subtree must become to force total XOR to `0` |

These six quantities turn the plane geometry into two flat array scans.

A trace on the first sample case has roots `1` (children `3`, `4`) and `5` (child `2`), giving `totalXor = 1 xor 2 = 3`.

| Square | Parent | `grundy` | `neededGrundy` | Winning? |
|---|---|---|---|---|
| 1 | 0 | 1 | `1 xor 3 = 2` | no |
| 5 | 0 | 2 | `2 xor 3 = 1` | no |
| 3 | 1 | 1 | `1 xor (0 xor 1) = 0` | yes |
| 4 | 1 | 1 | `1 xor (0 xor 1) = 0` | yes |
| 2 | 5 | 1 | `1 xor (1 xor 0) = 0` | yes |

Squares `2`, `3`, and `4` all win, so the smallest winning index is `2`, matching `Fat 2`.

## Code

**Bulk input and scanner.** One read loop fills `inputData`, and `nextInt` parses signed integers without splitting strings.

```nim
var inputData = ""
var readChunk = newString(readChunkBytes)
while true:
  let gotBytes = stdin.readBuffer(addr readChunk[0], readChunkBytes)
  if gotBytes <= 0:
    break
  let prevLen = inputData.len
  inputData.setLen(prevLen + gotBytes)
  copyMem(addr inputData[prevLen], addr readChunk[0], gotBytes)
```

```nim
proc nextInt(): int32 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let curChar = inputData[scanPos]
    if (curChar >= '0' and curChar <= '9') or curChar == '-':
      break
    inc scanPos
  var isNegative = false
  if scanPos < totalLen and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  if isNegative:
    int32(-value)
  else:
    int32(value)
```

The minus branch preserves negative coordinates down to `-10^8`, and `value` accumulates in `int64` to avoid overflow on long leading-zero runs. Both loops scan each input byte once.

**Sweep events and key packing.** Each square creates one enter event and one exit event with a 58-bit `sortKey`.

```nim
    let enterX = coordOffset + int64(leftX)
    let exitX = coordOffset + int64(leftX + sideLen)
    let enterRank = enterRankBase - int64(sideLen)
    let exitRank = int64(sideLen)
    let eventPos = (squareIdx - 1) shl 1
    events[eventPos] = SweepEvent(
      sortKey: (enterX shl eventKeyShift) or enterRank,
      taggedId: int32(squareIdx)
    )
    events[eventPos + 1] = SweepEvent(
      sortKey: (exitX shl eventKeyShift) or exitRank,
      taggedId: int32(-squareIdx)
    )
```

The offset shifts `x` non-negative, and `exitRank < enterRank` places exits before enters at equal `x`. A positive `taggedId` marks enter while a negative value marks exit, so sorting costs `O(n log n)`.

**Segment-tree parent query and stack update.** Active spans live in per-node linked-list stacks inside `segHead`.

```nim
      var bestParent: int32 = 0
      var bestSide: int32 = maxSideSentinel
      var treeNode = treeSize + lowIdx
      while treeNode > 0:
        let headIdx = segHead[treeNode]
        if headIdx != 0:
          let candId = poolSquare[headIdx]
          let candSide = squareSide[candId]
          if candSide < bestSide:
            bestSide = candSide
            bestParent = candId
        treeNode = treeNode shr 1
      parentId[squareIdx] = bestParent
```

```nim
      while leftNode < rightNode:
        if (leftNode and 1) != 0:
          poolSquare[poolTop] = tagged
          poolPrev[poolTop] = segHead[leftNode]
          segHead[leftNode] = poolTop
          inc poolTop
          inc leftNode
        if (rightNode and 1) != 0:
          dec rightNode
          poolSquare[poolTop] = tagged
          poolPrev[poolTop] = segHead[rightNode]
          segHead[rightNode] = poolTop
          inc poolTop
        leftNode = leftNode shr 1
        rightNode = rightNode shr 1
```

Checking `candSide < bestSide` selects the tightest enclosing square even when a smaller candidate sits higher in the tree. Each enter and exit visits at most `2 log n` nodes.

**Iterative Grundy and winning-move passes.** Walking `traversalOrder` backward computes `grundy`, and walking forward propagates `neededGrundy`.

```nim
  for i in countdown(orderLen - 1, 0):
    let currId = int(traversalOrder[i])
    var childXor: int32 = 0
    var childId = firstChild[currId]
    while childId != 0:
      childXor = childXor xor grundy[childId]
      childId = nextSibling[childId]
    grundy[currId] = childXor + 1
```

```nim
    var bestMove: int32 = int32(squareCount + 1)
    for i in 0 ..< orderLen:
      let currId = int(traversalOrder[i])
      let target = neededGrundy[currId]
      if target <= 0:
        if target == 0 and int32(currId) < bestMove:
          bestMove = int32(currId)
      else:
        let xorDelta = (grundy[currId] - 1) xor (target - 1)
        var childId = firstChild[currId]
        while childId != 0:
          neededGrundy[childId] = grundy[childId] xor xorDelta
          childId = nextSibling[childId]
```

Iterative passes avoid stack overflow on `50000`-deep chains. Skipping children when `target <= 0` stops search below any node that must become `0`. We do not prune `neededGrundy >= grundy`, because deleting a child can raise its parent's Grundy value.

**Buffered output.** Answers append to `outputBuffer` and flush in `256 KiB` blocks or at program end.

```nim
proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

One buffer write keeps stream overhead negligible.

## Complexity

The table reports time and space for each phase on one test case of `n` squares.

| Phase | Time | Space |
|---|---|---|
| Bulk read and scan | `O(input bytes)` | `O(input bytes)` |
| Sort `y` and compress | `O(n log n)` | `O(n)` |
| Sort `2n` sweep events | `O(n log n)` | `O(n)` |
| Segment-tree sweep | `O(n log n)` | `O(n log n)` |
| Grundy and move search | `O(n)` | `O(n)` |
| Output | `O(output bytes)` | `O(block)` |

Every phase stays inside `O(n log n)` time and `O(n log n)` memory.

The table states the total Big O across a full file with `S` total squares.

| Measure | Big O |
|---|---|
| Time | `O(input bytes + S log n_max)` |
| Space | `O(input bytes + n_max log n_max)` |

Naive pairwise containment checks need `O(n^2)` time, and brute-force game search needs exponential time.
