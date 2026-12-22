# EMILABC — Big Pyramid (SPOJ)

https://www.spoj.com/problems/EMILABC/

## Problem

An elevation map gives the integer height of stone blocks available in each cell of a rectangular grid. You must find the largest square-based pyramid that fits inside the grid without exceeding any cell's height.

A pyramid of `N` levels has a single block on top and a `(2N - 1) × (2N - 1)` square base. At Chebyshev distance `d` (the larger of row distance and column distance) from the center, the pyramid requires height at least `N - d`. If every cell is `0`, the answer is `0`.

Input begins with `H` and `W`, followed by `H` lines of `W` non-negative integers. Output is one integer, the maximum `N`, followed by a newline.

This table lists the problem bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Grid rows `H` | `1 ≤ H ≤ 200` |
| Grid columns `W` | `1 ≤ W ≤ 200` |
| Cell height | `0 ≤ height ≤ 200` |
| Time limit | `1 s` |
| Source limit | `50000 B` |

The largest valid pyramid has at most `100` levels because `2 × 100 - 1 = 199 ≤ 200`.

Sample input:

```text
5 6
0 0 0 0 0 0
0 1 0 0 0 0
0 0 1 1 1 1
0 0 1 1 2 1
0 0 1 1 1 1
```

Sample output:

```text
2
```

## Idea

Think of a low cell as a puddle whose depth limit ripples outward by one block per ring in every direction. Each cell starts with its own height inside a zero-padded border. Four directional sweeps then pull every cell down to the tightest limit from any cell or edge.

This algorithm is a four-pass Chebyshev distance transform. Each cell visits a constant number of neighbors per pass, so every cell costs `O(1)` work total. A naive search tries every center, every candidate size, and every covered cell, taking `O(H × W × min(H, W)³)` time.

Four short linear sweeps find the exact height limit of every center at once.

## Why It Works

A pyramid of size `k` fits at center `(r, c)` if and only if every cell `(r0, c0)` satisfies `height[r0][c0] + max(|r - r0|, |c - c0|) ≥ k`. Padding the grid with a frame of zeros enforces the grid boundary with the same rule.

1. The tightest bound for `(r, c)` is the minimum of `g[r0][c0] + max(|r - r0|, |c - c0|)` across all cells `(r0, c0)` in the padded grid.
2. Every offset `(r - r0, c - c0)` falls into at least one of four cones: top, bottom, left, or right.
3. Within each cone, stepping one row or one column toward the target shrinks the remaining Chebyshev distance by exactly `1`.
4. Each sweep updates a cell only downward from neighbors at Chebyshev distance `1`, so it never drops below the true answer.
5. After all four sweeps finish, every cell holds its exact maximum pyramid size, and the grid maximum is the answer.

This table lists the four sweeps and the neighbor cone each one resolves.

| Sweep | Loop order | Neighbors read | Cone covered |
| :--- | :--- | :--- | :--- |
| Top-down | `row = 1..H` | `(r-1, c-1), (r-1, c), (r-1, c+1)` | `r0 < r` and `|c - c0| ≤ r - r0` |
| Bottom-up | `row = H..1` | `(r+1, c-1), (r+1, c), (r+1, c+1)` | `r0 > r` and `|c - c0| ≤ r0 - r` |
| Left-to-right | `col = 1..W` | `(r-1, c-1), (r, c-1), (r+1, c-1)` | `c0 < c` and `|r - r0| ≤ c - c0` |
| Right-to-left | `col = W..1` | `(r-1, c+1), (r, c+1), (r+1, c+1)` | `c0 > c` and `|r - r0| ≤ c0 - c` |

Two sweeps miss the left and right cones, while all four sweeps cover the entire plane.

Consider this `5 × 6` grid with a single `0` at row `4`, column `2` (1-indexed) and `5` elsewhere.

Initial grid:

```text
5 5 5 5 5 5
5 5 5 5 5 5
5 5 5 5 5 5
5 0 5 5 5 5
5 5 5 5 5 5
```

After pass 1 (top-down) and pass 2 (bottom-up):

```text
1 1 1 1 1 1
1 2 2 2 2 1
1 1 1 3 2 1
1 0 2 2 2 1
1 1 1 1 1 1
```

Notice cell `(3, 4)` still holds `3` and cell `(4, 3)` still holds `2`. The left-to-right sweep propagates the `0` at `(4, 2)` rightward, cutting `(4, 3)` to `1` and `(3, 4)` to `2`.

After pass 3 (left-to-right) and pass 4 (right-to-left):

```text
1 1 1 1 1 1
1 2 2 2 2 1
1 1 1 2 2 1
1 0 1 2 2 1
1 1 1 1 1 1
```

The maximum value across the final grid is `2`.

## Code

Bulk input reads stdin once into a single string buffer in `64 KiB` chunks. It handles arbitrary blank lines, tabs, CRLF endings, and missing trailing newlines in `O(input bytes)` time.

```nim
proc readAllInput(): string =
  var chunkBuffer = newString(inputChunkBytes)
  result = newStringOfCap(inputReserveBytes)
  while true:
    let readBytes = readBuffer(stdin, addr chunkBuffer[0], chunkBuffer.len)
    if readBytes <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + readBytes)
    copyMem(addr result[prevLen], addr chunkBuffer[0], readBytes)
```

The digit scanner skips non-digits and parses each non-negative integer directly by index. Avoiding token splitting prevents per-number heap allocations and parses leading zeros cleanly.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  parsedValue
```

The grid loads into a zero-padded flat array of size `(rowCount + 2) * (colCount + 2)`. Zero padding lets every interior cell read all neighbors without edge branches.

```nim
  let stride = colCount + 2
  var levelGrid = newSeq[int]((rowCount + 2) * stride)
  for row in 1..rowCount:
    let currRow = row * stride
    for col in 1..colCount:
      levelGrid[currRow + col] = nextInt(inputData, scanPos)
```

The top-down and bottom-up sweeps relax vertical cones across every cell in `O(H × W)` time.

```nim
  for row in 1..rowCount:
    let prevRow = (row - 1) * stride
    let currRow = row * stride
    for col in 1..colCount:
      var best = levelGrid[currRow + col]
      let northWest = levelGrid[prevRow + col - 1] + 1
      if northWest < best:
        best = northWest
      let north = levelGrid[prevRow + col] + 1
      if north < best:
        best = north
      let northEast = levelGrid[prevRow + col + 1] + 1
      if northEast < best:
        best = northEast
      levelGrid[currRow + col] = best
  for row in countdown(rowCount, 1):
    let nextRow = (row + 1) * stride
    let currRow = row * stride
    for col in 1..colCount:
      var best = levelGrid[currRow + col]
      let southWest = levelGrid[nextRow + col - 1] + 1
      if southWest < best:
        best = southWest
      let south = levelGrid[nextRow + col] + 1
      if south < best:
        best = south
      let southEast = levelGrid[nextRow + col + 1] + 1
      if southEast < best:
        best = southEast
      levelGrid[currRow + col] = best
```

The left-to-right and right-to-left sweeps relax horizontal cones in `O(H × W)` time.

```nim
  for col in 1..colCount:
    let prevCol = col - 1
    for row in 1..rowCount:
      let currRow = row * stride
      var best = levelGrid[currRow + col]
      let northWest = levelGrid[currRow - stride + prevCol] + 1
      if northWest < best:
        best = northWest
      let west = levelGrid[currRow + prevCol] + 1
      if west < best:
        best = west
      let southWest = levelGrid[currRow + stride + prevCol] + 1
      if southWest < best:
        best = southWest
      levelGrid[currRow + col] = best
  for col in countdown(colCount, 1):
    let nextCol = col + 1
    for row in 1..rowCount:
      let currRow = row * stride
      var best = levelGrid[currRow + col]
      let northEast = levelGrid[currRow - stride + nextCol] + 1
      if northEast < best:
        best = northEast
      let east = levelGrid[currRow + nextCol] + 1
      if east < best:
        best = east
      let southEast = levelGrid[currRow + stride + nextCol] + 1
      if southEast < best:
        best = southEast
      levelGrid[currRow + col] = best
```

A final scan picks the largest surviving level across all interior cells and prints it through a buffered block writer.

```nim
  var bestLevel = 0
  for row in 1..rowCount:
    let currRow = row * stride
    for col in 1..colCount:
      let cellLevel = levelGrid[currRow + col]
      if cellLevel > bestLevel:
        bestLevel = cellLevel
  bestLevel
```

```nim
var outputBuffer = newStringOfCap(flushBlockBytes)
outputBuffer.add($answerLevel)
outputBuffer.add('\n')
if outputBuffer.len >= flushBlockBytes:
  stdout.write(outputBuffer)
  outputBuffer.setLen(0)
if outputBuffer.len > 0:
  stdout.write(outputBuffer)
  outputBuffer.setLen(0)
```

## Complexity

Every phase runs in linear time relative to the input grid size.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk read and parse | `O(H × W)` | `O(H × W)` |
| Four cone sweeps | `O(H × W)` | `O(H × W)` |
| Maximum scan and write | `O(H × W)` | `O(1)` |
| Total | `O(H × W)` | `O(H × W)` |

For `H = W = 200`, the four sweeps touch `40,000` cells four times for `160,000` cell updates. By contrast, brute-force checking of every candidate pyramid takes `O(H × W × min(H, W)³)` time in the worst case.
