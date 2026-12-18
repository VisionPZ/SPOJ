# CHI_ROOT — n-th root (SPOJ)

<https://www.spoj.com/problems/CHI_ROOT/>

## Problem

Each test case asks for the first 101 significant digits of the positive degree-th root of a decimal value. The answer keeps digits only, with leading and trailing zeros removed.

The input starts with a case count. Each case gives a positive 32-bit degree and one decimal value in plain or exponent notation. The output prints one answer per line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | not stated; the stress suite uses 2000 |
| Degree | positive 32-bit integer |
| Input value | decimal in plain or exponent notation |
| Output digits | first 101 significant digits, truncated, trailing zeros removed |
| Judge limit | 1000 ms, 1536 MB |

The wide degree and exponent ranges drive a fixed-size design.

The sample case:

```
4
3 2
4 16
2 5
2 3.1415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679
```

```
12599210498948731647672106072782283505702514647015079800819751121552996765139594837293965624362550941
2
22360679774997896964091736687312762354406183596115257242708972454105209256378048994144144083787822749
17724538509055160272981674833411451827975494561223871282138077898529112845910321813749506567385446653
```

The sample shows fractional digits, an exact root, and a long input value.

## Idea

The trick is to split the decimal exponent by the degree and keep the remainder. Then only a small mantissa needs a fractional power. Think of splitting a tray of zeroes into equal groups: whole groups move to the exponent, and leftover groups stay inside the mantissa.

The program parses each value into significant digits and an exponent. It writes the value as m times 10^s, with m between 1 and 10. Writing s as rootExponent times degree plus remainder keeps the fractional power between 1 and 10.

It computes y = exp((ln m + remainder * ln 10) / degree) in fixed point. Twelve precomputed pivots 1 + 2^-k reduce m near 1 before an atanh series gives ln m. A halved exponential series and 14 squarings produce y. The code then checks 55 guard digits and verifies exact boundaries with big integers.

Each case uses about a hundred fixed products over 27 limbs. A float path loses the required digits, and a Newton path repeats long division with variable precision. Fixed 27-limb storage keeps every case fast and allocation-free.

## Why It Works

1. Parsing removes leading and trailing zeros and records the matching exponent.
2. The split x = (m * 10^remainder) * 10^rootExponent leaves y in [1, 10).
3. Each pivot update divides the current value by 1 + 2^-k and adds ln(1 + 2^-k).
4. Twelve pivots drive the current value below 1 + 1/2048, so the atanh series converges quickly.
5. The identity ln(1 + 2^-k) = 2 atanh(1 / (2^(k+1) + 1)) avoids general division in the tables.
6. ln 10 equals 3 ln 2 plus ln(5/4), which are pivot logs 0 and 2.
7. exp(u) equals exp(u / 16384) raised to the 16384th power; 14 squarings restore it.
8. Mixed guard digits accept the leading 101 digits; all-zero or all-nine guards trigger an exact test.
9. Exact tests compare candidate^degree against the parsed input using integer limbs.
10. Output keeps the first 101 digits and strips trailing zeros.

The main terms:

| Term | Meaning |
|---|---|
| `significantDigits` | nonzero digits after stripping leading and trailing zeros |
| `rawExponent` | exponent of the last stored digit |
| `scientificExponent` | exponent of the leading digit |
| `remainder` | scientificExponent modulo degree |
| `rootExponent` | quotient after removing the remainder |
| `pivotValue[k]` | threshold 1 + 2^-k |
| `pivotLog[k]` | ln(1 + 2^-k) |
| `atanhRatio` | (current - 1) / (current + 1) |
| `logTen` | 3 ln 2 + ln(5/4) |

The table names every intermediate value used by the code.

A script-generated trace for degree 3 and input 0.00172800:

```
degree = 3, input = 0.00172800
significantDigits = "1728", rawExponent = -6, scientificExponent = -3
remainder = 0, rootExponent = -1
mantissa = 1.728
ln(mantissa) = 0.54696467038186387864
u = 0.18232155679395462621
y = exp(u) = 1.20000000000000000000...
leading digits = "1200000000...", guard digits = "0000000000..."
candidateDigits = "12", candidateExponent = -2
candidate^3 = 1728 * 10^-6 equals the input
answer = "12"
```

The trace ends at the exact root 0.12, so the answer is the two digits 12.

The fixed scale keeps 216 fractional digits, while the guard block stops at digit 156. Rounding errors stay far below the guard block. When the guard block is all zeros or all nines, the exact test decides between the candidate and the fallback. Exact terminating roots then print their short digit string.

## Code

**Fixed-point storage.** The type holds 27 base-1e9 limbs with 24 fractional limbs.

```nim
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
```

Two integer headroom limbs hold carries and scales up to ten. Math runs on stack arrays and allocates no heap memory.

**Small fixed-point helpers.** These functions cover comparison, addition, subtraction, and scalar multiplication or division.

```nim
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
```

Each loop visits 27 limbs, so cost is 27 operations. Scalar division carries a 64-bit remainder from top to bottom. Zero checks and comparisons stop at the first differing limb.

**Fixed-point multiplication.** The bounds skip zero limbs and add carry inline.

```nim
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
```

The inner loop adds a product, an existing slot, and a carry in 64 bits. Bounds skip zero limbs, and low work limbs drop cleanly. Each call costs at most 24 times 24 limb products.

**Fixed-point division.** Normalization prepares the divisor for long division.

```nim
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
```

Normalization scales the divisor so its top limb is large. Each quotient limb is estimated, then corrected by trial subtraction. The per-case division costs roughly 27 times 27 limb steps.

**Logarithm pivots and mantissa loading.** Startup builds the tables, and the loader places digits into limbs.

```nim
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
```

The atanh series uses only small integer division. Startup computes 12 pivot values and logs once. ln 10 is 3 ln 2 plus ln(5/4). The loader places the first 217 digits into fixed limbs.

**Parsing and prefix edits.** The parser normalizes the input token, and prefix helpers handle boundary candidates.

```nim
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
```

The parser accepts plain decimals, plus signs, and exponent markers. Leading and trailing zeros leave the significant digits and adjust the exponent. Prefix helpers increment or decrement the 101-digit leading block. A rollover from all nines becomes one followed by zeros.

**Exact boundary check.** BigNumber runs only when the guard block needs proof.

```nim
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
```

BigNumber appears only for rare guard-boundary checks. Binary exponentiation stops once a power exceeds the target length. The compare uses padded digit strings without allocating shifted arrays.

**Formatting and input helpers.** These routines render fixed digits and scan the input buffer.

```nim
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
```

Formatting prints the integer limb and 24 nine-digit groups. Input helpers walk one shared string by index. Token scanning keeps the full decimal token for parsing.

**Root computation.** One proc converts degree and token into the answer string.

```nim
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
```

The exponent split fixes the root scale before logarithm work. The pivot loop reduces the mantissa below 1 + 1/2048. Guard digits decide when an exact integer check is needed. Answers strip trailing zeros after truncating to 101 digits.

**Bulk input and buffered output.** The driver reads all stdin once and flushes output blocks.

```nim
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
```

One read loop fills a single input string from stdin chunks. Answers append to one buffer and flush at 128 KiB. A final write emits any remaining bytes.

## Complexity

The cost per case stays bounded because every fixed limb array has 27 entries.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Precomputation | 12 pivot logs once | constant arrays |
| Per case | about 100 fixed products and one 27-limb division | constant stack arrays |
| Output | one write per 128 KiB block | block buffer |

Precomputation happens once, and each case touches only constant-size arrays.

| Measure | Big O |
|---|---|
| Time | O(B + C * L^2) for B input bytes, C cases, and L = 27 limbs |
| Space | O(B + L) bytes |

A naive floating-point root loses digits after about 16 places. A BigNumber Newton path works with growing heap arrays and long divisions. The fixed 27-limb design keeps time per case constant and memory bounded by the input buffer.
