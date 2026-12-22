{.push checks: off.}
{.passC: "-O3".}
import math

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxVertices = 1000
  angleTolerance = 0.001
  inversePi = 1.0 / PI
  maxFractionDigits = 15

proc readEntireInput(): string =
  result = newString(readChunkBytes)
  var bytesRead = 0
  while true:
    if bytesRead == result.len:
      result.setLen(result.len * 2)
    let chunkSize = stdin.readBuffer(addr result[bytesRead], result.len - bytesRead)
    if chunkSize <= 0:
      break
    bytesRead += chunkSize
  result.setLen(bytesRead)

proc skipWhitespace(inputData: string; scanPos: var int) {.inline.} =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos

proc applyExponent(baseValue: float64; exponentValue: int): float64 {.inline.} =
  if exponentValue == 0:
    return baseValue
  var powerBase = 10.0
  var remaining = exponentValue
  if remaining < 0:
    powerBase = 0.1
    remaining = -remaining
  var multiplier = 1.0
  while remaining > 0:
    if (remaining and 1) != 0:
      multiplier *= powerBase
    powerBase *= powerBase
    remaining = remaining shr 1
  baseValue * multiplier

proc parseCoordinate(inputData: string; scanPos: var int): float64 {.inline.} =
  skipWhitespace(inputData, scanPos)
  var isNegative = false
  if scanPos < inputData.len:
    if inputData[scanPos] == '-':
      isNegative = true
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var wholePart = 0.0
  while scanPos < inputData.len:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    wholePart = wholePart * 10.0 + float64(int(ch) - firstDigitValue)
    inc scanPos
  var fracNumerator = 0.0
  var fracDenominator = 1.0
  if scanPos < inputData.len and inputData[scanPos] == '.':
    inc scanPos
    var fracDigits = 0
    while scanPos < inputData.len:
      let ch = inputData[scanPos]
      if ch < '0' or ch > '9':
        break
      if fracDigits < maxFractionDigits:
        fracNumerator = fracNumerator * 10.0 + float64(int(ch) - firstDigitValue)
        fracDenominator *= 10.0
        inc fracDigits
      inc scanPos
  var parsedValue = wholePart + fracNumerator / fracDenominator
  if scanPos < inputData.len and (inputData[scanPos] == 'e' or inputData[scanPos] == 'E'):
    inc scanPos
    var expNegative = false
    if scanPos < inputData.len:
      if inputData[scanPos] == '-':
        expNegative = true
        inc scanPos
      elif inputData[scanPos] == '+':
        inc scanPos
    var exponentValue = 0
    while scanPos < inputData.len:
      let ch = inputData[scanPos]
      if ch < '0' or ch > '9':
        break
      exponentValue = exponentValue * 10 + (int(ch) - firstDigitValue)
      inc scanPos
    if expNegative:
      exponentValue = -exponentValue
    parsedValue = applyExponent(parsedValue, exponentValue)
  if isNegative: -parsedValue else: parsedValue

proc vertexAngle(firstX, firstY, cornerX, cornerY, secondX, secondY: float64): float64 {.inline.} =
  let legOneX = firstX - cornerX
  let legOneY = firstY - cornerY
  let legTwoX = secondX - cornerX
  let legTwoY = secondY - cornerY
  let crossMagnitude = abs(legOneX * legTwoY - legOneY * legTwoX)
  let dotProduct = legOneX * legTwoX + legOneY * legTwoY
  arctan2(crossMagnitude, dotProduct)

proc isMultipleOfStep(scaledValue: float64): bool {.inline.} =
  let nearestStep = floor(scaledValue + 0.5)
  nearestStep >= 1.0 and abs(scaledValue - nearestStep) < angleTolerance

proc minimumVertexCount(ratioOne, ratioTwo, ratioThree: float64): int {.inline.} =
  for candidateSides in 3..<maxVertices:
    let sideScale = float64(candidateSides)
    if isMultipleOfStep(sideScale * ratioOne) and
       isMultipleOfStep(sideScale * ratioTwo) and
       isMultipleOfStep(sideScale * ratioThree):
      return candidateSides
  return maxVertices

proc main() =
  let inputData = readEntireInput()
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  while true:
    skipWhitespace(inputData, scanPos)
    if scanPos >= inputData.len or inputData[scanPos] == 'E':
      break
    let pointOneX = parseCoordinate(inputData, scanPos)
    let pointOneY = parseCoordinate(inputData, scanPos)
    let pointTwoX = parseCoordinate(inputData, scanPos)
    let pointTwoY = parseCoordinate(inputData, scanPos)
    let pointThreeX = parseCoordinate(inputData, scanPos)
    let pointThreeY = parseCoordinate(inputData, scanPos)
    let ratioOne = vertexAngle(pointTwoX, pointTwoY, pointOneX, pointOneY, pointThreeX, pointThreeY) * inversePi
    let ratioTwo = vertexAngle(pointOneX, pointOneY, pointTwoX, pointTwoY, pointThreeX, pointThreeY) * inversePi
    let ratioThree = vertexAngle(pointOneX, pointOneY, pointThreeX, pointThreeY, pointTwoX, pointTwoY) * inversePi
    let vertexCount = minimumVertexCount(ratioOne, ratioTwo, ratioThree)
    outputBuffer.add($vertexCount)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
