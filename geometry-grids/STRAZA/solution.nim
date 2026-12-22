{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 16
  outputCapBytes = 1 shl 18

type
  TrenchSegment = object
    normalX: int64
    normalY: int64
    lineOffset: int64
    dirX: int64
    dirY: int64
    paramLow: int64
    paramHigh: int64

var
  inputData = newString(readChunkBytes)
  inputSize = 0
  scanPos = 0
  outputBuffer: array[outputCapBytes, char]
  outputLen = 0

proc loadAllInput() =
  while true:
    if inputData.len - inputSize < readChunkBytes:
      inputData.setLen(inputSize + readChunkBytes)
    let bytesRead = stdin.readBuffer(addr inputData[inputSize], readChunkBytes)
    if bytesRead <= 0:
      break
    inputSize += bytesRead

proc readNextInt(): int64 =
  while scanPos < inputSize and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value: int64 = 0
  while scanPos < inputSize and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int64(ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  result = value

proc flushOutput() =
  if outputLen > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLen)
    outputLen = 0

proc writeByte(ch: char) {.inline.} =
  if outputLen == outputCapBytes:
    flushOutput()
  outputBuffer[outputLen] = ch
  inc outputLen

proc writeIntLine(value: int64) =
  var remaining = value
  var digits: array[32, char]
  var digitCount = 0
  if remaining == 0:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0:
      let quotient = remaining div 10
      digits[digitCount] = char(ord('0') + int(remaining - quotient * 10))
      remaining = quotient
      inc digitCount
  while digitCount > 0:
    dec digitCount
    writeByte(digits[digitCount])
  writeByte('\n')

proc absInt(value: int64): int64 {.inline.} =
  if value < 0: -value else: value

proc computeGcd(firstValue, secondValue: int64): int64 {.inline.} =
  var leftVal = absInt(firstValue)
  var rightVal = absInt(secondValue)
  while rightVal != 0:
    let remainder = leftVal mod rightVal
    leftVal = rightVal
    rightVal = remainder
  result = leftVal

proc segmentPrecedes(leftSeg, rightSeg: TrenchSegment): bool {.inline.} =
  if leftSeg.normalX != rightSeg.normalX:
    return leftSeg.normalX < rightSeg.normalX
  if leftSeg.normalY != rightSeg.normalY:
    return leftSeg.normalY < rightSeg.normalY
  if leftSeg.lineOffset != rightSeg.lineOffset:
    return leftSeg.lineOffset < rightSeg.lineOffset
  if leftSeg.paramLow != rightSeg.paramLow:
    return leftSeg.paramLow < rightSeg.paramLow
  result = leftSeg.paramHigh < rightSeg.paramHigh

proc sortSegments(segments: var seq[TrenchSegment], count: int) =
  for index in 1 ..< count:
    let current = segments[index]
    var insertPos = index
    while insertPos > 0 and segmentPrecedes(current, segments[insertPos - 1]):
      segments[insertPos] = segments[insertPos - 1]
      dec insertPos
    segments[insertPos] = current

proc segmentsCross(firstSeg, secondSeg: TrenchSegment): bool {.inline.} =
  var det = firstSeg.normalX * secondSeg.normalY - secondSeg.normalX * firstSeg.normalY
  if det == 0:
    return false
  var numX = firstSeg.lineOffset * secondSeg.normalY - secondSeg.lineOffset * firstSeg.normalY
  var numY = firstSeg.normalX * secondSeg.lineOffset - secondSeg.normalX * firstSeg.lineOffset
  if det < 0:
    det = -det
    numX = -numX
    numY = -numY
  let firstParam = firstSeg.dirX * numX + firstSeg.dirY * numY
  if firstParam < firstSeg.paramLow * det or firstParam > firstSeg.paramHigh * det:
    return false
  let secondParam = secondSeg.dirX * numX + secondSeg.dirY * numY
  if secondParam < secondSeg.paramLow * det or secondParam > secondSeg.paramHigh * det:
    return false
  result = true

proc linesConcurrent(firstSeg, secondSeg, thirdSeg: TrenchSegment): bool {.inline.} =
  let det = firstSeg.normalX * secondSeg.normalY - secondSeg.normalX * firstSeg.normalY
  let numX = firstSeg.lineOffset * secondSeg.normalY - secondSeg.lineOffset * firstSeg.normalY
  let numY = firstSeg.normalX * secondSeg.lineOffset - secondSeg.normalX * firstSeg.lineOffset
  result = thirdSeg.normalX * numX + thirdSeg.normalY * numY == thirdSeg.lineOffset * det

proc solve() =
  loadAllInput()
  let trenchCount = int(readNextInt())
  var rawSegments = newSeq[TrenchSegment](trenchCount)
  var rawCount = 0
  for index in 0 ..< trenchCount:
    let startX = readNextInt()
    let startY = readNextInt()
    let endX = readNextInt()
    let endY = readNextInt()
    let deltaX = endX - startX
    let deltaY = endY - startY
    if deltaX == 0 and deltaY == 0:
      continue
    let stepGcd = computeGcd(deltaX, deltaY)
    var unitX = deltaX div stepGcd
    var unitY = deltaY div stepGcd
    if unitX < 0 or (unitX == 0 and unitY < 0):
      unitX = -unitX
      unitY = -unitY
    let normX = -unitY
    let normY = unitX
    let offset = normX * startX + normY * startY
    let startParam = unitX * startX + unitY * startY
    let endParam = unitX * endX + unitY * endY
    var lowParam = startParam
    var highParam = endParam
    if lowParam > highParam:
      lowParam = endParam
      highParam = startParam
    rawSegments[rawCount] = TrenchSegment(
      normalX: normX,
      normalY: normY,
      lineOffset: offset,
      dirX: unitX,
      dirY: unitY,
      paramLow: lowParam,
      paramHigh: highParam
    )
    inc rawCount

  if rawCount < 3:
    writeIntLine(0)
    flushOutput()
    return

  sortSegments(rawSegments, rawCount)

  var mergedSegments = newSeq[TrenchSegment](rawCount)
  var mergedCount = 0
  for index in 0 ..< rawCount:
    let candidate = rawSegments[index]
    if mergedCount > 0 and
       mergedSegments[mergedCount - 1].normalX == candidate.normalX and
       mergedSegments[mergedCount - 1].normalY == candidate.normalY and
       mergedSegments[mergedCount - 1].lineOffset == candidate.lineOffset and
       candidate.paramLow <= mergedSegments[mergedCount - 1].paramHigh:
      if candidate.paramHigh > mergedSegments[mergedCount - 1].paramHigh:
        mergedSegments[mergedCount - 1].paramHigh = candidate.paramHigh
    else:
      mergedSegments[mergedCount] = candidate
      inc mergedCount

  if mergedCount < 3:
    writeIntLine(0)
    flushOutput()
    return

  var crossMatrix = newSeq[bool](mergedCount * mergedCount)
  for firstIdx in 0 ..< mergedCount:
    for secondIdx in (firstIdx + 1) ..< mergedCount:
      if segmentsCross(mergedSegments[firstIdx], mergedSegments[secondIdx]):
        crossMatrix[firstIdx * mergedCount + secondIdx] = true

  var triangleCount: int64 = 0
  for firstIdx in 0 ..< mergedCount:
    for secondIdx in (firstIdx + 1) ..< mergedCount:
      if not crossMatrix[firstIdx * mergedCount + secondIdx]:
        continue
      for thirdIdx in (secondIdx + 1) ..< mergedCount:
        if crossMatrix[firstIdx * mergedCount + thirdIdx] and crossMatrix[secondIdx * mergedCount + thirdIdx]:
          if not linesConcurrent(mergedSegments[firstIdx], mergedSegments[secondIdx], mergedSegments[thirdIdx]):
            inc triangleCount

  writeIntLine(triangleCount)
  flushOutput()

solve()
