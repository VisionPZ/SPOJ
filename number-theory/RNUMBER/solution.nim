{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const limbBase = 10000
const maxLimbs = 130
const printWidth = 3

type BigCount = object
  limbCount: int
  limbs: array[0 .. maxLimbs, int]

proc setSmall(target: var BigCount, value: int) =
  target.limbCount = 0
  target.limbs[0] = value

proc addNumbers(left: var BigCount, right: var BigCount, result: var BigCount) =
  var carry = 0
  var position = 0
  let lastPosition = if left.limbCount > right.limbCount: left.limbCount else: right.limbCount
  while position <= lastPosition or carry > 0:
    var total = carry
    if position <= left.limbCount: total += left.limbs[position]
    if position <= right.limbCount: total += right.limbs[position]
    result.limbs[position] = total mod limbBase
    carry = total div limbBase
    position += 1
  result.limbCount = position - 1
  while result.limbCount > 0 and result.limbs[result.limbCount] == 0: result.limbCount -= 1

proc subtractNumbers(left: var BigCount, right: var BigCount, result: var BigCount) =
  var borrow = 0
  var position = 0
  while position <= left.limbCount:
    var total = left.limbs[position] - borrow
    if position <= right.limbCount: total -= right.limbs[position]
    if total < 0:
      total += limbBase
      borrow = 1
    else:
      borrow = 0
    result.limbs[position] = total
    position += 1
  result.limbCount = left.limbCount
  while result.limbCount > 0 and result.limbs[result.limbCount] == 0: result.limbCount -= 1

proc halveNumber(source: var BigCount, result: var BigCount) =
  var carry = 0
  for position in countdown(source.limbCount, 0):
    let combined = carry * limbBase + source.limbs[position]
    result.limbs[position] = combined div 2
    carry = combined mod 2
  result.limbCount = source.limbCount
  while result.limbCount > 0 and result.limbs[result.limbCount] == 0: result.limbCount -= 1

proc compareNumbers(left: var BigCount, right: var BigCount): int =
  if left.limbCount > right.limbCount: return 1
  if left.limbCount < right.limbCount: return -1
  for position in countdown(left.limbCount, 0):
    if left.limbs[position] > right.limbs[position]: return 1
    if left.limbs[position] < right.limbs[position]: return -1
  return 0

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and data[pos] <= ' ': pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextBinaryDigit(data: string, pos: var int): int =
  while pos < data.len and data[pos] != '0' and data[pos] != '1' and data[pos] != '\n': pos += 1
  if pos >= data.len or data[pos] == '\n': return -1
  let value = int(data[pos]) - firstDigitValue
  pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendPadded(value: int) =
  var text = $value
  while text.len < printWidth: text = " " & text
  outputBuffer.add text

let datasetCount = nextInt(inputData, scanPos)
for datasetIndex in 0 ..< datasetCount:
  let maxValue = nextInt(inputData, scanPos)
  let sequenceLength = nextInt(inputData, scanPos)
  var bellman: array[0 .. 200, BigCount]
  for position in sequenceLength .. maxValue: setSmall(bellman[position], 1)
  for position in countdown(sequenceLength - 1, 1):
    setSmall(bellman[position], 0)
    var descending = maxValue - 1
    while descending >= position:
      addNumbers(bellman[descending], bellman[descending + 1], bellman[descending])
      descending -= 1
  var totalCount: BigCount
  setSmall(totalCount, 0)
  for position in 1 .. maxValue: addNumbers(totalCount, bellman[position], totalCount)
  var low: BigCount
  var high: BigCount
  setSmall(low, 1)
  setSmall(high, 0)
  addNumbers(high, totalCount, high)
  var one: BigCount
  setSmall(one, 1)
  while scanPos < inputData.len and inputData[scanPos] != '.': scanPos += 1
  scanPos += 1
  var bit = nextBinaryDigit(inputData, scanPos)
  while bit >= 0 and compareNumbers(low, high) != 0:
    if bit == 0:
      addNumbers(low, high, high)
      halveNumber(high, high)
    else:
      addNumbers(high, low, low)
      halveNumber(low, low)
      addNumbers(low, one, low)
    bit = nextBinaryDigit(inputData, scanPos)
  while scanPos < inputData.len and inputData[scanPos] != '\n': scanPos += 1
  if scanPos < inputData.len: scanPos += 1
  var number: BigCount
  setSmall(number, 0)
  addNumbers(number, low, number)
  var cumulative: BigCount
  var currentValue = 1
  for position in 1 .. sequenceLength:
    setSmall(cumulative, 0)
    dec currentValue
    while compareNumbers(number, cumulative) == 1:
      inc currentValue
      addNumbers(cumulative, bellman[currentValue], cumulative)
    if position mod 20 != 1: outputBuffer.add ' '
    appendPadded(currentValue)
    subtractNumbers(cumulative, bellman[currentValue], cumulative)
    subtractNumbers(number, cumulative, number)
    if position mod 20 == 0: appendOutput("\n")
    var rewrite = position
    while rewrite < maxValue:
      subtractNumbers(bellman[rewrite], bellman[rewrite + 1], bellman[rewrite])
      inc rewrite
  if sequenceLength mod 20 != 0: appendOutput("\n")
stdout.write outputBuffer
outputBuffer.setLen 0
