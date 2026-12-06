# MATHII — Yet Another Mathematical Problem (SPOJ)

<https://www.spoj.com/problems/MATHII/>

## Problem

For each limit N, count the ordered triples of positive whole numbers (a, b, c) with a·b·c ≤ N. The program prints one labeled count per input line.

Input holds one integer N per line and ends at EOF. Output holds one line per case in the form `Case X: Y`.

| item | bound |
|---|---|
| N | 1 to 100000000000 |
| answer | fits in a signed 64-bit integer |
| judge limit | 3000 ms, 1536 MB |

The upper bound rules out walking over triples, so the work must grow much slower than N.

Sample input:

```
1
3
6
10
15
21
28
```

Sample output:

```
Case 1: 1
Case 2: 7
Case 3: 25
Case 4: 53
Case 5: 95
Case 6: 161
Case 7: 246
```

## Idea

Sort the three entries before counting, like laying three sticks in order of length. One sorted shape stands for six ordered triples, so the overcount disappears before any addition.

The program loops over the two smallest entries a ≤ b. One division gives the number of possible largest entries. Each sorted shape then adds its permutation count: 6 when all entries differ, 3 when exactly two agree, 1 when all agree. Each sorted pair costs one division, and a limit N has about 1.5·N^(2/3) of them. A direct triple loop is O(N²) and cannot finish.

Repeated limits are answered from a cache, so equal input lines cost nothing after the first one. Takeaway: sorting removes the overcount, and one division per sorted pair is all the arithmetic.

## Why It Works

1. Every ordered triple has exactly one sorted arrangement with a ≤ b ≤ c.
2. In a sorted triple with product at most N, the smallest entry a is at most the cube root of N.
3. With a and b fixed, the largest entry runs from b to floor(N / (a·b)).
4. Each shape has a fixed number of orderings. The shape a < b < c has 6, both two-equal shapes have 3, and a = b = c has 1.
5. Weight times count, summed over every sorted shape, is the number of ordered triples.

| term | meaning |
|---|---|
| `smallest`, `middle` | the two smallest entries of a sorted triple |
| `reducedValue` | floor(N / smallest), the product left for the other two entries |
| `middleBound` | floor of the square root of `reducedValue`, the largest possible middle entry |
| `quotientSum` | sum of floor(`reducedValue` / middle) over the middle range |
| `fastQuotient` | exact floor division from a reciprocal estimate plus one repair step |

Roots and quotients are repaired with integer products, so float rounding cannot move a boundary.

A script trace for N = 10 shows every sorted shape and its weight:

```
a=1 b=1 q=10  weight 1 + 3*(10-1) = 28
a=1 b=2 q=5  weight 3 + 6*(5-2) = 21
a=1 b=3 q=3  weight 3 + 6*(3-3) = 3
a=2 b=2 q=2  weight 1 + 3*(2-2) = 1
total 53
```

The same count for a few limits:

```
N  : triples
1  : 1
3  : 7
6  : 25
10 : 53
15 : 95
21 : 161
28 : 246
```

Each value counts ordered factorizations of every number up to N.

## Code

**Input and reciprocal table.** The reader stores every limit, and the table holds one reciprocal per possible middle entry.

```nim
import math
import tables

const flushBlockBytes = 1 shl 17
const inverseBound = 400000

var inverseTable: array[inverseBound + 1, float64]

proc buildInverseTable() =
  var divisorValue = 1
  while divisorValue <= inverseBound:
    inverseTable[divisorValue] = 1.0 / float64(divisorValue)
    divisorValue += 1

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
```

The whole stream is read once.
The table covers every middle entry, since the square root of the largest limit is below 316228.

**Scanner, output buffer and exact roots.** All input is parsed before any counting.

```nim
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

proc integerSquareRoot(value: int64): int64 =
  var guess = int64(sqrt(float(value)))
  while (guess + 1) * (guess + 1) <= value:
    guess += 1
  while guess * guess > value:
    guess -= 1
  return guess

proc integerCubeRoot(value: int64): int64 =
  var guess = int64(pow(float(value), 1.0 / 3.0))
  while (guess + 1) * (guess + 1) * (guess + 1) <= value:
    guess += 1
  while guess * guess * guess > value:
    guess -= 1
  return guess
```

Each root starts from a float estimate and ends with exact integer checks.
The output buffer flushes in 128 KiB blocks, so a long file never holds all its text at once.

**Quotient and triple count.** The inner loop sums quotients over the middle range.

```nim
proc fastQuotient(numerator: int64, denominator: int64): int64 {.inline.} =
  var guess = int64(float64(numerator) * inverseTable[int(denominator)])
  let product = guess * denominator
  if product > numerator:
    guess -= 1
  elif product + denominator <= numerator:
    guess += 1
  return guess

proc tripleCount(limitValue: int64): int64 =
  let smallestBound = integerCubeRoot(limitValue)
  var answer: int64 = 0
  var smallest: int64 = 1
  while smallest <= smallestBound:
    let reducedValue = limitValue div smallest
    let middleBound = integerSquareRoot(reducedValue)
    answer = answer + 1 + 3 * (fastQuotient(reducedValue, smallest) - smallest)
    var quotientSum: int64 = 0
    var middle: int64 = smallest + 1
    while middle <= middleBound:
      quotientSum = quotientSum + fastQuotient(reducedValue, middle)
      middle += 1
    let middleCount = middleBound - smallest
    let middleSum = (smallest + 1 + middleBound) * middleCount div 2
    answer = answer + 3 * middleCount + 6 * quotientSum - 6 * middleSum
    smallest += 1
  return answer
```

The outer loop stops at the cube root of the limit.
The first term handles the case a = b, and the closed form for the middle sum removes a second loop.
`fastQuotient` replaces a hardware division with a multiply and one repair, and it stays exact.

**Output.** Equal limits share one cached answer.

```nim
buildInverseTable()

var answerCache = initTable[int64, int64]()

var caseIndex = 0
while scanPos < inputData.len:
  let limitValue = nextInt(inputData, scanPos)
  if limitValue < 1:
    continue
  caseIndex += 1
  let key = int64(limitValue)
  if answerCache.hasKey(key):
    appendOutput("Case " & $caseIndex & ": " & $answerCache[key])
  else:
    let computed = tripleCount(key)
    answerCache[key] = computed
    appendOutput("Case " & $caseIndex & ": " & $computed)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

A limit below one is skipped, and a trailing zero cannot add a case.
The answer is computed once per distinct limit.
The buffer flushes after the last line.

## Complexity

The sorted-pair loop sets the cost.

| phase | time | space |
|---|---|---|
| input read | one pass over the input bytes | one input string |
| outer loop | cube root of N steps | a few integers |
| inner loops | square root terms per step | a few integers |
| output | one line per case | block buffer |

Each outer step pays about the square root of N divided by that step.

| measure | Big O |
|---|---|
| time | O(N^(2/3)) per distinct limit |
| space | O(D) for D distinct limits, plus a fixed reciprocal table |

A triple loop would take O(N²) or O(N) per limit. Takeaway: the sorted-pair loop keeps a limit near 10^11 inside a second of work.
