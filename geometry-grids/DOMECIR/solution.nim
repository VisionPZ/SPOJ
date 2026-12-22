{.push checks: off.}
{.passC: "-O3".}
import algorithm, math, strutils

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  coordScaleFactor = 100.0
  coordScaleSteps = 100
  initialBufferCap = 1 shl 18

type
  PointKey = object
    distSq: int64
    heightScaled: int64

  HullPoint = object
    distSq: int64
    heightScaled: int64
    distVal: float64

proc readInt(data: string, scanPos: var int): int =
  let dataLen = data.len
  while scanPos < dataLen and int(data[scanPos]) <= 32:
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digitCode = int(data[scanPos])
    if digitCode < firstDigitValue or digitCode > lastDigitValue:
      break
    value = value * 10 + (digitCode - firstDigitValue)
    inc scanPos
  result = value

proc readScaledCoord(data: string, scanPos: var int): int64 =
  let dataLen = data.len
  while scanPos < dataLen and int(data[scanPos]) <= 32:
    inc scanPos
  var isNegative = false
  if scanPos < dataLen:
    if data[scanPos] == '-':
      isNegative = true
      inc scanPos
    elif data[scanPos] == '+':
      inc scanPos
  var value: int64 = 0
  while scanPos < dataLen:
    let digitCode = int(data[scanPos])
    if digitCode < firstDigitValue or digitCode > lastDigitValue:
      break
    value = value * 10 + int64(digitCode - firstDigitValue)
    inc scanPos
  var scaleLeft = coordScaleSteps
  if scanPos < dataLen and data[scanPos] == '.':
    inc scanPos
    while scanPos < dataLen:
      let digitCode = int(data[scanPos])
      if digitCode < firstDigitValue or digitCode > lastDigitValue:
        break
      if scaleLeft > 1:
        value = value * 10 + int64(digitCode - firstDigitValue)
        scaleLeft = scaleLeft div 10
      inc scanPos
  while scaleLeft > 1:
    value = value * 10
    scaleLeft = scaleLeft div 10
  if isNegative:
    result = -value
  else:
    result = value

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc comparePointsDesc(leftPt, rightPt: PointKey): int =
  if leftPt.distSq != rightPt.distSq:
    if leftPt.distSq > rightPt.distSq: -1 else: 1
  elif leftPt.heightScaled != rightPt.heightScaled:
    if leftPt.heightScaled > rightPt.heightScaled: -1 else: 1
  else:
    0

proc computeEdgeSlope(leftPt, rightPt: HullPoint): float64 =
  let heightDiff = float64(leftPt.heightScaled - rightPt.heightScaled)
  let distSum = rightPt.distVal + leftPt.distVal
  let distSqDiff = float64(rightPt.distSq - leftPt.distSq)
  result = (heightDiff * distSum) / distSqDiff

proc solveDome() =
  var inputData = newStringOfCap(initialBufferCap)
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add ' '

  var scanPos = 0
  let pointCount = readInt(inputData, scanPos)
  var points = newSeq[PointKey](pointCount)
  for i in 0 ..< pointCount:
    let coordX = readScaledCoord(inputData, scanPos)
    let coordY = readScaledCoord(inputData, scanPos)
    let coordZ = readScaledCoord(inputData, scanPos)
    points[i] = PointKey(distSq: coordX * coordX + coordY * coordY, heightScaled: coordZ)

  points.sort(comparePointsDesc)

  var paretoDesc = newSeqOfCap[PointKey](pointCount)
  var maxHeightSeen: int64 = -1
  for i in 0 ..< pointCount:
    let candidate = points[i]
    if candidate.heightScaled > maxHeightSeen:
      maxHeightSeen = candidate.heightScaled
      paretoDesc.add candidate

  var hull = newSeqOfCap[HullPoint](paretoDesc.len)
  for i in countdown(paretoDesc.len - 1, 0):
    let key = paretoDesc[i]
    let currentPt = HullPoint(
      distSq: key.distSq,
      heightScaled: key.heightScaled,
      distVal: sqrt(float64(key.distSq))
    )
    while hull.len >= 2:
      let firstPt = hull[hull.len - 2]
      let midPt = hull[hull.len - 1]
      if computeEdgeSlope(firstPt, midPt) >= computeEdgeSlope(midPt, currentPt):
        hull.setLen(hull.len - 1)
      else:
        break
    hull.add currentPt

  let hullCount = hull.len
  var edgeSlopes = newSeq[float64](hullCount - 1)
  for i in 0 ..< hullCount - 1:
    edgeSlopes[i] = computeEdgeSlope(hull[i], hull[i + 1])

  var bestVolume = 1e300
  var bestHeight = 0.0
  var bestRadius = 0.0
  for i in 0 ..< hullCount:
    let vertexPt = hull[i]
    let heightVal = float64(vertexPt.heightScaled)
    var optimalSlope = 0.0
    if vertexPt.distSq == 0:
      optimalSlope = edgeSlopes[0]
    else:
      optimalSlope = (2.0 * heightVal) / vertexPt.distVal
      if i > 0 and optimalSlope < edgeSlopes[i - 1]:
        optimalSlope = edgeSlopes[i - 1]
      if i < hullCount - 1 and optimalSlope > edgeSlopes[i]:
        optimalSlope = edgeSlopes[i]
    let candHeight = heightVal + optimalSlope * vertexPt.distVal
    let candRadius = vertexPt.distVal + heightVal / optimalSlope
    let candVolume = candRadius * candRadius * candHeight
    if candVolume < bestVolume:
      bestVolume = candVolume
      bestHeight = candHeight / coordScaleFactor
      bestRadius = candRadius / coordScaleFactor

  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add formatFloat(bestHeight, ffDecimal, 3)
  outputBuffer.add ' '
  outputBuffer.add formatFloat(bestRadius, ffDecimal, 3)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)
  flushOutput(outputBuffer)

solveDome()
