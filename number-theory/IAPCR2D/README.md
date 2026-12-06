# IAPCR2D — Find The Number (SPOJ)
<https://www.spoj.com/problems/IAPCR2D/>

## Problem

Given the number of divisors of some factorial `X!`, find the smallest `X` that produces that count. If no such `X` exists, print `nai`.

Input starts with `T`. Each of the next `T` lines holds one integer `N`, the divisor count. Output `X` or `nai` on one line per case. The statement guarantees `X < 110`. The judge accepts `X` up to 10000 and treats larger matches as `nai`.

| item | bound |
|---|---|
| cases T | 1 to 100000 |
| query N | 0 to 1000000000000000000 |
| guaranteed X | below 110 |
| accepted X | 1 to 10000 |
| judge limit | 300 ms, 1536 MB |

The large case count drives the design, so each query must be answered by a table lookup.

Sample input:

```
5
1
2
3
4
5
```

Sample output:

```
1
2
nai
3
nai
```

## Idea

The divisor count of `X!` is a product of small factors, one for each prime exponent. Think of it as a sorted phone book: build the book once, then look up each query quickly.

The program precomputes divisor counts for `X = 1, 2, 3, ...` and stops as soon as a count has more decimal digits than the longest query. Each count is stored as a list of 9-digit limbs, so comparison and arithmetic stay fast. A binary search over the growing table answers each query in O(log X) limb comparisons.

Recomputing factorials for every query would cost far more. The table is shared by all cases and is sized by the actual queries.

Takeaway: precompute a bounded table in fast limbs, then search it.

## Why It Works

1. If `X! = product(p^e)`, then the divisor count is `product(e + 1)`.
2. Moving from `(X−1)!` to `X!` adds the prime exponents of `X`.
3. For a prime p, the exponent changes from `old` to `new`, so the divisor count changes by a factor `(new + 1) / (old + 1)`.
4. That ratio is an exact integer division, because the old factor is still present.
5. Divisor counts grow strictly with `X`, since each step multiplies the count by a value above 1.
6. A count with more decimal digits than every query is larger than every query, so the table can stop there.
7. Binary search over the sorted table returns the smallest matching `X`, or no match at all.

| term | meaning |
|---|---|
| `smallestFactor` | smallest prime factor of each value |
| `primeExponents` | exponent of each prime in the current factorial |
| `currentValue` | divisor count of the current factorial, in limbs |
| `divisorCounts` | precomputed count for each stored factorial |
| `limbBase` | one billion, the radix of a single limb |
| `compareDecimal` | top-down comparison of two limb lists |
| `maximumQueryDigits` | digit count of the longest query |

The sample builds these counts.

```
X = 1: 1! = 1,     divisors = 1
X = 2: 2! = 2,     divisors = 2
X = 3: 3! = 6,     divisors = 4
X = 4: 4! = 24,    divisors = 8
X = 5: 5! = 120,   divisors = 16
query 3 is absent -> nai, query 4 -> X = 3
```

Nine decimal digits fit one 32-bit limb, and a 64-bit intermediate holds the carry. This avoids overflow and beats one digit per character.

## Code

**Input and token scanner.** One read pass loads the stream; two scanners find the integer `T` and the bounds of each query.

```nim
const flushBlockBytes = 1 shl 17
const maxNumber = 10000
const limbBase = 1000000000'i64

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

proc tokenEnd(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  let startPos = pos
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    pos += 1
  var firstDigit = startPos
  while firstDigit < pos - 1 and data[firstDigit] == '0':
    firstDigit += 1
  return firstDigit
```

Queries stay as digit text, so values beyond 64 bits are safe. Leading zeros are stripped before the length is measured.

**Limb conversion and comparison.** A query becomes a short list of 9-digit limbs, most significant last.

```nim
proc readDecimal(data: string, startPos, endPos: int, value: var seq[int32]) =
  value.setLen 0
  var endIndex = endPos
  while endIndex > startPos:
    let chunkStart = max(startPos, endIndex - 9)
    var chunk = 0
    for index in chunkStart .. endIndex - 1:
      chunk = chunk * 10 + int(data[index]) - 48
    value.add int32(chunk)
    endIndex = chunkStart

proc compareDecimal(left: seq[int32], right: seq[int32]): int =
  if left.len < right.len:
    return -1
  if left.len > right.len:
    return 1
  var index = left.len - 1
  while index >= 0:
    if left[index] < right[index]:
      return -1
    if left[index] > right[index]:
      return 1
    index -= 1
  return 0

proc decimalDigits(value: seq[int32]): int =
  let topLimb = int(value[value.len - 1])
  var topDigits = 1
  var threshold = 10
  while topDigits < 9 and topLimb >= threshold:
    topDigits += 1
    threshold *= 10
  return (value.len - 1) * 9 + topDigits
```

A longer limb list means a larger value. Equal lengths compare from the top limb down. `decimalDigits` gives the exact digit count without building a string.

**Limb arithmetic.** Multiply and divide the current count by a small integer, in place.

```nim
proc multiplyInPlace(value: var seq[int32], factor: int) =
  var carry = int64(0)
  for index in 0 .. value.len - 1:
    let product = int64(value[index]) * int64(factor) + carry
    value[index] = int32(product mod limbBase)
    carry = product div limbBase
  while carry > 0:
    value.add int32(carry mod limbBase)
    carry = carry div limbBase

proc divideInPlace(value: var seq[int32], divisor: int) =
  var remainder = int64(0)
  var index = value.len - 1
  while index >= 0:
    let current = remainder * limbBase + int64(value[index])
    value[index] = int32(current div int64(divisor))
    remainder = current mod int64(divisor)
    index -= 1
  while value.len > 1 and value[value.len - 1] == 0:
    value.setLen value.len - 1
```

Carry values stay inside 64 bits because a limb is below one billion and a factor is at most 10000. Division walks from the top limb down and trims leading zero limbs.

**Output helper.** Answers are buffered in one string.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The buffer flushes by byte count, not by line. One final write emits the remaining text. A hundred thousand answers still produce few writes.

**Table bound.** The longest query decides how far the table must grow.

```nim
let caseCount = nextInt(inputData, scanPos)
var scanningPos = scanPos
var maximumQueryDigits = 0
for caseIndex in 0 .. caseCount - 1:
  let firstDigit = tokenEnd(inputData, scanningPos)
  let digitCount = max(1, scanningPos - firstDigit)
  if digitCount > maximumQueryDigits:
    maximumQueryDigits = digitCount
```

A first pass measures every query without storing it. Table values with more digits than `maximumQueryDigits` can never match.

**Table construction.** Prime exponents of each factorial update one product.

```nim
var smallestFactor = newSeq[int](maxNumber + 1)
for prime in 2 .. maxNumber:
  if smallestFactor[prime] == 0:
    var multiple = prime
    while multiple <= maxNumber:
      if smallestFactor[multiple] == 0:
        smallestFactor[multiple] = prime
      multiple += prime

var primeExponents = newSeq[int](maxNumber + 1)
var divisorCounts = newSeq[seq[int32]](maxNumber + 1)
var currentValue = newSeq[int32](0)
currentValue.add 1
var tableCount = 0
for factorialIndex in 1 .. maxNumber:
  var remaining = factorialIndex
  while remaining > 1:
    let prime = smallestFactor[remaining]
    var added = 0
    while remaining mod prime == 0:
      added += 1
      remaining = remaining div prime
    let oldExponent = primeExponents[prime]
    let newExponent = oldExponent + added
    multiplyInPlace(currentValue, newExponent + 1)
    if oldExponent > 0:
      divideInPlace(currentValue, oldExponent + 1)
    primeExponents[prime] = newExponent
  if decimalDigits(currentValue) > maximumQueryDigits:
    break
  tableCount = factorialIndex
  divisorCounts[factorialIndex] = currentValue
```

The sieve gives a prime factor in O(1) per division step. Each new exponent updates the product with one multiply and one divide. The stored table ends at the first count that is longer than every query.

**Query loop.** Binary search maps each count to its factorial.

```nim
var query = newSeq[int32](0)
for caseIndex in 0 .. caseCount - 1:
  let firstDigit = tokenEnd(inputData, scanPos)
  readDecimal(inputData, firstDigit, scanPos, query)
  var answerIndex = 0
  if tableCount > 0:
    var low = 1
    var high = tableCount
    while low < high:
      let middle = (low + high) div 2
      if compareDecimal(divisorCounts[middle], query) < 0:
        low = middle + 1
      else:
        high = middle
    if compareDecimal(divisorCounts[low], query) == 0:
      answerIndex = low
  if answerIndex > 0:
    appendOutput($answerIndex)
  else:
    appendOutput("nai")
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The first matching index is the smallest valid `X`. A missing match prints `nai`, which also covers `N = 0`. One query costs logarithmic table probes.

## Complexity

The table is built once and bounded by the longest query; each query is a short binary search.

| phase | time | space |
|---|---|---|
| smallest-factor sieve | O(maxNumber log log maxNumber) | one integer per value |
| divisor table | O(tableCount · limbs · factors) | limbs per stored count |
| per query | O(log tableCount · limbs) | one query limb list |
| output | one line per case | block buffer |

`tableCount` never exceeds 10000 and shrinks to the query bound, so the table phase is fast in practice.

| measure | Big O |
|---|---|
| preprocessing | O(maxNumber · limbs · log maxNumber) |
| all queries | O(T · log maxNumber · limbs) |
| working space | O(maxNumber · limbs) |

Recomputing prime exponents for each query would multiply that work by the case count. Table reuse removes it.

Takeaway: a bounded sorted table turns many hard queries into cheap lookups.
