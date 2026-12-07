{.push checks: off.}
{.passC: "-O3".}

const digitZeroCode = 48
const outputBlockBytes = 1 shl 17

var inputCapacity = 1 shl 16
var inputBuffer = newSeq[char](inputCapacity)
var inputLength = 0

while true:
  if inputLength == inputCapacity:
    inputCapacity = inputCapacity * 2
    inputBuffer.setLen(inputCapacity)
  let readCount = stdin.readBuffer(addr inputBuffer[inputLength], inputCapacity - inputLength)
  if readCount <= 0:
    break
  inputLength += readCount

let inputPointer = cast[ptr UncheckedArray[char]](addr inputBuffer[0])
var scanPos = 0

proc nextValue(position: var int): int64 =
  while position < inputLength and (inputPointer[position] < '0' or inputPointer[position] > '9'):
    position += 1
  var value = 0.int64
  while position < inputLength and inputPointer[position] >= '0' and inputPointer[position] <= '9':
    value = value * 10 + int64(int(inputPointer[position]) - digitZeroCode)
    position += 1
  value

var powersOfTen: array[12, int64]
powersOfTen[0] = 1
for exponent in 1..11:
  powersOfTen[exponent] = powersOfTen[exponent - 1] * 10

proc countThrough(limit: int64): array[10, int64] =
  for digit in 0..9:
    result[digit] = 0
  if limit < 1:
    return
  var boundDigits: array[12, int]
  var digitCount = 0
  var remaining = limit
  while remaining > 0:
    boundDigits[digitCount] = int(remaining mod 10)
    digitCount += 1
    remaining = remaining div 10
  for length in 1..<digitCount:
    for digit in 1..9:
      result[digit] += powersOfTen[length - 1]
    if length >= 2:
      for digit in 0..9:
        result[digit] += int64(length - 1) * 9 * powersOfTen[length - 2]
  for position in 0..<digitCount:
    let remainingPositions = digitCount - position - 1
    let currentDigit = boundDigits[digitCount - 1 - position]
    let smallestDigit = if position == 0: 1 else: 0
    for smallerDigit in smallestDigit..<currentDigit:
      result[smallerDigit] += powersOfTen[remainingPositions]
      if remainingPositions >= 1:
        for digit in 0..9:
          result[digit] += int64(remainingPositions) * powersOfTen[remainingPositions - 1]
    let suffixValue = limit mod powersOfTen[remainingPositions]
    result[currentDigit] += suffixValue + 1

var outputBuffer: array[outputBlockBytes, char]
var outputLength = 0

proc flushOutput() =
  if outputLength > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLength)
    outputLength = 0

proc appendByte(character: char) =
  if outputLength == outputBlockBytes:
    flushOutput()
  outputBuffer[outputLength] = character
  outputLength += 1

proc appendNumber(value: int64) =
  if value == 0:
    appendByte('0')
    return
  var digitBuffer: array[24, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    digitBuffer[digitCount] = char(digitZeroCode + int(remaining mod 10))
    digitCount += 1
    remaining = remaining div 10
  while digitCount > 0:
    digitCount -= 1
    appendByte(digitBuffer[digitCount])

while true:
  let lowerBound = nextValue(scanPos)
  if scanPos >= inputLength:
    break
  let upperBound = nextValue(scanPos)
  if lowerBound == 0 and upperBound == 0:
    break
  var firstEndpoint = lowerBound
  var secondEndpoint = upperBound
  if firstEndpoint > secondEndpoint:
    let swapValue = firstEndpoint
    firstEndpoint = secondEndpoint
    secondEndpoint = swapValue
  let beforeFirst = countThrough(firstEndpoint - 1)
  let throughSecond = countThrough(secondEndpoint)
  for digit in 0..9:
    if digit > 0:
      appendByte(' ')
    appendNumber(throughSecond[digit] - beforeFirst[digit])
  appendByte('\n')

flushOutput()
