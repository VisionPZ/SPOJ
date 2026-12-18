# CHI_SIN — The real sine (SPOJ)

<https://www.spoj.com/problems/CHI_SIN/>

## Problem
The program reads a list of decimal real numbers and prints the first 101 significant digits of each number's sine.
The first token is the case count.
The next tokens are decimal arguments with optional sign and exponent notation.
Each answer sits on its own line with no decimal point and no trailing zeros.
Zero prints as `0`.
A negative sine starts with `-`.

The table lists the numeric contract and the judge limit.

| item | value |
|---|---|
| input | count token, then decimal arguments |
| output | 101 significant digits per argument |
| working scale | 270 fractional digits |
| rounding | truncation after 101 digits |
| judge limit | 1000 ms, 1536 MB |

The 270-digit scale leaves over 160 guard digits for a 101-digit answer.

Sample input:

    2
    0
    1.5707963267948966

Sample output:

    0
    99999999999999999999999999999999981507813299633318447401631655066443910339246693874482714867916134939

## Idea
Compute a sine like folding a long strip onto one short quarter, then adding a few shrinking corrections.
The program stores each number in one fixed `FixedNumber` array of 34 base-10^9 limbs.
Thirty limbs hold fractional digits down to 10^-270.
It computes pi once with Machin's formula, reflects the angle into `[0, quarterCircle]`, and sums a Taylor series until the term becomes zero.
Each normal case costs one square, a few reflections, and about 75 short terms.
A direct series over the whole circle needs many more terms per case.
The fixed width makes every normal case cheap and bounded.

## Why It Works
1. `parseArgument` turns a token into a sign, `sigDigits`, and `sciExp`; then |x| = m * 10^sciExp with 1 <= m < 10.
2. `buildConstants` computes pi from Machin's formula at 270 fractional digits and derives half, quarter, and full turns.
3. `reduceFullTurn` subtracts full turns with a doubling table; reflections then map the angle to `[0, quarterCircle]`.
4. `sineSeriesFixed` and `cosineSeriesFixed` shrink each term by `squared` divided by the next factorial pair.
5. Both loops stop only when the truncated fixed term is all zero, so near half-turn gaps keep full accuracy.
6. `renderTinySine` applies x - x^3/6 for `sciExp` <= -55, where the relative change is below 1.7e-109.
7. `formatFixedSignificant` prints the first 101 digits of the scaled integer and removes trailing zeros.

The table names each mathematical piece and its role.

| component | formula | role |
|---|---|---|
| `circleConstant` | 16 atan(1/5) - 4 atan(1/239) | pi at 270 fractional digits |
| `fullTurn` | 2 * `circleConstant` | modulus for turn reduction |
| `sineSeriesFixed` | sum (-1)^k x^(2k+1) / (2k+1)! | sine on the first eighth turn |
| `cosineSeriesFixed` | sum (-1)^k x^(2k) / (2k)! | cosine near half turn |
| `renderTinySine` | x - x^3/6 | fast path for tiny inputs |

Each piece keeps the fixed 270-digit grid exact enough for 101 output digits.

For the input `0.5`, the angle lies below `quarterCircle`, so no reflection changes the sine.
The first terms are x = 0.5, x^3/6 = 0.0208333333..., and x^5/120 = 0.0002604166....
The alternating sum approaches 0.47942553860420300027....
The program truncates to 101 significant digits and prints 47942553860420300027328793521557138808180336794060067518861661312553500028781483220963127468434826908.

All arithmetic truncates downward at 10^-270.
This error stays far below the 101st output digit.
The tiny path decides whether x^3/6 or a later tail digit flips the last printed digit.
For the five-digit crossover band it computes x - x^3/6 in a scaled `BigNumber`.
## Code

The blocks below are copied verbatim from `solution.nim`.
**Constants and storage.** One concrete 34-limb array holds every fixed-point value.
- The scale is 30 fractional base-10^9 limbs, or 270 decimal digits.
- The remaining limbs give room for integer folds and products.
- `BigNumber` handles only the tiny crossover buffer and huge reductions.

```nim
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
```
**Addition, subtraction, and multiplication.** Bounds skip empty limbs, and batching keeps carries inside `int64`.
- `normalizeProductWork` folds eight product rows before dividing by the base.
- Bounds `[low..top]` cut each product to its live limbs.
- `multiplyFixed` writes only the 34 result limbs.

```nim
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
```
**Residual series.** Each loop ends at the first all-zero term.
- `sineSeriesFixed` divides by `(2n)(2n+1)` and alternates signs.
- `cosineSeriesFixed` starts from one and divides by `(2n-1)(2n)`.
- Truncation happens on the 270-digit grid after every step.

```nim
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
```
**Constants and turn reduction.** Machin's formula runs once; the doubling table covers many turns.
- `arctangentInverse` evaluates atan(1/d) with alternating odd terms.
- `buildConstants` forms pi, half turn, quarter turn, and full turn.
- `fullTurnMultiples` powers of two allow greedy subtraction of turns.

```nim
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
```
**Huge turn reduction.** Large exponents reduce modulo one full turn before entering the fixed path.
- `reduceBigModuloTurn` parses the scaled value into `BigNumber`.
- A doubling table subtracts the largest turn multiples first.
- The remainder fits back into 34 limbs because it is below one full turn.

```nim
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
```
**Parsing and formatting.** Tokens become normalized significant digits, and answers become 101 digits.
- `parseArgument` accepts signs, decimals, and exponent notation.
- Leading and trailing zeros are removed from the digit stream.
- `formatFixedSignificant` takes the first 101 digits and strips trailing zeros.

```nim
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
```
**Tiny arguments.** Small inputs use one subtraction instead of the full series.
- Case A handles a leading one with 101 nines.
- Case B pads short digits, decrements by one, and strips zeros.
- Case C compares the tail digit place with the cube term and uses `BigNumber` in the narrow band.

```nim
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
```
**Driver.** Bulk input is scanned once, each case is reduced and evaluated, and output flushes in blocks.
- `readAllInput` reads stdin in 64 KiB chunks.
- `outputBuffer` flushes at 128 KiB and at end of input.
- `main` routes zero, tiny, huge, and normal arguments to their paths.
- Reflections set `turnSign` and `useCosine` before the final series.

```nim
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
```
## Complexity
The table lists time and space for each phase.

| phase | time | space |
|---|---|---|
| startup constants | bounded Machin series over 34 limbs | constant |
| normal case | one square and about 75 series terms over 34 limbs | constant |
| tiny case | string scan, decrement, or narrow `BigNumber` crossover | O(d) in digit count d |
| total | O(n) for n normal cases | O(1) for normal cases |

Startup cost is constant because the limb width is fixed.
A normal case takes O(1) time and O(1) space; n normal cases take O(n) total time.
The rare tiny crossover uses O(d^2) time and O(d) space for its scaled buffer.
A naive full-angle Taylor series at 380 digits needs many more terms and limbs per case.
