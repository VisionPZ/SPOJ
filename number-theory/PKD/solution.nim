{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc simplestDenominator(lowerNumerator, lowerDenominator: int64): int64 =
  var leftNumerator: int64 = 0
  var leftDenominator: int64 = 1
  var rightNumerator: int64 = 1
  var rightDenominator: int64 = 0
  let upperNumerator = lowerNumerator + 2
  while true:
    let middleNumerator = leftNumerator + rightNumerator
    let middleDenominator = leftDenominator + rightDenominator
    if middleNumerator * lowerDenominator < lowerNumerator * middleDenominator:
      let gapToLower = lowerNumerator * leftDenominator - leftNumerator * lowerDenominator
      let gapToRight = rightNumerator * lowerDenominator - lowerNumerator * rightDenominator
      var stepCount = (gapToLower - 1) div gapToRight
      if stepCount < 1:
        stepCount = 1
      leftNumerator += stepCount * rightNumerator
      leftDenominator += stepCount * rightDenominator
    elif middleNumerator * lowerDenominator >= upperNumerator * middleDenominator:
      let gapToUpper = rightNumerator * lowerDenominator - upperNumerator * rightDenominator
      let gapToLeft = upperNumerator * leftDenominator - leftNumerator * lowerDenominator
      var stepCount = gapToUpper div gapToLeft
      if stepCount < 1:
        stepCount = 1
      rightNumerator += stepCount * leftNumerator
      rightDenominator += stepCount * leftDenominator
    else:
      return middleDenominator

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var caseSerial = 0
while scanPos < inputData.len:
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\r', '\n'}:
    inc scanPos
  if scanPos >= inputData.len:
    break
  var negativeValue = false
  if inputData[scanPos] == '-':
    negativeValue = true
    inc scanPos
  var integerPart: int64 = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    integerPart = integerPart * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  var fractionDigits: int64 = 0
  var fractionScale: int64 = 1
  if scanPos < inputData.len and inputData[scanPos] == '.':
    inc scanPos
    while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
      fractionDigits = fractionDigits * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
      fractionScale = fractionScale * 10
      inc scanPos
  if negativeValue:
    break
  let ratingValue = integerPart * fractionScale + fractionDigits
  let voters = simplestDenominator(2 * ratingValue - 1, 2 * fractionScale)
  inc caseSerial
  appendOutput("Case " & $caseSerial & ": " & $voters & "\n")

stdout.write outputBuffer
outputBuffer.setLen 0
