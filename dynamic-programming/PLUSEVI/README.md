# PLUSEVI — How Many Plusses (SPOJ)

Problem URL: https://www.spoj.com/problems/PLUSEVI/

## Problem

You receive an `N x N` grid of `'0'` and `'1'` characters. Count square subgrids of odd side length above `1`. Each must hold `'1'` on its middle row and column, and `'0'` everywhere else.

### Input

- Line 1 holds the integer `N`, the side length of the square grid.
- The next `N` lines each hold `N` binary characters (`'0'` or `'1'`).

### Output

Print one integer, the total number of plusses in the grid, followed by a newline.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Grid dimension `N` | `1 <= N <= 2000` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

All cells hold either `'0'` or `'1'`, and nested plusses count separately.

### Sample

Input:

```text
8
00010000
00010000
00010000
11111111
00010000
00010010
00010111
00010010
```

Output:

```text
3
```

## Idea

Think of a plus as a cross surrounded by four clear square panes of glass. Each pane must contain only `'0'` cells, and all four arms must contain only `'1'` cells.

The algorithm uses dynamic programming (reusing results from neighboring cells) across four directional sweeps over the flat grid. Each cell stores the largest valid radius (distance from the center to each side), updated in constant time per cell.

Every positive radius `r` up to that maximum forms one distinct plus, so the answer is the sum of those limits. A naive check scans all four quadrants from scratch for every center and radius, which grows to `O(N^4)` time.

Four short sweeps turn an intractable grid search into a tight linear scan over the matrix cells.

## Why It Works

1. Every plus has a unique center `(row, col)` and radius `r >= 1`, giving side length `2r + 1`.
2. Four one-dimensional runs around `(row, col)` measure consecutive `'1'` cells upward, downward, leftward, and rightward, inclusive of the center.
3. Subtracting `1` from each run gives the maximum radius supported by that arm.
4. The four off-axis quadrants are disjoint `r x r` squares touching the four diagonal neighbors of `(row, col)`.
5. The largest all-zero square ending at a corner equals `1` plus the minimum of its three adjacent squares in the sweep direction.
6. Taking the minimum of the four arm limits and the four diagonal zero-square sizes yields the exact maximum radius at `(row, col)`.
7. Every smaller radius `1 .. limit` satisfies all eight bounds automatically, so that center contributes `limit` plusses.
8. Border cells cannot center a plus, so the first pass skips row `0`, row `N - 1`, column `0`, and column `N - 1`.

This table defines each term used in the four sweeps.

| Term | Meaning |
| --- | --- |
| `bestRadius` | Flat `int16` array holding the running minimum radius at each cell |
| `verticalRun` | Consecutive `'1'` count along the current column |
| `leftRun`, `rightRun` | Consecutive `'1'` count along the current row |
| `prevZeroRow`, `currZeroRow` | Padded row buffers for largest all-zero square side lengths |
| `quadLimit` | Largest all-zero square touching the center in the current quadrant |

All row buffers use `int16` and index columns `1 .. N` with zero sentinels at `0` and `N + 1`.

### Worked Example

Consider the sample `8 x 8` grid using `0`-based coordinates.

This table shows the eight limits for four interior `'1'` cells in the sample.

| Cell `(row, col)` | `up-1` | `down-1` | `left-1` | `right-1` | `TL` | `TR` | `BL` | `BR` | `limit` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `(3, 3)` | `3` | `4` | `3` | `4` | `3` | `3` | `3` | `2` | `2` |
| `(6, 6)` | `1` | `1` | `1` | `1` | `2` | `1` | `1` | `1` | `1` |
| `(5, 6)` | `0` | `2` | `0` | `0` | `1` | `1` | `0` | `0` | `0` |
| `(3, 6)` | `0` | `0` | `6` | `1` | `2` | `1` | `2` | `1` | `0` |

Cell `(3, 3)` has `BR = 2` because `(5, 6)` holds `'1'`, capping its radius at `2`. Summing the limits gives `2 + 1 + 0 + 0 = 3`.

## Code

The program reads all input in chunks, scans the matrix, runs four flat DP sweeps, and flushes output through a block buffer.

Bulk input reader: reads stdin into one contiguous string in `256 KiB` chunks.

```nim
proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData
```

This loop reads raw bytes without line-by-line overhead and handles arbitrary input sizes. Cost is `O(input bytes)`.

Hand integer scanner: parses the grid dimension `N` without allocating tokens.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + (ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value
```

Leading spaces, blank lines, and leading zeros are skipped or accumulated safely. Cost is `O(digits)`.

Grid parser: reads exactly `N * N` binary digits into a flat `uint8` array.

```nim
proc readGrid(inputData: string, scanPos: var int, gridSize: int): seq[uint8] =
  let totalLen = inputData.len
  let totalCells = gridSize * gridSize
  var grid = newSeq[uint8](totalCells)
  var writePos = 0
  while writePos < totalCells and scanPos < totalLen:
    let charCode = ord(inputData[scanPos])
    inc scanPos
    if charCode == zeroCharCode:
      grid[writePos] = 0'u8
      inc writePos
    elif charCode == oneCharCode:
      grid[writePos] = 1'u8
      inc writePos
  result = grid
```

Skipping non-binary bytes handles CRLF endings, spare spaces, tabs, blank rows, and missing final newlines. Cost is `O(input bytes)`.

Buffered output writer: writes the final integer through a reusable `256 KiB` buffer.

```nim
proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendLine(outputBuffer: var string, value: int64) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)
```

Using `setLen(0)` avoids reallocating the buffer on flush. Cost is `O(output bytes)`.

Pass 1 (top-left): computes upward runs, leftward runs, top-left all-zero squares, and seeds `bestRadius`.

```nim
  for row in 0 ..< gridSize:
    let rowOffset = row * gridSize
    var leftRun = 0
    currZeroRow[0] = 0
    for col in 0 ..< gridSize:
      let bufCol = col + 1
      let cellIndex = rowOffset + col
      if grid[cellIndex] == 0'u8:
        verticalRun[col] = 0
        leftRun = 0
        var sideLen = int(prevZeroRow[bufCol])
        let leftZero = int(currZeroRow[bufCol - 1])
        let diagZero = int(prevZeroRow[bufCol - 1])
        if leftZero < sideLen:
          sideLen = leftZero
        if diagZero < sideLen:
          sideLen = diagZero
        currZeroRow[bufCol] = int16(sideLen + 1)
      else:
        let upCount = int(verticalRun[col]) + 1
        verticalRun[col] = int16(upCount)
        inc leftRun
        currZeroRow[bufCol] = 0
        if row > 0 and row < lastInner and col > 0 and col < lastInner:
          var limit = upCount - 1
          let leftLimit = leftRun - 1
          let quadLimit = int(prevZeroRow[bufCol - 1])
          if leftLimit < limit:
            limit = leftLimit
          if quadLimit < limit:
            limit = quadLimit
          bestRadius[cellIndex] = int16(limit)
    swap(prevZeroRow, currZeroRow)
```

Reading `prevZeroRow[bufCol - 1]` fetches the square ending at `(row - 1, col - 1)` before the current cell updates `currZeroRow`. Cost is `O(N^2)`.

Pass 2 (top-right): clamps `bestRadius` with rightward runs and top-right all-zero squares.

```nim
  for clearCol in 0 ..< rowBufLen:
    prevZeroRow[clearCol] = 0
  for row in 0 ..< gridSize:
    let rowOffset = row * gridSize
    var rightRun = 0
    currZeroRow[gridSize + 1] = 0
    for col in countdown(lastInner, 0):
      let bufCol = col + 1
      let cellIndex = rowOffset + col
      if grid[cellIndex] == 0'u8:
        rightRun = 0
        var sideLen = int(prevZeroRow[bufCol])
        let rightZero = int(currZeroRow[bufCol + 1])
        let diagZero = int(prevZeroRow[bufCol + 1])
        if rightZero < sideLen:
          sideLen = rightZero
        if diagZero < sideLen:
          sideLen = diagZero
        currZeroRow[bufCol] = int16(sideLen + 1)
      else:
        inc rightRun
        currZeroRow[bufCol] = 0
        var limit = int(bestRadius[cellIndex])
        if limit > 0:
          let rightLimit = rightRun - 1
          let quadLimit = int(prevZeroRow[bufCol + 1])
          if rightLimit < limit:
            limit = rightLimit
          if quadLimit < limit:
            limit = quadLimit
          bestRadius[cellIndex] = int16(limit)
    swap(prevZeroRow, currZeroRow)
```

Clearing `prevZeroRow` and setting `currZeroRow[gridSize + 1] = 0` prevents stale sentinel values from Pass 1. Cost is `O(N^2)`.

Pass 3 (bottom-left): clamps `bestRadius` with downward runs and bottom-left all-zero squares.

```nim
  for clearCol in 0 ..< rowBufLen:
    prevZeroRow[clearCol] = 0
  for clearCol in 0 ..< gridSize:
    verticalRun[clearCol] = 0
  for row in countdown(lastInner, 0):
    let rowOffset = row * gridSize
    currZeroRow[0] = 0
    for col in 0 ..< gridSize:
      let bufCol = col + 1
      let cellIndex = rowOffset + col
      if grid[cellIndex] == 0'u8:
        verticalRun[col] = 0
        var sideLen = int(prevZeroRow[bufCol])
        let leftZero = int(currZeroRow[bufCol - 1])
        let diagZero = int(prevZeroRow[bufCol - 1])
        if leftZero < sideLen:
          sideLen = leftZero
        if diagZero < sideLen:
          sideLen = diagZero
        currZeroRow[bufCol] = int16(sideLen + 1)
      else:
        let downCount = int(verticalRun[col]) + 1
        verticalRun[col] = int16(downCount)
        currZeroRow[bufCol] = 0
        var limit = int(bestRadius[cellIndex])
        if limit > 0:
          let downLimit = downCount - 1
          let quadLimit = int(prevZeroRow[bufCol - 1])
          if downLimit < limit:
            limit = downLimit
          if quadLimit < limit:
            limit = quadLimit
          bestRadius[cellIndex] = int16(limit)
    swap(prevZeroRow, currZeroRow)
```

Reusing `verticalRun` after resetting it avoids allocating a second column array. Cost is `O(N^2)`.

Pass 4 (bottom-right): applies the final quadrant bound and accumulates the answer into `int64`.

```nim
  for clearCol in 0 ..< rowBufLen:
    prevZeroRow[clearCol] = 0
  var totalPlusses = 0'i64
  for row in countdown(lastInner, 0):
    let rowOffset = row * gridSize
    currZeroRow[gridSize + 1] = 0
    for col in countdown(lastInner, 0):
      let bufCol = col + 1
      let cellIndex = rowOffset + col
      if grid[cellIndex] == 0'u8:
        var sideLen = int(prevZeroRow[bufCol])
        let rightZero = int(currZeroRow[bufCol + 1])
        let diagZero = int(prevZeroRow[bufCol + 1])
        if rightZero < sideLen:
          sideLen = rightZero
        if diagZero < sideLen:
          sideLen = diagZero
        currZeroRow[bufCol] = int16(sideLen + 1)
      else:
        currZeroRow[bufCol] = 0
        var limit = int(bestRadius[cellIndex])
        if limit > 0:
          let quadLimit = int(prevZeroRow[bufCol + 1])
          if quadLimit < limit:
            limit = quadLimit
          totalPlusses = totalPlusses + int64(limit)
    swap(prevZeroRow, currZeroRow)
  result = totalPlusses
```

Adding directly into `totalPlusses` avoids writing back to `bestRadius` during the final sweep. Cost is `O(N^2)`.

Driver: wires bulk input, parsing, DP counting, and buffered output.

```nim
proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let gridSize = nextInt(inputData, scanPos)
  let grid = readGrid(inputData, scanPos, gridSize)
  let answer = countPlusses(grid, gridSize)
  var outputBuffer = newString(0)
  appendLine(outputBuffer, answer)
  flushOutput(outputBuffer)

solve()
```

Calling `flushOutput` at the end emits the buffered answer even when it is shorter than `flushBlockBytes`. Cost is `O(1)` beyond the phases above.

## Complexity

Four linear sweeps over the grid dominate both time and memory.

This table breaks down time and space per phase for an `N x N` grid.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and parse | `O(N^2)` | `O(N^2)` (`4 MB` at `N = 2000`) |
| Four directional DP sweeps | `O(N^2)` | `O(N^2)` (`8 MB` for `bestRadius`) |
| Row buffers (`int16`) | `O(N^2)` | `O(N)` (`12 KB` at `N = 2000`) |
| Buffered output | `O(1)` | `O(1)` |
| Total | `O(N^2)` | `O(N^2)` |

A naive scan checks all `(2r + 1)^2` cells for every candidate center and radius, taking `O(N^4)` time. This flat four-pass design runs in `O(N^2)` time and uses about `12 MB` at `N = 2000`.
