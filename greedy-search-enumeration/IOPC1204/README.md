# IOPC1204 — A function over factors (SPOJ)

<https://www.spoj.com/problems/IOPC1204/>

## Problem

For each threshold X, find the smallest natural number N whose divisor sum f(N) = Σ d·μ(d) exceeds X in absolute value. The sum runs over the positive divisors d of N and collapses to a product over the distinct primes of N: f(N) = ∏(1−p), so |f(N)| = ∏(p−1).

Input starts with the test count T. Each of the next T lines holds one integer X. Output one integer N per line.

| item | bound |
|---|---|
| test cases T | up to 1000 |
| threshold X | 0 to 10^12 |
| judge limit | 1000 ms, 1536 MB |

The sample fixes X = 1 to 3 and X = 2 to 5.

Sample input:

```
2
1
2
```

Sample output:

```
3
5
```

## Idea

A prime N carries one factor, N−1, inside its absolute divisor sum. That is the largest share a number of its size can offer, because splitting N into smaller prime factors multiplies smaller terms. So the answer is the first prime above X+1, except for X = 0, where N = 1 already passes with |f(1)| = 1. Miller–Rabin tests odd candidates until the first prime appears.

The cost is one primality test per odd candidate in the prime gap after X+1.

## Why It Works

1. The divisor sum is multiplicative, so f(N) = ∏(1−p) over the distinct primes dividing N.
2. Taking absolute values gives |f(N)| = ∏(p−1).
3. For N ≥ 2, ∏(p−1) < ∏p = rad(N) ≤ N, so |f(N)| < N.
4. N = 1 gives |f(1)| = 1, so X = 0 answers 1.
5. For X ≥ 1, the first prime P above X+1 has |f(P)| = P−1 > X, so P passes.
6. A prime below P is at most X+1, so its value N−1 is at most X.
7. A composite N has |f(N)| ≤ N − √N. The gap at N is below √N above 5,000, and a direct check covers the few smaller cases, so |f(N)| stays below the previous prime and the case fails.

| term | meaning |
|---|---|
| `threshold` | the input value X |
| `answer` | the smallest N that passes |
| `isPrime` | deterministic Miller–Rabin test for the input range |
| `modMultiply` | product modulo a value, split into 20-bit halves |

The split keeps every intermediate under 2^63 because both factors stay below 2^40.

For X = 2, candidate 4 is even and skipped. Candidate 5 is prime, and |f(5)| = 4 > 2. The answer is 5, matching the sample.

## Code

**Input and scanner.** The hand reader loads the test count and every threshold.

```nim
const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const splitMask = (1 shl 20) - 1
const splitShift = 20
const splitBase = 1 shl 20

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

Thresholds fit in int64 after parsing.

The scanner skips spaces and newlines in the same way.

**Output buffer and modular arithmetic.** Text is buffered, and a modular product splits the multiplier into two 20-bit halves.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc modMultiply(leftValue: int64, rightValue: int64, modulus: int64): int64 =
  let lowPart = rightValue and splitMask
  let highPart = rightValue shr splitShift
  var product = (leftValue * highPart) mod modulus
  product = (product * splitBase) mod modulus
  product = (product + leftValue * lowPart) mod modulus
  return product

proc modPower(baseValue: int64, exponent: int64, modulus: int64): int64 =
  var power = exponent
  var current = baseValue mod modulus
  var powerResult: int64 = 1
  while power > 0:
    if (power and 1) == 1:
      powerResult = modMultiply(powerResult, current, modulus)
    current = modMultiply(current, current, modulus)
    power = power div 2
  return powerResult
```

Each product stays below 2^63 because the modulus is below 2^40.

Exponentiation scans the binary digits of the exponent.

**Primality test.** Small primes are checked first, then seven Miller–Rabin witnesses.

```nim
proc isPrime(candidate: int64): bool =
  if candidate < 2:
    return false
  let smallPrimes = [int64(2), 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
  for primeValue in smallPrimes:
    if candidate == primeValue:
      return true
    if candidate mod primeValue == 0:
      return false
  var oddPart = candidate - 1
  var powerOfTwo = 0
  while (oddPart and 1) == 0:
    oddPart = oddPart div 2
    powerOfTwo += 1
  let witnessValues = [int64(2), 3, 5, 7, 11, 13, 17]
  for witness in witnessValues:
    var observed = modPower(witness, oddPart, candidate)
    if observed == 1 or observed == candidate - 1:
      continue
    var isWitness = true
    for roundIndex in 1 .. powerOfTwo - 1:
      observed = modMultiply(observed, observed, candidate)
      if observed == candidate - 1:
        isWitness = false
        break
    if isWitness:
      return false
  return true
```

The witness set is deterministic below 3.4×10^14.

The input bound stays well inside that range.

**Candidate search.** Each threshold handles X = 0 first, then tests odd candidates above X+1.

```nim
let testCount = nextInt(inputData, scanPos)
for testIndex in 0 .. testCount - 1:
  let threshold = int64(nextInt(inputData, scanPos))
  var answer: int64
  if threshold == 0:
    answer = 1
  else:
    answer = threshold + 2
    if (answer mod 2) == 0:
      answer += 1
    while not isPrime(answer):
      answer += 2
  appendOutput($answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The zero branch covers the only case where 1 is the answer.

Every later candidate is odd, which halves the number of tests.

## Complexity

Each case tests odd candidates until the first prime appears.

| phase | time | space |
|---|---|---|
| input read | one pass over T thresholds | one input string |
| primality tests | O(g log X) word multiplications for gap g | constant arrays |
| output | one buffered write per block | block buffer |

Prime gaps near 10^12 stay small, so g stays modest.

| measure | Big O |
|---|---|
| time per case | O(g log X) |
| space per case | O(1) |

Trial division of every candidate would cost O(√X) per number.

The primality shortcut keeps 1000 cases within the limit.
