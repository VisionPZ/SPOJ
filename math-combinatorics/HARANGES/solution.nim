{.push checks: off.}
{.passC: "-O3".}

const modulus = 1000000007'i64
const maxDigits = 160
const inverseOfFour = 250000002'i64

var powersOfTen: array[maxDigits, int64]
var fullLengthSum: array[maxDigits, int64]
var contributionPrefix: array[maxDigits, int64]
var inputData = ""
var lineBuffer = ""

proc normalize(text: string): string =
  var start = 0
  while start + 1 < text.len and text[start] == '0':
    inc start
  result = text[start .. ^1]

proc modValue(text: string): int64 =
  var value = 0'i64
  for index in 0 ..< text.len:
    value = (value * 10 + int64(int(text[index]) - 48)) mod modulus
  value

proc compareNumber(leftText, rightText: string): int =
  let left = normalize(leftText)
  let right = normalize(rightText)
  if left.len != right.len:
    return (if left.len < right.len: -1 else: 1)
  if left < right:
    return -1
  if left > right:
    return 1
  0

proc subtractOne(text: string): string =
  var digits = normalize(text)
  var index = digits.len - 1
  while digits[index] == '0':
    digits[index] = '9'
    dec index
  digits[index] = char(int(digits[index]) - 1)
  normalize(digits)

proc addOne(text: string): string =
  if text.len == 0:
    return "1"
  var digits = text
  var index = digits.len - 1
  while index >= 0 and digits[index] == '9':
    digits[index] = '0'
    dec index
  if index < 0:
    result = "1" & digits
  else:
    digits[index] = char(int(digits[index]) + 1)
    result = digits

proc lastDigit(text: string): int64 =
  int64(int(text[text.len - 1]) - 48)

proc digitAt(text: string, place: int): int64 =
  let index = text.len - 1 - place
  if index < 0:
    return 0
  int64(int(text[index]) - 48)

proc isEvenLast(text: string): bool =
  (lastDigit(text) mod 2) == 0

proc signSum(text: string): int64 =
  if isEvenLast(text): 1 else: 0

proc digitWeightSum(text: string, place: int): int64 =
  let remainderDigit = lastDigit(text)
  if place == 0:
    var higher = "0"
    if text.len > 1:
      higher = text[0 .. ^2]
    var partial = 0'i64
    for digit in 0 .. int(remainderDigit):
      if digit mod 2 == 0:
        partial += int64(digit)
      else:
        partial -= int64(digit)
    var value = (-5 * modValue(higher) + partial) mod modulus
    if value < 0:
      value += modulus
    return value
  else:
    if isEvenLast(text):
      return digitAt(text, place) mod modulus
    return 0

proc reverseText(text: string): string =
  result = newString(text.len)
  for index in 0 ..< text.len:
    result[index] = text[text.len - 1 - index]

proc fullGroupSum(startHalf, endHalf: string, halfLength: int, oddLength: bool, groupSize: int64): int64 =
  let endMinus = subtractOne(startHalf)
  let parityOffset = signSum(endHalf) - signSum(endMinus)
  var reversedSum = 0'i64
  for place in 0 ..< halfLength:
    var difference = digitWeightSum(endHalf, place) - digitWeightSum(endMinus, place)
    difference = difference mod modulus
    if difference < 0:
      difference += modulus
    var weight = 0'i64
    if oddLength:
      if place >= 1:
        weight = powersOfTen[halfLength - 1 - place]
    else:
      weight = powersOfTen[halfLength - 1 - place]
    reversedSum = (reversedSum + weight * difference) mod modulus
  var value = (2 * reversedSum - groupSize * parityOffset) mod modulus
  if value < 0:
    value += modulus
  if halfLength == 1 and value != 0:
    value = modulus - value
  value

proc topLengthContribution(text: string): int64 =
  let digitCount = text.len
  let halfLength = (digitCount + 1) div 2
  let oddLength = (digitCount mod 2) == 1
  var groupSize = 0'i64
  if oddLength:
    groupSize = powersOfTen[halfLength - 1]
  else:
    groupSize = powersOfTen[halfLength]
  let highHalf = text[0 ..< halfLength]
  var lowHalf = "1"
  for _ in 1 ..< halfLength:
    lowHalf.add '0'
  var total = 0'i64
  if compareNumber(lowHalf, highHalf) < 0:
    total = fullGroupSum(lowHalf, subtractOne(highHalf), halfLength, oddLength, groupSize)
  var reversedHalf = ""
  if oddLength:
    reversedHalf = reverseText(highHalf[0 ..< halfLength - 1])
  else:
    reversedHalf = reverseText(highHalf)
  reversedHalf = normalize(reversedHalf)
  let lowerPart = text[halfLength .. ^1]
  let includedCount = addOne(lowerPart)
  var windowSum = 0'i64
  if compareNumber(includedCount, reversedHalf) <= 0:
    windowSum = modValue(includedCount)
  else:
    windowSum = (2 * modValue(reversedHalf) - modValue(includedCount)) mod modulus
    if windowSum < 0:
      windowSum += modulus
  var halfSign = 1'i64
  if halfLength == 1:
    halfSign = -1
  if not isEvenLast(highHalf):
    halfSign = -halfSign
  total = (total + halfSign * windowSum) mod modulus
  if total < 0:
    total += modulus
  total

proc prefixAlternatingSum(text: string): int64 =
  if text.len == 1 and text[0] == '0':
    return 1
  let digitCount = text.len
  result = 1
  result = (result + contributionPrefix[digitCount - 1]) mod modulus
  var top = topLengthContribution(text)
  if digitCount == 2:
    if top != 0:
      top = modulus - top
  result = (result + top) mod modulus

proc prefixAlternatingSumAt(text: string): int64 =
  prefixAlternatingSum(normalize(text))

proc solveCase(leftText, rightText: string): int64 =
  let left = normalize(leftText)
  let right = normalize(rightText)
  let rangeLength = ((modValue(right) - modValue(left) + 2) mod modulus + modulus) mod modulus
  let rightSum = prefixAlternatingSumAt(right)
  var beforeLeft = 0'i64
  if compareNumber(left, "1") > 0:
    let twoBelow = subtractOne(subtractOne(left))
    beforeLeft = prefixAlternatingSumAt(twoBelow)
  let difference = (rightSum - beforeLeft + modulus) mod modulus
  var numerator = (rangeLength * rangeLength + difference * difference) mod modulus
  numerator = (numerator - 2 * rangeLength) mod modulus
  if numerator < 0:
    numerator += modulus
  (numerator * inverseOfFour) mod modulus

proc prepareTables() =
  powersOfTen[0] = 1
  for index in 1 ..< maxDigits:
    powersOfTen[index] = (powersOfTen[index - 1] * 10) mod modulus
  for digitCount in 1 ..< maxDigits:
    let halfLength = (digitCount + 1) div 2
    let oddLength = (digitCount mod 2) == 1
    let groupSize = powersOfTen[digitCount - halfLength]
    var startHalf = "1"
    for _ in 1 ..< halfLength:
      startHalf.add '0'
    var endHalf = ""
    for _ in 0 ..< halfLength:
      endHalf.add '9'
    var value = fullGroupSum(startHalf, endHalf, halfLength, oddLength, groupSize)
    if digitCount == 2:
      if value != 0:
        value = modulus - value
    fullLengthSum[digitCount] = value
    contributionPrefix[digitCount] = (contributionPrefix[digitCount - 1] + value) mod modulus

proc main() =
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add ' '
  var scanPos = 0
  var testCount = 0
  var outputBuffer = ""
  var caseIndex = 0
  while scanPos < inputData.len:
    while scanPos < inputData.len and inputData[scanPos] notin {'0' .. '9'}:
      inc scanPos
    if scanPos >= inputData.len:
      break
    var value = 0
    while scanPos < inputData.len and inputData[scanPos] in {'0' .. '9'}:
      value = value * 10 + (int(inputData[scanPos]) - 48)
      inc scanPos
    testCount = value
    break
  for _ in 0 ..< testCount:
    var leftText = ""
    var rightText = ""
    while scanPos < inputData.len and inputData[scanPos] notin {'0' .. '9'}:
      inc scanPos
    while scanPos < inputData.len and inputData[scanPos] in {'0' .. '9'}:
      leftText.add inputData[scanPos]
      inc scanPos
    while scanPos < inputData.len and inputData[scanPos] notin {'0' .. '9'}:
      inc scanPos
    while scanPos < inputData.len and inputData[scanPos] in {'0' .. '9'}:
      rightText.add inputData[scanPos]
      inc scanPos
    inc caseIndex
    let answer = solveCase(leftText, rightText)
    outputBuffer.add "Case #"
    outputBuffer.add $caseIndex
    outputBuffer.add ": "
    outputBuffer.add $answer
    outputBuffer.add '\n'
  stdout.write outputBuffer

prepareTables()
main()
