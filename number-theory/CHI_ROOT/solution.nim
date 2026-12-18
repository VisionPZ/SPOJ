{.push checks: off.}
{.passC: "-O3".}

const limbBase = 1000000000
const fracLimbs = 24
const totalLimbs = 27
const outputDigits = 101
const guardEnd = 155
const flushBlockBytes = 1 shl 17
const fixedWorkSize = totalLimbs + fracLimbs + 8
const fixedDivisorSize = totalLimbs + 4

type
  FixedNumber = array[totalLimbs, int32]
  BigNumber = seq[int32]

var fixedUnit: FixedNumber
var pivotValue: array[12, FixedNumber]
var pivotLog: array[12, FixedNumber]
var logTen: FixedNumber

proc isZeroFixed(value: FixedNumber): bool =
  for index in 0 ..< totalLimbs:
    if value[index] != 0:
      return false
  return true

proc compareFixed(left: FixedNumber, right: FixedNumber): int =
  for index in countdown(totalLimbs - 1, 0):
    if left[index] > right[index]:
      return 1
    if left[index] < right[index]:
      return -1
  return 0

proc addFixed(left: FixedNumber, right: FixedNumber): FixedNumber =
  var answer: FixedNumber
  var carry: int64 = 0
  for index in 0 ..< totalLimbs:
    let combined = int64(left[index]) + int64(right[index]) + carry
    answer[index] = int32(combined mod int64(limbBase))
    carry = combined div int64(limbBase)
  return answer

proc subtractFixed(left: FixedNumber, right: FixedNumber): FixedNumber =
  var answer: FixedNumber
  var borrow: int64 = 0
  for index in 0 ..< totalLimbs:
    var difference = int64(left[index]) - int64(right[index]) - borrow
    if difference < 0:
      difference = difference + int64(limbBase)
      borrow = 1
    else:
      borrow = 0
    answer[index] = int32(difference)
  return answer

proc addInto(target: var FixedNumber, value: FixedNumber) =
  var carry: int64 = 0
  for index in 0 ..< totalLimbs:
    let combined = int64(target[index]) + int64(value[index]) + carry
    target[index] = int32(combined mod int64(limbBase))
    carry = combined div int64(limbBase)

proc multiplySmallFixed(value: FixedNumber, factor: int64): FixedNumber =
  var answer: FixedNumber
  if factor == 0:
    return answer
  var carry: int64 = 0
  for index in 0 ..< totalLimbs:
    let combined = int64(value[index]) * factor + carry
    answer[index] = int32(combined mod int64(limbBase))
    carry = combined div int64(limbBase)
  return answer

proc divideSmallFixed(value: FixedNumber, divisor: int64): FixedNumber =
  var answer: FixedNumber
  var remainder: int64 = 0
  for index in countdown(totalLimbs - 1, 0):
    let combined = remainder * int64(limbBase) + int64(value[index])
    answer[index] = int32(combined div divisor)
    remainder = combined mod divisor
  return answer

proc multiplyFixed(left: FixedNumber, right: FixedNumber): FixedNumber =
  var leftLow = 0
  while leftLow < totalLimbs and left[leftLow] == 0:
    leftLow = leftLow + 1
  var answer: FixedNumber
  if leftLow == totalLimbs:
    return answer
  var leftTop = totalLimbs - 1
  while left[leftTop] == 0:
    leftTop = leftTop - 1
  var rightLow = 0
  while rightLow < totalLimbs and right[rightLow] == 0:
    rightLow = rightLow + 1
  if rightLow == totalLimbs:
    return answer
  var rightTop = totalLimbs - 1
  while right[rightTop] == 0:
    rightTop = rightTop - 1
  var work: array[fixedWorkSize, int32]
  for leftIndex in leftLow .. leftTop:
    var carry: int64 = 0
    for rightIndex in rightLow .. rightTop:
      let slot = leftIndex + rightIndex
      let combined = int64(work[slot]) + int64(left[leftIndex]) * int64(right[rightIndex]) + carry
      work[slot] = int32(combined mod int64(limbBase))
      carry = combined div int64(limbBase)
    var slot = leftIndex + rightTop + 1
    while carry > 0:
      let combined = int64(work[slot]) + carry
      work[slot] = int32(combined mod int64(limbBase))
      carry = combined div int64(limbBase)
      slot = slot + 1
  for index in 0 ..< totalLimbs:
    answer[index] = work[index + fracLimbs]
  return answer

proc subtractProduct(window: var array[fixedWorkSize, int32], divisor: array[fixedDivisorSize, int32], divisorLength: int, factor: int64): bool =
  let savedTop = window[divisorLength]
  var carry: int64 = 0
  var borrow: int64 = 0
  for index in 0 ..< divisorLength:
    let productPart = int64(divisor[index]) * factor + carry
    carry = productPart div int64(limbBase)
    let productLimb = int32(productPart mod int64(limbBase))
    var difference = int64(window[index]) - int64(productLimb) - borrow
    if difference < 0:
      difference = difference + int64(limbBase)
      borrow = 1
    else:
      borrow = 0
    window[index] = int32(difference)
  let top = int64(window[divisorLength]) - carry - borrow
  if top < 0:
    var carried: int64 = 0
    for index in 0 ..< divisorLength:
      let combined = int64(window[index]) + int64(divisor[index]) * factor + carried
      window[index] = int32(combined mod int64(limbBase))
      carried = combined div int64(limbBase)
    window[divisorLength] = savedTop
    return false
  window[divisorLength] = int32(top)
  return true

proc divideFixed(numerator: FixedNumber, denominator: FixedNumber): FixedNumber =
  var answer: FixedNumber
  var divisorTop = totalLimbs - 1
  while divisorTop >= 0 and denominator[divisorTop] == 0:
    divisorTop = divisorTop - 1
  if divisorTop < 0:
    return answer
  var numeratorTop = totalLimbs - 1
  while numeratorTop >= 0 and numerator[numeratorTop] == 0:
    numeratorTop = numeratorTop - 1
  if numeratorTop < 0:
    return answer
  let scaleFactor = int32(int64(limbBase) div (int64(denominator[divisorTop]) + 1))
  var divisor: array[fixedDivisorSize, int32]
  var carry: int64 = 0
  for index in 0 .. divisorTop:
    let combined = int64(denominator[index]) * int64(scaleFactor) + carry
    divisor[index] = int32(combined mod int64(limbBase))
    carry = combined div int64(limbBase)
  var divisorLength = divisorTop + 1
  while carry > 0:
    divisor[divisorLength] = int32(carry mod int64(limbBase))
    carry = carry div int64(limbBase)
    divisorLength = divisorLength + 1
  var scaledNumerator: array[totalLimbs + 2, int32]
  carry = 0
  for index in 0 .. numeratorTop:
    let combined = int64(numerator[index]) * int64(scaleFactor) + carry
    scaledNumerator[index] = int32(combined mod int64(limbBase))
    carry = combined div int64(limbBase)
  var numeratorLength = numeratorTop + 1
  while carry > 0:
    scaledNumerator[numeratorLength] = int32(carry mod int64(limbBase))
    carry = carry div int64(limbBase)
    numeratorLength = numeratorLength + 1
  var dividend: array[fixedWorkSize, int32]
  for index in 0 ..< numeratorLength:
    dividend[index + fracLimbs] = scaledNumerator[index]
  let dividendLength = numeratorLength + fracLimbs
  if dividendLength < divisorLength:
    return answer
  let quotientLength = dividendLength - divisorLength + 1
  var quotient: array[fixedWorkSize, int32]
  var window: array[fixedWorkSize, int32]
  for index in 0 .. divisorLength - 2:
    window[index] = dividend[quotientLength + index]
  for position in countdown(quotientLength - 1, 0):
    for index in countdown(divisorLength, 1):
      window[index] = window[index - 1]
    window[0] = dividend[position]
    var estimate = (int64(window[divisorLength]) * int64(limbBase) + int64(window[divisorLength - 1])) div int64(divisor[divisorLength - 1])
    if estimate >= int64(limbBase):
      estimate = int64(limbBase) - 1
    while estimate > 0 and not subtractProduct(window, divisor, divisorLength, estimate):
      estimate = estimate - 1
    quotient[position] = int32(estimate)
  for index in 0 ..< totalLimbs:
    if index < quotientLength:
      answer[index] = quotient[index]
  return answer

proc computePivotLog(divisor: int64): FixedNumber =
  let seriesRatio = divideSmallFixed(fixedUnit, divisor)
  var seriesTotal = seriesRatio
  var seriesTerm = seriesRatio
  let ratioSquared = multiplyFixed(seriesRatio, seriesRatio)
  var oddDenominator: int64 = 3
  while true:
    seriesTerm = multiplyFixed(seriesTerm, ratioSquared)
    if isZeroFixed(seriesTerm):
      break
    let seriesPiece = divideSmallFixed(seriesTerm, oddDenominator)
    if isZeroFixed(seriesPiece):
      break
    addInto(seriesTotal, seriesPiece)
    oddDenominator = oddDenominator + 2
  return multiplySmallFixed(seriesTotal, 2)

proc initializeConstants() =
  fixedUnit[fracLimbs] = int32(1)
  for exponentShift in 0 .. 11:
    let denominator = int64(1 shl (exponentShift + 1)) + 1
    pivotLog[exponentShift] = computePivotLog(denominator)
    let fractionPart = divideSmallFixed(fixedUnit, int64(1 shl exponentShift))
    pivotValue[exponentShift] = addFixed(fixedUnit, fractionPart)
  logTen = addFixed(multiplySmallFixed(pivotLog[0], 3), pivotLog[2])

proc loadMantissa(significantDigits: string): FixedNumber =
  var answer: FixedNumber
  answer[fracLimbs] = int32(ord(significantDigits[0]) - 48)
  let available = significantDigits.len
  for limbIndex in countdown(fracLimbs - 1, 0):
    var groupValue: int32 = 0
    let groupStart = 1 + (fracLimbs - 1 - limbIndex) * 9
    for offset in 0 .. 8:
      groupValue = groupValue * 10
      let digitPosition = groupStart + offset
      if digitPosition < available:
        groupValue = groupValue + int32(ord(significantDigits[digitPosition]) - 48)
    answer[limbIndex] = groupValue
  return answer

proc parseArgument(token: string): tuple[digits: string, rawExp: int64] =
  var wholeDigits = ""
  var fractionDigits = ""
  var exponentValue: int64 = 0
  var exponentSign: int64 = 1
  var fractionMode = false
  var exponentMode = false
  for character in token:
    if character == 'e' or character == 'E':
      exponentMode = true
    elif exponentMode:
      if character == '-':
        exponentSign = -1
      elif character >= '0' and character <= '9':
        exponentValue = exponentValue * 10 + int64(ord(character) - 48)
    elif character == '.':
      fractionMode = true
    elif character == '+' or character == '-':
      discard
    elif character >= '0' and character <= '9':
      if fractionMode:
        fractionDigits.add character
      else:
        wholeDigits.add character
  let fractionLength = fractionDigits.len
  let combinedDigits = wholeDigits & fractionDigits
  var start = 0
  while start < combinedDigits.len and combinedDigits[start] == '0':
    start = start + 1
  if start == combinedDigits.len:
    return ("", 0'i64)
  var finish = combinedDigits.len - 1
  while combinedDigits[finish] == '0':
    finish = finish - 1
  let significantDigits = combinedDigits[start .. finish]
  let strippedTrailingZeros = combinedDigits.len - 1 - finish
  let rawExponent = exponentValue * exponentSign - int64(fractionLength) + int64(strippedTrailingZeros)
  return (significantDigits, rawExponent)

proc stripTrailingZeros(text: string): string =
  var finish = text.len - 1
  while finish > 0 and text[finish] == '0':
    finish = finish - 1
  return text[0 .. finish]

proc incrementPrefix(prefix: string): string =
  var characters = prefix
  var index = characters.len - 1
  while index >= 0 and characters[index] == '9':
    characters[index] = '0'
    index = index - 1
  if index >= 0:
    characters[index] = char(ord(characters[index]) + 1)
    return characters
  return "1" & characters

proc decrementPrefix(prefix: string): string =
  var allZeroAfterFirst = true
  for index in 1 ..< prefix.len:
    if prefix[index] != '0':
      allZeroAfterFirst = false
      break
  if prefix[0] == '1' and allZeroAfterFirst:
    var nines = ""
    for _ in 0 ..< prefix.len:
      nines.add '9'
    return nines
  var characters = prefix
  var index = characters.len - 1
  while index >= 0 and characters[index] == '0':
    characters[index] = '9'
    index = index - 1
  if index >= 0:
    characters[index] = char(ord(characters[index]) - 1)
  return characters

proc trimBig(value: var BigNumber) =
  while value.len > 0 and value[value.len - 1] == 0:
    value.setLen(value.len - 1)

proc digitsToBig(text: string): BigNumber =
  var value: BigNumber = @[]
  var finish = text.len - 1
  while finish >= 0:
    let start = if finish - 8 >= 0: finish - 8 else: 0
    var groupValue: int64 = 0
    for index in start .. finish:
      groupValue = groupValue * 10 + int64(ord(text[index]) - 48)
    value.add int32(groupValue)
    finish = start - 1
  trimBig(value)
  return value

proc multiplyBig(left: BigNumber, right: BigNumber): BigNumber =
  if left.len == 0 or right.len == 0:
    return @[]
  var answer = newSeq[int32](left.len + right.len + 1)
  for leftIndex in 0 ..< left.len:
    var carry: int64 = 0
    for rightIndex in 0 ..< right.len:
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

proc decimalLength(value: BigNumber): int =
  if value.len == 0:
    return 1
  var topValue = int64(value[value.len - 1])
  var digits = 0
  while topValue > 0:
    digits = digits + 1
    topValue = topValue div 10
  return 9 * (value.len - 1) + digits

proc toDecimalBig(value: BigNumber): string =
  if value.len == 0:
    return "0"
  var rendered = ""
  rendered.add $int64(value[value.len - 1])
  for index in countdown(value.len - 2, 0):
    var limbValue = int64(value[index])
    var group = "000000000"
    for place in countdown(8, 0):
      group[place] = char(48 + int(limbValue mod 10))
      limbValue = limbValue div 10
    rendered.add group
  return rendered

proc compareExactBoundary(candidateDigits: string, degree: int64, significantDigits: string, rawExponent: int64, candidateExponent: int64): bool =
  let deltaExponent = rawExponent - candidateExponent * degree
  let leftExtraZero = if deltaExponent < 0: -deltaExponent else: 0'i64
  let rightExtraZero = if deltaExponent > 0: deltaExponent else: 0'i64
  let targetLength = int64(significantDigits.len) + rightExtraZero
  let maxPowerDigits = targetLength - leftExtraZero
  if maxPowerDigits <= 0:
    return false
  var answer: BigNumber = @[int32(1)]
  var working = digitsToBig(candidateDigits)
  var remaining = degree
  var tooLarge = false
  while remaining > 0:
    if (remaining and 1) == 1:
      if int64(decimalLength(answer)) + int64(decimalLength(working)) - 1 > maxPowerDigits:
        tooLarge = true
        break
      answer = multiplyBig(answer, working)
      if int64(decimalLength(answer)) > maxPowerDigits:
        tooLarge = true
        break
    remaining = remaining shr 1
    if remaining > 0:
      if int64(decimalLength(working)) * 2 - 1 > maxPowerDigits:
        tooLarge = true
        break
      working = multiplyBig(working, working)
      if int64(decimalLength(working)) > maxPowerDigits:
        tooLarge = true
        break
  if tooLarge:
    return false
  let leftText = toDecimalBig(answer)
  let leftLength = int64(leftText.len) + leftExtraZero
  if leftLength != targetLength:
    return leftLength < targetLength
  let totalLength = int(targetLength)
  for index in 0 ..< totalLength:
    let leftCharacter = if index < leftText.len: leftText[index] else: '0'
    let rightCharacter = if index < significantDigits.len: significantDigits[index] else: '0'
    if leftCharacter < rightCharacter:
      return true
    if leftCharacter > rightCharacter:
      return false
  return true

proc fixedToDigits(value: FixedNumber): string =
  var rendered = $int64(value[fracLimbs])
  for limbIndex in countdown(fracLimbs - 1, 0):
    var limbValue = int64(value[limbIndex])
    var group = "000000000"
    for place in countdown(8, 0):
      group[place] = char(48 + int(limbValue mod 10))
      limbValue = limbValue div 10
    rendered.add group
  return rendered

proc nextInteger(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + ord(inputData[scanPos]) - 48
    scanPos = scanPos + 1
  return value

proc nextToken(inputData: string, scanPos: var int): string =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  var token = ""
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    token.add inputData[scanPos]
    scanPos = scanPos + 1
  return token

proc rootAnswer(degree: int64, argumentToken: string): string =
  let parsed = parseArgument(argumentToken)
  let significantDigits = parsed.digits
  let rawExponent = parsed.rawExp
  if significantDigits.len == 0:
    return "0"
  if degree == 1:
    let keepLength = if significantDigits.len < outputDigits: significantDigits.len else: outputDigits
    return stripTrailingZeros(significantDigits[0 ..< keepLength])
  let scientificExponent = rawExponent + int64(significantDigits.len - 1)
  if significantDigits == "1" and (scientificExponent mod degree) == 0:
    return "1"
  var remainder = scientificExponent mod degree
  if remainder < 0:
    remainder = remainder + degree
  let rootExponent = (scientificExponent - remainder) div degree
  var current = loadMantissa(significantDigits)
  var lnMantissa: FixedNumber
  for pivotIndex in 0 .. 11:
    while compareFixed(current, pivotValue[pivotIndex]) >= 0:
      current = multiplySmallFixed(current, int64(1 shl pivotIndex))
      current = divideSmallFixed(current, int64((1 shl pivotIndex) + 1))
      addInto(lnMantissa, pivotLog[pivotIndex])
  let numeratorValue = subtractFixed(current, fixedUnit)
  let denominatorValue = addFixed(current, fixedUnit)
  let atanhRatio = divideFixed(numeratorValue, denominatorValue)
  var seriesTotal = atanhRatio
  var seriesTerm = atanhRatio
  let atanhRatioSquared = multiplyFixed(atanhRatio, atanhRatio)
  var oddDenominator: int64 = 3
  while true:
    seriesTerm = multiplyFixed(seriesTerm, atanhRatioSquared)
    if isZeroFixed(seriesTerm):
      break
    let seriesPiece = divideSmallFixed(seriesTerm, oddDenominator)
    if isZeroFixed(seriesPiece):
      break
    addInto(seriesTotal, seriesPiece)
    oddDenominator = oddDenominator + 2
  addInto(lnMantissa, multiplySmallFixed(seriesTotal, 2))
  var scaledLogarithm = multiplySmallFixed(logTen, remainder)
  addInto(scaledLogarithm, lnMantissa)
  let logQuotient = divideSmallFixed(scaledLogarithm, degree)
  let scaledStep = divideSmallFixed(logQuotient, int64(16384))
  var exponentialTotal = fixedUnit
  var exponentialTerm = fixedUnit
  var factorialIndex: int64 = 1
  while true:
    exponentialTerm = multiplyFixed(exponentialTerm, scaledStep)
    exponentialTerm = divideSmallFixed(exponentialTerm, factorialIndex)
    if isZeroFixed(exponentialTerm):
      break
    addInto(exponentialTotal, exponentialTerm)
    factorialIndex = factorialIndex + 1
  var rootValue = exponentialTotal
  for _ in 0 ..< 14:
    rootValue = multiplyFixed(rootValue, rootValue)
  let yDigits = fixedToDigits(rootValue)
  let integerLength = yDigits.len - fracLimbs * 9
  let effectiveExponent = rootExponent + int64(integerLength - 1)
  let leadingDigits = yDigits[0 ..< outputDigits]
  var guardAllZero = true
  var guardAllNine = true
  for index in outputDigits .. guardEnd:
    if yDigits[index] != '0':
      guardAllZero = false
    if yDigits[index] != '9':
      guardAllNine = false
  if not guardAllZero and not guardAllNine:
    return stripTrailingZeros(leadingDigits)
  var candidateDigits: string
  var candidateExponent: int64
  var fallbackDigits: string
  if guardAllNine:
    let incremented = incrementPrefix(leadingDigits)
    if incremented.len == outputDigits + 1:
      candidateDigits = "1"
      candidateExponent = effectiveExponent + 1
      fallbackDigits = leadingDigits
    else:
      candidateDigits = stripTrailingZeros(incremented)
      candidateExponent = effectiveExponent - int64(candidateDigits.len - 1)
      fallbackDigits = stripTrailingZeros(leadingDigits)
  else:
    candidateDigits = stripTrailingZeros(leadingDigits)
    candidateExponent = effectiveExponent - int64(candidateDigits.len - 1)
    fallbackDigits = stripTrailingZeros(decrementPrefix(leadingDigits))
  var candidateFits: bool
  if candidateDigits == "1":
    candidateFits = candidateExponent * degree <= scientificExponent
  else:
    let deltaExponent = rawExponent - candidateExponent * degree
    let rightExtraZero = if deltaExponent > 0: deltaExponent else: 0'i64
    let targetLength = int64(significantDigits.len) + rightExtraZero
    if degree <= 200000'i64 and degree * int64(candidateDigits.len - 1) <= 45000'i64 and targetLength <= 45000'i64:
      candidateFits = compareExactBoundary(candidateDigits, degree, significantDigits, rawExponent, candidateExponent)
    else:
      candidateFits = true
  if candidateFits:
    return candidateDigits
  return fallbackDigits

proc main() =
  initializeConstants()
  var inputData = ""
  var chunk: array[65536, char]
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], chunk.len)
    if bytesRead <= 0:
      break
    for index in 0 ..< bytesRead:
      inputData.add chunk[index]
  var scanPos = 0
  let caseCount = nextInteger(inputData, scanPos)
  var outputBuffer = ""
  for _ in 0 ..< caseCount:
    let degreeValue = nextInteger(inputData, scanPos)
    let argumentToken = nextToken(inputData, scanPos)
    outputBuffer.add rootAnswer(int64(degreeValue), argumentToken)
    outputBuffer.add "\n"
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
