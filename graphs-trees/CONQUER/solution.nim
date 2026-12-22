{.push checks: off.}
{.passC: "-O3".}
const
  maxSide = 52
  maxCells = maxSide * maxSide * maxSide
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18

var
  inputData = ""
  lineBuffer = ""
  outputBuffer = ""
  scanPos = 0
  cellState: array[maxCells, uint8]
  queueBuffer: array[maxCells, int32]
  neighborOffsets: array[26, int32]

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  parsedValue

proc nextCell(): uint8 =
  while scanPos < inputData.len:
    let currentChar = inputData[scanPos]
    inc scanPos
    if currentChar == 'X':
      return 2'u8
    if currentChar == 'O':
      return 1'u8
  0'u8

while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

let caseCount = nextInt()
for caseIndex in 0 ..< caseCount:
  let layerCount = nextInt()
  let rowCount = nextInt()
  let colCount = nextInt()
  let rowStride = colCount + 2
  let layerStride = (rowCount + 2) * rowStride
  let totalSlots = (layerCount + 2) * layerStride
  for slotIndex in 0 ..< totalSlots:
    cellState[slotIndex] = 0'u8

  var offsetPos = 0
  for layerDelta in -1 .. 1:
    for rowDelta in -1 .. 1:
      for colDelta in -1 .. 1:
        if layerDelta != 0 or rowDelta != 0 or colDelta != 0:
          neighborOffsets[offsetPos] = int32(layerDelta * layerStride + rowDelta * rowStride + colDelta)
          inc offsetPos

  for layerIndex in 1 .. layerCount:
    let layerBase = layerIndex * layerStride
    for rowIndex in 1 .. rowCount:
      var cellIndex = layerBase + rowIndex * rowStride + 1
      for colIndex in 1 .. colCount:
        cellState[cellIndex] = nextCell()
        inc cellIndex

  var componentCounts: array[3, int]
  for layerIndex in 1 .. layerCount:
    let layerBase = layerIndex * layerStride
    for rowIndex in 1 .. rowCount:
      var cellIndex = int32(layerBase + rowIndex * rowStride + 1)
      for colIndex in 1 .. colCount:
        let cellColor = cellState[cellIndex]
        if cellColor != 0'u8:
          inc componentCounts[cellColor]
          cellState[cellIndex] = 0'u8
          var headIndex = 0
          var tailIndex = 1
          queueBuffer[0] = cellIndex
          while headIndex < tailIndex:
            let activeIndex = queueBuffer[headIndex]
            inc headIndex
            for offsetIndex in 0 .. 25:
              let neighborIndex = activeIndex + neighborOffsets[offsetIndex]
              if cellState[neighborIndex] == cellColor:
                cellState[neighborIndex] = 0'u8
                queueBuffer[tailIndex] = neighborIndex
                inc tailIndex
        inc cellIndex

  if componentCounts[2] >= componentCounts[1]:
    outputBuffer.add 'X'
  else:
    outputBuffer.add 'O'
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
