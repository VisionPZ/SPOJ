{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc computeGcd(firstVal, secondVal: int64): int64 =
  var leftVal = firstVal
  var rightVal = secondVal
  while rightVal != 0:
    let remainder = leftVal mod rightVal
    leftVal = rightVal
    rightVal = remainder
  result = leftVal

proc evaluateBest(
  capacity, stepSize, stepValue, fillSize, fillValue, maxCount: int64
): int64 =
  var fillCount = capacity div fillSize
  var fillRem = capacity - fillCount * fillSize
  let quotientStep = stepSize div fillSize
  let remStep = stepSize - quotientStep * fillSize
  let totalStepValue = stepValue - quotientStep * fillValue
  var currentValue = fillCount * fillValue
  var bestValue = currentValue
  var remainingSteps = maxCount
  while remainingSteps > 0:
    fillRem -= remStep
    currentValue += totalStepValue
    if fillRem < 0:
      fillRem += fillSize
      currentValue -= fillValue
    if currentValue > bestValue:
      bestValue = currentValue
    dec remainingSteps
  result = bestValue

proc solveCase(
  capacity, emeraldSize, emeraldValue, sapphireSize, sapphireValue: int64
): int64 =
  let commonDiv = computeGcd(emeraldSize, sapphireSize)
  let reducedEmeraldSize = emeraldSize div commonDiv
  let reducedSapphireSize = sapphireSize div commonDiv
  let emeraldCross = emeraldValue * sapphireSize
  let sapphireCross = sapphireValue * emeraldSize

  var maxSapphireSteps = capacity div sapphireSize
  if emeraldCross >= sapphireCross and reducedEmeraldSize - 1 < maxSapphireSteps:
    maxSapphireSteps = reducedEmeraldSize - 1

  var maxEmeraldSteps = capacity div emeraldSize
  if sapphireCross >= emeraldCross and reducedSapphireSize - 1 < maxEmeraldSteps:
    maxEmeraldSteps = reducedSapphireSize - 1

  if maxSapphireSteps <= maxEmeraldSteps:
    result = evaluateBest(
      capacity, sapphireSize, sapphireValue, emeraldSize, emeraldValue, maxSapphireSteps
    )
  else:
    result = evaluateBest(
      capacity, emeraldSize, emeraldValue, sapphireSize, sapphireValue, maxEmeraldSteps
    )

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt64(inputData, scanPos)
var outputBuffer = ""
var caseIndex: int64 = 1
while caseIndex <= caseCount:
  let capacity = nextInt64(inputData, scanPos)
  let emeraldSize = nextInt64(inputData, scanPos)
  let emeraldValue = nextInt64(inputData, scanPos)
  let sapphireSize = nextInt64(inputData, scanPos)
  let sapphireValue = nextInt64(inputData, scanPos)
  let bestValue = solveCase(
    capacity, emeraldSize, emeraldValue, sapphireSize, sapphireValue
  )
  outputBuffer.add "Case #"
  outputBuffer.add $caseIndex
  outputBuffer.add ": "
  outputBuffer.add $bestValue
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  inc caseIndex

if outputBuffer.len > 0:
  stdout.write outputBuffer
