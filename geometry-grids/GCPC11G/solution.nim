{.push checks: off.}
{.passC: "-O3".}
import math, strutils, algorithm

const flushBlockBytes = 1 shl 18
const zeroDigitCode = 48
const twoPi = 2.0 * PI
const minAngleSpan = 1e-15
const maxCircles = 25

proc skipWhitespace(inputData: string, scanPos: var int) {.inline.} =
  while scanPos < inputData.len and ord(inputData[scanPos]) <= 32:
    inc scanPos

proc nextInt(inputData: string, scanPos: var int): int {.inline.} =
  skipWhitespace(inputData, scanPos)
  var isNegative = false
  if scanPos < inputData.len:
    if inputData[scanPos] == '-':
      isNegative = true
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var value = 0
  while scanPos < inputData.len:
    let digitValue = ord(inputData[scanPos]) - zeroDigitCode
    if digitValue < 0 or digitValue > 9:
      break
    value = value * 10 + digitValue
    inc scanPos
  if isNegative:
    return -value
  return value

proc wrapAngle(angle: float): float {.inline.} =
  var wrapped = angle
  while wrapped < 0.0:
    wrapped += twoPi
  while wrapped >= twoPi:
    wrapped -= twoPi
  return wrapped

proc solveCase(
  circleCount: int,
  centerX: array[maxCircles, int],
  centerY: array[maxCircles, int],
  radius: array[maxCircles, int],
  keptX: var array[maxCircles, int],
  keptY: var array[maxCircles, int],
  keptRadius: var array[maxCircles, int],
  tangentAngles: var seq[float]
): float =
  var keptCount = 0
  for circleIndex in 0 ..< circleCount:
    var isContained = false
    for otherIndex in 0 ..< circleCount:
      if circleIndex == otherIndex:
        continue
      if radius[otherIndex] >= radius[circleIndex]:
        let diffX = centerX[circleIndex] - centerX[otherIndex]
        let diffY = centerY[circleIndex] - centerY[otherIndex]
        let radDiff = radius[otherIndex] - radius[circleIndex]
        if diffX * diffX + diffY * diffY <= radDiff * radDiff:
          if radius[otherIndex] > radius[circleIndex] or otherIndex < circleIndex:
            isContained = true
            break
    if not isContained:
      keptX[keptCount] = centerX[circleIndex]
      keptY[keptCount] = centerY[circleIndex]
      keptRadius[keptCount] = radius[circleIndex]
      inc keptCount
  if keptCount == 0:
    return 0.0
  if keptCount == 1:
    return twoPi * float(keptRadius[0])
  tangentAngles.setLen(0)
  for firstIndex in 0 ..< keptCount:
    for secondIndex in firstIndex + 1 ..< keptCount:
      let deltaX = float(keptX[secondIndex] - keptX[firstIndex])
      let deltaY = float(keptY[secondIndex] - keptY[firstIndex])
      let centerDist = sqrt(deltaX * deltaX + deltaY * deltaY)
      let radiusDiff = float(keptRadius[firstIndex] - keptRadius[secondIndex])
      if centerDist > abs(radiusDiff):
        let baseAngle = arctan2(deltaY, deltaX)
        var cosRatio = radiusDiff / centerDist
        if cosRatio > 1.0:
          cosRatio = 1.0
        elif cosRatio < -1.0:
          cosRatio = -1.0
        let spreadAngle = arccos(cosRatio)
        tangentAngles.add(wrapAngle(baseAngle - spreadAngle))
        tangentAngles.add(wrapAngle(baseAngle + spreadAngle))
  if tangentAngles.len == 0:
    var maxRadius = keptRadius[0]
    for circleIndex in 1 ..< keptCount:
      if keptRadius[circleIndex] > maxRadius:
        maxRadius = keptRadius[circleIndex]
    return twoPi * float(maxRadius)
  tangentAngles.sort(system.cmp[float])
  var perimeter = 0.0
  let angleCount = tangentAngles.len
  for angleIndex in 0 ..< angleCount:
    let startAngle = tangentAngles[angleIndex]
    var endAngle = tangentAngles[0] + twoPi
    if angleIndex + 1 < angleCount:
      endAngle = tangentAngles[angleIndex + 1]
    let span = endAngle - startAngle
    if span <= minAngleSpan:
      continue
    let midAngle = startAngle + 0.5 * span
    let cosMid = cos(midAngle)
    let sinMid = sin(midAngle)
    var bestSupport = -1e300
    var bestIndex = 0
    for circleIndex in 0 ..< keptCount:
      let supportValue = float(keptX[circleIndex]) * cosMid + float(keptY[circleIndex]) * sinMid + float(keptRadius[circleIndex])
      if supportValue > bestSupport:
        bestSupport = supportValue
        bestIndex = circleIndex
    let chordFactor = 2.0 * sin(0.5 * span)
    perimeter += float(keptX[bestIndex]) * (chordFactor * cosMid) + float(keptY[bestIndex]) * (chordFactor * sinMid) + float(keptRadius[bestIndex]) * span
  return perimeter

proc main() =
  var inputData = newStringOfCap(1 shl 16)
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add(inputLine)
    inputData.add('\n')
  var scanPos = 0
  skipWhitespace(inputData, scanPos)
  if scanPos >= inputData.len:
    return
  let caseCount = nextInt(inputData, scanPos)
  var centerX: array[maxCircles, int]
  var centerY: array[maxCircles, int]
  var radius: array[maxCircles, int]
  var keptX: array[maxCircles, int]
  var keptY: array[maxCircles, int]
  var keptRadius: array[maxCircles, int]
  var tangentAngles = newSeqOfCap[float](maxCircles * (maxCircles - 1))
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< caseCount:
    let circleCount = nextInt(inputData, scanPos)
    for circleIndex in 0 ..< circleCount:
      centerX[circleIndex] = nextInt(inputData, scanPos)
      centerY[circleIndex] = nextInt(inputData, scanPos)
      radius[circleIndex] = nextInt(inputData, scanPos)
    let perimeter = solveCase(
      circleCount,
      centerX,
      centerY,
      radius,
      keptX,
      keptY,
      keptRadius,
      tangentAngles
    )
    outputBuffer.add(formatFloat(perimeter, ffDecimal, 10))
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
