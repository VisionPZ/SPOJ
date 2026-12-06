{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

type ConduitSegment = object
  lineA: int64
  lineB: int64
  lineC: int64
  lowCoord: int64
  highCoord: int64

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value

proc nextScaledCoord(inputData: string, scanPos: var int): int64 =
  while scanPos < inputData.len and inputData[scanPos] <= ' ': scanPos += 1
  var wholePart = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    wholePart = wholePart * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  var fractionPart = 0
  var fractionDigits = 0
  if scanPos < inputData.len and inputData[scanPos] == '.':
    scanPos += 1
    while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9' and fractionDigits < 2:
      fractionPart = fractionPart * 10 + int(inputData[scanPos]) - firstDigitValue
      fractionDigits += 1
      scanPos += 1
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9': scanPos += 1
  var scaleFactor = 1
  if fractionDigits == 0: scaleFactor = 100
  elif fractionDigits == 1: scaleFactor = 10
  return int64(wholePart * 100 + fractionPart * scaleFactor)

proc appendOutput(outputBuffer: var string, text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc greatestCommonDivisor(firstValue: int64, secondValue: int64): int64 =
  var leftValue = firstValue
  var rightValue = secondValue
  if leftValue < 0: leftValue = -leftValue
  if rightValue < 0: rightValue = -rightValue
  while rightValue != 0:
    let remainder = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainder
  return leftValue

proc lessSegment(firstSegment, secondSegment: ConduitSegment): bool =
  if firstSegment.lineA != secondSegment.lineA: return firstSegment.lineA < secondSegment.lineA
  if firstSegment.lineB != secondSegment.lineB: return firstSegment.lineB < secondSegment.lineB
  if firstSegment.lineC != secondSegment.lineC: return firstSegment.lineC < secondSegment.lineC
  if firstSegment.lowCoord != secondSegment.lowCoord: return firstSegment.lowCoord < secondSegment.lowCoord
  return firstSegment.highCoord < secondSegment.highCoord

proc mergeSegments(segments: var seq[ConduitSegment], buffer: var seq[ConduitSegment],
                   leftStart, middlePos, rightEnd: int) =
  var leftPos = leftStart
  var rightPos = middlePos
  var writePos = leftStart
  while leftPos < middlePos and rightPos < rightEnd:
    if lessSegment(segments[leftPos], segments[rightPos]):
      buffer[writePos] = segments[leftPos]
      leftPos += 1
    else:
      buffer[writePos] = segments[rightPos]
      rightPos += 1
    writePos += 1
  while leftPos < middlePos:
    buffer[writePos] = segments[leftPos]
    leftPos += 1
    writePos += 1
  while rightPos < rightEnd:
    buffer[writePos] = segments[rightPos]
    rightPos += 1
    writePos += 1

proc sortSegments(segments: var seq[ConduitSegment]) =
  if segments.len < 2: return
  var buffer = newSeq[ConduitSegment](segments.len)
  var blockSize = 1
  while blockSize < segments.len:
    var leftStart = 0
    while leftStart + blockSize < segments.len:
      let middlePos = leftStart + blockSize
      let rightEnd = min(leftStart + 2 * blockSize, segments.len)
      mergeSegments(segments, buffer, leftStart, middlePos, rightEnd)
      leftStart = leftStart + 2 * blockSize
    while leftStart < segments.len:
      buffer[leftStart] = segments[leftStart]
      leftStart += 1
    swap segments, buffer
    blockSize = blockSize * 2

proc solveCase(segmentCount: int, scanPos: var int, inputData: string): string =
  var segments = newSeq[ConduitSegment](segmentCount)
  for segmentIndex in 0..<segmentCount:
    let firstX = nextScaledCoord(inputData, scanPos)
    let firstY = nextScaledCoord(inputData, scanPos)
    let secondX = nextScaledCoord(inputData, scanPos)
    let secondY = nextScaledCoord(inputData, scanPos)
    var lineA = secondY - firstY
    var lineB = firstX - secondX
    var lineC = -(lineA * firstX + lineB * firstY)
    var divisor = greatestCommonDivisor(greatestCommonDivisor(lineA, lineB), lineC)
    if divisor == 0: divisor = 1
    lineA = lineA div divisor
    lineB = lineB div divisor
    lineC = lineC div divisor
    if lineA < 0 or (lineA == 0 and lineB < 0):
      lineA = -lineA
      lineB = -lineB
      lineC = -lineC
    segments[segmentIndex].lineA = lineA
    segments[segmentIndex].lineB = lineB
    segments[segmentIndex].lineC = lineC
    if lineB == 0:
      segments[segmentIndex].lowCoord = min(firstY, secondY)
      segments[segmentIndex].highCoord = max(firstY, secondY)
    else:
      segments[segmentIndex].lowCoord = min(firstX, secondX)
      segments[segmentIndex].highCoord = max(firstX, secondX)
  sortSegments(segments)

  var drawnCount = 0
  var previousA = int64(0)
  var previousB = int64(0)
  var previousC = int64(0)
  var coveredUntil = int64(0)
  for segmentIndex in 0..<segmentCount:
    let currentSegment = segments[segmentIndex]
    let newLine = segmentIndex == 0 or currentSegment.lineA != previousA or
                  currentSegment.lineB != previousB or currentSegment.lineC != previousC
    if newLine:
      drawnCount += 1
      coveredUntil = currentSegment.highCoord
      previousA = currentSegment.lineA
      previousB = currentSegment.lineB
      previousC = currentSegment.lineC
    elif currentSegment.lowCoord > coveredUntil:
      drawnCount += 1
      coveredUntil = currentSegment.highCoord
    elif currentSegment.highCoord > coveredUntil:
      coveredUntil = currentSegment.highCoord
  return $drawnCount

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
var scanPos = 0
var outputBuffer = ""
while true:
  let segmentCount = nextInt(inputData, scanPos)
  if segmentCount == 0: break
  appendOutput(outputBuffer, solveCase(segmentCount, scanPos, inputData))
  outputBuffer.add '\n'
stdout.write outputBuffer
