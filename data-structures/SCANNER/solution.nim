{.push checks: off.}
{.passC: "-O3".}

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
