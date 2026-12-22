# MCU20E — Edge Detection (SPOJ)

Problem: <https://www.spoj.com/problems/MCU20E/>

## Problem

Given a grayscale image stored in run-length encoding (pairs of pixel value and repeat count), compute its edge-detected image in the same compressed format. Each output pixel equals the largest absolute difference between that input pixel and its valid horizontal, vertical, and diagonal neighbors.

Input contains one or more images, ending with a line holding `0`. Each image starts with `width`, followed by `(pixelValue, runLength)` pairs on separate lines, and ends with `0 0`. Successive input pairs have distinct pixel values, and `width` divides the total pixel count.

Output prints each edge-detected image with the same `width`, merged consecutive output runs `(value, length)`, and a closing `0 0`. After the last image, print a single `0`.

The table lists the problem limits and judge constraints.

| Field | Value |
| --- | --- |
| Total pixels per image | `2` to `1,000,000,000` |
| Input RLE pairs per image | at most `1,000` |
| Pixel values | `0` to `255` |
| Run lengths | `1` to `1,000,000,000` |
| Time limit | `1s` |
| Memory limit | `1536MB` |
| Source limit | `50000B` |

Every image fits in memory as runs, never as an unpacked pixel grid.

Sample input:

```text
7
15 4
100 15
25 2
175 2
25 5
175 2
25 5
0 0
10
35 500000000
200 500000000
0 0
3
255 1
10 1
255 2
10 1
255 2
10 1
255 1
0 0
0
```

Sample output:

```text
7
85 5
0 2
85 5
75 10
150 2
75 3
0 2
150 2
0 4
0 0
10
0 499999990
165 20
0 499999990
0 0
3
245 9
0 0
0
```

## Idea

Slide a three-row stencil over the image like checking a wallpaper roll, and jump past every solid band untouched. Only rows within one row of an input run boundary can contain a nonzero edge.

Inside each active row, keep run segments for the row above, the current row, and the row below. Three column pointers per row step across intervals where all nine stencil probes stay constant, emitting one output run per jump.

A naive pixel-by-pixel scan visits up to `1,000,000,000` pixels per image and misses the time limit. This row-and-segment sweep works strictly on the `runCount` boundaries instead of pixel counts.

## Why It Works

1. Any row `r` with `r - 1`, `r`, and `r + 1` free of run boundaries lies inside one input run. Every neighbor equals the center pixel, so the entire row outputs `0`.
2. For each boundary `runStart[boundaryIdx]`, only rows `baseRow - 1`, `baseRow`, and `baseRow + 1` need inspection. Because `runStart` rises monotonically, appending candidates greater than `lastAdded` yields sorted, unique `activeRows` without sorting.
3. Three adjacent rows have distinct remainders modulo `3`. Storing each sliced row in slot `targetRow mod 3` reuses rows when consecutive active rows appear.
4. Inside an active row, `centerVal` and each neighbor probe stay constant until `col + offset` reaches the end of its current segment or enters `[0, width)`. Taking the smallest positive `jump` across all valid probes gives the exact longest run `step` with constant output `maxDiff`.
5. `emitRun` merges identical consecutive output values, keeping output compressed across skipped zero rows and active rows alike.

The table maps each key term to its role in the sweep.

| Term | Meaning |
| --- | --- |
| `baseRow` | Row holding `runStart[boundaryIdx]`, equal to `runStart[boundaryIdx] div width` |
| `activeRows` | Sorted unique rows within one row of any input run boundary |
| `rowSegRight` | Exclusive column end of each run segment sliced onto one row |
| `probeCol` | Column `col + (offPos - 1)` tested for a stencil neighbor |
| `step` | Shortest distance until any stencil probe enters a new segment or grid edge |
| `maxDiff` | Largest absolute difference between `centerVal` and valid neighbors |

Every pixel in `[col, col + step)` shares the exact same stencil values and bounds.

Walk through the first sample image (`width = 7`, `35` pixels, `5` rows). Run starts are `[0, 4, 19, 21, 23, 28, 30, 35]`, with base rows `[0, 0, 2, 3, 3, 4, 4, 5]`.

| Row | Input pixels | Output pixels |
| --- | --- | --- |
| `0` | `15 15 15 15 100 100 100` | `85 85 85 85 85 0 0` |
| `1` | `100 100 100 100 100 100 100` | `85 85 85 85 85 75 75` |
| `2` | `100 100 100 100 100 25 25` | `75 75 75 75 75 75 75` |
| `3` | `175 175 25 25 25 25 25` | `75 150 150 75 75 75 0` |
| `4` | `175 175 25 25 25 25 25` | `0 150 150 0 0 0 0` |

Merging the output rows in scan order yields `85 5`, `0 2`, `85 5`, `75 10`, `150 2`, `75 3`, `0 2`, `150 2`, and `0 4`.

For a skipped band like the second sample (`width = 10`, `35 500000000`, `200 500000000`), only rows `0`, `1`, `49999999`, `50000000`, `50000001`, and `99999999` become active. Gaps emit `0` runs of length `499999980` and `499999980`, which merge with adjacent zeros to give `0 499999990`, `165 20`, and `0 499999990`.

## Code

Bulk input refill and hand integer scanner:

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(int(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

Reads stdin in `inputBufSize` chunks (`256 KiB`) with zero per-token allocation.
Skips arbitrary whitespace, tabs, blank lines, and carriage returns cleanly.
Parses nonnegative `int64` values, handling leading zeros and missing final newlines.

Buffered output writer and run merger:

```nim
proc emitRun(value: int; length: int64) =
  if length <= 0'i64:
    return
  if hasPending and pendingVal == value:
    pendingLen += length
  else:
    if hasPending:
      writePair(pendingVal, pendingLen)
    hasPending = true
    pendingVal = value
    pendingLen = length

proc flushPending() =
  if hasPending:
    writePair(pendingVal, pendingLen)
    hasPending = false
```

Coalesces identical consecutive edge values across skipped rows and active rows.
Writes finalized pairs into `outputBuf` and flushes in `outputBufSize` chunks (`256 KiB`).
Avoids emitting duplicate adjacent output values or empty zero-length runs.

Row slicing with a three-slot rotating cache:

```nim
proc ensureRow(targetRow: int64; width: int64; runCount: int): int =
  let slot = int(targetRow mod 3'i64)
  if rowBuiltFor[slot] == targetRow:
    return slot
  let rowStartPos = targetRow * width
  let rowEndPos = rowStartPos + width
  while buildRunIdx < runCount and runEnd[buildRunIdx] <= rowStartPos:
    inc buildRunIdx
  var segCount = 0
  var scanIdx = buildRunIdx
  while scanIdx < runCount and runStart[scanIdx] < rowEndPos:
    var segRight = runEnd[scanIdx] - rowStartPos
    if segRight > width:
      segRight = width
    rowSegRight[slot][segCount] = segRight
    rowSegVal[slot][segCount] = runVal[scanIdx]
    inc segCount
    inc scanIdx
  rowSegLen[slot] = segCount
  rowBuiltFor[slot] = targetRow
  return slot
```

Caches up to three consecutive rows in slots `0`, `1`, and `2`.
Advances `buildRunIdx` forward only, because requested rows strictly increase on cache misses.
Clips each overlapping run to `[0, width)` using exclusive right endpoints `rowSegRight`.

Interval-jumping stencil sweep for one active row:

```nim
  var col = 0'i64
  while col < width:
    var step = width - col
    while rowSegRight[curSlot][probeIdx[curSlot][1]] <= col:
      inc probeIdx[curSlot][1]
    let centerVal = rowSegVal[curSlot][probeIdx[curSlot][1]]
    let centerJump = rowSegRight[curSlot][probeIdx[curSlot][1]] - col
    if centerJump < step:
      step = centerJump
    var maxDiff = 0
    for rPos in 0 ..< rowSlotCount:
      let slot = rowSlotsUsed[rPos]
      for offPos in 0 .. 2:
        if slot == curSlot and offPos == 1:
          continue
        let probeCol = col + int64(offPos - 1)
        if probeCol < 0'i64:
          let jump = -probeCol
          if jump < step:
            step = jump
        elif probeCol < width:
          var idx = probeIdx[slot][offPos]
          while rowSegRight[slot][idx] <= probeCol:
            inc idx
          probeIdx[slot][offPos] = idx
          let neighborVal = rowSegVal[slot][idx]
          let diff = if centerVal >= neighborVal: centerVal - neighborVal else: neighborVal - centerVal
          if diff > maxDiff:
            maxDiff = diff
          let jump = rowSegRight[slot][idx] - probeCol
          if jump < step:
            step = jump
    emitRun(maxDiff, step)
    col += step
```

Evaluates the center pixel and up to eight valid neighbors at column `col`.
Computes `step` as the minimum distance until any probe hits a segment end or grid edge.
Advances `col` by `step` directly, skipping flat stretches in one loop iteration.

Active-row construction and gap emission:

```nim
  var activeCount = 0
  var lastAdded = -1'i64
  for boundaryIdx in 0 .. runCount:
    let baseRow = runStart[boundaryIdx] div width
    for delta in -1'i64 .. 1'i64:
      let candidate = baseRow + delta
      if candidate >= 0'i64 and candidate < totalRows and candidate > lastAdded:
        activeRows[activeCount] = candidate
        inc activeCount
        lastAdded = candidate

  for slot in 0 ..< rowSlots:
    rowBuiltFor[slot] = -1'i64
  buildRunIdx = 0
  hasPending = false
  pendingVal = 0
  pendingLen = 0'i64

  var nextRow = 0'i64
  for activeIdx in 0 ..< activeCount:
    let activeRow = activeRows[activeIdx]
    if activeRow > nextRow:
      emitRun(0, (activeRow - nextRow) * width)
    processActiveRow(activeRow, totalRows, width, runCount)
    nextRow = activeRow + 1'i64
  if nextRow < totalRows:
    emitRun(0, (totalRows - nextRow) * width)
```

Builds sorted unique `activeRows` in one linear pass over `runStart`.
Resets the row cache and pending run state before every image.
Emits `(0, (activeRow - nextRow) * width)` for every untouched band of uniform rows.

## Complexity

Let `R` be the number of input runs per image (`R <= 1000`). The table summarizes time and space across all phases.

| Phase | Time | Space |
| --- | --- | --- |
| Read image runs | `O(R)` | `O(R)` |
| Build `activeRows` | `O(R)` | `O(R)` |
| Slice and sweep active rows | `O(R)` | `O(R)` |
| Emit and flush output | `O(K)` for `K` output runs | `O(1)` buffer |
| Total per image | `O(R + K)` | `O(R)` plus fixed `512 KiB` I/O buffers |

Each run creates at most three active rows, and each segment pointer advances strictly forward across one active row. Total work is linear in the number of input and output runs, while a naive pixel scan takes `O(totalPixels)` time and space.
