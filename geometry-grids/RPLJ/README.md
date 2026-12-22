# RPLJ — Just the distance (SPOJ)

https://www.spoj.com/problems/RPLJ/

## Problem

Each test case gives a square grid holding two separate four-connected regions of `*` cells. Compare the shortest global four-way distance (north, south, east, west) between any pair of cells across the two regions against the shortest global eight-way distance (allowing diagonals). Print `1` when the two minimum distances tie, and print `0` when diagonal steps achieve a strictly shorter distance.

Input begins with the test count `T`. Each case gives an integer `N` followed by `N` rows of `N` characters from `-` (empty) and `*` (occupied). The statement guarantees two separate four-connected regions of `*` cells in every case.

Output prints one line per case in the form `Scenario #i: a`, where `i` is the 1-based case index and `a` is `1` or `0`.

The table below summarizes the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Grid side `N` | `2 <= N <= 1000` |
| Time limit | `106 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The statement bounds are tight enough that every case needs linear work in the grid area.

Sample input:

```text
2
5
---**
---**
-----
**---
**---
4
*--*
*--*
*--*
*--*
```

Sample output:

```text
Scenario #1: 0
Scenario #2: 1
```

## Idea

Think of each region as a beacon painting outward on the grid in ripples. The global minimum four-way distance equals the global minimum eight-way distance if and only if some axis-aligned pair of cells (sharing a row or a column) attains that minimum Chebyshev distance.

The program labels one region with a breadth-first search (BFS), finds the shortest axis-aligned distance `minAligned` between the two regions in one row-major sweep, exits early with `0` if no pair shares a row or column, and otherwise runs a single two-pass Chebyshev distance transform from Map A to check whether any Map B cell sits strictly closer than `minAligned`.

Scanning the grid once beats the naive all-pairs comparison that wastes time multiplying the sizes of both regions.

## Why It Works

1. Four-way distance between two cells is the Manhattan distance `|dr| + |dc|`, and eight-way distance is the Chebyshev distance `max(|dr|, |dc|)`.
2. Those two distances match if and only if `dr = 0` or `dc = 0`, meaning the two cells share a row or a column.
3. Let `d4` be the minimum Manhattan distance over all pairs `(a, b)` with `a` in Map A and `b` in Map B, let `d8` be the minimum Chebyshev distance over all such pairs, and let `minAligned` be the minimum distance over pairs sharing a row or a column.
4. Because `d8 <= d4 <= minAligned`, we have `d4 == d8` if and only if `minAligned` is finite and `d8 >= minAligned`.
5. Checking row and column overlap alone is wrong: two regions can share a row at distance `5` while another pair sits at Chebyshev distance `3` along a diagonal.
6. Comparing per-start-point ties (`exists p: d4(p) == d8(p)`) also disagrees with the global minimum: a single distant aligned point can tie locally from its own side while a much closer diagonal pair exists elsewhere between the two regions.
7. The two-pass Chebyshev sweep computes exact distances from Map A in constant work per cell without a queue. The top-to-bottom pass resolves every Map A cell above or on the current row, and the bottom-to-top pass folds in every Map A cell below it; any Map B cell reaching `< minAligned` exits early with `0`.

The table below names each term in the global tie condition.

| Term | Meaning |
| --- | --- |
| `d4` | Minimum Manhattan distance over all pairs `(a, b)` across Map A and Map B |
| `d8` | Minimum Chebyshev distance over all pairs `(a, b)` across Map A and Map B |
| `minAligned` | Minimum distance over all pairs `(a, b)` sharing a row or column |
| `infDist` | Sentinel value `4000`, strictly larger than the maximum possible distance `999` |

A finite `minAligned` with no Map B cell strictly closer than `minAligned` in Chebyshev distance proves `d4 == d8`.

The worked example below uses a `7 x 7` grid where both regions share row `3`, yet diagonal steps still win from every start cell.

```text
r0: ***----
r1: *------
r2: *------
r3: *----*-
r4: -----*-
r5: -----*-
r6: ---***-
```

The table below lists `d4` and `d8` from every cell in Map A and Map B.

| Start cell | Region | `d4` | `d8` |
| --- | --- | --- | --- |
| `(0, 0)` | A | `8` | `5` |
| `(0, 1)` | A | `7` | `4` |
| `(0, 2)` | A | `6` | `3` |
| `(1, 0)` | A | `7` | `5` |
| `(2, 0)` | A | `6` | `4` |
| `(3, 0)` | A | `5` | `3` |
| `(3, 5)` | B | `5` | `3` |
| `(4, 5)` | B | `6` | `4` |
| `(5, 5)` | B | `7` | `5` |
| `(6, 3)` | B | `6` | `3` |
| `(6, 4)` | B | `7` | `4` |
| `(6, 5)` | B | `8` | `5` |

Every cell has `d8 < d4`, so the program prints `0` even though row `3` contains both `(3, 0)` and `(3, 5)`.

## Code

Bulk input reads stdin once in 64 KiB chunks, and the scanner reads integers and grid characters directly by index.

```nim
proc readAllInput(): string =
  result = newString(initialInputBytes)
  var totalBytes = 0
  while true:
    let bytesRead = readBuffer(stdin, addr result[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
    if totalBytes + readChunkBytes > result.len:
      result.setLen(result.len * 2)
  result.setLen(totalBytes)

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLen = inputData.len
  while scanPos < inputLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value
```

`readBuffer` avoids per-line string allocations and handles CRLF, blank lines, and missing trailing newlines.
`nextInt` skips any non-digit separator before accumulating non-negative integers in linear time.
Total input cost equals one pass over the input bytes.

Component labeling marks all stars as `mapBCell` and floods the first star's component into `mapACell` with a flat BFS queue.

```nim
  if firstStarIdx < 0:
    return 0
  var queueHead = 0
  var queueTail = 0
  gridCells[firstStarIdx] = mapACell
  bfsQueue[queueTail] = int32(firstStarIdx)
  inc queueTail
  while queueHead < queueTail:
    let currentIdx = int(bfsQueue[queueHead])
    inc queueHead
    let northIdx = currentIdx - stride
    if gridCells[northIdx] == mapBCell:
      gridCells[northIdx] = mapACell
      bfsQueue[queueTail] = int32(northIdx)
      inc queueTail
    let southIdx = currentIdx + stride
    if gridCells[southIdx] == mapBCell:
      gridCells[southIdx] = mapACell
      bfsQueue[queueTail] = int32(southIdx)
      inc queueTail
    let westIdx = currentIdx - 1
    if gridCells[westIdx] == mapBCell:
      gridCells[westIdx] = mapACell
      bfsQueue[queueTail] = int32(westIdx)
      inc queueTail
    let eastIdx = currentIdx + 1
    if gridCells[eastIdx] == mapBCell:
      gridCells[eastIdx] = mapACell
      bfsQueue[queueTail] = int32(eastIdx)
      inc queueTail
  let minAligned = findMinAligned(gridSide)
  if minAligned >= infDist:
    return 0
  if globalMinChebAtLeast(gridSide, minAligned):
    return 1
  return 0
```

A one-cell sentinel border of `freeCell` removes all edge checks inside the BFS loop.
The iterative queue avoids recursion stack overflow on long snake-shaped components up to `N^2` cells.
If no row or column holds both regions, `minAligned >= infDist` exits before the Chebyshev sweep.

`findMinAligned` finds the shortest row- or column-aligned distance between Map A and Map B in a single row-major pass.

```nim
proc findMinAligned(gridSide: int): int16 =
  let stride = gridSide + 2
  var bestAligned = infDist
  for col in 1..gridSide:
    colLastA[col] = -1
    colLastB[col] = -1
  for row in 1..gridSide:
    let rowBase = row * stride
    let rowIdx = int32(row)
    var lastA = -1
    var lastB = -1
    for col in 1..gridSide:
      let cellMark = gridCells[rowBase + col]
      if cellMark == mapACell:
        if lastB > 0:
          let dist = int16(col - lastB)
          if dist < bestAligned:
            bestAligned = dist
        let prevRowB = int(colLastB[col])
        if prevRowB > 0:
          let dist = int16(row - prevRowB)
          if dist < bestAligned:
            bestAligned = dist
        lastA = col
        colLastA[col] = rowIdx
      elif cellMark == mapBCell:
        if lastA > 0:
          let dist = int16(col - lastA)
          if dist < bestAligned:
            bestAligned = dist
        let prevRowA = int(colLastA[col])
        if prevRowA > 0:
          let dist = int16(row - prevRowA)
          if dist < bestAligned:
            bestAligned = dist
        lastB = col
        colLastB[col] = rowIdx
  return bestAligned
```

Tracking only the latest Map A and Map B coordinates on each row and column guarantees every closest aligned pair is checked in `O(N^2)` time.

`globalMinChebAtLeast` runs one two-pass Chebyshev distance transform from Map A and returns `false` as soon as any Map B cell reaches `< minAligned`.

```nim
proc globalMinChebAtLeast(gridSide: int, limitDist: int16): bool =
  let stride = gridSide + 2
  let bottomRow = gridSide + 1
  for col in 0..bottomRow:
    chebDist[col] = infDist
    chebDist[bottomRow * stride + col] = infDist
  for row in 1..gridSide:
    let rowBase = row * stride
    let prevRowBase = rowBase - stride
    chebDist[rowBase] = infDist
    chebDist[rowBase + bottomRow] = infDist
    var prevDist = infDist
    for col in 1..gridSide:
      let cellIdx = rowBase + col
      let cellMark = gridCells[cellIdx]
      if cellMark == mapACell:
        chebDist[cellIdx] = 0
        prevDist = 0
      else:
        let upperIdx = prevRowBase + col
        var bestDist = chebDist[upperIdx]
        let upperLeft = chebDist[upperIdx - 1]
        let upperRight = chebDist[upperIdx + 1]
        if upperLeft < bestDist:
          bestDist = upperLeft
        if upperRight < bestDist:
          bestDist = upperRight
        if prevDist < bestDist:
          bestDist = prevDist
        inc bestDist
        if bestDist > infDist:
          bestDist = infDist
        chebDist[cellIdx] = bestDist
        prevDist = bestDist
        if cellMark == mapBCell and bestDist < limitDist:
          return false
    prevDist = infDist
    for col in countdown(gridSide, 1):
      let cellIdx = rowBase + col
      let currentDist = chebDist[cellIdx]
      if currentDist == 0:
        prevDist = 0
      else:
        let rightCandidate = prevDist + 1
        var updatedDist = currentDist
        if rightCandidate < updatedDist:
          updatedDist = rightCandidate
          chebDist[cellIdx] = updatedDist
        prevDist = updatedDist
        if gridCells[cellIdx] == mapBCell and updatedDist < limitDist:
          return false
  for row in countdown(gridSide, 1):
    let rowBase = row * stride
    let nextRowBase = rowBase + stride
    for col in 1..gridSide:
      let cellIdx = rowBase + col
      let cellMark = gridCells[cellIdx]
      if cellMark != mapACell:
        let lowerIdx = nextRowBase + col
        var bestDist = chebDist[cellIdx]
        var lowerDist = chebDist[lowerIdx]
        let lowerLeft = chebDist[lowerIdx - 1]
        let lowerRight = chebDist[lowerIdx + 1]
        if lowerLeft < lowerDist:
          lowerDist = lowerLeft
        if lowerRight < lowerDist:
          lowerDist = lowerRight
        inc lowerDist
        if lowerDist < bestDist:
          bestDist = lowerDist
          chebDist[cellIdx] = bestDist
        if cellMark == mapBCell and bestDist < limitDist:
          return false
  return true
```

Only one direction (Map A to Map B) is needed because global minimum distance is symmetric.
This pass takes `O(N^2)` time in the worst case and exits early whenever a diagonal shortcut beats `minAligned`.

The driver buffers answers in 256 KiB blocks and flushes once at the end.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for caseIndex in 1..testCount:
    let answer = solveCase(inputData, scanPos)
    outputBuffer.add "Scenario #"
    outputBuffer.add $caseIndex
    outputBuffer.add ": "
    if answer == 1:
      outputBuffer.add "1\n"
    else:
      outputBuffer.add "0\n"
    if outputBuffer.len >= flushBlockBytes:
      flushOutput(outputBuffer)
  flushOutput(outputBuffer)
```

Block flushing caps output memory and avoids per-line stream overhead when `T` is large.
The final flush writes any remaining lines left in `outputBuffer`.

## Complexity

The table below gives time and space per phase for one grid of side `N`.

| Phase | Time | Space |
| --- | --- | --- |
| Read grid | `O(N^2)` | `O(N^2)` |
| BFS label and `findMinAligned` | `O(N^2)` | `O(N^2)` |
| Single-direction Chebyshev sweep | `O(N^2)` | `O(N^2)` |
| Total per case | `O(N^2)` | `O(N^2)` |

Across `T` cases with side `N_i`, total runtime is `O(sum N_i^2)` and static working memory stays fixed for `N <= 1000`.
By contrast, checking every pair of `*` cells across both regions takes `O(N^4)` time per case and exceeds the time limit.
