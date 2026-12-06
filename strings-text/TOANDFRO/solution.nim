{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 17

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos = scanPos + 1
  return value

proc nextTokenBounds(inputData: string, scanPos: var int, tokenStart, tokenEnd: var int) =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  tokenStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    scanPos = scanPos + 1
  tokenEnd = scanPos

var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
var outputBuffer = ""
while true:
  let colCount = nextInt(inputData, scanPos)
  if colCount == 0:
    break
  var tokenStart = 0
  var tokenEnd = 0
  nextTokenBounds(inputData, scanPos, tokenStart, tokenEnd)
  let rowCount = (tokenEnd - tokenStart) div colCount
  for colIdx in 0 ..< colCount:
    for rowIdx in 0 ..< rowCount:
      let offsetInRow = if (rowIdx and 1) == 0: colIdx else: colCount - 1 - colIdx
      outputBuffer.add inputData[tokenStart + rowIdx * colCount + offsetInRow]
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
