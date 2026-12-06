{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc readInt(data: string, pos: var int, value: var int64): bool =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  if pos >= data.len:
    return false
  var parsedValue = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    parsedValue = parsedValue * 10 + int64(int(data[pos]) - 48)
    pos += 1
  value = parsedValue
  return true

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc gcdValues(firstValue: int64, secondValue: int64): int64 =
  var leftValue = firstValue
  var rightValue = secondValue
  while rightValue != 0:
    let remainder = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainder
  return leftValue

proc divisibleCount(limit: int64, divisorA: int64, divisorB: int64,
                    commonMultiple: int64): int64 =
  return limit div divisorA + limit div divisorB - limit div commonMultiple

var caseCount: int64 = 0
discard readInt(inputData, scanPos, caseCount)
var divisorA: int64 = 1
var divisorB: int64 = 1
var targetIndex: int64 = 1
var nextValue: int64 = 0
for caseIndex in 0 .. caseCount - 1:
  if readInt(inputData, scanPos, nextValue):
    divisorA = nextValue
  if readInt(inputData, scanPos, nextValue):
    divisorB = nextValue
  if readInt(inputData, scanPos, nextValue):
    targetIndex = nextValue
  let commonMultiple = divisorA div gcdValues(divisorA, divisorB) * divisorB
  let smallerDivisor = if divisorA < divisorB: divisorA else: divisorB
  var lowValue: int64 = 0
  var highValue: int64 = targetIndex * smallerDivisor + 1
  while lowValue < highValue:
    let middleValue = lowValue + (highValue - lowValue) div 2
    if divisibleCount(middleValue, divisorA, divisorB, commonMultiple) >= targetIndex:
      highValue = middleValue
    else:
      lowValue = middleValue + 1
  appendOutput($lowValue)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
