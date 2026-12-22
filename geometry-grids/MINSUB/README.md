# MINSUB — Largest Submatrix (SPOJ)

https://www.spoj.com/problems/MINSUB/

## Problem

You receive a grid of non-negative integers and a target area `K`. Pick an axis-aligned subrectangle with area at least `K` so its smallest entry is as large as possible, and report that smallest entry plus the largest area attaining it.

Each input begins with `T`, the number of test cases. Each case gives `R`, `C`, and `K` on one line, followed by `R` lines of `C` integers `M[r][c]`.

Print one line per case containing two space-separated integers: the best minimum value `bestMin` and the maximum area `bestArea` of a subrectangle with minimum `bestMin`.

The table summarizes the statement bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 10` |
| Grid rows `R` and columns `C` | `1 <= R, C <= 1000` |
| Target area `K` | `1 <= K <= R * C` |
| Entry values `M[r][c]` | `0 <= M[r][c] <= 10^9` |
| Time limit | `2s` |
| Memory limit | `1536MB` |
| Source limit | `50000B` |

Every case holds at most one million entries and fits inside 32-bit signed integers.

Sample input:

```text
2
2 2 2
1 1
1 1
3 3 2
1 2 3
4 5 6
7 8 9
```

Sample output:

```text
1 4
8 2
```

## Idea

Checking a fixed threshold turns the grid into a black-and-white photo where raising the brightness erases lower cells. For any threshold `thr`, a cell counts as usable when `M[r][c] >= thr`, and the largest rectangle of usable cells shrinks as `thr` climbs.

Binary search over the distinct grid values (sorted ascending by radix sort) finds the highest threshold `bestMin` that still allows a rectangle of area at least `K`. Each feasibility check scans row by row, updates a bar height per column, and runs a monotonic stack (a stack of strictly increasing bar heights) to find the widest rectangle in linear time.

Checking every subrectangle pair costs `O(R^2 * C^2)`, which exceeds the limit on a `1000 x 1000` grid. The radix sort plus histogram binary search costs `O(R * C * log(R * C))` per case and finishes with room to spare.

## Why It Works

Four facts prove the search finds the exact pair `(bestMin, bestArea)`.

1. Monotonicity holds because raising `thr` only turns usable cells into unusable ones, so the largest usable rectangle area never grows as `thr` increases.
2. Any subrectangle with area at least `K` contains at least `K` entries, so its minimum cannot exceed the `K`-th largest entry in the grid (`sortedValues[totalCells - needArea]`).
3. If `bestMin` is the maximum achievable minimum for area at least `K`, no subrectangle with minimum strictly above `bestMin` can reach area `bestArea >= K`, so the largest rectangle with minimum at least `bestMin` has minimum equal to `bestMin`.
4. Transposing during input when `R < C` keeps the column count at `min(R, C)`, keeping the histogram and stack arrays inside CPU L1 cache.

The table maps each program concept to its role.

| Term | Meaning |
| :--- | :--- |
| `totalCells` | `rows * cols`, total entries in the grid |
| `upperIdx` | `totalCells - needArea`, index of the `K`-th largest entry |
| `uniqueCount` | Number of distinct candidate thresholds in `sortedValues[0 .. upperIdx]` |
| `minHeight` | `ceil(needArea / cols)`, fewest rows needed for area `needArea` |
| `colHeights[colIdx]` | Consecutive usable cells ending at the current row in column `colIdx` |
| `heightSum` | Sum of `colHeights`, upper bound on any rectangle ending at the current row |

When `heightSum` falls below the required area, the stack pass is skipped for that row without missing any answer.

The table traces the second sample case (`3 x 3`, `K = 2`) across every sorted distinct threshold.

| `thr` | Column heights after rows 0, 1, 2 | Max usable area | Area `>= 2`? |
| :--- | :--- | :--- | :--- |
| `1` | `[1, 1, 1]`, `[2, 2, 2]`, `[3, 3, 3]` | `9` | Yes |
| `2` | `[0, 1, 1]`, `[1, 2, 2]`, `[2, 3, 3]` | `6` | Yes |
| `3` | `[0, 0, 1]`, `[1, 1, 2]`, `[2, 2, 3]` | `6` | Yes |
| `4` | `[0, 0, 0]`, `[1, 1, 1]`, `[2, 2, 2]` | `6` | Yes |
| `5` | `[0, 0, 0]`, `[0, 1, 1]`, `[1, 2, 2]` | `4` | Yes |
| `6` | `[0, 0, 0]`, `[0, 0, 1]`, `[1, 1, 2]` | `3` | Yes |
| `7` | `[0, 0, 0]`, `[0, 0, 0]`, `[1, 1, 1]` | `3` | Yes |
| `8` | `[0, 0, 0]`, `[0, 0, 0]`, `[0, 1, 1]` | `2` | Yes |
| `9` | `[0, 0, 0]`, `[0, 0, 0]`, `[0, 0, 1]` | `1` | No |

Binary search stops at the rightmost `Yes` row, giving `bestMin = 8`, and the final full pass returns `bestArea = 2`.

## Code

Bulk input scanner (`readBuffer` + hand digit loop):

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc readNextInt(parsed: var int): bool =
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    if inputBuf[inputPos] > ' ':
      break
    inc inputPos
  var value = 0
  while true:
    let ch = inputBuf[inputPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (ord(ch) - firstDigitCode)
    inc inputPos
    if inputPos >= inputLen:
      if not refillInput():
        break
  parsed = value
  return true
```

This loop reads stdin in 256 KiB chunks and parses non-negative integers with zero allocations. Checking `inputPos >= inputLen` inside the digit loop preserves tokens split across chunk boundaries and stops cleanly at EOF without a trailing newline. Total input cost is linear in the byte length of stdin.

Block-buffered output writer (`1 shl 18` bytes):

```nim
proc writeAnswer(minVal: int32, bestArea: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  writeInt(int(minVal))
  outputBuf[outputPos] = ' '
  inc outputPos
  writeInt(bestArea)
  outputBuf[outputPos] = '\n'
  inc outputPos
```

Each output line is at most 19 bytes, so `flushMargin = 64` keeps every write inside `outputBuf`. The buffer flushes only when nearly full and once more after all cases finish. Output cost is `O(T)`.

Adaptive 10-bit radix sort:

```nim
proc sortValues(cellCount: int, maxVal: int32) =
  if maxVal < int32(radixBuckets):
    for bucketIdx in 0 ..< radixBuckets:
      bucketLow[bucketIdx] = 0'i32
    for cellIdx in 0 ..< cellCount:
      inc bucketLow[int(gridValues[cellIdx])]
    var writeIdx = 0
    for val in 0 .. int(maxVal):
      let freq = int(bucketLow[val])
      for rep in 0 ..< freq:
        sortedValues[writeIdx] = int32(val)
        inc writeIdx
    return
  for bucketIdx in 0 ..< radixBuckets:
    bucketLow[bucketIdx] = 0'i32
    bucketMid[bucketIdx] = 0'i32
    bucketHigh[bucketIdx] = 0'i32
  let needHigh = maxVal >= highPassThreshold
  for cellIdx in 0 ..< cellCount:
    let bits = uint32(gridValues[cellIdx])
    inc bucketLow[int(bits and radixMask)]
    inc bucketMid[int((bits shr radixBits) and radixMask)]
    if needHigh:
      inc bucketHigh[int(bits shr (2 * radixBits))]
```

Values below `1024` use one counting pass directly. Larger values use two 10-bit passes below `1048576` and three passes up to `10^9`, since `2^30 = 1073741824 > 10^9`. Sorting runs in `O(cellCount + 1024)` time with no comparisons.

Histogram check with branchless height updates and monotonic stack:

```nim
    for colIdx in 0 ..< cols:
      let okFlag = int32(ord(gridValues[rowBase + colIdx] >= threshold))
      let nextHeight = (colHeights[colIdx] + 1'i32) and (-okFlag)
      colHeights[colIdx] = nextHeight
      heightSum = heightSum + int(nextHeight)
    if earlyStop and (rowIdx + 1 < minHeight or heightSum < needArea):
      continue
    if not earlyStop and heightSum <= bestArea:
      continue
    var topIdx = 0
    stackHeight[0] = 0'i32
    stackCol[0] = -1'i32
    for colIdx in 0 .. cols:
      let curHeight = colHeights[colIdx]
      var startCol = int32(colIdx)
      while stackHeight[topIdx] > curHeight:
        let rectHeight = int(stackHeight[topIdx])
        startCol = stackCol[topIdx]
        dec topIdx
        let area = rectHeight * (colIdx - int(startCol))
        if area > bestArea:
          bestArea = area
          if earlyStop and bestArea >= needArea:
            return bestArea
      if stackHeight[topIdx] < curHeight:
        inc topIdx
        stackHeight[topIdx] = curHeight
        stackCol[topIdx] = startCol
```

The bit mask `and (-okFlag)` resets a column height to zero without a mispredicted branch. Sentinel `colHeights[cols] = 0` flushes every remaining bar at row end, and early stop exits as soon as any rectangle reaches `needArea`. Each column is pushed and popped at most once per row, so the scan runs in `O(rows * cols)` time.

Binary search driver with fast boundary exits:

```nim
proc solveCase(rows, cols, needArea: int, minVal, maxVal: int32) =
  let totalCells = rows * cols
  if minVal == maxVal or needArea == totalCells:
    writeAnswer(minVal, totalCells)
    return
  if needArea == 1:
    writeAnswer(maxVal, largestRectArea(rows, cols, 1, maxVal, false))
    return
  sortValues(totalCells, maxVal)
  let upperIdx = totalCells - needArea
  var uniqueCount = 0
  var prevVal = -1'i32
  for cellIdx in 0 .. upperIdx:
    let val = sortedValues[cellIdx]
    if val != prevVal:
      sortedValues[uniqueCount] = val
      inc uniqueCount
      prevVal = val
  var leftIdx = 0
  var rightIdx = uniqueCount - 1
  var bestIdx = 0
  while leftIdx <= rightIdx:
    let midIdx = (leftIdx + rightIdx) shr 1
    if largestRectArea(rows, cols, needArea, sortedValues[midIdx], true) >= needArea:
      bestIdx = midIdx
      leftIdx = midIdx + 1
    else:
      rightIdx = midIdx - 1
  let bestMin = sortedValues[bestIdx]
  let bestArea = largestRectArea(rows, cols, needArea, bestMin, false)
  writeAnswer(bestMin, bestArea)
```

Uniform grids and `K = R * C` return immediately without sorting, and `K = 1` skips binary search because `bestMin` equals `maxVal`. Deduplicating only `sortedValues[0 .. upperIdx]` drops every impossible threshold above the `K`-th largest entry. The loop runs at most `ceil(log2(uniqueCount))` early-stopping checks plus one final full pass for `bestArea`.

On-the-fly transpose during reading:

```nim
    let transposed = rawRows < rawCols
    let rows = if transposed: rawCols else: rawRows
    let cols = if transposed: rawRows else: rawCols
```

Swapping dimensions when `rawRows < rawCols` ensures `cols <= rows`, so every histogram pass stays short and cache-friendly.

## Complexity

The table reports time and space for each phase on one test case with `N = R * C` entries and `U <= N` distinct candidates.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Read and optional transpose | `O(N)` | `O(N)` |
| 10-bit radix sort and dedup | `O(N + 1024)` | `O(N)` |
| Binary search (`ceil(log2 U)` checks) | `O(N log U)` | `O(min(R, C))` |
| Final full histogram pass | `O(N)` | `O(min(R, C))` |
| Total per case | `O(N log N)` | `O(N)` |

Total time across `T` cases is `O(T * R * C * log(R * C))`, and static memory is about 13 MiB regardless of input size. By contrast, enumerating every subrectangle takes `O(R^2 * C^2)` time per case and cannot finish inside the limit.
