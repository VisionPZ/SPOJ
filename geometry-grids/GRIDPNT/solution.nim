{.push checks: off.}
{.passC: "-O3".}

const firstDigitCode = 48
const flushBlockBytes = 1 shl 18

proc nextInt(buffer: string, scanPos: var int): int =
  let bufferLen = buffer.len
  while scanPos < bufferLen and (buffer[scanPos] < '0' or buffer[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < bufferLen and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + (int(buffer[scanPos]) - firstDigitCode)
    inc scanPos
  value

proc basePointY(curX, curY: int): int =
  var
    prevRem = curX
    currRem = curY
    prevCoeff = -1
    currCoeff = 0
  while currRem != 0:
    let quotient = prevRem div currRem
    let nextRem = prevRem - quotient * currRem
    prevRem = currRem
    currRem = nextRem
    let nextCoeff = prevCoeff - quotient * currCoeff
    prevCoeff = currCoeff
    currCoeff = nextCoeff
  if prevCoeff < 0:
    prevCoeff = prevCoeff + curY
  prevCoeff

var lineText = ""
var inputData = ""
while readLine(stdin, lineText):
  inputData.add lineText
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var outputBuffer = ""

for _ in 0 ..< caseCount:
  let gridLimit = nextInt(inputData, scanPos)
  let curX = nextInt(inputData, scanPos)
  let curY = nextInt(inputData, scanPos)
  var nextX = 1
  var nextY = gridLimit
  if curX > 0:
    let startY = basePointY(curX, curY)
    let startX = (1 + startY * curX) div curY
    let stepX = (gridLimit - startX) div curX
    let stepY = (gridLimit - startY) div curY
    let stepCount = min(stepX, stepY)
    nextX = startX + stepCount * curX
    nextY = startY + stepCount * curY
  outputBuffer.add $nextX
  outputBuffer.add ' '
  outputBuffer.add $nextY
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
