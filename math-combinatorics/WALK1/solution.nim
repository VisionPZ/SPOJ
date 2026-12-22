{.push checks: off.}
{.passC: "-O3".}

const
  routeModulus = 500000003'i64
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48

proc readNextInt(inputBuffer: string; scanPos: var int): int64 =
  let bufferLength = inputBuffer.len
  while scanPos < bufferLength and ord(inputBuffer[scanPos]) <= 32:
    inc scanPos
  var isNegative = false
  if scanPos < bufferLength and inputBuffer[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif scanPos < bufferLength and inputBuffer[scanPos] == '+':
    inc scanPos
  var parsedValue = 0'i64
  while scanPos < bufferLength:
    let digitCode = int(inputBuffer[scanPos]) - firstDigitValue
    if digitCode < 0 or digitCode > 9:
      break
    parsedValue = parsedValue * 10'i64 + int64(digitCode)
    inc scanPos
  if isNegative:
    return -parsedValue
  parsedValue

proc modPow(baseValue, exponentValue: int64): int64 =
  var
    acc = 1'i64
    factor = baseValue mod routeModulus
    remExp = exponentValue
  while remExp > 0'i64:
    if (remExp and 1'i64) != 0'i64:
      acc = (acc * factor) mod routeModulus
    factor = (factor * factor) mod routeModulus
    remExp = remExp shr 1
  acc

proc countWalks(stepCount, targetX, targetY: int64): int64 =
  let
    diagSum = targetX + targetY
    diagDiff = targetX - targetY
    absDiagSum = if diagSum < 0'i64: -diagSum else: diagSum
    absDiagDiff = if diagDiff < 0'i64: -diagDiff else: diagDiff
  if absDiagSum > stepCount or absDiagDiff > stepCount:
    return 0'i64
  if ((stepCount + absDiagSum) and 1'i64) != 0'i64:
    return 0'i64
  let
    plusSteps = (stepCount + diagSum) div 2'i64
    plusRest = stepCount - plusSteps
    minusSteps = (stepCount + diagDiff) div 2'i64
    minusRest = stepCount - minusSteps
  var
    factorialAcc = 1'i64
    factPlus = 1'i64
    factPlusRest = 1'i64
    factMinus = 1'i64
    factMinusRest = 1'i64
  for stepIndex in 1'i64 .. stepCount:
    factorialAcc = (factorialAcc * stepIndex) mod routeModulus
    if stepIndex == plusSteps:
      factPlus = factorialAcc
    if stepIndex == plusRest:
      factPlusRest = factorialAcc
    if stepIndex == minusSteps:
      factMinus = factorialAcc
    if stepIndex == minusRest:
      factMinusRest = factorialAcc
  let numerator = (factorialAcc * factorialAcc) mod routeModulus
  var denominator = (factPlus * factPlusRest) mod routeModulus
  denominator = (denominator * factMinus) mod routeModulus
  denominator = (denominator * factMinusRest) mod routeModulus
  (numerator * modPow(denominator, routeModulus - 2'i64)) mod routeModulus

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var
  inputBuffer = ""
  currentLine = ""
while readLine(stdin, currentLine):
  inputBuffer.add currentLine
  inputBuffer.add ' '

var
  scanPos = 0
  outputBuffer = newStringOfCap(64)
let
  stepCount = readNextInt(inputBuffer, scanPos)
  targetX = readNextInt(inputBuffer, scanPos)
  targetY = readNextInt(inputBuffer, scanPos)
  answer = countWalks(stepCount, targetX, targetY)

outputBuffer.add $answer
outputBuffer.add '\n'
if outputBuffer.len >= flushBlockBytes:
  flushBuffer(outputBuffer)
flushBuffer(outputBuffer)
