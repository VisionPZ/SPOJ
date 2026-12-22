{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const bitCount = 30
const limbBase = 1_000_000_000'i64
const limbDigits = 9
const maxLimbs = 26

type BigInt = object
  limbCount: int
  limbs: array[maxLimbs, int64]

proc setSmall(value: var BigInt, smallValue: int64) =
  value.limbs[0] = smallValue
  value.limbCount = 1

proc multiplySmall(value: var BigInt, factor: int64) =
  if factor == 0:
    value.limbs[0] = 0
    value.limbCount = 1
    return
  var carry = 0'i64
  var index = 0
  while index < value.limbCount:
    let product = value.limbs[index] * factor + carry
    value.limbs[index] = product mod limbBase
    carry = product div limbBase
    index += 1
  while carry > 0:
    value.limbs[value.limbCount] = carry mod limbBase
    carry = carry div limbBase
    value.limbCount += 1
  while value.limbCount > 1 and value.limbs[value.limbCount - 1] == 0:
    value.limbCount -= 1

proc multiplyAndAdd(value: var BigInt, factor: int64, term: BigInt) =
  var carry = 0'i64
  let limit = if term.limbCount > value.limbCount: term.limbCount else: value.limbCount
  var index = 0
  while index < limit or carry > 0:
    let leftLimb = if index < value.limbCount: value.limbs[index] else: 0'i64
    let rightLimb = if index < term.limbCount: term.limbs[index] else: 0'i64
    let combined = leftLimb * factor + rightLimb + carry
    value.limbs[index] = combined mod limbBase
    carry = combined div limbBase
    index += 1
  value.limbCount = if index > 0: index else: 1
  while value.limbCount > 1 and value.limbs[value.limbCount - 1] == 0:
    value.limbCount -= 1

proc addShifted(total: var BigInt, value: BigInt, weight: int64) =
  if value.limbCount == 1 and value.limbs[0] == 0:
    return
  var carry = 0'i64
  let limit = if value.limbCount > total.limbCount: value.limbCount else: total.limbCount
  var index = 0
  while index < limit or carry > 0:
    let currentLimb = if index < total.limbCount: total.limbs[index] else: 0'i64
    let addedLimb = if index < value.limbCount: value.limbs[index] else: 0'i64
    let combined = currentLimb + addedLimb * weight + carry
    total.limbs[index] = combined mod limbBase
    carry = combined div limbBase
    index += 1
  total.limbCount = if index > 0: index else: 1
  while total.limbCount > 1 and total.limbs[total.limbCount - 1] == 0:
    total.limbCount -= 1

proc toDecimalString(value: BigInt): string =
  result = $value.limbs[value.limbCount - 1]
  var index = value.limbCount - 2
  while index >= 0:
    let chunk = $value.limbs[index]
    var padCount = limbDigits - chunk.len
    while padCount > 0:
      result.add '0'
      padCount -= 1
    result.add chunk
    index -= 1

proc roundToTwoDecimals(total: BigInt, itemCount: int): string =
  let rawDigits = toDecimalString(total)
  if itemCount <= 1:
    result = rawDigits
    result.add ".00"
    return
  let shiftDigits = 2 * (itemCount - 1)
  var paddedDigits = ""
  var leadingZeros = shiftDigits + 1 - rawDigits.len
  while leadingZeros > 0:
    paddedDigits.add '0'
    leadingZeros -= 1
  paddedDigits.add rawDigits
  let dropDigits = shiftDigits - 2
  let keptLength = paddedDigits.len - dropDigits
  var keptDigits = newString(keptLength)
  for i in 0..<keptLength:
    keptDigits[i] = paddedDigits[i]
  if dropDigits > 0:
    let firstDropped = int(paddedDigits[keptLength]) - firstDigitValue
    var hasNonZeroTail = false
    var tailIndex = keptLength + 1
    while tailIndex < paddedDigits.len:
      if paddedDigits[tailIndex] != '0':
        hasNonZeroTail = true
        break
      tailIndex += 1
    let lastKept = int(keptDigits[keptLength - 1]) - firstDigitValue
    let shouldRoundUp = firstDropped > 5 or
      (firstDropped == 5 and (hasNonZeroTail or (lastKept and 1) == 1))
    if shouldRoundUp:
      var carry = 1
      var pos = keptLength - 1
      while pos >= 0 and carry > 0:
        let digit = int(keptDigits[pos]) - firstDigitValue + carry
        if digit >= 10:
          keptDigits[pos] = char(digit - 10 + firstDigitValue)
          carry = 1
        else:
          keptDigits[pos] = char(digit + firstDigitValue)
          carry = 0
        pos -= 1
      if carry > 0:
        var extended = "1"
        extended.add keptDigits
        keptDigits = extended
  let dotPos = keptDigits.len - 2
  result = newString(keptDigits.len + 1)
  for i in 0..<dotPos:
    result[i] = keptDigits[i]
  result[dotPos] = '.'
  result[dotPos + 1] = keptDigits[dotPos]
  result[dotPos + 2] = keptDigits[dotPos + 1]

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextProbabilityHundredths(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '.':
    pos += 1
  var wholePart = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    wholePart = wholePart * 10 + int64(ord(data[pos]) - firstDigitValue)
    pos += 1
  var fracPart = 0'i64
  var fracDigits = 0
  if pos < data.len and data[pos] == '.':
    pos += 1
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      if fracDigits < 2:
        fracPart = fracPart * 10 + int64(ord(data[pos]) - firstDigitValue)
        fracDigits += 1
      pos += 1
  while fracDigits < 2:
    fracPart = fracPart * 10
    fracDigits += 1
  return wholePart * 100 + fracPart

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(ord(data[pos]) - firstDigitValue)
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let dropHundredths = nextProbabilityHundredths(inputData, scanPos)
let keepHundredths = 100'i64 - dropHundredths
let itemCount = int(nextInt(inputData, scanPos))

var bitNumerators: array[bitCount, BigInt]
var denominator: BigInt
var scaledDenominator: BigInt
denominator.setSmall(1'i64)

let firstValue = nextInt(inputData, scanPos)
for bitIndex in 0..<bitCount:
  bitNumerators[bitIndex].setSmall((firstValue shr bitIndex) and 1'i64)

for stepIndex in 1..<itemCount:
  let currentValue = nextInt(inputData, scanPos)
  scaledDenominator = denominator
  scaledDenominator.multiplySmall(keepHundredths)
  for bitIndex in 0..<bitCount:
    let bitValue = (currentValue shr bitIndex) and 1'i64
    if bitValue == 1'i64:
      bitNumerators[bitIndex].multiplyAndAdd(dropHundredths, scaledDenominator)
    else:
      bitNumerators[bitIndex].multiplySmall(keepHundredths)
  denominator.multiplySmall(100'i64)

var expectedNumerator: BigInt
expectedNumerator.setSmall(0'i64)
for bitIndex in 0..<bitCount:
  expectedNumerator.addShifted(bitNumerators[bitIndex], 1'i64 shl bitIndex)

appendOutput(roundToTwoDecimals(expectedNumerator, itemCount))
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
