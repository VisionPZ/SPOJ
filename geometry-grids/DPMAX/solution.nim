{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const coordScale = 1000
const coordOffset = 100000000
const radixShift = 14
const radixBuckets = 1 shl radixShift
const radixMask = radixBuckets - 1
const readChunkBytes = 1 shl 18
const flushBlockBytes = 1 shl 18
const outputBufBytes = flushBlockBytes + 64
const roundHalf = 500'i64
const fracBase = 1000'i64

type
  Point = object
    x: int32
    y: int32

var inputData = newString(readChunkBytes)
var inputLength = 0
while true:
  if inputLength + readChunkBytes > inputData.len:
    inputData.setLen(inputData.len * 2)
  let bytesRead = stdin.readBuffer(addr inputData[inputLength], readChunkBytes)
  if bytesRead <= 0:
    break
  inputLength += bytesRead
inputData.setLen(inputLength)

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextCoord(data: string, pos: var int): int32 =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  var negative = false
  if pos < data.len:
    if data[pos] == '-':
      negative = true
      pos += 1
    elif data[pos] == '+':
      pos += 1
  var wholePart = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    wholePart = wholePart * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  var fracPart = 0
  if pos < data.len and data[pos] == '.':
    pos += 1
    var fracScale = 100
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      if fracScale > 0:
        fracPart += (int(data[pos]) - firstDigitValue) * fracScale
        fracScale = fracScale div 10
      pos += 1
  var scaled = wholePart * coordScale + fracPart
  if negative:
    scaled = -scaled
  return int32(scaled)

proc crossProduct(origin, middle: Point, targetX, targetY: int32): int64 {.inline.} =
  let firstDx = int64(middle.x) - int64(origin.x)
  let firstDy = int64(middle.y) - int64(origin.y)
  let secondDx = int64(targetX) - int64(origin.x)
  let secondDy = int64(targetY) - int64(origin.y)
  return firstDx * secondDy - firstDy * secondDx

proc bestDotOnHull(hull: openArray[Point], hullCount: int, queryX, queryY: int64): int64 {.inline.} =
  var leftIndex = 0
  var rightIndex = hullCount - 1
  while leftIndex < rightIndex:
    let midIndex = (leftIndex + rightIndex) shr 1
    let edgeDx = int64(hull[midIndex + 1].x) - int64(hull[midIndex].x)
    let edgeDy = int64(hull[midIndex + 1].y) - int64(hull[midIndex].y)
    if queryX * edgeDx + queryY * edgeDy > 0:
      leftIndex = midIndex + 1
    else:
      rightIndex = midIndex
  return queryX * int64(hull[leftIndex].x) + queryY * int64(hull[leftIndex].y)

var outputBuf: array[outputBufBytes, char]
var outputLen = 0
var digitBuf: array[24, char]

proc flushOutput() =
  if outputLen > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputLen)
    outputLen = 0

proc appendScaledDot(rawDot: int64) {.inline.} =
  let rounded = (rawDot + roundHalf) div fracBase
  var wholeValue = rounded div fracBase
  let fracValue = int(rounded mod fracBase)
  var digitCount = 0
  if wholeValue == 0:
    digitBuf[0] = '0'
    digitCount = 1
  else:
    while wholeValue > 0:
      digitBuf[digitCount] = char(firstDigitValue + int(wholeValue mod 10))
      wholeValue = wholeValue div 10
      digitCount += 1
  while digitCount > 0:
    digitCount -= 1
    outputBuf[outputLen] = digitBuf[digitCount]
    outputLen += 1
  outputBuf[outputLen] = '.'
  outputBuf[outputLen + 1] = char(firstDigitValue + (fracValue div 100))
  outputBuf[outputLen + 2] = char(firstDigitValue + ((fracValue div 10) mod 10))
  outputBuf[outputLen + 3] = char(firstDigitValue + (fracValue mod 10))
  outputBuf[outputLen + 4] = '\n'
  outputLen += 5
  if outputLen >= flushBlockBytes:
    flushOutput()

let pointCount = nextInt(inputData, scanPos)
var queries = newSeq[Point](pointCount)
var countLow: array[radixBuckets, int]
var countHigh: array[radixBuckets, int]
var minCoordX = int32(coordOffset)
var maxCoordX = int32(-coordOffset)

for i in 0..<pointCount:
  let coordX = nextCoord(inputData, scanPos)
  let coordY = nextCoord(inputData, scanPos)
  queries[i] = Point(x: coordX, y: coordY)
  if coordX < minCoordX:
    minCoordX = coordX
  if coordX > maxCoordX:
    maxCoordX = coordX
  let shiftedKey = uint32(int(coordX) + coordOffset)
  countLow[shiftedKey and uint32(radixMask)] += 1
  countHigh[shiftedKey shr radixShift] += 1

var runningLow = 0
var runningHigh = 0
for i in 0..<radixBuckets:
  let bucketLow = countLow[i]
  countLow[i] = runningLow
  runningLow += bucketLow
  let bucketHigh = countHigh[i]
  countHigh[i] = runningHigh
  runningHigh += bucketHigh

var scratch = newSeq[Point](pointCount)
for i in 0..<pointCount:
  let point = queries[i]
  let shiftedKey = uint32(int(point.x) + coordOffset)
  let destIndex = countLow[shiftedKey and uint32(radixMask)]
  countLow[shiftedKey and uint32(radixMask)] = destIndex + 1
  scratch[destIndex] = point

var sortedPoints = newSeq[Point](pointCount)
for i in 0..<pointCount:
  let point = scratch[i]
  let shiftedKey = uint32(int(point.x) + coordOffset)
  let destIndex = countHigh[shiftedKey shr radixShift]
  countHigh[shiftedKey shr radixShift] = destIndex + 1
  sortedPoints[destIndex] = point

var upperHull = newSeq[Point](pointCount)
var lowerHull = newSeq[Point](pointCount)
var upperCount = 0
var lowerCount = 0

var scanIndex = 0
while scanIndex < pointCount:
  let groupX = sortedPoints[scanIndex].x
  var groupMinY = sortedPoints[scanIndex].y
  var groupMaxY = groupMinY
  scanIndex += 1
  while scanIndex < pointCount and sortedPoints[scanIndex].x == groupX:
    let nextY = sortedPoints[scanIndex].y
    if nextY < groupMinY:
      groupMinY = nextY
    if nextY > groupMaxY:
      groupMaxY = nextY
    scanIndex += 1
  while upperCount >= 2 and crossProduct(upperHull[upperCount - 2], upperHull[upperCount - 1], groupX, groupMaxY) >= 0:
    upperCount -= 1
  upperHull[upperCount] = Point(x: groupX, y: groupMaxY)
  upperCount += 1
  while lowerCount >= 2 and crossProduct(lowerHull[lowerCount - 2], lowerHull[lowerCount - 1], groupX, groupMinY) <= 0:
    lowerCount -= 1
  lowerHull[lowerCount] = Point(x: groupX, y: groupMinY)
  lowerCount += 1

for i in 0..<pointCount:
  let queryX = int64(queries[i].x)
  let queryY = int64(queries[i].y)
  var bestDot: int64
  if queryY > 0:
    bestDot = bestDotOnHull(upperHull, upperCount, queryX, queryY)
  elif queryY < 0:
    bestDot = bestDotOnHull(lowerHull, lowerCount, queryX, queryY)
  elif queryX > 0:
    bestDot = queryX * int64(maxCoordX)
  elif queryX < 0:
    bestDot = queryX * int64(minCoordX)
  else:
    bestDot = 0
  appendScaledDot(bestDot)

flushOutput()
