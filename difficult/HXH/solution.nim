{.push checks: off.}
{.passC: "-O3".}

const maxGridSide = 500
const unreachableValue: int32 = -1
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57

const firstPrintableByte = 33
const lastPrintableByte = 126

var rowBest: seq[int32]
var diagBest: seq[int32]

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

proc solveGrid(gridSide: int, gridCells: string): int32 =
  if rowBest.len < gridSide:
    rowBest.setLen(gridSide)
    diagBest.setLen(gridSide)
  let lastIndex = gridSide - 1
  let endOffset = lastIndex * gridSide + lastIndex
  if gridCells[0] == '#' or gridCells[endOffset] == '#':
    return unreachableValue

  let startBonus: int32 = if gridCells[0] == '*': 1 else: 0
  rowBest[0] = startBonus
  for colIndex in 1 .. lastIndex:
    let cellChar = gridCells[colIndex]
    if cellChar == '#' or rowBest[colIndex - 1] < 0:
      rowBest[colIndex] = unreachableValue
    elif cellChar == '*':
      rowBest[colIndex] = rowBest[colIndex - 1] + 1
    else:
      rowBest[colIndex] = rowBest[colIndex - 1]
  diagBest[0] = rowBest[lastIndex]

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

  let lastRowOffset = lastIndex * gridSide
  let killuaStartBonus: int32 = if gridCells[endOffset] == '*': 1 else: 0
  rowBest[lastIndex] = killuaStartBonus
  var bottomCol = lastIndex - 1
  while bottomCol >= 0:
    let cellChar = gridCells[lastRowOffset + bottomCol]
    if cellChar == '#' or rowBest[bottomCol + 1] < 0:
      rowBest[bottomCol] = unreachableValue
    elif cellChar == '*':
      rowBest[bottomCol] = rowBest[bottomCol + 1] + 1
    else:
      rowBest[bottomCol] = rowBest[bottomCol + 1]
    dec bottomCol

  var bestMeet: int32 = unreachableValue
  if diagBest[lastIndex] >= 0 and rowBest[0] >= 0:
    let meetBonus: int32 = if gridCells[lastRowOffset] == '*': 1 else: 0
    bestMeet = diagBest[lastIndex] + rowBest[0] - meetBonus

  var rowIndex = lastIndex - 1
  while rowIndex >= 0:
    let rowOffset = rowIndex * gridSide
    let diagCol = lastIndex - rowIndex
    let rightChar = gridCells[rowOffset + lastIndex]
    if rightChar == '#' or rowBest[lastIndex] < 0:
      rowBest[lastIndex] = unreachableValue
    elif rightChar == '*':
      rowBest[lastIndex] = rowBest[lastIndex] + 1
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
    dec rowIndex

  result = bestMeet

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var caseCount = 0
  if not readNextInt(inputData, scanPos, caseCount):
    return
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var gridCells = newStringOfCap(maxGridSide * maxGridSide)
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

main()
