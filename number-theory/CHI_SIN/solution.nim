{.push checks: off.}
{.passC: "-O3".}

const limbBase = 1000000000
const fractionalDigits = 252
const seriesGuardDigits = 220
const tinyExponentCutoff = 40
const tinyGuardDigits = 40
const outputDigits = 101
const flushBlockBytes = 1 shl 17
const readChunkBytes = 1 shl 16
const digitPowers = [1, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000]

type BigNumber = seq[int32]
type Reduction = tuple[reduced: BigNumber, negative: bool]
type CircleConstants = object
  circle: BigNumber
  halfCircle: BigNumber
  quarterCircle: BigNumber
  unitValue: BigNumber
  seriesCutoff: BigNumber

proc trimBig(value: var BigNumber) =
  while value.len > 0 and value[value.len - 1] == 0:
    value.setLen(value.len - 1)

proc multiplySmall(value: var BigNumber, factor: int32) =
  if factor == 0:
    value.setLen 0
    return
  var carry: int64 = 0
  for index in 0 .. value.len - 1:
    let combined = int64(value[index]) * int64(factor) + carry
    value[index] = int32(combined mod int64(limbBase))
    carry = combined div int64(limbBase)
  while carry > 0:
    value.add int32(carry mod int64(limbBase))
    carry = carry div int64(limbBase)

proc scaledSmall(value: BigNumber, factor: int32): BigNumber =
  var copy = value
  multiplySmall(copy, factor)
  return copy

proc addSmall(value: var BigNumber, digit: int32) =
  var carry: int64 = int64(digit)
  var position = 0
  while carry > 0 and position < value.len:
    let combined = int64(value[position]) + carry
    value[position] = int32(combined mod int64(limbBase))
    carry = combined div int64(limbBase)
    position = position + 1
  while carry > 0:
    value.add int32(carry mod int64(limbBase))
    carry = carry div int64(limbBase)

proc compareBig(left: BigNumber, right: BigNumber): int =
  if left.len > right.len: return 1
  if left.len < right.len: return -1
  for index in countdown(left.len - 1, 0):
    if left[index] > right[index]: return 1
    if left[index] < right[index]: return -1
  return 0

proc addBig(left: BigNumber, right: BigNumber): BigNumber =
  var answer: BigNumber = @[]
  let longest = max(left.len, right.len)
  answer.setLen longest
  var carry: int64 = 0
  for index in 0 .. longest - 1:
    var combined = carry
    if index < left.len: combined = combined + int64(left[index])
    if index < right.len: combined = combined + int64(right[index])
    answer[index] = int32(combined mod int64(limbBase))
    carry = combined div int64(limbBase)
  if carry > 0: answer.add int32(carry)
  trimBig(answer)
  return answer

proc addInPlace(target: var BigNumber, other: BigNumber) =
  if other.len > target.len:
    let missing = other.len - target.len
    for _ in 1 .. missing: target.add 0
  var carry: int64 = 0
  for index in 0 .. target.len - 1:
    var combined = int64(target[index]) + carry
    if index < other.len: combined = combined + int64(other[index])
    target[index] = int32(combined mod int64(limbBase))
    carry = combined div int64(limbBase)
  if carry > 0: target.add int32(carry)
  trimBig(target)

proc subtractBig(left: BigNumber, right: BigNumber): BigNumber =
  var answer: BigNumber = @[]
  answer.setLen left.len
  var borrow: int64 = 0
  for index in 0 .. left.len - 1:
    var difference = int64(left[index]) - borrow
    if index < right.len: difference = difference - int64(right[index])
    if difference < 0:
      difference = difference + int64(limbBase)
      borrow = 1
    else:
      borrow = 0
    answer[index] = int32(difference)
  trimBig(answer)
  return answer

proc subtractInPlace(target: var BigNumber, other: BigNumber) =
  var borrow: int64 = 0
  for index in 0 .. target.len - 1:
    var difference = int64(target[index]) - borrow
    if index < other.len: difference = difference - int64(other[index])
    if difference < 0:
      difference = difference + int64(limbBase)
      borrow = 1
    else:
      borrow = 0
    target[index] = int32(difference)
  trimBig(target)

proc multiplyBig(left: BigNumber, right: BigNumber): BigNumber =
  if left.len == 0 or right.len == 0:
    return @[]
  var answer = newSeq[int32](left.len + right.len)
  for leftIndex in 0 .. left.len - 1:
    var carry: int64 = 0
    for rightIndex in 0 .. right.len - 1:
      let slot = leftIndex + rightIndex
      let combined = int64(answer[slot]) + int64(left[leftIndex]) * int64(right[rightIndex]) + carry
      answer[slot] = int32(combined mod int64(limbBase))
      carry = combined div int64(limbBase)
    var slot = leftIndex + right.len
    while carry > 0:
      let combined = int64(answer[slot]) + carry
      answer[slot] = int32(combined mod int64(limbBase))
      carry = combined div int64(limbBase)
      slot = slot + 1
  trimBig(answer)
  return answer

proc divideSmallInPlace(value: var BigNumber, divisor: int32): int32 =
  var remainder: int64 = 0
  for index in countdown(value.len - 1, 0):
    let combined = remainder * int64(limbBase) + int64(value[index])
    value[index] = int32(combined div int64(divisor))
    remainder = combined mod int64(divisor)
  trimBig(value)
  return int32(remainder)

proc divideSmall(value: BigNumber, divisor: int32): BigNumber =
  var copy = value
  discard divideSmallInPlace(copy, divisor)
  return copy

proc powerOfTen(digitCount: int): BigNumber =
  var value: BigNumber = @[int32(1)]
  for _ in 1 .. digitCount:
    multiplySmall(value, 10)
  return value

proc unitAtScale(): BigNumber =
  var value = newSeq[int32](fractionalDigits div 9 + 1)
  value[fractionalDigits div 9] = 1
  return value

proc multiplyByPowerOfTen(value: BigNumber, digitCount: int): BigNumber =
  if value.len == 0: return @[]
  let limbShift = digitCount div 9
  let digitRemainder = digitCount mod 9
  var answer = newSeq[int32](value.len + limbShift + 1)
  for index in 0 .. value.len - 1:
    answer[index + limbShift] = value[index]
  if digitRemainder > 0:
    multiplySmall(answer, int32(digitPowers[digitRemainder]))
  trimBig(answer)
  return answer

proc divideByPowerOfTen(value: BigNumber, digitCount: int): BigNumber =
  let limbShift = digitCount div 9
  if limbShift >= value.len: return @[]
  var answer = newSeq[int32](value.len - limbShift)
  for index in limbShift .. value.len - 1:
    answer[index - limbShift] = value[index]
  let digitRemainder = digitCount mod 9
  if digitRemainder > 0:
    discard divideSmallInPlace(answer, int32(digitPowers[digitRemainder]))
  trimBig(answer)
  return answer

proc decimalLength(value: BigNumber): int =
  if value.len == 0: return 1
  var topValue = int64(value[value.len - 1])
  var digits = 0
  while topValue > 0:
    digits = digits + 1
    topValue = topValue div 10
  return 9 * (value.len - 1) + digits

proc toDecimal(value: BigNumber): string =
  if value.len == 0: return "0"
  var rendered = ""
  rendered.add $int64(value[value.len - 1])
  for index in countdown(value.len - 2, 0):
    var limbValue = int64(value[index])
    var group = ""
    for place in 0 .. 8:
      group = char(48 + limbValue mod 10) & group
      limbValue = limbValue div 10
    rendered.add group
  return rendered

proc expandExponent(token: string): string =
  var mantissa = ""
  var exponentText = ""
  var seenExponent = false
  for character in token:
    if character == 'e' or character == 'E':
      seenExponent = true
    elif seenExponent:
      exponentText.add character
    else:
      mantissa.add character
  if not seenExponent: return token
  var exponentValue = 0
  var exponentNegative = false
  for character in exponentText:
    if character == '-':
      exponentNegative = true
    elif character >= '0' and character <= '9':
      exponentValue = exponentValue * 10 + ord(character) - 48
  var wholeDigits = ""
  var fractionDigits = ""
  var afterPoint = false
  for character in mantissa:
    if character == '.':
      afterPoint = true
    elif character >= '0' and character <= '9':
      if afterPoint:
        fractionDigits.add character
      else:
        wholeDigits.add character
  var allDigits = wholeDigits & fractionDigits
  if allDigits.len == 0: return "0"
  var pointPosition = wholeDigits.len
  if exponentNegative:
    pointPosition = pointPosition - exponentValue
  else:
    pointPosition = pointPosition + exponentValue
  if pointPosition <= -101:
    var tiny = "0."
    for _ in 1 .. 100: tiny.add '0'
    tiny.add '1'
    return tiny
  if pointPosition > 400: pointPosition = 400
  var rendered = ""
  if pointPosition <= 0:
    rendered = "0."
    for _ in 1 .. -pointPosition: rendered.add '0'
    rendered.add allDigits
  elif pointPosition >= allDigits.len:
    rendered = allDigits
    for _ in 1 .. pointPosition - allDigits.len: rendered.add '0'
  else:
    for index in 0 .. pointPosition - 1: rendered.add allDigits[index]
    rendered.add '.'
    for index in pointPosition .. allDigits.len - 1: rendered.add allDigits[index]
  return rendered

proc isNegative(token: string): bool =
  for character in token:
    if character == '-': return true
    if character >= '0' and character <= '9': return false
  return false

proc parseFixed(text: string, scale: int): BigNumber =
  var wholeDigits = ""
  var fractionDigits = ""
  var afterPoint = false
  for character in text:
    if character == '.':
      afterPoint = true
    elif character >= '0' and character <= '9':
      if afterPoint:
        fractionDigits.add character
      else:
        wholeDigits.add character
  var value: BigNumber = @[]
  for character in wholeDigits:
    multiplySmall(value, 10)
    addSmall(value, int32(ord(character) - 48))
  value = multiplyByPowerOfTen(value, scale)
  if fractionDigits.len > 0:
    let kept = min(scale, fractionDigits.len)
    var fractionValue: BigNumber = @[]
    for index in 0 .. kept - 1:
      multiplySmall(fractionValue, 10)
      addSmall(fractionValue, int32(ord(fractionDigits[index]) - 48))
    value = addBig(value, multiplyByPowerOfTen(fractionValue, scale - kept))
  return value

proc multiplyFixed(left: BigNumber, right: BigNumber, scale: int): BigNumber =
  return divideByPowerOfTen(multiplyBig(left, right), scale)

proc formatSignificant(value: BigNumber): string =
  if value.len == 0: return "0"
  let shift = decimalLength(value) - outputDigits
  var digits: BigNumber = @[]
  if shift <= 0:
    digits = multiplyByPowerOfTen(value, -shift)
  else:
    digits = divideByPowerOfTen(value, shift)
  var rendered = toDecimal(digits)
  while rendered.len > 1 and rendered[rendered.len - 1] == '0':
    rendered.setLen(rendered.len - 1)
  return rendered

proc tinyExponent(text: string): int =
  var wholeHasDigit = false
  for character in text:
    if character == '.': break
    if character >= '1' and character <= '9':
      wholeHasDigit = true
      break
  if wholeHasDigit: return 0
  var zeroCount = 0
  var afterPoint = false
  for character in text:
    if character == '.':
      afterPoint = true
    elif afterPoint and character >= '0' and character <= '9':
      if character == '0':
        zeroCount = zeroCount + 1
      else:
        let exponent = zeroCount + 1
        if exponent >= tinyExponentCutoff: return exponent
        return 0
  return 0

proc nextIndex(inputData: string, position: var int): int =
  while position < inputData.len and (inputData[position] < '0' or inputData[position] > '9'):
    position = position + 1
  var value = 0
  while position < inputData.len and inputData[position] >= '0' and inputData[position] <= '9':
    value = value * 10 + ord(inputData[position]) - 48
    position = position + 1
  return value

proc nextToken(inputData: string, position: var int): string =
  while position < inputData.len and inputData[position] <= ' ':
    position = position + 1
  var token = ""
  while position < inputData.len and inputData[position] > ' ':
    token.add inputData[position]
    position = position + 1
  return token

proc readAllInput(): string =
  var data = ""
  var buffer = newString(readChunkBytes)
  while true:
    let received = readBuffer(stdin, addr buffer[0], buffer.len)
    if received <= 0: break
    if received == buffer.len:
      data.add buffer
    else:
      data.add buffer[0 ..< received]
  return data

proc arctanSeries(argument: BigNumber, scale: int): BigNumber =
  let squared = multiplyFixed(argument, argument, scale)
  var term = argument
  var total = argument
  var sign = -1
  var denominator = 1
  while denominator <= 1400:
    term = multiplyFixed(term, squared, scale)
    denominator = denominator + 2
    if sign > 0:
      addInPlace(total, divideSmall(term, int32(denominator)))
    else:
      let quotient = divideSmall(term, int32(denominator))
      if compareBig(total, quotient) < 0: break
      subtractInPlace(total, quotient)
    sign = -sign
    if term.len == 0: break
  return total

proc machinPi(scale: int): BigNumber =
  let unitValue = powerOfTen(scale)
  let fifth = divideSmall(unitValue, 5)
  let twoThirtyNinth = divideSmall(unitValue, 239)
  let first = scaledSmall(arctanSeries(fifth, scale), 16)
  let second = scaledSmall(arctanSeries(twoThirtyNinth, scale), 4)
  return subtractBig(first, second)

proc buildConstants(): CircleConstants =
  result.circle = machinPi(fractionalDigits)
  result.halfCircle = divideSmall(result.circle, 2)
  result.quarterCircle = divideSmall(result.circle, 4)
  result.unitValue = unitAtScale()
  result.seriesCutoff = powerOfTen(fractionalDigits - seriesGuardDigits)

proc multiplyBigInto(product: var BigNumber, left: BigNumber, right: BigNumber) =
  if left.len == 0 or right.len == 0:
    product.setLen 0
    return
  let fullLength = left.len + right.len
  product.setLen fullLength
  for index in 0 .. fullLength - 1:
    product[index] = 0
  for leftIndex in 0 .. left.len - 1:
    var carry: int64 = 0
    for rightIndex in 0 .. right.len - 1:
      let slot = leftIndex + rightIndex
      let combined = int64(product[slot]) + int64(left[leftIndex]) * int64(right[rightIndex]) + carry
      product[slot] = int32(combined mod int64(limbBase))
      carry = combined div int64(limbBase)
    var slot = leftIndex + right.len
    while carry > 0:
      let combined = int64(product[slot]) + carry
      product[slot] = int32(combined mod int64(limbBase))
      carry = combined div int64(limbBase)
      slot = slot + 1
  trimBig(product)

proc multiplyFixedInto(destination: var BigNumber, left: BigNumber, right: BigNumber, scratch: var BigNumber, scale: int) =
  multiplyBigInto(scratch, left, right)
  let limbShift = scale div 9
  if scratch.len <= limbShift:
    destination.setLen 0
    return
  destination.setLen scratch.len - limbShift
  for index in limbShift .. scratch.len - 1:
    destination[index - limbShift] = scratch[index]
  let digitRemainder = scale mod 9
  if digitRemainder > 0:
    discard divideSmallInPlace(destination, int32(digitPowers[digitRemainder]))
  trimBig(destination)

proc seriesSum(start: BigNumber, squared: BigNumber, cutoff: BigNumber, scale: int, firstDivisor: int): BigNumber =
  var term = start
  var total = start
  var scratch: BigNumber = @[]
  var denominator = firstDivisor - 1
  var sign = -1
  while true:
    multiplyFixedInto(term, term, squared, scratch, scale)
    denominator = denominator + 1
    discard divideSmallInPlace(term, int32(denominator))
    denominator = denominator + 1
    discard divideSmallInPlace(term, int32(denominator))
    if compareBig(term, cutoff) < 0: break
    if sign > 0:
      addInPlace(total, term)
    else:
      subtractInPlace(total, term)
    sign = -sign
  return total

proc sineSeries(argument: BigNumber, squared: BigNumber, cutoff: BigNumber, scale: int): BigNumber =
  return seriesSum(argument, squared, cutoff, scale, 2)

proc cosineSeries(unitValue: BigNumber, squared: BigNumber, cutoff: BigNumber, scale: int): BigNumber =
  return seriesSum(unitValue, squared, cutoff, scale, 1)

proc reduceToHalfTurn(value: BigNumber, circleConstant: BigNumber): Reduction =
  let fullTurn = scaledSmall(circleConstant, 2)
  var remainder = value
  if compareBig(remainder, fullTurn) >= 0:
    var multiples: seq[BigNumber] = @[fullTurn]
    while true:
      let next = addBig(multiples[multiples.len - 1], multiples[multiples.len - 1])
      if compareBig(next, remainder) > 0: break
      multiples.add next
    for index in countdown(multiples.len - 1, 0):
      if compareBig(remainder, multiples[index]) >= 0:
        remainder = subtractBig(remainder, multiples[index])
  var turnSign = false
  if compareBig(remainder, circleConstant) >= 0:
    remainder = subtractBig(fullTurn, remainder)
    turnSign = true
  return (remainder, turnSign)

proc sineFixed(value: BigNumber, constants: CircleConstants): BigNumber =
  var reduced = value
  if compareBig(reduced, constants.halfCircle) > 0:
    reduced = subtractBig(constants.circle, reduced)
  var useCosine = false
  if compareBig(reduced, constants.quarterCircle) > 0:
    reduced = subtractBig(constants.halfCircle, reduced)
    useCosine = true
  let squared = multiplyFixed(reduced, reduced, fractionalDigits)
  if useCosine:
    return cosineSeries(constants.unitValue, squared, constants.seriesCutoff, fractionalDigits)
  return sineSeries(reduced, squared, constants.seriesCutoff, fractionalDigits)

var inputData = readAllInput()
var position = 0
let caseCount = nextIndex(inputData, position)
let constants = buildConstants()
var outputBuffer = ""
for caseIndex in 1 .. caseCount:
  let argumentToken = nextToken(inputData, position)
  let tokenNegative = isNegative(argumentToken)
  let expandedToken = expandExponent(argumentToken)
  let exponent = tinyExponent(expandedToken)
  var answer: BigNumber = @[]
  var reduction: Reduction = (@[], false)
  if exponent > 0:
    let tinyScale = 3 * exponent + tinyGuardDigits
    let tinyValue = parseFixed(expandedToken, tinyScale)
    let tinySquared = multiplyFixed(tinyValue, tinyValue, tinyScale)
    answer = sineSeries(tinyValue, tinySquared, @[int32(1)], tinyScale)
  else:
    let argumentValue = parseFixed(expandedToken, fractionalDigits)
    reduction = reduceToHalfTurn(argumentValue, constants.circle)
    answer = sineFixed(reduction.reduced, constants)
  var rendered = formatSignificant(answer)
  if (tokenNegative xor reduction.negative) and answer.len > 0:
    rendered = "-" & rendered
  outputBuffer.add rendered
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
