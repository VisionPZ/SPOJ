# TMB — Thousands ByteMan March (SPOJ)

<https://www.spoj.com/problems/TMB/>

## Problem

Count the set partitions of N times K distinct people into teams of one common size, over every common size that divides the total. Print the exact count, since it can exceed 64 bits.

Input starts with the test count. Each next line holds the bus count N and the common bus capacity K. Print one exact integer per line.

| item | bound |
|---|---|
| test count | 1 to 100 |
| bus count N | 1 to 100 |
| capacity K | 1 to 100 |
| total people | up to 10000 |
| judge limit | 2500 ms, 1536 MB |

The exact output drives the design because no modulus is given.

Sample input:

```
3
2 2
1 6
2 3
```

Sample output:

```
5
27
27
```

Six people give 27 in both bus layouts.

## Idea

The answer is a sum of uniform set partitions, one term per team size. Build each term from its prime factors, like factoring a number before multiplying it back. A sieve supplies every prime exponent, so the program never divides huge factorials.

A second saving covers the test cases. When another total uses the same team size, its term equals the previous one times the binomials of the new groups.

The takeaway: sieve the exponents, then reuse each team-size term across totals.

## Why It Works

1. A team size d must divide the total n, so only divisors matter.
2. The term for size d is `n! / ((d!)^m * m!)`, where m = n/d is the group count.
3. The exponent of a prime p in k! is `floor(k/p) + floor(k/p^2) + ...`, so three Legendre counts give the exponent in one term.
4. Every exponent is at least zero because the term is a whole number.
5. The term equals the product of `p` raised to its exponent, over all primes up to n.
6. For one fixed d, a later total adds whole groups, and each added group multiplies the term by `binomial(m*d-1, d-1)`.
7. Totals run in increasing order, so a later total extends the chain of every team size it divides.
8. The answer for a total is the sum of its team-size terms.

| term | meaning |
|---|---|
| `totalSize` | N times K people |
| `groupSize` | one common team size d |
| `groupMultiple` | number of teams, m = n/d |
| `legendre` | exponent of a prime in k! |
| `buildPrimeTerm` | first term for a team size |
| `addDivisorTerm` | one term, built or extended |
| `termForDivisor` | last term seen for each team size |

The table names the helpers and the shared state.

A script trace for six people follows:

```
divisor 1: 720/(1^6 * 720) = 1
divisor 2: 720/(2^3 * 6) = 15
divisor 3: 720/(6^2 * 2) = 10
divisor 6: 720/(720 * 1) = 1
sum = 27
```

The trace matches both six-person sample cases.

## Code

**Big integer limbs.** Every value is a little-endian list of base 10^9 limbs.

```nim
{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const digitBaseValue = 1000000000'i64
const maximumTotal = 10000

proc normalizeDigits(digits: var seq[int32]) =
  while digits.len > 0 and digits[digits.len - 1] == 0:
    digits.setLen(digits.len - 1)
  if digits.len == 0:
    digits.add 0

proc addBigNumbers(result: var seq[int32], other: seq[int32]) =
  if result.len < other.len:
    result.setLen(other.len)
  var carryValue = 0'i64
  for digitIndex in 0 .. other.len - 1:
    let sumValue = int64(result[digitIndex]) + int64(other[digitIndex]) + carryValue
    result[digitIndex] = int32(sumValue mod digitBaseValue)
    carryValue = sumValue div digitBaseValue
  var extensionIndex = other.len
  while carryValue > 0:
    if extensionIndex >= result.len:
      result.add 0
    let sumValue = int64(result[extensionIndex]) + carryValue
    result[extensionIndex] = int32(sumValue mod digitBaseValue)
    carryValue = sumValue div digitBaseValue
    extensionIndex += 1

proc multiplyBySmall(digits: var seq[int32], factor: int64) =
  if factor == 1: return
  var carryValue = 0'i64
  for digitIndex in 0 ..< digits.len:
    let productValue = int64(digits[digitIndex]) * factor + carryValue
    digits[digitIndex] = int32(productValue mod digitBaseValue)
    carryValue = productValue div digitBaseValue
  while carryValue > 0:
    digits.add int32(carryValue mod digitBaseValue)
    carryValue = carryValue div digitBaseValue
  normalizeDigits(digits)

proc divideBySmall(digits: var seq[int32], divisor: int64) =
  var remainderValue = 0'i64
  for digitIndex in countdown(digits.len - 1, 0):
    let currentValue = remainderValue * digitBaseValue + int64(digits[digitIndex])
    digits[digitIndex] = int32(currentValue div divisor)
    remainderValue = currentValue mod divisor
  normalizeDigits(digits)

proc digitsToString(digits: seq[int32]): string =
  var text = $digits[digits.len - 1]
  for digitIndex in countdown(digits.len - 2, 0):
    var blockText = $digits[digitIndex]
    while blockText.len < 9:
      blockText = "0" & blockText
    text.add blockText
  return text
```

Each limb stays below the base, so one product plus a carry fits in 64 bits.
Decimal output pads every lower limb to nine places.

**In-place multiplication.** The hot loop multiplies the running number without a fresh buffer.

```nim
var scratchDigits = newSeq[int32](0)

proc multiplyInto(accumulator: var seq[int32], factor: seq[int32]) =
  let factorLength = factor.len
  let oldLength = accumulator.len
  if factorLength == 1:
    multiplyBySmall(accumulator, int64(factor[0]))
    return
  if factorLength <= 8:
    var saved: array[8, int64]
    var carryValue = 0'i64
    accumulator.setLen(oldLength + factorLength)
    for digitIndex in 0 ..< oldLength + factorLength:
      let currentOld = if digitIndex < oldLength: int64(accumulator[digitIndex]) else: 0'i64
      var productValue = carryValue + currentOld * int64(factor[0])
      var slot = 0
      while slot < factorLength - 1:
        productValue += saved[slot] * int64(factor[slot + 1])
        slot += 1
      accumulator[digitIndex] = int32(productValue mod digitBaseValue)
      carryValue = productValue div digitBaseValue
      var moveIndex = 7
      while moveIndex > 0:
        saved[moveIndex] = saved[moveIndex - 1]
        moveIndex -= 1
      saved[0] = currentOld
    while carryValue > 0:
      accumulator.add int32(carryValue mod digitBaseValue)
      carryValue = carryValue div digitBaseValue
    normalizeDigits(accumulator)
    return
  let resultLength = oldLength + factorLength + 1
  if scratchDigits.len < resultLength:
    scratchDigits.setLen(resultLength)
  for index in 0 ..< resultLength:
    scratchDigits[index] = 0
  for factorIndex in 0 ..< factorLength:
    let factorValue = int64(factor[factorIndex])
    var carryValue = 0'i64
    for digitIndex in 0 ..< oldLength:
      let productValue = int64(scratchDigits[digitIndex + factorIndex]) +
                         int64(accumulator[digitIndex]) * factorValue + carryValue
      scratchDigits[digitIndex + factorIndex] = int32(productValue mod digitBaseValue)
      carryValue = productValue div digitBaseValue
    var position = factorIndex + oldLength
    while carryValue > 0:
      let productValue = int64(scratchDigits[position]) + carryValue
      scratchDigits[position] = int32(productValue mod digitBaseValue)
      carryValue = productValue div digitBaseValue
      position += 1
  accumulator.setLen(resultLength)
  for index in 0 ..< resultLength:
    accumulator[index] = scratchDigits[index]
  normalizeDigits(accumulator)
```

A one-limb factor multiplies in place with a single carry.
A factor of at most eight limbs keeps the last eight old limbs in a small window, so eight products stay inside 64 bits.
A wider factor falls back to one scratch buffer that is reused.

**Prime exponents.** A sieve supplies the primes, and Legendre counts supply each exponent.

```nim
var basePrimes = newSeq[int](0)

proc buildPrimes(limit: int) =
  var composite = newSeq[bool](limit + 1)
  for value in 2 .. limit:
    if not composite[value]:
      basePrimes.add value
      var multiple = value * value
      while multiple <= limit:
        composite[multiple] = true
        multiple += value

proc legendre(value, prime: int): int =
  var resultValue = 0
  var quotientValue = value div prime
  while quotientValue > 0:
    resultValue += quotientValue
    quotientValue = quotientValue div prime
  return resultValue

proc powerDigits(baseValue, exponentValue: int): seq[int32] =
  result = @[1.int32]
  var squareDigits = @[int32(baseValue)]
  var remaining = exponentValue
  while remaining > 0:
    if (remaining and 1) == 1:
      multiplyInto(result, squareDigits)
    remaining = remaining shr 1
    if remaining > 0:
      var squared = squareDigits
      multiplyInto(squared, squareDigits)
      squareDigits = squared
  return result

proc buildPrimeTerm(totalSize, groupSize: int): seq[int32] =
  let groupMultiple = totalSize div groupSize
  result = @[1.int32]
  for prime in basePrimes:
    if prime > totalSize: break
    var exponentValue = legendre(totalSize, prime) -
                        groupMultiple * legendre(groupSize, prime) -
                        legendre(groupMultiple, prime)
    if exponentValue <= 0: continue
    if exponentValue == 1:
      multiplyBySmall(result, int64(prime))
    else:
      multiplyInto(result, powerDigits(prime, exponentValue))
  return result
```

Every prime up to the total is visited once.
An exponent of one multiplies by the prime directly; a larger exponent uses binary powering.
Primes with exponent zero are skipped.

**Shared chains.** A later total with the same team size multiplies the stored term by the new groups.

```nim
proc binomialDigits(totalCount, chosenCount: int): seq[int32] =
  var resultDigits = @[1.int32]
  for stepValue in 1 .. chosenCount:
    multiplyBySmall(resultDigits, int64(totalCount - chosenCount + stepValue))
    divideBySmall(resultDigits, int64(stepValue))
  return resultDigits

proc addDivisorTerm(answerDigits: var seq[int32], totalSize, groupSize: int) =
  let groupMultiple = totalSize div groupSize
  var termDigits: seq[int32]
  if not knownTerm[groupSize]:
    termDigits = buildPrimeTerm(totalSize, groupSize)
    knownTerm[groupSize] = true
  else:
    termDigits = termForDivisor[groupSize]
    for currentMultiple in knownMultiple[groupSize] + 1 .. groupMultiple:
      multiplyInto(termDigits,
                   binomialDigits(currentMultiple * groupSize - 1, groupSize - 1))
  termForDivisor[groupSize] = termDigits
  knownMultiple[groupSize] = groupMultiple
  addBigNumbers(answerDigits, termDigits)
```

Multiplying before dividing keeps every binomial step exact.
The first total for a team size pays the full prime build; later totals pay only for the added groups.

**Input and driver.** Totals run in increasing order so every chain extends forward.

```nim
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

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
var caseTotals = newSeq[int](caseCount)
var presentTotal = newSeq[bool](maximumTotal + 1)
for caseIndex in 0 .. caseCount - 1:
  let busCount = nextInt(inputData, scanPos)
  let busCapacity = nextInt(inputData, scanPos)
  let totalSize = busCount * busCapacity
  caseTotals[caseIndex] = totalSize
  presentTotal[totalSize] = true

buildPrimes(maximumTotal)

var totalSize = 1
while totalSize <= maximumTotal:
  if presentTotal[totalSize]:
    var answerDigits = @[0.int32]
    var divisor = 1
    while divisor * divisor <= totalSize:
      if totalSize mod divisor == 0:
        addDivisorTerm(answerDigits, totalSize, divisor)
        let pairedDivisor = totalSize div divisor
        if pairedDivisor != divisor:
          addDivisorTerm(answerDigits, totalSize, pairedDivisor)
      divisor += 1
    answerForTotal[totalSize] = answerDigits
  totalSize += 1

for caseIndex in 0 .. caseCount - 1:
  appendOutput(digitsToString(answerForTotal[caseTotals[caseIndex]]))
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

Divisor pairs are found by trial division up to the square root.
Only totals that appear in the input are computed, and each is computed once.
Buffered output emits all exact answers together.

## Complexity

The prime build dominates the first total for each team size, and the chain steps dominate later totals.

| phase | time | space |
|---|---|---|
| input read | one pass over pairs | array of totals |
| sieve | O(n log log n) | primes up to n |
| first term build | one Legendre walk plus limb products | one big integer per team size |
| later term | one binomial per added group | the shared term |
| output | one buffered write | block buffer |

The phase table shows that a repeated team size is far cheaper than a new one.

| measure | Big O |
|---|---|
| time | O(D * S^2) limb work, D team sizes and S limbs per answer |
| space | O(D * S) limbs for stored terms |

Listing all set partitions takes factorial time, and dividing the factorials directly needs four n-digit divisions. The sieve exponents and the shared chains replace both with products of small factors.
