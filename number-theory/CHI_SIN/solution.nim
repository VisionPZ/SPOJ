{.push checks: off.}
{.passC: "-O3".}

const limbBase = 1000000000
const fracLimbs = 30
const totalLimbs = 34
const outputDigits = 101
const flushBlockBytes = 1 shl 17
const readChunkBytes = 1 shl 16
const tinyExponentCutoff = -55
const fractionalDigits = fracLimbs * 9

type FixedNumber = array[totalLimbs, int32]
type BigNumber = seq[int32]
type ParsedNumber = tuple[isNegative: bool, sigDigits: string, sciExp: int64]

var circleConstant: FixedNumber
var halfCircle: FixedNumber
var quarterCircle: FixedNumber
var fullTurn: FixedNumber
var fullTurnMultiples: seq[FixedNumber]
var productWork: seq[int64]
var tinyNines: string

proc clearFixed(value: var FixedNumber) =
  for index in 0 .. totalLimbs - 1:
    value[index] = 0'i32

proc isZeroFixed(value: FixedNumber): bool =
  for index in 0 .. totalLimbs - 1:
    if value[index] != 0:
      return false
  return true

proc topLimb(value: FixedNumber): int =
  for index in countdown(totalLimbs - 1, 0):
    if value[index] != 0:
      return index
  return -1

proc lowLimb(value: FixedNumber, topIndex: int): int =
  for index in 0 .. topIndex:
    if value[index] != 0:
      return index
  return topIndex

proc compareFixed(left: FixedNumber, right: FixedNumber): int =
  for index in countdown(totalLimbs - 1, 0):
    if left[index] != right[index]:
      if left[index] > right[index]:
        return 1
      return -1
  return 0

proc addFixed(left: FixedNumber, right: FixedNumber): FixedNumber =
  var carry: int64 = 0
  let baseValue = int64(limbBase)
  for index in 0 .. totalLimbs - 1:
    let combined = int64(left[index]) + int64(right[index]) + carry
    result[index] = int32(combined mod baseValue)
    carry = combined div baseValue

proc subtractFixed(left: FixedNumber, right: FixedNumber): FixedNumber =
  var borrow: int64 = 0
  let baseValue = int64(limbBase)
  for index in 0 .. totalLimbs - 1:
    var difference = int64(left[index]) - int64(right[index]) - borrow
    if difference < 0:
      difference = difference + baseValue
      borrow = 1
    else:
      borrow = 0
    result[index] = int32(difference)

proc normalizeProductWork(lowSlot, maxSlot: int) =
  var carry: int64 = 0
  let baseValue = int64(limbBase)
  for slot in lowSlot .. maxSlot:
    let combined = productWork[slot] + carry
    productWork[slot] = combined mod baseValue
    carry = combined div baseValue

proc multiplyFixed(left: FixedNumber, right: FixedNumber): FixedNumber =
  clearFixed(result)
  let leftTop = topLimb(left)
  let rightTop = topLimb(right)
  if leftTop < 0 or rightTop < 0:
    return result
  let leftLow = lowLimb(left, leftTop)
  let rightLow = lowLimb(right, rightTop)
  let lowSlot = leftLow + rightLow
  let highSlot = leftTop + rightTop
  let maxSlot = highSlot + 1
  for slot in lowSlot .. maxSlot:
    productWork[slot] = 0
  var accumulatedRows = 0
  for leftIndex in leftLow .. leftTop:
    let leftValue = int64(left[leftIndex])
    if leftValue == 0:
      continue
    for rightIndex in rightLow .. rightTop:
      let slot = leftIndex + rightIndex
      productWork[slot] = productWork[slot] + leftValue * int64(right[rightIndex])
    accumulatedRows = accumulatedRows + 1
    if accumulatedRows == 8:
      normalizeProductWork(lowSlot, maxSlot)
      accumulatedRows = 0
  if accumulatedRows > 0:
    normalizeProductWork(lowSlot, maxSlot)
  var firstResult = lowSlot - fracLimbs
  if firstResult < 0:
    firstResult = 0
  var lastResult = maxSlot - fracLimbs
  if lastResult >= totalLimbs:
    lastResult = totalLimbs - 1
  if firstResult <= lastResult:
    for resultIndex in firstResult .. lastResult:
      result[resultIndex] = int32(productWork[resultIndex + fracLimbs])

proc divideSmallFixed(value: var FixedNumber, divisor: int64) =
  if divisor <= 1:
    return
  var remainder: int64 = 0
  let baseValue = int64(limbBase)
  for index in countdown(totalLimbs - 1, 0):
    let current = remainder * baseValue + int64(value[index])
    value[index] = int32(current div divisor)
    remainder = current mod divisor

proc multiplySmallFixed(value: var FixedNumber, factor: int64) =
  var carry: int64 = 0
  let baseValue = int64(limbBase)
  for index in 0 .. totalLimbs - 1:
    let product = int64(value[index]) * factor + carry
    value[index] = int32(product mod baseValue)
    carry = product div baseValue

proc sineSeriesFixed(argument: FixedNumber, squared: FixedNumber): FixedNumber =
  var term = argument
  var total = argument
  var pairBase: int64 = 2
  var sign = -1
  while true:
    term = multiplyFixed(term, squared)
    divideSmallFixed(term, pairBase * (pairBase + 1))
    pairBase = pairBase + 2
    if isZeroFixed(term):
      break
    if sign > 0:
      total = addFixed(total, term)
    else:
      total = subtractFixed(total, term)
    sign = -sign
  return total

proc cosineSeriesFixed(squared: FixedNumber): FixedNumber =
  var term: FixedNumber
  clearFixed(term)
  term[fracLimbs] = 1
  var total = term
  var pairBase: int64 = 1
  var sign = -1
  while true:
    term = multiplyFixed(term, squared)
    divideSmallFixed(term, pairBase * (pairBase + 1))
    pairBase = pairBase + 2
    if isZeroFixed(term):
      break
    if sign > 0:
      total = addFixed(total, term)
    else:
      total = subtractFixed(total, term)
    sign = -sign
  return total

proc arctangentInverse(divisor: int64): FixedNumber =
  var term: FixedNumber
  clearFixed(term)
  term[fracLimbs] = 1
  divideSmallFixed(term, divisor)
  var total = term
  let squared = multiplyFixed(term, term)
  var denominator: int64 = 1
  var sign = -1
  while true:
    term = multiplyFixed(term, squared)
    denominator = denominator + 2
    var quotient = term
    divideSmallFixed(quotient, denominator)
    if isZeroFixed(quotient):
      break
    if sign > 0:
      total = addFixed(total, quotient)
    else:
      total = subtractFixed(total, quotient)
    sign = -sign
  return total

proc buildConstants() =
  var first = arctangentInverse(5)
  var second = arctangentInverse(239)
  multiplySmallFixed(first, 16)
  multiplySmallFixed(second, 4)
  circleConstant = subtractFixed(first, second)
  halfCircle = circleConstant
  divideSmallFixed(halfCircle, 2)
  quarterCircle = circleConstant
  divideSmallFixed(quarterCircle, 4)
  fullTurn = circleConstant
  multiplySmallFixed(fullTurn, 2)
  fullTurnMultiples = @[]
  fullTurnMultiples.add fullTurn
  for index in 1 .. 90:
    let previous = fullTurnMultiples[index - 1]
    fullTurnMultiples.add addFixed(previous, previous)

proc reduceFullTurn(value: FixedNumber): FixedNumber =
  if compareFixed(value, fullTurn) < 0:
    return value
  result = value
  for index in countdown(fullTurnMultiples.len - 1, 0):
    if compareFixed(result, fullTurnMultiples[index]) >= 0:
      result = subtractFixed(result, fullTurnMultiples[index])

proc trimBig(value: var BigNumber) =
  while value.len > 0 and value[value.len - 1] == 0:
    value.setLen(value.len - 1)

proc compareBig(left: BigNumber, right: BigNumber): int =
  if left.len > right.len:
    return 1
  if left.len < right.len:
    return -1
  if left.len == 0:
    return 0
  for index in countdown(left.len - 1, 0):
    if left[index] > right[index]:
      return 1
    if left[index] < right[index]:
      return -1
  return 0

proc addBig(left: BigNumber, right: BigNumber): BigNumber =
  var longest = left.len
  if right.len > longest:
    longest = right.len
  result = newSeq[int32](longest + 1)
  var carry: int64 = 0
  let baseValue = int64(limbBase)
  for index in 0 .. longest - 1:
    var combined = carry
    if index < left.len:
      combined = combined + int64(left[index])
    if index < right.len:
      combined = combined + int64(right[index])
    result[index] = int32(combined mod baseValue)
    carry = combined div baseValue
  if carry > 0:
    result[longest] = int32(carry)
  trimBig(result)

proc subtractBig(left: BigNumber, right: BigNumber): BigNumber =
  result = newSeq[int32](left.len)
  var borrow: int64 = 0
  let baseValue = int64(limbBase)
  for index in 0 .. left.len - 1:
    var difference = int64(left[index]) - borrow
    if index < right.len:
      difference = difference - int64(right[index])
    if difference < 0:
      difference = difference + baseValue
      borrow = 1
    else:
      borrow = 0
    result[index] = int32(difference)
  trimBig(result)

proc multiplyBig(left: BigNumber, right: BigNumber): BigNumber =
  if left.len == 0 or right.len == 0:
    return @[]
  var answer = newSeq[int32](left.len + right.len + 1)
  let baseValue = int64(limbBase)
  for leftIndex in 0 .. left.len - 1:
    let leftValue = int64(left[leftIndex])
    if leftValue == 0:
      continue
    var carry: int64 = 0
    for rightIndex in 0 .. right.len - 1:
      let slot = leftIndex + rightIndex
      let combined = int64(answer[slot]) + leftValue * int64(right[rightIndex]) + carry
      answer[slot] = int32(combined mod baseValue)
      carry = combined div baseValue
    var slot = leftIndex + right.len
    while carry > 0:
      let combined = int64(answer[slot]) + carry
      answer[slot] = int32(combined mod baseValue)
      carry = combined div baseValue
      inc slot
  trimBig(answer)
  return answer

proc multiplySmallBig(value: var BigNumber, factor: int64) =
  var carry: int64 = 0
  let baseValue = int64(limbBase)
  for index in 0 .. value.len - 1:
    let combined = int64(value[index]) * factor + carry
    value[index] = int32(combined mod baseValue)
    carry = combined div baseValue
  while carry > 0:
    value.add int32(carry mod baseValue)
    carry = carry div baseValue

proc multiplyByPowerOfTenBig(value: BigNumber, digitCount: int): BigNumber =
  result = @[]
  if value.len == 0:
    return
  let limbShift = digitCount div 9
  let digitRemainder = digitCount mod 9
  result = newSeq[int32](value.len + limbShift)
  for index in 0 .. value.len - 1:
    result[index + limbShift] = value[index]
  if digitRemainder > 0:
    var factor: int64 = 1
    for _ in 1 .. digitRemainder:
      factor = factor * 10
    multiplySmallBig(result, factor)
  trimBig(result)

proc divideByPowerOfTenBig(value: BigNumber, digitCount: int): BigNumber =
  result = @[]
  let limbShift = digitCount div 9
  if value.len <= limbShift:
    return
  result = newSeq[int32](value.len - limbShift)
  for index in limbShift .. value.len - 1:
    result[index - limbShift] = value[index]
  let digitRemainder = digitCount mod 9
  if digitRemainder > 0:
    var divisor: int64 = 1
    for _ in 1 .. digitRemainder:
      divisor = divisor * 10
    var remainder: int64 = 0
    let baseValue = int64(limbBase)
    if result.len > 0:
      for index in countdown(result.len - 1, 0):
        let current = remainder * baseValue + int64(result[index])
        result[index] = int32(current div divisor)
        remainder = current mod divisor
  trimBig(result)

proc multiplyFixedBig(left: BigNumber, right: BigNumber, scale: int): BigNumber =
  return divideByPowerOfTenBig(multiplyBig(left, right), scale)

proc divideSmallBigInPlace(value: var BigNumber, divisor: int64) =
  var remainder: int64 = 0
  let baseValue = int64(limbBase)
  if value.len > 0:
    for index in countdown(value.len - 1, 0):
      let current = remainder * baseValue + int64(value[index])
      value[index] = int32(current div divisor)
      remainder = current mod divisor
  trimBig(value)

proc bigFromDigits(rawDigits: string): BigNumber =
  result = @[]
  var endPosition = rawDigits.len
  while endPosition > 0:
    var startPosition = endPosition - 9
    if startPosition < 0:
      startPosition = 0
    var chunk: int32 = 0
    for position in startPosition .. endPosition - 1:
      chunk = chunk * 10 + int32(ord(rawDigits[position]) - 48)
    result.add chunk
    endPosition = startPosition
  trimBig(result)

proc bigFromFixed(value: FixedNumber): BigNumber =
  result = @[]
  for index in 0 .. totalLimbs - 1:
    result.add value[index]
  trimBig(result)

proc bigToDecimal(value: BigNumber): string =
  if value.len == 0:
    return "0"
  result = $int64(value[value.len - 1])
  if value.len > 1:
    for index in countdown(value.len - 2, 0):
      var limbValue = int64(value[index])
      var group = ""
      for _ in 0 .. 8:
        group = char(ord('0') + int(limbValue mod 10)) & group
        limbValue = limbValue div 10
      result.add group

proc parseScaledBig(sigDigits: string, sciExp: int64, decimalScale: int): BigNumber =
  let pointShift = sciExp - int64(sigDigits.len - 1) + int64(decimalScale)
  if pointShift >= 0:
    var value = bigFromDigits(sigDigits)
    if pointShift > 0:
      value = multiplyByPowerOfTenBig(value, int(pointShift))
    return value
  let kept = int64(sigDigits.len) + pointShift
  if kept <= 0:
    return @[]
  let prefix = sigDigits[0 ..< int(kept)]
  return bigFromDigits(prefix)

proc reduceBigModuloTurn(sigDigits: string, sciExp: int64): FixedNumber =
  var remainder = parseScaledBig(sigDigits, sciExp, fractionalDigits)
  let turnValue = bigFromFixed(fullTurn)
  if compareBig(remainder, turnValue) >= 0:
    var multiples: seq[BigNumber] = @[]
    multiples.add turnValue
    while true:
      let previous = multiples[multiples.len - 1]
      let nextValue = addBig(previous, previous)
      if compareBig(nextValue, remainder) > 0:
        break
      multiples.add nextValue
    for index in countdown(multiples.len - 1, 0):
      if compareBig(remainder, multiples[index]) >= 0:
        remainder = subtractBig(remainder, multiples[index])
  clearFixed(result)
  var copyCount = remainder.len
  if copyCount > totalLimbs:
    copyCount = totalLimbs
  if copyCount > 0:
    for index in 0 .. copyCount - 1:
      result[index] = remainder[index]

proc parseFixedValue(sigDigits: string, sciExp: int64): FixedNumber =
  clearFixed(result)
  let pointShift = sciExp - int64(sigDigits.len - 1) + int64(fractionalDigits)
  var rawDigits: string
  if pointShift >= 0:
    rawDigits = sigDigits
    for _ in 1 .. int(pointShift):
      rawDigits.add '0'
  else:
    let kept = int64(sigDigits.len) + pointShift
    if kept <= 0:
      return result
    rawDigits = sigDigits[0 ..< int(kept)]
  var limbIndex = 0
  var endPosition = rawDigits.len
  while endPosition > 0 and limbIndex < totalLimbs:
    var startPosition = endPosition - 9
    if startPosition < 0:
      startPosition = 0
    var chunk: int32 = 0
    for position in startPosition .. endPosition - 1:
      chunk = chunk * 10 + int32(ord(rawDigits[position]) - 48)
    result[limbIndex] = chunk
    limbIndex = limbIndex + 1
    endPosition = startPosition

proc appendNineDigits(target: var string, value: int32) =
  var divisor: int64 = 100000000
  let limbValue = int64(value)
  for _ in 0 .. 8:
    target.add char(ord('0') + int((limbValue div divisor) mod 10))
    divisor = divisor div 10

proc formatFixedSignificant(value: FixedNumber): string =
  let topIndex = topLimb(value)
  if topIndex < 0:
    return "0"
  var rendered = $int64(value[topIndex])
  if topIndex > 0:
    for index in countdown(topIndex - 1, 0):
      appendNineDigits(rendered, value[index])
  if rendered.len > outputDigits:
    rendered.setLen(outputDigits)
  var lastIndex = rendered.len - 1
  while lastIndex > 0 and rendered[lastIndex] == '0':
    lastIndex = lastIndex - 1
  rendered.setLen(lastIndex + 1)
  return rendered

proc parseArgument(token: string): ParsedNumber =
  var isNegative = false
  var position = 0
  if position < token.len and token[position] == '-':
    isNegative = true
    position = position + 1
  elif position < token.len and token[position] == '+':
    position = position + 1
  var wholeDigits = ""
  var fractionDigits = ""
  var afterPoint = false
  var inExponent = false
  var exponentNegative = false
  var exponentValue: int64 = 0
  while position < token.len:
    let current = token[position]
    if current == 'e' or current == 'E':
      inExponent = true
    elif inExponent:
      if current == '-':
        exponentNegative = true
      elif current >= '0' and current <= '9':
        exponentValue = exponentValue * 10 + int64(ord(current) - 48)
    elif current == '.':
      afterPoint = true
    elif current >= '0' and current <= '9':
      if afterPoint:
        fractionDigits.add current
      else:
        wholeDigits.add current
    position = position + 1
  if exponentNegative:
    exponentValue = -exponentValue
  let allDigits = wholeDigits & fractionDigits
  var firstSignificant = 0
  while firstSignificant < allDigits.len and allDigits[firstSignificant] == '0':
    firstSignificant = firstSignificant + 1
  if firstSignificant == allDigits.len:
    return (isNegative, "", 0'i64)
  var lastSignificant = allDigits.len - 1
  while allDigits[lastSignificant] == '0':
    lastSignificant = lastSignificant - 1
  let sigDigits = allDigits[firstSignificant .. lastSignificant]
  let strippedTrailing = allDigits.len - 1 - lastSignificant
  let sciExp = exponentValue - int64(fractionDigits.len) + int64(strippedTrailing) + int64(sigDigits.len - 1)
  return (isNegative, sigDigits, sciExp)

proc stripTrailingZeros(text: string): string =
  if text.len == 0:
    return text
  var lastIndex = text.len - 1
  while lastIndex > 0 and text[lastIndex] == '0':
    lastIndex = lastIndex - 1
  if lastIndex == text.len - 1:
    return text
  return text[0 .. lastIndex]

proc decrementDecimal(digits: string): string =
  var characters = digits
  var index = characters.len - 1
  while index >= 0 and characters[index] == '0':
    characters[index] = '9'
    index = index - 1
  if index >= 0:
    characters[index] = char(ord(characters[index]) - 1)
  return characters

proc renderTinySine(isNegative: bool, sigDigits: string, sciExp: int64): string =
  var rendered: string
  if sigDigits.len == 1 and sigDigits[0] == '1':
    rendered = tinyNines
  elif sigDigits.len <= outputDigits:
    var padded = sigDigits
    while padded.len < outputDigits:
      padded.add '0'
    rendered = stripTrailingZeros(decrementDecimal(padded))
  else:
    var nextIndex = outputDigits
    while nextIndex < sigDigits.len and sigDigits[nextIndex] == '0':
      nextIndex = nextIndex + 1
    let tailPlace = int64(nextIndex - 100)
    let boundary = -2 * sciExp
    if tailPlace < boundary - 103:
      rendered = stripTrailingZeros(sigDigits[0 .. outputDigits - 1])
    elif tailPlace > boundary - 99:
      let prefix = sigDigits[0 .. outputDigits - 1]
      let decremented = decrementDecimal(prefix)
      if decremented[0] == '0':
        rendered = tinyNines
      else:
        rendered = stripTrailingZeros(decremented)
    else:
      let decimalScale = 3 * int(-sciExp) + 60
      let argument = parseScaledBig(sigDigits, sciExp, decimalScale)
      let squared = multiplyFixedBig(argument, argument, decimalScale)
      var cubeTerm = multiplyFixedBig(squared, argument, decimalScale)
      divideSmallBigInPlace(cubeTerm, 6)
      let difference = subtractBig(argument, cubeTerm)
      var raw = bigToDecimal(difference)
      if raw.len > outputDigits:
        raw.setLen(outputDigits)
      rendered = stripTrailingZeros(raw)
  if isNegative and rendered != "0":
    return "-" & rendered
  return rendered

proc nextToken(inputData: string, scanPos: var int): string =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  let tokenStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    scanPos = scanPos + 1
  if scanPos == tokenStart:
    return ""
  return inputData[tokenStart ..< scanPos]

proc readAllInput(): string =
  var chunk = newString(readChunkBytes)
  while true:
    let received = readBuffer(stdin, addr chunk[0], chunk.len)
    if received <= 0:
      break
    if received == chunk.len:
      result.add chunk
    else:
      result.add chunk[0 ..< received]

proc main() =
  productWork = newSeq[int64](totalLimbs * 2 + 2)
  for _ in 1 .. outputDigits:
    tinyNines.add '9'
  buildConstants()
  let inputData = readAllInput()
  var scanPos = 0
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  var caseCount = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    caseCount = caseCount * 10 + ord(inputData[scanPos]) - 48
    scanPos = scanPos + 1
  var outputBuffer = ""
  for _ in 1 .. caseCount:
    let argumentToken = nextToken(inputData, scanPos)
    let parsed = parseArgument(argumentToken)
    var rendered: string
    if parsed.sigDigits.len == 0:
      rendered = "0"
    elif parsed.sciExp <= int64(tinyExponentCutoff):
      rendered = renderTinySine(parsed.isNegative, parsed.sigDigits, parsed.sciExp)
    else:
      var value: FixedNumber
      if parsed.sciExp >= 27:
        value = reduceBigModuloTurn(parsed.sigDigits, parsed.sciExp)
      else:
        value = parseFixedValue(parsed.sigDigits, parsed.sciExp)
      value = reduceFullTurn(value)
      var turnSign = false
      if compareFixed(value, circleConstant) >= 0:
        value = subtractFixed(fullTurn, value)
        turnSign = true
      var useCosine = false
      if compareFixed(value, halfCircle) > 0:
        value = subtractFixed(circleConstant, value)
      if compareFixed(value, quarterCircle) > 0:
        value = subtractFixed(halfCircle, value)
        useCosine = true
      let squared = multiplyFixed(value, value)
      var answer: FixedNumber
      if useCosine:
        answer = cosineSeriesFixed(squared)
      else:
        answer = sineSeriesFixed(value, squared)
      rendered = formatFixedSignificant(answer)
      if useCosine and rendered == "1":
        rendered = tinyNines
      if (parsed.isNegative != turnSign) and rendered != "0":
        rendered = "-" & rendered
    outputBuffer.add rendered
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
