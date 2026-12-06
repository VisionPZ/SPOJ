{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maxNumber = 10000
const limbBase = 1000000000'i64

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc tokenEnd(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  let startPos = pos
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    pos += 1
  var firstDigit = startPos
  while firstDigit < pos - 1 and data[firstDigit] == '0':
    firstDigit += 1
  return firstDigit

proc readDecimal(data: string, startPos, endPos: int, value: var seq[int32]) =
  value.setLen 0
  var endIndex = endPos
  while endIndex > startPos:
    let chunkStart = max(startPos, endIndex - 9)
    var chunk = 0
    for index in chunkStart .. endIndex - 1:
      chunk = chunk * 10 + int(data[index]) - 48
    value.add int32(chunk)
    endIndex = chunkStart

proc compareDecimal(left: seq[int32], right: seq[int32]): int =
  if left.len < right.len:
    return -1
  if left.len > right.len:
    return 1
  var index = left.len - 1
  while index >= 0:
    if left[index] < right[index]:
      return -1
    if left[index] > right[index]:
      return 1
    index -= 1
  return 0

proc decimalDigits(value: seq[int32]): int =
  let topLimb = int(value[value.len - 1])
  var topDigits = 1
  var threshold = 10
  while topDigits < 9 and topLimb >= threshold:
    topDigits += 1
    threshold *= 10
  return (value.len - 1) * 9 + topDigits

proc multiplyInPlace(value: var seq[int32], factor: int) =
  var carry = int64(0)
  for index in 0 .. value.len - 1:
    let product = int64(value[index]) * int64(factor) + carry
    value[index] = int32(product mod limbBase)
    carry = product div limbBase
  while carry > 0:
    value.add int32(carry mod limbBase)
    carry = carry div limbBase

proc divideInPlace(value: var seq[int32], divisor: int) =
  var remainder = int64(0)
  var index = value.len - 1
  while index >= 0:
    let current = remainder * limbBase + int64(value[index])
    value[index] = int32(current div int64(divisor))
    remainder = current mod int64(divisor)
    index -= 1
  while value.len > 1 and value[value.len - 1] == 0:
    value.setLen value.len - 1

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
var scanningPos = scanPos
var maximumQueryDigits = 0
for caseIndex in 0 .. caseCount - 1:
  let firstDigit = tokenEnd(inputData, scanningPos)
  let digitCount = max(1, scanningPos - firstDigit)
  if digitCount > maximumQueryDigits:
    maximumQueryDigits = digitCount

var smallestFactor = newSeq[int](maxNumber + 1)
for prime in 2 .. maxNumber:
  if smallestFactor[prime] == 0:
    var multiple = prime
    while multiple <= maxNumber:
      if smallestFactor[multiple] == 0:
        smallestFactor[multiple] = prime
      multiple += prime

var primeExponents = newSeq[int](maxNumber + 1)
var divisorCounts = newSeq[seq[int32]](maxNumber + 1)
var currentValue = newSeq[int32](0)
currentValue.add 1
var tableCount = 0
for factorialIndex in 1 .. maxNumber:
  var remaining = factorialIndex
  while remaining > 1:
    let prime = smallestFactor[remaining]
    var added = 0
    while remaining mod prime == 0:
      added += 1
      remaining = remaining div prime
    let oldExponent = primeExponents[prime]
    let newExponent = oldExponent + added
    multiplyInPlace(currentValue, newExponent + 1)
    if oldExponent > 0:
      divideInPlace(currentValue, oldExponent + 1)
    primeExponents[prime] = newExponent
  if decimalDigits(currentValue) > maximumQueryDigits:
    break
  tableCount = factorialIndex
  divisorCounts[factorialIndex] = currentValue

var query = newSeq[int32](0)
for caseIndex in 0 .. caseCount - 1:
  let firstDigit = tokenEnd(inputData, scanPos)
  readDecimal(inputData, firstDigit, scanPos, query)
  var answerIndex = 0
  if tableCount > 0:
    var low = 1
    var high = tableCount
    while low < high:
      let middle = (low + high) div 2
      if compareDecimal(divisorCounts[middle], query) < 0:
        low = middle + 1
      else:
        high = middle
    if compareDecimal(divisorCounts[low], query) == 0:
      answerIndex = low
  if answerIndex > 0:
    appendOutput($answerIndex)
  else:
    appendOutput("nai")
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
