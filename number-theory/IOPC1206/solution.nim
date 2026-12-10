{.push checks: off.}
{.passC: "-O3".}

import math

const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - 48)
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc powerLimited(baseValue: int64, exponentCount: int, limitValue: int64): int64 =
  result = 1
  for exponentIndex in 1 .. exponentCount:
    result = result * baseValue
    if result > limitValue:
      return result

proc integerRoot(targetValue: int64, exponentCount: int): int64 =
  if exponentCount == 1:
    return targetValue
  var rootValue = int64(sqrt(float64(targetValue)))
  if exponentCount > 2:
    rootValue = int64(pow(float64(targetValue), 1.0 / float64(exponentCount)))
  while powerLimited(rootValue + 1, exponentCount, targetValue) <= targetValue:
    rootValue += 1
  while rootValue > 1 and powerLimited(rootValue, exponentCount, targetValue) > targetValue:
    rootValue -= 1
  return rootValue

proc fairnessPrefix(limitValue: int64): int64 =
  if limitValue < 2:
    return 0
  var exponentCount = 1
  while true:
    var multiplier = 1'i64
    var foundMultiplier = false
    while true:
      let nextBase = multiplier + 1
      let quotient = limitValue div multiplier
      if powerLimited(nextBase, exponentCount, quotient) > quotient:
        break
      let maximumBase = integerRoot(quotient, exponentCount)
      if maximumBase > multiplier:
        result += maximumBase - multiplier
        foundMultiplier = true
      multiplier += 1
    if exponentCount > 1 and not foundMultiplier:
      break
    exponentCount += 1

let caseCount = nextInt(inputData, scanPos)
var cachedLimits: array[64, int64]
var cachedValues: array[64, int64]
var cachedCount = 0
for caseIndex in 0 .. int(caseCount) - 1:
  let rangeStart = nextInt(inputData, scanPos)
  let rangeEnd = nextInt(inputData, scanPos)
  var upperValue = 0'i64
  var lowerValue = 0'i64
  var upperFound = false
  var lowerFound = false
  for cacheIndex in 0 .. cachedCount - 1:
    if cachedLimits[cacheIndex] == rangeEnd:
      upperValue = cachedValues[cacheIndex]
      upperFound = true
    if cachedLimits[cacheIndex] == rangeStart - 1:
      lowerValue = cachedValues[cacheIndex]
      lowerFound = true
  if not upperFound:
    upperValue = fairnessPrefix(rangeEnd)
    cachedLimits[cachedCount] = rangeEnd
    cachedValues[cachedCount] = upperValue
    cachedCount += 1
  if not lowerFound:
    lowerValue = fairnessPrefix(rangeStart - 1)
    cachedLimits[cachedCount] = rangeStart - 1
    cachedValues[cachedCount] = lowerValue
    cachedCount += 1
  let answer = upperValue - lowerValue
  appendOutput($answer)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
