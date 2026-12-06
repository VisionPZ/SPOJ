{.push checks: off.}
{.push stackTrace: off.}
{.push lineTrace: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maxLimbs = 9
const chunkLimit = 1000000

type
  BigNum = object
    limb: array[0 .. maxLimbs, uint64]
    len: int

proc mulHigh(leftValue, rightValue: uint64, lowValue: var uint64): uint64 {.inline.} =
  {.emit: """
  unsigned __int128 product = (unsigned __int128)`leftValue` * (unsigned __int128)`rightValue`;
  *`lowValue` = (unsigned long long)product;
  `result` = (unsigned long long)(product >> 64);
  """.}

proc divMod128(highValue, lowValue, divisorValue: uint64, remainderValue: var uint64): uint64 {.inline.} =
  {.emit: """
  unsigned __int128 dividend = ((unsigned __int128)`highValue` << 64) | (unsigned __int128)`lowValue`;
  `result` = (unsigned long long)(dividend / (unsigned __int128)`divisorValue`);
  *`remainderValue` = (unsigned long long)(dividend % (unsigned __int128)`divisorValue`);
  """.}

proc makeSmall(value: uint64): BigNum =
  result.len = 1
  result.limb[0] = value

proc trim(value: var BigNum) =
  while value.len > 1 and value.limb[value.len - 1] == 0:
    value.len -= 1

proc parseDecimal(text: string): BigNum =
  result.len = 1
  result.limb[0] = 0
  for characterIndex in 0 .. text.len - 1:
    var carry = uint64(int(text[characterIndex]) - 48)
    for limbIndex in 0 .. result.len - 1:
      var lowValue: uint64
      let highValue = mulHigh(result.limb[limbIndex], 10'u64, lowValue)
      let sumValue = lowValue + carry
      result.limb[limbIndex] = sumValue
      carry = highValue + (if sumValue < lowValue: 1'u64 else: 0'u64)
    if carry != 0:
      result.limb[result.len] = carry
      result.len += 1
  trim(result)

proc scaleSmall(value: BigNum, factor: uint64): BigNum =
  var carry = 0'u64
  for limbIndex in 0 .. value.len - 1:
    var lowValue: uint64
    let highValue = mulHigh(value.limb[limbIndex], factor, lowValue)
    let sumValue = lowValue + carry
    result.limb[limbIndex] = sumValue
    carry = highValue + (if sumValue < lowValue: 1'u64 else: 0'u64)
  result.len = value.len
  if carry != 0:
    result.limb[result.len] = carry
    result.len += 1

proc divideSmall(value: BigNum, divisor: uint64): BigNum =
  result.len = value.len
  var carry = 0'u64
  for limbIndex in countdown(value.len - 1, 0):
    var remainderValue: uint64
    result.limb[limbIndex] = divMod128(carry, value.limb[limbIndex], divisor, remainderValue)
    carry = remainderValue
  trim(result)

proc compareBig(left, right: BigNum): int =
  if left.len != right.len:
    return if left.len < right.len: -1 else: 1
  for limbIndex in countdown(left.len - 1, 0):
    if left.limb[limbIndex] != right.limb[limbIndex]:
      return if left.limb[limbIndex] < right.limb[limbIndex]: -1 else: 1
  return 0

proc addBig(left, right: BigNum): BigNum =
  let lengthValue = max(left.len, right.len)
  var carry = 0'u64
  for limbIndex in 0 .. lengthValue - 1:
    var sumValue = carry
    if limbIndex < left.len:
      let leftValue = left.limb[limbIndex]
      sumValue = sumValue + leftValue
      carry = if sumValue < leftValue: 1'u64 else: 0'u64
    else:
      carry = 0
    if limbIndex < right.len:
      let rightValue = right.limb[limbIndex]
      let previous = sumValue
      sumValue = sumValue + rightValue
      if sumValue < previous:
        carry = 1
    result.limb[limbIndex] = sumValue
  result.len = lengthValue
  if carry != 0:
    result.limb[result.len] = carry
    result.len += 1

proc subtractBig(left, right: BigNum): BigNum =
  var borrow = 0'u64
  result.len = left.len
  for limbIndex in 0 .. left.len - 1:
    let leftValue = left.limb[limbIndex]
    var difference = leftValue - borrow
    var nextBorrow = if difference > leftValue: 1'u64 else: 0'u64
    if limbIndex < right.len:
      let rightValue = right.limb[limbIndex]
      let previous = difference
      difference = difference - rightValue
      if difference > previous:
        nextBorrow = 1
    result.limb[limbIndex] = difference
    borrow = nextBorrow
  trim(result)

proc isEven(value: BigNum): bool =
  return (value.limb[0] and 1'u64) == 0

proc shiftRightOne(value: BigNum): BigNum =
  result.len = value.len
  var carryDown = 0'u64
  for limbIndex in countdown(value.len - 1, 0):
    result.limb[limbIndex] = (value.limb[limbIndex] shr 1) or carryDown
    carryDown = value.limb[limbIndex] shl 63
  trim(result)

proc subtractMod(left, right, modulus: BigNum): BigNum =
  if compareBig(left, right) >= 0:
    return subtractBig(left, right)
  return subtractBig(addBig(modulus, left), right)

proc inverseMod(value, modulus: BigNum): BigNum =
  let oneValue = makeSmall(1)
  var upper = value
  var lower = modulus
  var upperCoefficient = makeSmall(1)
  var lowerCoefficient = makeSmall(0)
  while compareBig(upper, oneValue) != 0 and compareBig(lower, oneValue) != 0:
    while isEven(upper):
      upper = shiftRightOne(upper)
      if isEven(upperCoefficient):
        upperCoefficient = shiftRightOne(upperCoefficient)
      else:
        upperCoefficient = shiftRightOne(addBig(upperCoefficient, modulus))
    while isEven(lower):
      lower = shiftRightOne(lower)
      if isEven(lowerCoefficient):
        lowerCoefficient = shiftRightOne(lowerCoefficient)
      else:
        lowerCoefficient = shiftRightOne(addBig(lowerCoefficient, modulus))
    if compareBig(upper, lower) >= 0:
      upper = subtractBig(upper, lower)
      upperCoefficient = subtractMod(upperCoefficient, lowerCoefficient, modulus)
    else:
      lower = subtractBig(lower, upper)
      lowerCoefficient = subtractMod(lowerCoefficient, upperCoefficient, modulus)
  var resultValue = upperCoefficient
  if compareBig(upper, oneValue) != 0:
    resultValue = lowerCoefficient
  while compareBig(resultValue, modulus) >= 0:
    resultValue = subtractBig(resultValue, modulus)
  return resultValue

proc appendBigDecimal(value: BigNum, outputBuffer: var string) =
  var current = value
  var groups: array[0 .. 11, uint64]
  var groupCount = 0
  while true:
    var quotient = BigNum()
    quotient.len = current.len
    var carry = 0'u64
    for limbIndex in countdown(current.len - 1, 0):
      var remainderValue: uint64
      quotient.limb[limbIndex] = divMod128(carry, current.limb[limbIndex], 1000000000'u64, remainderValue)
      carry = remainderValue
    trim(quotient)
    groups[groupCount] = carry
    groupCount += 1
    current = quotient
    if current.len == 1 and current.limb[0] == 0:
      break
  outputBuffer.add $groups[groupCount - 1]
  for groupIndex in countdown(groupCount - 2, 0):
    var groupText = $groups[groupIndex]
    while groupText.len < 9:
      groupText = "0" & groupText
    outputBuffer.add groupText

var modulusLimbs: array[0 .. maxLimbs, uint64]
var modulusLength: int

proc reduceHot(value: var array[0 .. maxLimbs, uint64], valueLength: var int) {.inline.} =
  if valueLength < modulusLength:
    return
  let topDivisor = modulusLimbs[modulusLength - 1]
  var highValue = 0'u64
  if valueLength > modulusLength:
    highValue = value[modulusLength]
  var remainderEstimate: uint64
  var quotientEstimate = divMod128(highValue, value[modulusLength - 1], topDivisor, remainderEstimate)
  if modulusLength >= 2:
    let secondDivisor = modulusLimbs[modulusLength - 2]
    let thirdValue = value[modulusLength - 2]
    while true:
      var lowProduct: uint64
      let highProduct = mulHigh(quotientEstimate, secondDivisor, lowProduct)
      if highProduct < remainderEstimate or (highProduct == remainderEstimate and lowProduct <= thirdValue):
        break
      quotientEstimate -= 1
      let previous = remainderEstimate
      remainderEstimate = remainderEstimate + topDivisor
      if remainderEstimate < previous:
        break
  var carry = 0'u64
  var borrow = 0'u64
  for limbIndex in 0 .. modulusLength - 1:
    var lowProduct: uint64
    let highProduct = mulHigh(quotientEstimate, modulusLimbs[limbIndex], lowProduct)
    let productValue = lowProduct + carry
    let productHigh = highProduct + (if productValue < lowProduct: 1'u64 else: 0'u64)
    let sourceValue = value[limbIndex]
    let middleValue = sourceValue - productValue
    var nextBorrow = if middleValue > sourceValue: 1'u64 else: 0'u64
    let difference = middleValue - borrow
    if difference > middleValue:
      nextBorrow = 1
    value[limbIndex] = difference
    carry = productHigh
    borrow = nextBorrow
  let topSource = if modulusLength < valueLength: value[modulusLength] else: 0'u64
  let middleTop = topSource - carry
  var topBorrow = if middleTop > topSource: 1'u64 else: 0'u64
  let topDifference = middleTop - borrow
  if topDifference > middleTop:
    topBorrow = 1
  value[modulusLength] = topDifference
  if topBorrow != 0:
    var addCarry = 0'u64
    for limbIndex in 0 .. modulusLength - 1:
      let lowSum = value[limbIndex] + modulusLimbs[limbIndex]
      var highCarry = if lowSum < value[limbIndex]: 1'u64 else: 0'u64
      let sumValue = lowSum + addCarry
      if sumValue < lowSum:
        highCarry = 1
      value[limbIndex] = sumValue
      addCarry = highCarry
    value[modulusLength] = value[modulusLength] + addCarry
  valueLength = modulusLength + 1
  while valueLength > 1 and value[valueLength - 1] == 0:
    valueLength -= 1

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

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let startPos = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  return data[startPos .. pos - 1]

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let testCount = nextInt(inputData, scanPos)
var limitValues = newSeq[string](testCount)
var primeValues = newSeq[string](testCount)
var limitNumbers = newSeq[BigNum](testCount)
var primeNumbers = newSeq[BigNum](testCount)
var missingCounts = newSeq[int](testCount)
var maximumTail = 0
for caseIndex in 0 .. testCount - 1:
  limitValues[caseIndex] = nextToken(inputData, scanPos)
  primeValues[caseIndex] = nextToken(inputData, scanPos)
  limitNumbers[caseIndex] = parseDecimal(limitValues[caseIndex])
  primeNumbers[caseIndex] = parseDecimal(primeValues[caseIndex])
  if compareBig(limitNumbers[caseIndex], primeNumbers[caseIndex]) >= 0:
    missingCounts[caseIndex] = -1
    continue
  let missingValue = subtractBig(subtractBig(primeNumbers[caseIndex], limitNumbers[caseIndex]), makeSmall(1))
  let missingCount = int(missingValue.limb[0])
  missingCounts[caseIndex] = missingCount
  if missingCount > maximumTail:
    maximumTail = missingCount

var chunkProduct: array[0 .. chunkLimit, uint64]
var chunkEnd: array[0 .. chunkLimit, int32]
var chunkTotal = 0

proc buildChunks(maximumValue: int) =
  var factorValue = 1
  while factorValue <= maximumValue:
    var productValue = 1'u64
    var endValue = factorValue
    while endValue <= maximumValue and productValue <= (0xFFFFFFFFFFFFFFFF'u64 div uint64(endValue)):
      productValue = productValue * uint64(endValue)
      endValue += 1
    chunkProduct[chunkTotal] = productValue
    chunkEnd[chunkTotal] = int32(endValue - 1)
    chunkTotal += 1
    factorValue = endValue

buildChunks(maximumTail)

var residue: array[0 .. maxLimbs, uint64]
var product: array[0 .. maxLimbs, uint64]
for caseIndex in 0 .. testCount - 1:
  if missingCounts[caseIndex] < 0:
    appendOutput("0\n")
    continue
  let missingCount = missingCounts[caseIndex]
  let primeModulus = primeNumbers[caseIndex]
  let normalizer = 0xFFFFFFFFFFFFFFFF'u64 div (primeModulus.limb[primeModulus.len - 1] + 1'u64)
  let scaledPrime = scaleSmall(primeModulus, max(normalizer, 1'u64))
  modulusLength = scaledPrime.len
  for limbIndex in 0 .. modulusLength - 1:
    modulusLimbs[limbIndex] = scaledPrime.limb[limbIndex]
  var residueLength = 1
  residue[0] = max(normalizer, 1'u64)
  var factorValue = 1
  for chunkIndex in 0 ..< chunkTotal:
    if int(chunkEnd[chunkIndex]) > missingCount:
      break
    let factor = chunkProduct[chunkIndex]
    var carry = 0'u64
    for limbIndex in 0 ..< residueLength:
      var lowValue: uint64
      let highValue = mulHigh(residue[limbIndex], factor, lowValue)
      let sumValue = lowValue + carry
      product[limbIndex] = sumValue
      carry = highValue + (if sumValue < lowValue: 1'u64 else: 0'u64)
    product[residueLength] = carry
    var productLength = residueLength + 1
    reduceHot(product, productLength)
    for limbIndex in 0 ..< productLength:
      residue[limbIndex] = product[limbIndex]
    residueLength = productLength
    factorValue = int(chunkEnd[chunkIndex]) + 1
  while factorValue <= missingCount:
    let factor = uint64(factorValue)
    var carry = 0'u64
    for limbIndex in 0 ..< residueLength:
      var lowValue: uint64
      let highValue = mulHigh(residue[limbIndex], factor, lowValue)
      let sumValue = lowValue + carry
      product[limbIndex] = sumValue
      carry = highValue + (if sumValue < lowValue: 1'u64 else: 0'u64)
    product[residueLength] = carry
    var productLength = residueLength + 1
    reduceHot(product, productLength)
    for limbIndex in 0 ..< productLength:
      residue[limbIndex] = product[limbIndex]
    residueLength = productLength
    factorValue += 1
  var residueValue = BigNum()
  residueValue.len = residueLength
  for limbIndex in 0 ..< residueLength:
    residueValue.limb[limbIndex] = residue[limbIndex]
  let tailValue = divideSmall(residueValue, max(normalizer, 1'u64))
  if compareBig(tailValue, makeSmall(0)) == 0:
    appendOutput("0\n")
    continue
  let inverseValue = inverseMod(tailValue, primeModulus)
  if (missingCount and 1) == 0:
    appendBigDecimal(subtractBig(primeModulus, inverseValue), outputBuffer)
  else:
    appendBigDecimal(inverseValue, outputBuffer)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
