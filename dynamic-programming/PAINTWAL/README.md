# PAINTWAL — Paint on a Wall (SPOJ)

https://www.spoj.com/problems/PAINTWAL/

## Problem

You start with an unpainted 2-by-`n` wall and want it to match a target grid of uppercase color letters. In each step, you pick one color and paint a single axis-aligned rectangle, overwriting any older paint inside that rectangle.

Find the minimum number of steps needed to produce the target pattern for each test case.

- Input starts with the test case count `T`.
- Each case gives `n`, followed by two lines of `n` uppercase letters (`A` to `Z`).
- Output prints `Case #k: ans` on its own line for 1-based case index `k`.

This table lists the stated problem constraints and judge limits.

| Parameter | Value |
| --- | --- |
| Wall height | 2 rows |
| Wall width `n` | `1 <= n <= 8` |
| Cell colors | Uppercase letters `A` to `Z` |
| Time limit | 3000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

The wall holds at most 16 cells, so every answer lies between 1 and 16.

```text
Input:
3
3
ABA
CBC
3
BAA
CCB
3
BBB
BAB

Output:
Case #1: 3
Case #2: 3
Case #3: 2
```

## Idea

Run the painting backward like peeling stickers off a finished poster. A sticker on top hides whatever sat underneath it, so any cell already peeled away becomes a wild card for earlier strokes.

Track the remaining unpeeled cells as two 8-bit masks (`mask0` for row 0 and `mask1` for row 1). Remove identical adjacent columns first, then safely peel any color whose bounding box holds no other remaining color.

Use bucketed A* search (best-first search ordered by `g + h`) over maximal single-color runs. Exact 1D row costs (`d1Row0`, `d1Row1`) and row-exclusive colors guide the search.

Checking every arbitrary rectangle across all `2^16` masks wastes work on sub-rectangles and states that cannot beat the best bound. Maximal runs plus safe peeling cut both the branching factor and the number of visited states while keeping the answer exact.

## Why It Works

1. **Reverse peeling matches forward painting.** Undo strokes from last to first. Each removed stroke touches only its own color or already-removed cells.
2. **Identical adjacent columns collapse.** Two equal adjacent columns behave as one column. Any stroke touching one extends to both at zero extra cost.
3. **Pure bounding boxes peel safely.** Suppose a rectangle spans all remaining cells of color `c` and holds no other color. Placing that rectangle last never increases the step count.
4. **Monotonicity keeps only maximal runs.** Removing a larger valid rectangle leaves a subset of remaining cells, and a subset never requires more strokes. Across all colors in a row, maximal runs hold at most `n` choices.
5. **Disjoint row colors solve immediately.** If row 0 and row 1 share no remaining color, no stroke can help both rows at once. The exact remaining cost equals `d1Row0[mask0] + d1Row1[mask1]`.
6. **The heuristic is admissible and consistent.** Let `onlyRow0` count colors present in `mask0` only, and `onlyRow1` count colors in `mask1` only. No stroke of a color in `onlyRow1` removes any cell of `mask0`, so `d1Row0[mask0] + onlyRow1` never overestimates. Taking the larger of both row bounds gives a tight lower bound that drops by at most 1 per stroke.

This table summarizes each term used in the lower bound and state search.

| Term | Meaning |
| --- | --- |
| `mask0`, `mask1` | Bitmasks of unpeeled cells on row 0 and row 1 |
| `colorsRow0[m]`, `colorsRow1[m]` | 16-bit masks of distinct colors still present in row mask `m` |
| `d1Row0[m]`, `d1Row1[m]` | Exact minimum strokes to finish row mask `m` alone |
| `onlyRow0`, `onlyRow1` | Counts of remaining colors exclusive to one row |
| `startCost` | Strokes peeled safely before A* search begins |

Each quantity comes from a 256-entry lookup table built once per test case.

The worked example below traces the second sample grid (`BAA / CCB`) with dots showing peeled wild-card cells.

```text
State 0:                         BAA / CCB
Peel A on row 0 [1..2] (cost 1): B.. / CCB
Peel C on row 1 [0..1] (cost 2): B.. / ..B
Peel B on both [0..2] (cost 3):  ... / ...
```

Notice that peeling `A` and `C` turns the middle column into wild cards, letting one `B` stroke bridge both corners.

A second example (`ACBB / ACCA`) shows why naive column-interval splitting fails while reverse peeling succeeds in 3 strokes.

```text
State 0:                         ACBB / ACCA
Peel B on row 0 [2..3] (cost 1): AC.. / ACCA
Peel C on both [1..2] (cost 2):  A... / A..A
Peel A on both [0..3] (cost 3):  .... / ....
```

No single column cut separates the `C` and `B` strokes without splitting one of them, yet reverse peeling clears both cleanly.

## Code

Precompute lowest-bit, highest-bit, and popcount lookup tables for all 8-bit masks.

```nim
proc initBitTables() =
  for mask in 1..<maxRowStates:
    var lowest = 0
    while ((mask shr lowest) and 1) == 0:
      inc lowest
    lsbTable[mask] = int8(lowest)
    var highest = maxCols - 1
    while ((mask shr highest) and 1) == 0:
      dec highest
    msbTable[mask] = int8(highest)
    popTable[mask] = popTable[mask and (mask - 1)] + 1
```

Loop runs 255 times total at startup. Table lookups replace bit-scan branches inside the search loop and cost O(1).

Build the exact 1D stroke count, color bitset, and maximal runs for every mask of a single row.

```nim
proc buildRowTables(
  colors: var array[maxCols, int];
  outDist: var array[maxRowStates, uint8];
  outColors: var array[maxRowStates, uint16];
  outMoveCnt: var array[maxRowStates, uint8];
  outMoves: var array[maxRowStates, array[maxCols, uint8]]
) =
  let totalMasks = 1 shl gridCols
  outDist[0] = 0
  outColors[0] = 0
  outMoveCnt[0] = 0
  var runs: array[maxCols, int]
  var dp: array[maxCols, array[maxCols, uint8]]
  for mask in 1..<totalMasks:
    var runCount = 0
    var colorBits: uint16 = 0
    var remaining = mask
    var activeColor = -1
    var activeRun = 0
    while remaining != 0:
      let col = int(lsbTable[remaining])
      let bit = 1 shl col
      remaining = remaining and (remaining - 1)
      let colorVal = colors[col]
      colorBits = colorBits or uint16(1 shl colorVal)
      if colorVal == activeColor:
        activeRun = activeRun or bit
      else:
        if activeRun != 0:
          outMoves[mask][runCount - 1] = uint8(activeRun)
        runs[runCount] = colorVal
        inc runCount
        activeColor = colorVal
        activeRun = bit
    outMoves[mask][runCount - 1] = uint8(activeRun)
    outMoveCnt[mask] = uint8(runCount)
    outColors[mask] = colorBits
    if runCount == 1:
      outDist[mask] = 1
      continue
    for idx in 0..<runCount:
      dp[idx][idx] = 1
    for length in 2..runCount:
      for leftIdx in 0..(runCount - length):
        let rightIdx = leftIdx + length - 1
        var bestVal = dp[leftIdx][rightIdx - 1] + 1
        let rightColor = runs[rightIdx]
        for midIdx in leftIdx..<rightIdx:
          if runs[midIdx] == rightColor:
            var cand = dp[leftIdx][midIdx]
            if midIdx + 1 <= rightIdx - 1:
              cand = cand + dp[midIdx + 1][rightIdx - 1]
            if cand < bestVal:
              bestVal = cand
        dp[leftIdx][rightIdx] = bestVal
    outDist[mask] = dp[0][runCount - 1]
```

Compressing adjacent equal colors yields at most `n` runs. The interval DP computes the exact 1D painting cost for each mask in `O(runCount^3)` time, bounded by `8^3` steps per mask.

Safely peel every color whose bounding box contains no other remaining color.

```nim
proc tryPeelColor(colorIdx: int; mask0: var int; mask1: var int): bool {.inline.} =
  let c0 = int(colorMask0[colorIdx]) and mask0
  let c1 = int(colorMask1[colorIdx]) and mask1
  let unionMask = c0 or c1
  let leftCol = int(lsbTable[unionMask])
  let rightCol = int(msbTable[unionMask])
  let spanMask = ((1 shl (rightCol - leftCol + 1)) - 1) shl leftCol
  if (c0 != 0 and (spanMask and mask0) != c0) or
     (c1 != 0 and (spanMask and mask1) != c1):
    return false
  mask0 = mask0 xor c0
  mask1 = mask1 xor c1
  result = true
```

Checking `c0 != 0` and `c1 != 0` separately prevents a single-row color from checking the opposite row. Clearing the color uses two XOR instructions and runs in O(1).

Compute the admissible lower bound and detect disjoint row colors in constant time.

```nim
proc computeHeuristic(mask0: int; mask1: int): int {.inline.} =
  let rowColors0 = int(colorsRow0[mask0])
  let rowColors1 = int(colorsRow1[mask1])
  if (rowColors0 and rowColors1) == 0:
    return int(d1Row0[mask0]) + int(d1Row1[mask1])
  let onlyRow0 = popcount16(rowColors0 and (not rowColors1))
  let onlyRow1 = popcount16(rowColors1 and (not rowColors0))
  let bound0 = int(d1Row0[mask0]) + onlyRow1
  let bound1 = int(d1Row1[mask1]) + onlyRow0
  if bound0 >= bound1:
    result = bound0
  else:
    result = bound1
```

A zero bitwise AND between `rowColors0` and `rowColors1` returns the exact remaining answer immediately. Otherwise the maximum of both row bounds runs in O(1) using `popTable`.

Generate and relax bucketed A* successors with a fixed-size doubly-linked bucket list.

```nim
proc unlinkBucket(stateKey: int) {.inline.} =
  let bIdx = int(bucketIdx[stateKey])
  if bIdx < 0:
    return
  let prevKey = int(bucketPrev[stateKey])
  let nextKey = int(bucketNext[stateKey])
  if prevKey != -1:
    bucketNext[prevKey] = int32(nextKey)
  else:
    bucketHead[bIdx] = int32(nextKey)
  if nextKey != -1:
    bucketPrev[nextKey] = int32(prevKey)
  bucketIdx[stateKey] = -1

proc pushBucket(stateKey: int; bIdx: int) {.inline.} =
  let headKey = bucketHead[bIdx]
  bucketPrev[stateKey] = -1
  bucketNext[stateKey] = headKey
  if headKey != -1:
    bucketPrev[headKey] = int32(stateKey)
  bucketHead[bIdx] = int32(stateKey)
  bucketIdx[stateKey] = int8(bIdx)
```

Indexing links directly by `stateKey` keeps every state in at most one bucket at once. Unlinking and inserting run in O(1) with zero heap growth or overflow risk.

Read all input into one buffer, scan tokens by index, and flush output in 256 KiB blocks.

```nim
proc readAllInput(): string =
  var line = ""
  result = ""
  while readLine(stdin, line):
    result.add(line)
    result.add('\n')

proc nextInt(inputData: string; scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value
```

Skipping all bytes `<= ' '` handles blank lines, tabs, leading zeros, and CRLF line endings cleanly. One input buffer and one block-flushed output buffer avoid per-line stream overhead.

## Complexity

Let `n <= 8` be the wall width and `C <= 2n` be the number of distinct colors in one case.

This table breaks down time and space costs per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Startup bit tables | `O(2^n * n)` | `O(2^n)` |
| Per-case column collapse and color compression | `O(n)` | `O(n)` |
| Per-case 1D row tables | `O(2^n * n^3)` | `O(2^n * n)` |
| Per-case bucketed A* search | `O(2^(2n) * n * C)` worst case | `O(2^(2n))` |
| Input scan and buffered output | `O(bytes)` | `O(bytes)` |

For `n = 8`, the entire search state fits inside `2^16 = 65536` slots using fixed static arrays. Naive unweighted search tests all `O(n^2)` rectangles per mask without safe peeling or 1D lower bounds, visiting far more states per case.

Safe peeling, column merging, and the row-exclusive lower bound make typical grids finish after a small fraction of the 65536-state space.
