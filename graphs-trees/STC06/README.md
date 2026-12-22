# STC06 — Keyboard (SPOJ)

Problem URL: https://www.spoj.com/problems/STC06/

## Problem

An `N x M` keyboard has every key covered by a `1 x 2` domino tile except the top-left key. You may slide a domino by its shorter side onto the single open key, and you may press a key only while it is open. Find the fewest tile moves needed to press every vowel (`a`, `e`, `i`, `o`, `u`, or `y`), or print `NIE` if that is impossible.

Input gives `N` and `M`, then `N` lines of `M` lowercase letters, then `N` lines of `M` tile marks (`.` open, `-` horizontal, `|` vertical). Output prints one integer or the word `NIE` followed by a newline.

This table lists the stated input bounds and judge limits.

| Item | Value |
| :--- | :--- |
| Grid dimensions | `1 <= N, M < 70` (odd, `(N * M - 1) / 2` dominoes) |
| Vowels | `a`, `e`, `i`, `o`, `u`, `y` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The largest legal grid has `69 x 69` keys and at most `1225` reachable open positions.

Sample input:

```text
3 3
ytr
hgf
dsa
.--
|||
|||
```

Sample output:

```text
2
```

## Idea

Think of the open key as a walker inside a maze of fixed doorways where each domino swings between two even-grid rooms. Every slide shifts the open key by two steps along one row or column, so only cells with even row and even column can ever open. Each initial domino pairs one such cell with the single parent cell on the opposite side of its midpoint, forming a rooted tree at `(0, 0)`.

If any vowel sits on a cell with an odd row or odd column, print `NIE`. Otherwise run a breadth-first search (BFS, a level-by-level scan) from `(0, 0)` to find node depths and parents, mark the smallest subtree covering all vowels, and compute `2 * subtreeEdges - maxVowelDepth`. The cost is constant work per cell, whereas searching full domino board states blows up exponentially with the tile count.

Every puzzle reduces to one short walk on a tree of at most `1225` nodes.

## Why It Works

1. **Parity invariant.** The open key starts at `(0, 0)`. Sliding a `1 x 2` domino by its shorter side always moves the open key by `(±2, 0)` or `(0, ±2)`. So every reachable cell has an even row and an even column.
2. **Unique run pairing.** In any row, a maximal contiguous run of `-` characters splits uniquely into consecutive horizontal pairs from left to right. The same holds for vertical runs of `|` in each column.
3. **One parent per room.** A horizontal domino on an even row covers one even-even cell `child` and one midpoint `mid`. Only the cell `parent` on the opposite side of `mid` can slide that domino in, giving `child` at most one parent. Vertical dominoes on even columns work the same way.
4. **No cycles.** Suppose a simple cycle of such edges existed on the even-even grid. By Euler's formula, the strictly interior region would hold one more chessboard-black cell than chessboard-white cell, so dominoes could not tile it. Because `(0, 0)` sits at the corner, it cannot lie inside any cycle, so every even-even cell connects to `(0, 0)` in one tree.
5. **Minimum walk length.** Every edge in the minimal subtree containing `(0, 0)` and all vowels must be crossed at least once. Returning from a branch crosses those edges twice, while the path to the last visited vowel is crossed once. Ending at the deepest vowel minimizes total moves.

This table defines every term in the walk formula.

| Term | Meaning |
| :--- | :--- |
| `nodeCount` | Number of even-even cells, `((N + 1) div 2) * ((M + 1) div 2)` |
| `subtreeEdges` | Edges in the smallest subtree covering `(0, 0)` and all vowels |
| `maxVowelDepth` | Largest distance in moves from `(0, 0)` to any vowel |
| `moveCount` | `2 * subtreeEdges - maxVowelDepth` |

When there are no vowels, or only `(0, 0)` holds a vowel, both counts are zero and the answer is `0`.

Consider this `3 x 5` example:

```text
3 5
bcdfg
hjklm
anpqe
.----
|||||
|||||
```

The vowels sit at `(2, 0)` (`a`) and `(2, 4)` (`e`), both on even coordinates. Parsing the dominoes produces these edges from root `(0, 0)`:

- `(0, 0) -> (2, 0)` at depth `1` (vowel `a`).
- `(0, 0) -> (0, 2)` at depth `1`.
- `(0, 2) -> (2, 2)` at depth `2` (branch with no vowels, skipped).
- `(0, 2) -> (0, 4)` at depth `2`.
- `(0, 4) -> (2, 4)` at depth `3` (vowel `e`).

The minimal subtree uses `4` edges: `(0, 0)-(2, 0)`, `(0, 0)-(0, 2)`, `(0, 2)-(0, 4)`, and `(0, 4)-(2, 4)`. The deepest vowel is `(2, 4)` at depth `3`. The formula gives `2 * 4 - 3 = 5` moves: `(0, 0) -> (2, 0) -> (0, 0) -> (0, 2) -> (0, 4) -> (2, 4)`.

## Code

Bulk input and hand scanner: reads all bytes once and parses integers and non-space characters without splitting tokens.

```nim
const
  readChunkBytes = 1 shl 16
  outputFlushBytes = 1 shl 18

var inputData = ""
var chunkData = newString(readChunkBytes)
while true:
  let bytesRead = stdin.readBuffer(addr chunkData[0], readChunkBytes)
  if bytesRead == 0:
    break
  let oldLength = inputData.len
  inputData.setLen(oldLength + bytesRead)
  copyMem(addr inputData[oldLength], addr chunkData[0], bytesRead)

var scanPos = 0

proc nextInt(): int =
  let totalLength = inputData.len
  while scanPos < totalLength and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var value = 0
  while scanPos < totalLength:
    let digit = ord(inputData[scanPos]) - 48
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  return value

proc nextChar(): char =
  let totalLength = inputData.len
  while scanPos < totalLength and ord(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos < totalLength:
    result = inputData[scanPos]
    inc scanPos
  else:
    result = '\0'
```

Skipping ASCII bytes `<= 32` handles spaces, tabs, blank lines, and CRLF line endings. The input loop runs in time linear in input bytes and allocates one growing buffer.

Buffered output: writes output through a `256 KiB` buffer and flushes once at exit.

```nim
var outputBuffer = newStringOfCap(outputFlushBytes)

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendText(text: string) =
  if outputBuffer.len + text.len > outputFlushBytes:
    flushOutput()
  outputBuffer.add(text)
```

Using `setLen(0)` reuses the buffer without extra heap allocation. Flushing runs once for this single-line answer.

Vowel reading and parity check: marks reachable vowel targets and flags any odd-coordinate vowel.

```nim
proc isVowel(letter: char): bool =
  return letter == 'a' or letter == 'e' or letter == 'i' or
         letter == 'o' or letter == 'u' or letter == 'y'
```

```nim
  let gridRows = (rowCount + 1) div 2
  let gridCols = (colCount + 1) div 2
  let nodeCount = gridRows * gridCols
  var needsVisit = newSeq[bool](nodeCount)
  var vowelCount = 0
  var impossible = false

  for row in 0 ..< rowCount:
    for col in 0 ..< colCount:
      let letter = nextChar()
      if isVowel(letter):
        if (row and 1) != 0 or (col and 1) != 0:
          impossible = true
        else:
          let nodeId = (row div 2) * gridCols + (col div 2)
          needsVisit[nodeId] = true
          inc vowelCount

  let cellCount = rowCount * colCount
  var dominoGrid = newString(cellCount)
  for idx in 0 ..< cellCount:
    dominoGrid[idx] = nextChar()

  if impossible:
    appendText("NIE\n")
    flushOutput()
    return

  if vowelCount == 0 or (vowelCount == 1 and needsVisit[0]):
    appendText("0\n")
    flushOutput()
    return
```

Wait to exit until after scanning vowels so `impossible` checks every cell. Setting `nodeId = (row div 2) * gridCols + (col div 2)` packs all even-even cells tightly.

Domino edge builder: scans horizontal `-` runs and vertical `|` runs to link each child room to its parent room.

```nim
  for row in 0 ..< rowCount:
    let rowBase = row * colCount
    var col = 0
    while col < colCount:
      if dominoGrid[rowBase + col] == '-':
        if (row and 1) == 0 and col + 1 < colCount:
          var childCol = col + 1
          var parentCol = col - 1
          if (col and 1) == 0:
            childCol = col
            parentCol = col + 2
          if parentCol >= 0 and parentCol < colCount:
            let nodeRow = row div 2
            let parentId = nodeRow * gridCols + (parentCol div 2)
            let childId = nodeRow * gridCols + (childCol div 2)
            childTo[edgeUsed] = childId
            childNext[edgeUsed] = childHead[parentId]
            childHead[parentId] = edgeUsed
            inc edgeUsed
        inc col, 2
      else:
        inc col

  for col in 0 ..< colCount:
    var row = 0
    while row < rowCount:
      if dominoGrid[row * colCount + col] == '|':
        if (col and 1) == 0 and row + 1 < rowCount:
          var childRow = row + 1
          var parentRow = row - 1
          if (row and 1) == 0:
            childRow = row
            parentRow = row + 2
          if parentRow >= 0 and parentRow < rowCount:
            let nodeCol = col div 2
            let parentId = (parentRow div 2) * gridCols + nodeCol
            let childId = (childRow div 2) * gridCols + nodeCol
            childTo[edgeUsed] = childId
            childNext[edgeUsed] = childHead[parentId]
            childHead[parentId] = edgeUsed
            inc edgeUsed
        inc row, 2
      else:
        inc row
```

Advancing by `2` after each `-` or `|` pairs runs deterministically without a visited matrix. Both loops ignore odd rows (for `-`) and odd columns (for `|`) because those dominoes never touch an even-even cell.

Iterative BFS and reverse-order subtree count: computes depths from node `0`, checks reachability, and counts minimal-subtree edges bottom up.

```nim
  while queueHead < queueTail:
    let current = queueNodes[queueHead]
    inc queueHead
    let nextDepth = nodeDepth[current] + 1
    var edgeIdx = childHead[current]
    while edgeIdx != -1:
      let neighbor = childTo[edgeIdx]
      if not visitedNode[neighbor]:
        visitedNode[neighbor] = true
        nodeDepth[neighbor] = nextDepth
        treeParent[neighbor] = current
        queueNodes[queueTail] = neighbor
        inc queueTail
      edgeIdx = childNext[edgeIdx]

  var maxVowelDepth = 0
  for nodeId in 0 ..< nodeCount:
    if needsVisit[nodeId]:
      if not visitedNode[nodeId]:
        appendText("NIE\n")
        flushOutput()
        return
      if nodeDepth[nodeId] > maxVowelDepth:
        maxVowelDepth = nodeDepth[nodeId]

  var inSubtree = needsVisit
  var subtreeEdges = 0
  for pos in countdown(queueTail - 1, 1):
    let nodeId = queueNodes[pos]
    if inSubtree[nodeId]:
      inc subtreeEdges
      inSubtree[treeParent[nodeId]] = true

  let moveCount = 2 * subtreeEdges - maxVowelDepth
  appendText($moveCount)
  appendText("\n")
  flushOutput()
```

Walking `queueNodes` backward visits every child before its parent with zero recursion. Each marked non-root node contributes one edge to `subtreeEdges` and propagates its mark upward.

## Complexity

This table summarizes time and space across every phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan and parity check | `O(N * M)` | `O(N * M)` |
| Domino run pairing and graph build | `O(N * M)` | `O(N * M)` |
| BFS and reverse subtree count | `O(N * M)` | `O(N * M)` |
| Total | `O(N * M)` | `O(N * M)` |

Both time and memory scale linearly with the keyboard area, at most `4761` cells. A naive breadth-first search over board configurations and pressed-vowel bitmasks explores exponentially many states.

For `N, M < 70`, the solution finishes in one linear pass over a tiny flat tree.
