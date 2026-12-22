# SHUFFLEK — Shuffling cards (SPOJ)

https://www.spoj.com/problems/SHUFFLEK/

## Problem

A deck holds `2N` cards labeled `1` through `2N` in increasing order from top to bottom. Each move removes a centered block of `2|k|` cards, placing it on top (`k > 0`) or bottom (`k < 0`). Find the fewest cards to delete so the remaining cards stay strictly increasing.

Input:
- Line 1 contains two integers `N` and `M` separated by whitespace.
- Line 2 contains `M` signed integers `k_1, ..., k_M` (empty when `M = 0`).

Output:
- Print one integer: the minimum number of cards to remove, followed by a newline.

Constraints and judge limits appear below.

| Item | Value |
| --- | --- |
| `N` | `2 <= N <= 10^9` |
| `M` | `0 <= M <= 10^5` |
| Instruction `k_i` | `1 <= |k_i| < N` |
| Time limit | `904 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The deck size reaches two billion cards, while the move count stays at one hundred thousand.

Sample input:

```text
3 2
-2 1
```

Sample output:

```text
2
```

## Idea

Think of the deck as a row of uncut bricks instead of individual cards. Each shuffle moves the middle brick slice without reordering cards inside any brick. An implicit treap (prefix-indexed balanced tree) runs moves in `O(log M)` time, and a Fenwick tree finds the heaviest chain.

Simulating individual cards fails because `2N` reaches `2 * 10^9` cards. Tracking only contiguous increasing ranges keeps the element count at most `2M + 1`.

## Why It Works

1. The initial deck is one increasing interval `[1, 2N]`.
2. Removing `2|k|` cards from the center leaves `N - |k|` cards above and `N - |k|` cards below.
3. Each move splits at positions `N - |k|` and `N + |k|`, adding at most two new intervals.
4. After `M` moves, at most `2M + 1` disjoint intervals partition `1..2N`.
5. An optimal increasing subsequence either takes all cards of an interval or none of them.
6. Taking one card from `[l, r]` forbids any earlier card inside `[l, r]` from outside and any later card inside `[l, r]` from outside.
7. Adding all remaining cards of that interval keeps the subsequence strictly increasing and raises its length.
8. Intervals are disjoint, so `r_a < l_b` holds if and only if `l_a < l_b`.
9. Sorting interval start values into ranks `1..S` turns the longest increasing subsequence into a maximum-weight increasing chain.
10. Subtracting the best chain weight from `2N` gives the minimum number of removed cards.

The table lists each key value and its formula.

| Quantity | Formula | Meaning |
| --- | --- | --- |
| Deck size | `totalCards = 2 * halfDeck` | Total cards numbered `1` through `2N` |
| Half-width | `halfWidth = |moveCommand|` | Half of the moved middle block |
| Left prefix | `leftCards = halfDeck - halfWidth` | Cards above the middle block |
| Middle width | `middleCards = 2 * halfWidth` | Cards moved to top or bottom |
| Node cap | `2 * M + 1 <= 200001` | Maximum intervals after `M` moves |
| Packed key | `(startCard << 20) | deckPos` | Sort key tying each start card to its position |
| Answer | `totalCards - longestKept` | Fewest cards deleted from the final deck |

Every card bound fits in signed 32-bit integers since `2N <= 2 * 10^9`. The packed sort key fits safely in signed 64-bit integers.

For the sample `N = 3`, `M = 2`, moves `[-2, 1]`, the deck changes step by step below.

| Step | Move | Blocks `(A, B, C)` | Resulting deck | Intervals `(start..end, len)` |
| --- | --- | --- | --- | --- |
| `0` | start | none | `[1, 2, 3, 4, 5, 6]` | `[1..6] (6)` |
| `1` | `-2` | `[1]`, `[2, 3, 4, 5]`, `[6]` | `[1, 6, 2, 3, 4, 5]` | `[1..1] (1), [6..6] (1), [2..5] (4)` |
| `2` | `1` | `[1, 6]`, `[2, 3]`, `[4, 5]` | `[2, 3, 1, 6, 4, 5]` | `[2..3] (2), [1..1] (1), [6..6] (1), [4..5] (2)` |

The four final intervals represent six cards in four records.

Sorting the start values `2, 1, 6, 4` assigns ranks `2, 1, 4, 3`, and the Fenwick tree updates appear below.

| Deck order | Interval | Rank | `queryFenwick(rank - 1)` | `candidateLen` | `longestKept` |
| --- | --- | --- | --- | --- | --- |
| `0` | `[2..3] (2)` | `2` | `0` | `2` | `2` |
| `1` | `[1..1] (1)` | `1` | `0` | `1` | `2` |
| `2` | `[6..6] (1)` | `4` | `2` | `3` | `3` |
| `3` | `[4..5] (2)` | `3` | `2` | `4` | `4` |

The optimal chain keeps `[2..3]` and `[4..5]` for weight `4`, so the answer is `6 - 4 = 2`.

## Code

Node layout and pool declarations keep every treap field in one 24-byte object for cache locality.

```nim
const
  flushBlockBytes = 1 shl 18
  maxNodeCount = 200005
  posBits = 20
  posMask = (1'i64 shl posBits) - 1'i64
  firstDigitValue = 48
  lastDigitValue = 57
  whitespaceLimit = 32
  initialSeed = 2463534242'u32

type
  TreapNode = object
    leftChild: int32
    rightChild: int32
    priority: uint32
    startCard: int32
    cardCount: int32
    subCount: int32
```

Every `int32` field fits `2 * 10^9` without overflow.
`maxNodeCount` reserves room for `2M + 1 = 200001` intervals with margin.
One contiguous array prevents per-node heap allocation.

Priority generation and node creation run in `O(1)` time per new interval.

```nim
proc nextPriority(): uint32 {.inline.} =
  var state = rngState
  state = state xor (state shl 13)
  state = state xor (state shr 17)
  state = state xor (state shl 5)
  rngState = state
  result = state

proc newNode(startCard, cardCount: int32): int32 {.inline.} =
  inc nodeCount
  result = nodeCount
  nodes[result].leftChild = 0
  nodes[result].rightChild = 0
  nodes[result].priority = nextPriority()
  nodes[result].startCard = startCard
  nodes[result].cardCount = cardCount
  nodes[result].subCount = cardCount

proc pullNode(nodeIdx: int32) {.inline.} =
  let leftIdx = nodes[nodeIdx].leftChild
  let rightIdx = nodes[nodeIdx].rightChild
  var total = nodes[nodeIdx].cardCount
  if leftIdx != 0:
    total += nodes[leftIdx].subCount
  if rightIdx != 0:
    total += nodes[rightIdx].subCount
  nodes[nodeIdx].subCount = total
```

Index `0` serves as the empty-tree sentinel so child reads avoid pointer checks.
`nextPriority` uses xorshift32 to keep expected tree height at `O(log M)`.
`pullNode` maintains exact subtree card counts after every structural change.

Tree merge joins two ordered interval sequences while keeping the max-heap priority invariant.

```nim
proc mergeTrees(leftRoot, rightRoot: int32): int32 =
  if leftRoot == 0:
    return rightRoot
  if rightRoot == 0:
    return leftRoot
  if nodes[leftRoot].priority >= nodes[rightRoot].priority:
    nodes[leftRoot].rightChild = mergeTrees(nodes[leftRoot].rightChild, rightRoot)
    pullNode(leftRoot)
    return leftRoot
  else:
    nodes[rightRoot].leftChild = mergeTrees(leftRoot, nodes[rightRoot].leftChild)
    pullNode(rightRoot)
    return rightRoot
```

All cards in `leftRoot` precede all cards in `rightRoot` in deck order.
The higher-priority root stays on top, and recursion depth matches tree height.
Cost is `O(log M)` expected time per call.

Tree split cuts the sequence after `prefixCards` cards, splitting an interior interval only when required.

```nim
proc splitTree(root, prefixCards: int32; leftRoot, rightRoot: var int32) =
  if root == 0:
    leftRoot = 0
    rightRoot = 0
    return
  if prefixCards <= 0:
    leftRoot = 0
    rightRoot = root
    return
  if prefixCards >= nodes[root].subCount:
    leftRoot = root
    rightRoot = 0
    return
  let leftIdx = nodes[root].leftChild
  let leftCards = if leftIdx != 0: nodes[leftIdx].subCount else: 0'i32
  if prefixCards <= leftCards:
    var splitLeft: int32
    splitTree(leftIdx, prefixCards, leftRoot, splitLeft)
    nodes[root].leftChild = splitLeft
    pullNode(root)
    rightRoot = root
  else:
    let currentCards = nodes[root].cardCount
    let remainingAfterLeft = prefixCards - leftCards
    if remainingAfterLeft < currentCards:
      let oldRight = nodes[root].rightChild
      let rightHalfNode = newNode(nodes[root].startCard + remainingAfterLeft, currentCards - remainingAfterLeft)
      nodes[root].cardCount = remainingAfterLeft
      nodes[root].rightChild = 0
      pullNode(root)
      leftRoot = root
      rightRoot = mergeTrees(rightHalfNode, oldRight)
    else:
      var splitRight: int32
      splitTree(nodes[root].rightChild, remainingAfterLeft - currentCards, splitRight, rightRoot)
      nodes[root].rightChild = splitRight
      pullNode(root)
      leftRoot = root
```

When a cut lands inside a node, `mergeTrees(rightHalfNode, oldRight)` restores the heap invariant for the new node.
Short-circuiting `prefixCards <= 0` and `prefixCards >= subCount` avoids redundant traversal at exact boundaries.
At most one node is created per split, so `M` moves stay within `2M + 1` nodes.

Bulk input reading and signed integer scanning parse the entire stream without token allocation.

```nim
proc readAllInput() =
  var line = ""
  while readLine(stdin, line):
    inputData.add line
    inputData.add '\n'
  inputLen = inputData.len

proc nextInt(): int32 =
  while scanPos < inputLen and ord(inputData[scanPos]) <= whitespaceLimit:
    inc scanPos
  var isNegative = false
  if scanPos < inputLen and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif scanPos < inputLen and inputData[scanPos] == '+':
    inc scanPos
  var parsedValue: int32 = 0
  while scanPos < inputLen:
    let byteVal = ord(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedValue = parsedValue * 10 + int32(byteVal - firstDigitValue)
    inc scanPos
  if isNegative: -parsedValue else: parsedValue
```

Checking bytes `<= 32` skips spaces, tabs, carriage returns, newlines, and blank separators.
Handling `-` and `+` parses signed shuffle commands and positive inputs safely.
Each input byte is scanned once in `O(input bytes)` time.

The Fenwick tree maintains prefix maximum weights over coordinate-compressed interval ranks.

```nim
proc updateFenwick(startRank, newValue, maxRank: int32) {.inline.} =
  var bitIndex = startRank
  while bitIndex <= maxRank:
    if newValue > fenwickMax[bitIndex]:
      fenwickMax[bitIndex] = newValue
    bitIndex += bitIndex and (-bitIndex)

proc queryFenwick(endRank: int32): int32 {.inline.} =
  var bitIndex = endRank
  var bestValue: int32 = 0
  while bitIndex > 0:
    if fenwickMax[bitIndex] > bestValue:
      bestValue = fenwickMax[bitIndex]
    bitIndex -= bitIndex and (-bitIndex)
  result = bestValue
```

Ranks are 1-based so `bitIndex and (-bitIndex)` terminates at `0` for queries and `maxRank` for updates.
Both operations take `O(log S)` time over `S <= 2M + 1` intervals.
Because interval start values are distinct, querying `rankVal - 1` strictly enforces increasing order.

The main driver runs all shuffles, flattens intervals iteratively, ranks them, solves weighted LIS, and flushes output in a buffered block.

```nim
when isMainModule:
  readAllInput()
  let halfDeck = nextInt()
  let moveCount = nextInt()
  let totalCards = halfDeck * 2
  var root = newNode(1'i32, totalCards)
  for moveIndex in 0 ..< moveCount:
    let moveCommand = nextInt()
    let halfWidth = if moveCommand >= 0: moveCommand else: -moveCommand
    let leftCards = halfDeck - halfWidth
    let middleCards = halfWidth * 2
    var leftTree, restTree, middleTree, rightTree: int32
    splitTree(root, leftCards, leftTree, restTree)
    splitTree(restTree, middleCards, middleTree, rightTree)
    if moveCommand > 0:
      root = mergeTrees(mergeTrees(middleTree, leftTree), rightTree)
    else:
      root = mergeTrees(mergeTrees(leftTree, rightTree), middleTree)
  let totalIntervals = int(nodeCount)
  packedCards.setLen(totalIntervals)
  intervalLens.setLen(totalIntervals)
  intervalRanks.setLen(totalIntervals)
  traversalStack.setLen(totalIntervals + 5)
  var stackTop = 0
  var currentNode = root
  var deckPos = 0
  while currentNode != 0 or stackTop > 0:
    while currentNode != 0:
      traversalStack[stackTop] = currentNode
      inc stackTop
      currentNode = nodes[currentNode].leftChild
    dec stackTop
    let nodeIdx = traversalStack[stackTop]
    packedCards[deckPos] = (int64(nodes[nodeIdx].startCard) shl posBits) or int64(deckPos)
    intervalLens[deckPos] = nodes[nodeIdx].cardCount
    inc deckPos
    currentNode = nodes[nodeIdx].rightChild
  sort(packedCards, cmp[int64])
  for rankIndex in 0 ..< totalIntervals:
    let origPos = int(packedCards[rankIndex] and posMask)
    intervalRanks[origPos] = int32(rankIndex + 1)
  fenwickMax.setLen(totalIntervals + 2)
  let maxRank = int32(totalIntervals)
  var longestKept: int32 = 0
  for intervalIndex in 0 ..< totalIntervals:
    let rankVal = intervalRanks[intervalIndex]
    let candidateLen = queryFenwick(rankVal - 1) + intervalLens[intervalIndex]
    updateFenwick(rankVal, candidateLen, maxRank)
    if candidateLen > longestKept:
      longestKept = candidateLen
  var outputBuffer = ""
  outputBuffer.add $(totalCards - longestKept)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Iterative traversal with `traversalStack` extracts all intervals in deck order without recursion.
Packing `(startCard << 20) | deckPos` avoids a custom comparator and works across `deckPos <= 200000 < 2^20`.
Buffered output flushes at `flushBlockBytes` and writes the final answer once.

## Complexity

Let `S <= 2M + 1` be the final number of intervals after `M` instructions.

| Phase | Time | Space |
| --- | --- | --- |
| Read and scan input | `O(M)` | `O(input bytes)` |
| Shuffle moves (implicit treap) | `O(M log M)` expected | `O(M)` |
| Iterative in-order flatten | `O(S)` | `O(S)` |
| Sort and rank intervals | `O(S log S)` | `O(S)` |
| Weighted LIS (Fenwick tree) | `O(S log S)` | `O(S)` |
| Total | `O(M log M)` | `O(M)` |

Memory usage stays under 15 MB for `M = 10^5` because `200005` compact nodes and four flat arrays fit tightly in RAM.

By contrast, simulating individual cards takes `O(N * M)` time and `O(N)` memory, which overflows both limits when `N = 10^9`.
