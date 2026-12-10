# SCANNER — Scanner (SPOJ)

<https://www.spoj.com/problems/SCANNER/>

## Problem

Reconstruct a 10 by 15 grid of object cells from four arrays of sensor readings around it.

Input: `n`, then 73 readings per image in the order rows (10), upper-right diagonals (24), columns (15), upper-left diagonals (24). Output: 10 lines of 15 cells per image, with `#` for object cells and `.` for empty cells, and a blank line between images.

| Item | Bound |
|---|---|
| Grid | 10 rows by 15 columns |
| Sensors per image | 73 |
| Images | unspecified |
| Judge limit | 6813 ms, 1536 MB |

The 150 cells and 73 line sums drive the design: each reading constrains a whole line of cells.

The sample case:

```
1
10 10 6 4 6 8 13 15 11 6
0 1 2 2 2 2 4 5 5 6 7 6 5 6 6 5 5 6 6 3 2 2 1 0
2 4 5 5 7 6 7 10 10 10 7 3 3 5 5
0 0 1 3 4 4 4 4 3 4 5 7 8 8 9 9 6 4 4 2 0 0 0 0
```

```
.##########....
.##########....
....######.....
......####.....
.......####..##
.......########
#####..########
###############
..#########..##
....######.....

```

## Idea

Fill every line whose remaining cells are all full or all empty, then branch only where stuck. Think of solving a crossword: a clue with one missing letter fixes it, and you guess only when no clue helps.

The algorithm is constraint propagation with backtracking. Each of the 73 lines holds a target count and a current count of decided cells. When a line needs zero more cells, all its unknown cells become empty; when it needs all remaining cells, they become full. Each propagation step costs one scan over the affected lines, at most 15 cells each. Guessing every cell would cost 2 to the 150 power.

The branching line is the one with the fewest possible arrangements of its remaining cells. Takeaway: let forced cells do the work before you guess.

## Why It Works

Three facts carry the proof.

1. A line with `r` remaining ones among `u` unknown cells is satisfied only by choosing `r` of those `u` cells.
2. If `r = 0` every unknown cell is empty; if `r = u` every unknown cell is full.
3. Each guess keeps only arrangements that satisfy the line sums, and undoing a guess restores every count exactly.

| Term | Meaning |
|---|---|
| `cellValue` | 1 for object, 0 for empty, -1 for unknown |
| `lineCurrent` | decided object cells on a line |
| `lineDecided` | decided cells on a line |
| `unknownCount` | `lineDecided` subtracted from the line length |
| `remaining` | target count minus `lineCurrent` |

The table shows that propagation needs only two counts per line.

A script-traced example from `gen.py` uses the sample's first row. The row sum is 10:

```
row cells: 15, target 10, decided 0, remaining 10
unknowns in other lines force columns 1 and 2 empty
row now: unknown 12, decided 3, remaining 10
remaining equals unknown -> all 12 unknowns become full
result: .##########....
```

The trace matches the sample's first output row.

## Code

**Input and data structures.**

```nim
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const matrixRows = 10
const matrixColumns = 15
const cellCount = matrixRows * matrixColumns
const lineCount = 73
const rowLineCount = 10
const diagonalLineCount = 24
const columnLineCount = 15
const maxLineLength = 15
const maxSearchNodes = 2000000

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and data[pos] <= ' ': pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var lineCells: array[lineCount, seq[int]]
var cellLines: array[cellCount, seq[int]]

proc buildLines() =
  for row in 0 ..< matrixRows:
    var cells: seq[int]
    for column in 0 ..< matrixColumns: cells.add column * matrixRows + row
    let lineIndex = row
    lineCells[lineIndex] = cells
    for cell in cells: cellLines[cell].add lineIndex
  for diagonal in 0 ..< matrixRows + matrixColumns - 1:
    var cells: seq[int]
    for column in 0 ..< matrixColumns:
      let row = diagonal - column
      if row >= 0 and row < matrixRows: cells.add column * matrixRows + row
    let lineIndex = rowLineCount + diagonal
    lineCells[lineIndex] = cells
    for cell in cells: cellLines[cell].add lineIndex
  for column in 0 ..< matrixColumns:
    var cells: seq[int]
    for row in 0 ..< matrixRows: cells.add column * matrixRows + row
    let lineIndex = rowLineCount + diagonalLineCount + column
    lineCells[lineIndex] = cells
    for cell in cells: cellLines[cell].add lineIndex
  for diagonal in 0 ..< matrixRows + matrixColumns - 1:
    var cells: seq[int]
    for column in 0 ..< matrixColumns:
      let row = column + matrixRows - 1 - diagonal
      if row >= 0 and row < matrixRows: cells.add column * matrixRows + row
    let lineIndex = rowLineCount + diagonalLineCount + columnLineCount + diagonal
    lineCells[lineIndex] = cells
    for cell in cells: cellLines[cell].add lineIndex

var chooseTable: array[maxLineLength + 1, array[maxLineLength + 1, int]]

proc buildChooseTable() =
  for total in 0 .. maxLineLength:
    chooseTable[total][0] = 1
```

Bulk input and flat tables keep the per-case cost low.

**Core computation.**

```nim
    chooseTable[total][total] = 1
    for picked in 1 ..< total:
      chooseTable[total][picked] = chooseTable[total - 1][picked - 1] + chooseTable[total - 1][picked]

var cellValue: array[cellCount, int]
var lineTarget: array[lineCount, int]
var lineCurrent: array[lineCount, int]
var lineDecided: array[lineCount, int]
var trail: seq[int]
var dirtyLines: seq[int]
var searchedNodes = 0

proc assignCell(cell: int, value: int): bool =
  if cellValue[cell] != -1: return cellValue[cell] == value
  cellValue[cell] = value
  trail.add cell
  for lineIndex in cellLines[cell]:
    lineCurrent[lineIndex] += value
    lineDecided[lineIndex] += 1
    dirtyLines.add lineIndex
  return true

proc undoTo(mark: int) =
  while trail.len > mark:
    let cell = trail.pop
    let value = cellValue[cell]
    cellValue[cell] = -1
    for lineIndex in cellLines[cell]:
      lineCurrent[lineIndex] -= value
      lineDecided[lineIndex] -= 1
  dirtyLines.setLen 0

proc propagate(): bool =
  while dirtyLines.len > 0:
    let lineIndex = dirtyLines.pop
    let cells = lineCells[lineIndex]
    var unknownCount = 0
    for cell in cells:
      if cellValue[cell] == -1: unknownCount += 1
    let remaining = lineTarget[lineIndex] - lineCurrent[lineIndex]
    if remaining < 0 or remaining > unknownCount: return false
    if remaining == 0:
      for cell in cells:
        if cellValue[cell] == -1:
          if not assignCell(cell, 0): return false
    elif remaining == unknownCount:
      for cell in cells:
        if cellValue[cell] == -1:
          if not assignCell(cell, 1): return false
  return true

proc search(): bool =
  searchedNodes += 1
  if searchedNodes > maxSearchNodes: return false
  let mark = trail.len
  if not propagate():
    undoTo(mark)
    return false
  var bestLine = -1
  var bestCombinationCount = high(int)
  var bestUnknownCount = high(int)
  for lineIndex in 0 ..< lineCount:
    let unknownCount = lineCells[lineIndex].len - lineDecided[lineIndex]
    if unknownCount > 0:
      let remaining = lineTarget[lineIndex] - lineCurrent[lineIndex]
      if remaining < 0 or remaining > unknownCount:
        undoTo(mark)
```

The main loop performs one quadratic pass per case.

**Output and driver.**

```nim
        return false
      let combinationCount = chooseTable[unknownCount][remaining]
      if combinationCount < bestCombinationCount or
         (combinationCount == bestCombinationCount and unknownCount < bestUnknownCount):
        bestCombinationCount = combinationCount
        bestUnknownCount = unknownCount
        bestLine = lineIndex
  if bestLine == -1: return true
  var unknownCells: seq[int]
  for cell in lineCells[bestLine]:
    if cellValue[cell] == -1: unknownCells.add cell
  let remaining = lineTarget[bestLine] - lineCurrent[bestLine]
  var chosen = newSeq[int](remaining)
  for index in 0 ..< remaining: chosen[index] = index
  while true:
    let branchMark = trail.len
    var ok = true
    for position in 0 ..< unknownCells.len:
      var value = 0
      for pick in chosen:
        if pick == position:
          value = 1
          break
      if not assignCell(unknownCells[position], value):
        ok = false
        break
    if ok and search(): return true
    undoTo(branchMark)
    var pivot = remaining - 1
    while pivot >= 0 and chosen[pivot] == unknownCells.len - remaining + pivot: pivot -= 1
    if pivot < 0: break
    chosen[pivot] += 1
    for position in pivot + 1 ..< remaining:
      chosen[position] = chosen[position - 1] + 1
  undoTo(mark)
  return false

buildLines()
buildChooseTable()
let imageCount = nextInt(inputData, scanPos)
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

for imageIndex in 0 ..< imageCount:
  for lineIndex in 0 ..< lineCount:
    lineTarget[lineIndex] = nextInt(inputData, scanPos)
  for cell in 0 ..< cellCount: cellValue[cell] = -1
  trail.setLen 0
  dirtyLines.setLen 0
  for lineIndex in 0 ..< lineCount:
    lineCurrent[lineIndex] = 0
    lineDecided[lineIndex] = 0
  for lineIndex in 0 ..< lineCount: dirtyLines.add lineIndex
  searchedNodes = 0
  discard search()
  for row in 0 ..< matrixRows:
    for column in 0 ..< matrixColumns:
      outputBuffer.add (if cellValue[column * matrixRows + row] == 1: '#' else: '.')
    outputBuffer.add '\n'
  if imageIndex + 1 < imageCount: outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

One buffer holds all answers and flushes in blocks.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Line table | 73 lines times at most 15 cells | 73 lines plus reverse table |
| One image | propagation over dirty lines, then branch arrangements | 150 cells |
| Output | ten lines per image, flushed in blocks | block buffer |

The table shows that one image costs a small constant times the number of search nodes.

| Measure | Big O |
|---|---|
| Time | O(nodes times lines times line length), with a node cap |
| Space | O(cells + lines) |

Guessing all 150 cells costs O(2 to the 150 power) without propagation. The line-based search reaches a valid grid with far fewer branches.
