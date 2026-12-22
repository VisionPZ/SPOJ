# GCPC11D — Magic Star (SPOJ)

https://www.spoj.com/problems/GCPC11D/

## Problem

Fill the blank cells of a 12-cell hexagram with the letters `A` through `L` (numbers 1 through 12) so every four-cell line sums to 26. Return the lexicographically smallest valid grid when rows are read from top to bottom.

The input is five 9-character lines using `.` for padding, `x` for blank cells, and `A` through `L` for fixed cells. Every input follows the same grid alignment and guarantees at least one valid completion. The output replaces each `x` with its assigned letter and keeps every `.` unchanged.

The table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Grid size | 5 rows by 9 columns |
| Star cells | 12 distinct values (`A` = 1 to `L` = 12) |
| Magic lines | 6 lines of 4 cells, each summing to 26 |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source limit | 50000 bytes |

The problem has a fixed tiny board size and one valid grid shape.

Sample input:

```text
....x....
.A.I.D.x.
..x...x..
.x.x.x.x.
....x....
```

Sample output:

```text
....F....
.A.I.D.L.
..H...E..
.C.J.B.K.
....G....
```

## Idea

Think of filling a crossword grid in reading order, erasing a letter the instant a line sum can no longer reach 26. We run a backtracking search (depth-first search that undoes dead-end choices) over cells 0 through 11 in row-major order. At each blank cell we try unused values from 1 to 12 in ascending order, checking both lines touching that cell. The first complete grid we reach is guaranteed to be lexicographically smallest, so we stop right away. A naive search checks all `12!` permutations at the end, which does millions of times more work.

Pruned search in reading order finds the smallest solution without generating every magic star.

## Why It Works

1. Every `.` stays fixed, so row-by-row string order matches tuple order over cells 0 through 11.
2. Trying values 1 to 12 in ascending order visits smaller prefixes before larger prefixes.
3. Each cell belongs to two lines, recorded in `firstCellLine` and `secondCellLine`.
4. Checking remaining sums after every placement drops branches whose missing cells cannot sum to 26.
5. When one cell remains on a line, its value is forced to `26 - lineSums[lineIndex]` and must be unused.

The table defines every bound stored in `minMissingSum` and `maxMissingSum`.

| Missing cells | Smallest possible sum | Largest possible sum | Meaning |
| --- | --- | --- | --- |
| 0 | 0 | 0 | Completed line must equal 26 |
| 1 | 1 | 12 | Forced value must be unused |
| 2 | 3 | 23 | `1 + 2 = 3` and `11 + 12 = 23` |
| 3 | 6 | 33 | `1 + 2 + 3 = 6` and `10 + 11 + 12 = 33` |

These tight bounds reject impossible partial lines before deeper recursion runs.

On the sample input, cells 1, 2, and 3 are fixed to `A` (1), `I` (9), and `D` (4). Only two complete magic stars match those letters: `FAIDLHECJBKG` and `GAIDLHEBKCJF`. Because cell 0 is tested in order, `F` (6) beats `G` (7) and the search finishes on the first valid grid.

The table checks all six line sums in the returned sample grid.

| Line | Cell indices | Letters | Sum |
| --- | --- | --- | --- |
| 0 | 1, 2, 3, 4 | `A + I + D + L` | `1 + 9 + 4 + 12 = 26` |
| 1 | 7, 8, 9, 10 | `C + J + B + K` | `3 + 10 + 2 + 11 = 26` |
| 2 | 0, 2, 5, 7 | `F + I + H + C` | `6 + 9 + 8 + 3 = 26` |
| 3 | 0, 3, 6, 10 | `F + D + E + K` | `6 + 4 + 5 + 11 = 26` |
| 4 | 1, 5, 8, 11 | `A + H + J + G` | `1 + 8 + 10 + 7 = 26` |
| 5 | 4, 6, 9, 11 | `L + E + B + G` | `12 + 5 + 2 + 7 = 26` |

Every line hits 26 and every number from 1 to 12 appears once.

## Code

Bulk input reader and buffered output writer:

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

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendOutput(outputBuffer: var string, text: string) =
  outputBuffer.add(text)
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)
```

`readAllInput` reads stdin in `262144`-byte chunks into one string without splitting lines. `appendOutput` writes through one buffer and flushes at `flushBlockBytes`. Both run in linear time over the input and output sizes.

Character scanner for the 12 star cells:

```nim
proc parseStarCells(inputData: string, cellValues: var array[cellCount, int]) =
  var scanPos = 0
  var filledIndex = 0
  let totalLen = inputData.len
  while scanPos < totalLen and filledIndex < cellCount:
    let charCode = ord(inputData[scanPos])
    if charCode == blankCharCode:
      cellValues[filledIndex] = 0
      inc filledIndex
    elif charCode >= firstLetterCode and charCode <= lastLetterCode:
      cellValues[filledIndex] = charCode - firstLetterCode + 1
      inc filledIndex
    inc scanPos
```

`parseStarCells` ignores dots, spaces, tabs, and line endings while reading the 12 star slots. It maps `x` to `0` and `A` through `L` to `1` through `12`. The scan stops as soon as all 12 cells are filled.

Line feasibility check:

```nim
proc canCompleteLine(lineIndex: int, lineSums, lineCounts: array[lineCount, int],
                     valueUsed: array[cellCount + 1, bool]): bool =
  let missingCount = 4 - lineCounts[lineIndex]
  let remainingSum = targetLineSum - lineSums[lineIndex]
  if remainingSum < minMissingSum[missingCount] or remainingSum > maxMissingSum[missingCount]:
    return false
  if missingCount == 1:
    return not valueUsed[remainingSum]
  result = true
```

`canCompleteLine` checks one line in `O(1)` time without looping over cells. It compares `remainingSum` against the precomputed bounds for `missingCount` open slots. When one slot stays open, it also verifies that the forced value is unused.

Row-major backtracking search:

```nim
proc searchStar(cellIndex: int, cellValues: var array[cellCount, int],
                lineSums, lineCounts: var array[lineCount, int],
                valueUsed: var array[cellCount + 1, bool]): bool =
  if cellIndex == cellCount:
    return true
  if cellValues[cellIndex] != 0:
    return searchStar(cellIndex + 1, cellValues, lineSums, lineCounts, valueUsed)
  let firstLine = firstCellLine[cellIndex]
  let secondLine = secondCellLine[cellIndex]
  for candidate in 1 .. cellCount:
    if valueUsed[candidate]:
      continue
    valueUsed[candidate] = true
    cellValues[cellIndex] = candidate
    lineSums[firstLine] = lineSums[firstLine] + candidate
    lineCounts[firstLine] = lineCounts[firstLine] + 1
    lineSums[secondLine] = lineSums[secondLine] + candidate
    lineCounts[secondLine] = lineCounts[secondLine] + 1
    if canCompleteLine(firstLine, lineSums, lineCounts, valueUsed) and
       canCompleteLine(secondLine, lineSums, lineCounts, valueUsed):
      if searchStar(cellIndex + 1, cellValues, lineSums, lineCounts, valueUsed):
        return true
    lineSums[firstLine] = lineSums[firstLine] - candidate
    lineCounts[firstLine] = lineCounts[firstLine] - 1
    lineSums[secondLine] = lineSums[secondLine] - candidate
    lineCounts[secondLine] = lineCounts[secondLine] - 1
    cellValues[cellIndex] = 0
    valueUsed[candidate] = false
  result = false
```

`searchStar` keeps `cellIndex` moving from 0 to 11 so candidates are tried in lexicographic order. It updates only the two lines touching `cellIndex`, and restores all counters on backtrack. Returning `true` at `cellIndex == 12` exits immediately with the smallest solution.

Output template renderer and entry point:

```nim
proc renderStar(cellValues: array[cellCount, int], outputBuffer: var string) =
  var rendered = newString(5 * (lineWidth + 1))
  var writePos = 0
  var cellIndex = 0
  for rowIndex in 0 .. 4:
    let pattern = templateRows[rowIndex]
    for colIndex in 0 ..< lineWidth:
      let symbol = pattern[colIndex]
      if symbol == '#':
        rendered[writePos] = chr(firstLetterCode + cellValues[cellIndex] - 1)
        inc cellIndex
      else:
        rendered[writePos] = symbol
      inc writePos
    rendered[writePos] = '\n'
    inc writePos
  appendOutput(outputBuffer, rendered)

proc solveMain() =
  let inputData = readAllInput()
  var cellValues: array[cellCount, int]
  parseStarCells(inputData, cellValues)
  var lineSums: array[lineCount, int]
  var lineCounts: array[lineCount, int]
  var valueUsed: array[cellCount + 1, bool]
  for cellIndex in 0 ..< cellCount:
    let fixedValue = cellValues[cellIndex]
    if fixedValue != 0:
      valueUsed[fixedValue] = true
      let firstLine = firstCellLine[cellIndex]
      let secondLine = secondCellLine[cellIndex]
      lineSums[firstLine] = lineSums[firstLine] + fixedValue
      lineCounts[firstLine] = lineCounts[firstLine] + 1
      lineSums[secondLine] = lineSums[secondLine] + fixedValue
      lineCounts[secondLine] = lineCounts[secondLine] + 1
  discard searchStar(0, cellValues, lineSums, lineCounts, valueUsed)
  var outputBuffer = newString(0)
  renderStar(cellValues, outputBuffer)
  flushOutput(outputBuffer)
```

`renderStar` fills the 50-byte grid template directly from `cellValues` in one pass. `solveMain` seeds `lineSums`, `lineCounts`, and `valueUsed` from the given letters before starting `searchStar`. It calls `flushOutput` once at the end to emit the final grid.

## Complexity

The board size is fixed at 12 cells, so both time and memory stay constant.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(L)` for input byte length `L` | `O(L)` |
| Backtracking search | `O(1)` (worst legal case under 3,000 nodes) | `O(1)` (12 stack frames) |
| Render and flush output | `O(1)` (50 bytes) | `O(1)` |
| Total | `O(L)` | `O(L)` |

Checking all `12! = 479,001,600` permutations without pruning takes orders of magnitude longer. Incremental line-sum pruning keeps even the hardest single-clue input under a few thousand search steps.
