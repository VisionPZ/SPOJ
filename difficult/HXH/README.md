# HXH — Hunter x Hunter (SPOJ)

Problem URL: https://www.spoj.com/problems/HXH/

## Problem

Gon starts at the top-left corner of an `N x N` grid and moves only right or down. Killua starts at the bottom-right corner and moves only left or up. Both move together on every step until they land on the same cell, and you must report the maximum number of enemies (`*`) they defeat together without entering walls (`#`), or `-1` if no meeting is possible.

### Input and Output

The input starts with an integer `T`, the number of test cases. Each case gives an integer `N` followed by `N` rows of `N` characters from `.` (empty), `*` (enemy), and `#` (wall). Print one integer per case: the maximum defeated enemies, or `-1` when they cannot meet.

The table below lists the statement bounds and judge limits.

| Parameter | Bound or Limit |
| :--- | :--- |
| Grid side `N` | `2 <= N <= 500` |
| Grid characters | `.`, `*`, `#` |
| Time limit | `0.100 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample defines the exact input and output format.

Input:
```text
1
5
..*..
.*..*
#...*
..*..
.....
```

Output:
```text
3
```

## Idea

Think of two hikers walking from opposite corners of a square park toward a dividing line down the middle. Because both take one step per turn, their paths cannot cross or desynchronize before they reach that middle line. So each hiker solves an independent half-grid dynamic programming (storing the best score at each cell) problem up to the anti-diagonal (`row + col = N - 1`), and we pick the best meeting cell on that line.

A naive joint state tracks both positions at once and costs `O(N^3)` time, which misses the tight `0.100 s` limit. Splitting the grid at the anti-diagonal cuts the work to `O(N^2)` per case using two small one-dimensional arrays.

## Why It Works

1. After `k` simultaneous steps, Gon satisfies `r1 + c1 = k` and Killua satisfies `r2 + c2 = 2(N - 1) - k`.
2. Equality `r1 + c1 = r2 + c2` holds only at `k = N - 1`, which is the anti-diagonal `r + c = N - 1`.
3. For every earlier step `k < N - 1`, Gon stays strictly above-left of the anti-diagonal and Killua stays strictly below-right, so their paths never intersect or block each other.
4. Any valid path of length `N - 1` for Gon pairs freely with any valid path of length `N - 1` for Killua to the same meeting cell `(r, c)`, because both make exactly one valid move per step.
5. If the meeting cell contains `*`, both half-grid totals include it, so we subtract `1` to count that enemy once.
6. If either start cell `(0, 0)` or `(N - 1, N - 1)` is `#`, or if no anti-diagonal cell is reachable from both sides, the answer is `-1`.

The table below defines each term used in the recurrence.

| Term | Meaning |
| :--- | :--- |
| `rowBest[c]` | Best enemy count reaching the current row at column `c`, or `-1` if unreachable |
| `diagBest[r]` | Gon's best enemy count reaching anti-diagonal cell `(r, N - 1 - r)` |
| `meetBonus` | `1` when meeting cell `(r, N - 1 - r)` holds `*`, else `0` |
| `bestMeet` | Maximum combined count across all mutually reachable anti-diagonal cells |

Each row depends only on itself and the adjacent row, so one `500`-element array suffices for both passes.

The worked example below runs on the `5 x 5` sample grid.

Gon fills the upper-left triangle (`r + c <= 4`), marking unreachable cells with `-1`:

```text
 0  0  1  1  1
 0  1  1  1  .
-1  1  1  .  .
-1  1  .  .  .
-1  .  .  .  .
```

Killua fills the lower-right triangle (`r + c >= 4`) in reverse row and column order:

```text
 .  .  .  .  2
 .  .  .  2  2
 .  .  1  1  1
 .  1  1  0  0
 0  0  0  0  0
```

The table below combines both halves on every cell of the anti-diagonal `r + c = 4`.

| Cell `(r, c)` | Symbol | `gon` | `killua` | Combined Total |
| :--- | :--- | :--- | :--- | :--- |
| `(0, 4)` | `.` | `1` | `2` | `3` |
| `(1, 3)` | `.` | `1` | `2` | `3` |
| `(2, 2)` | `.` | `1` | `1` | `2` |
| `(3, 1)` | `.` | `1` | `1` | `2` |
| `(4, 0)` | `.` | `-1` | `0` | `-1` |

The maximum combined total on the anti-diagonal is `3`.

## Code

Bulk input reads the full stream into one string in `64 KiB` chunks to avoid per-line overhead.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData
```

This loop copies each chunk directly into the growing buffer in `O(bytes)` total time.

The digit scanner parses non-negative integers without allocating token strings.

```nim
proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true
```

It skips blank lines, tabs, spaces, and leading zeros safely while stopping cleanly at end of input.

The grid reader fills one reused string buffer with printable ASCII map characters.

```nim
proc readGrid(inputData: string, scanPos: var int, cellCount: int, gridCells: var string): bool =
  gridCells.setLen(cellCount)
  let inputLength = inputData.len
  var cellIndex = 0
  while cellIndex < cellCount and scanPos < inputLength:
    let cellChar = inputData[scanPos]
    let byteValue = int(cellChar)
    inc scanPos
    if byteValue >= firstPrintableByte and byteValue <= lastPrintableByte:
      gridCells[cellIndex] = cellChar
      inc cellIndex
  result = cellIndex == cellCount
```

Reading printable ASCII bytes skips spaces and line breaks while treating any unexpected symbol as walkable instead of shifting later cells.

The forward pass computes Gon's best enemy count across the upper-left triangle and saves the anti-diagonal in `diagBest`.

```nim
  for rowIndex in 1 .. lastIndex:
    let rowOffset = rowIndex * gridSide
    let diagCol = lastIndex - rowIndex
    let leftChar = gridCells[rowOffset]
    if leftChar == '#' or rowBest[0] < 0:
      rowBest[0] = unreachableValue
    elif leftChar == '*':
      rowBest[0] = rowBest[0] + 1
    for colIndex in 1 .. diagCol:
      let cellChar = gridCells[rowOffset + colIndex]
      if cellChar == '#':
        rowBest[colIndex] = unreachableValue
      else:
        let fromUp = rowBest[colIndex]
        let fromLeft = rowBest[colIndex - 1]
        let bestPrev = if fromUp > fromLeft: fromUp else: fromLeft
        if bestPrev < 0:
          rowBest[colIndex] = unreachableValue
        elif cellChar == '*':
          rowBest[colIndex] = bestPrev + 1
        else:
          rowBest[colIndex] = bestPrev
    diagBest[rowIndex] = rowBest[diagCol]
```

Stopping each row at `diagCol = lastIndex - rowIndex` visits only half the grid and guards against adding `1` to an unreachable `-1` state.

The backward pass computes Killua's best enemy count across the lower-right triangle and merges at each anti-diagonal cell.

```nim
    var colIndex = lastIndex - 1
    while colIndex >= diagCol:
      let cellChar = gridCells[rowOffset + colIndex]
      if cellChar == '#':
        rowBest[colIndex] = unreachableValue
      else:
        let fromDown = rowBest[colIndex]
        let fromRight = rowBest[colIndex + 1]
        let bestPrev = if fromDown > fromRight: fromDown else: fromRight
        if bestPrev < 0:
          rowBest[colIndex] = unreachableValue
        elif cellChar == '*':
          rowBest[colIndex] = bestPrev + 1
        else:
          rowBest[colIndex] = bestPrev
      dec colIndex
    if diagBest[rowIndex] >= 0 and rowBest[diagCol] >= 0:
      let meetBonus: int32 = if gridCells[rowOffset + diagCol] == '*': 1 else: 0
      let candidate = diagBest[rowIndex] + rowBest[diagCol] - meetBonus
      if candidate > bestMeet:
        bestMeet = candidate
```

Checking `diagBest[rowIndex] >= 0 and rowBest[diagCol] >= 0` prevents invalid pairings, and subtracting `meetBonus` avoids counting a shared `*` enemy twice.

The main loop reuses the grid buffer and flushes answers in `256 KiB` blocks.

```nim
  for caseIndex in 0 ..< caseCount:
    var gridSide = 0
    if not readNextInt(inputData, scanPos, gridSide):
      break
    if gridSide <= 0:
      break
    if not readGrid(inputData, scanPos, gridSide * gridSide, gridCells):
      break
    let answer = solveGrid(gridSide, gridCells)
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Clearing the buffer with `setLen(0)` keeps memory bounded and avoids per-line output calls.

## Complexity

The table below gives time and space per phase for one `N x N` grid and total input size `B`.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(B)` | `O(B)` |
| Gon forward pass | `O(N^2 / 2)` | `O(N)` |
| Killua backward pass | `O(N^2 / 2)` | `O(N)` |
| Grid storage (reused) | `O(N^2)` | `O(N^2)` |
| Buffered output | `O(T)` | `O(256 KiB)` |
| Total per case | `O(N^2)` | `O(N^2)` |

A joint state DP tracking both hunters at step `k` needs `O(N^3)` time and `O(N^2)` DP space, whereas anti-diagonal decoupling runs in `O(N^2)` time with `O(N)` DP space.
