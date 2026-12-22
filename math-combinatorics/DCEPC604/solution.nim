{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  modulusValue = 1_000_000_000'i64
  smallLimit = 10
  fiveDivisor = 5
  tenDivisor = 10
  cycleLength = 25
  baseFour = 4'i64
  maxMultiplier = 5
  baseFunctionValues = [
    1'i64, 1'i64, 1'i64, 3'i64, 3'i64,
    15'i64, 15'i64, 105'i64, 105'i64, 105'i64, 105'i64
  ]

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let totalLength = inputData.len
  while scanPos < totalLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= totalLength:
    return false
  var accumulated = 0
  while scanPos < totalLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    accumulated = accumulated * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  parsedValue = accumulated
  result = true

proc computeGcd(leftValue: int, rightValue: int): int =
  var currentLeft = leftValue
  var currentRight = rightValue
  while currentRight != 0:
    let remainder = currentLeft mod currentRight
    currentLeft = currentRight
    currentRight = remainder
  result = currentLeft

proc trailingZeroCount(inputNumber: int): int =
  var remaining = inputNumber
  var zeroCount = 0
  while remaining >= fiveDivisor:
    remaining = remaining div fiveDivisor
    zeroCount += remaining
  result = zeroCount

proc hasFactorFive(inputNumber: int): bool =
  if inputNumber <= smallLimit:
    return inputNumber >= fiveDivisor
  if hasFactorFive(inputNumber div fiveDivisor):
    return true
  result = hasFactorFive(inputNumber div tenDivisor)

proc computePowerFour(exponentValue: int): int64 =
  var powerResult = 1'i64
  for stepIndex in 1 .. exponentValue:
    powerResult *= baseFour
  result = powerResult

proc computeFunctionValue(inputNumber: int): int64 =
  if inputNumber <= smallLimit:
    return baseFunctionValues[inputNumber]
  let adjustedExponent = (trailingZeroCount(inputNumber) mod cycleLength) + 1
  let leftFactor = computeFunctionValue(inputNumber div fiveDivisor)
  let rightFactor = computeFunctionValue(inputNumber div tenDivisor)
  result = computePowerFour(adjustedExponent) * leftFactor * rightFactor

proc modularPower(baseValue: int64, exponentValue: int64): int64 =
  var currentResult = 1'i64
  var currentBase = baseValue mod modulusValue
  var remainingExponent = exponentValue
  while remainingExponent > 0:
    if (remainingExponent and 1'i64) == 1'i64:
      currentResult = (currentResult * currentBase) mod modulusValue
    currentBase = (currentBase * currentBase) mod modulusValue
    remainingExponent = remainingExponent shr 1
  result = currentResult

proc solveCase(inputNumber: int): int64 =
  if inputNumber > smallLimit and hasFactorFive(inputNumber):
    return 0'i64
  let factorValue = computeFunctionValue(inputNumber)
  var bestValue = -1'i64
  for leftMultiplier in 1 .. maxMultiplier:
    for rightMultiplier in 1 .. maxMultiplier:
      if computeGcd(leftMultiplier, rightMultiplier) == 1:
        let baseTerm = int64(leftMultiplier) * factorValue
        let exponentTerm = int64(rightMultiplier) * factorValue
        let candidate = modularPower(baseTerm, exponentTerm)
        if candidate > bestValue:
          bestValue = candidate
  result = bestValue

proc main() =
  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add '\n'
  var scanPos = 0
  var testCount = 0
  if not readNextInt(inputData, scanPos, testCount):
    return
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< testCount:
    var inputNumber = 0
    if not readNextInt(inputData, scanPos, inputNumber):
      break
    outputBuffer.add($solveCase(inputNumber))
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

main()
