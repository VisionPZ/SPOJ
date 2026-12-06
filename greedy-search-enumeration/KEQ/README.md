# KEQ — K Equal Digits (SPOJ)

<https://www.spoj.com/problems/KEQ/>

## Problem

A repetitive number is a positive integer whose decimal expansion uses only one digit, such as `7`, `11`, or `5555`. For each puzzle, find the largest repetitive number that has at most `K` digits and is divisible by at least one number from a given set. Report its digit count and its digit; when only zero works, report `1 0`.

Input starts with `T` cases, each preceded by a blank line. A case gives `K` and `R`, then `R` divisor lines. Output has two integers per case: the digit count and the repeated digit.

| item | bound |
|---|---|
| maximal digit count `K` | 1 to 10^9 |
| divisor count `R` | 1 to 7 |
| each divisor | 1 to 10^14 |
| judge limit | 2000 ms, 1536 MB |

The sample is reproduced below.

```
3

47 2
42
47

99 4
123
234
345
456

3 1
4700
```

```
46 9
96 6
1 0
```

## Idea

Turn divisibility into a period question, like a clock hand that returns to twelve after a fixed number of ticks. A repetitive number with `N` copies of digit `D` equals `D` times the repunit of length `N`, so after removing the shared factor of `D` and the divisor, the remaining factor must divide that repunit. That happens exactly when `N` is a multiple of the order of ten modulo nine times the reduced divisor.

The program factors each reduced divisor, computes Euler's totient, and reduces the order by trying to divide out each prime factor. The largest legal length is then the largest multiple of that period not exceeding `K`. Comparing length first and digit second picks the answer; if no positive digit works, `1 0` represents zero. Brute force over every length and every digit would need up to `9 * 10^9` checks per divisor. One period per digit and divisor settles the whole search.

The takeaway: reduce divisibility to a multiplicative order, then jump to the largest multiple.

## Why It Works

1. A repeated-digit number with `N` digits is `D * R_N`, where `R_N = (10^N - 1) / 9`.
2. Let `g = gcd(d, D)`. Then `d` divides `D * R_N` exactly when `d / g` divides `R_N`.
3. `d' = d / g` divides `R_N` exactly when `9 d'` divides `10^N - 1`.
4. If `d'` has a factor 2 or 5, no positive `N` can work, because `R_N` is odd and is one modulo five.
5. Otherwise ten is coprime to `9 d'`, and the smallest legal `N` is the multiplicative order of ten modulo `9 d'`.
6. Every legal length is a multiple of that order, so the best length is the largest multiple not exceeding `K`.
7. Comparing candidates by length first and digit second gives the greatest number; zero is reported as `1 0`.

| term | meaning |
|---|---|
| `sharedFactor` | `gcd(divisor, digit)` |
| `reducedDivisor` | divisor left after removing the shared factor |
| `modulusValue` | `9 * reducedDivisor`, the repunit modulus |
| `phiValue` | Euler's totient of `modulusValue` |
| `periodLength` | order of ten modulo `modulusValue` |

A script trace of the first sample case gives the numbers below.

| divisor | digit | reduced | modulus | period | best length |
|---|---|---|---|---|---|
| 42 | 8 | 21 | 189 | 6 | 42 |
| 42 | 6 | 7 | 63 | 6 | 42 |
| 47 | 9 | 47 | 423 | 46 | 46 |

The largest length is 46, so the answer is `46 9`, matching the sample.

## Code

**Exact products and input.** The imported helper reduces a 128-bit product exactly.

```nim
{.emit: """
static unsigned long long keq_mul_mod(unsigned long long a, unsigned long long b, unsigned long long m) {
  return (unsigned long long)(((unsigned __int128)a * b) % m);
}
""".}

const flushBlockBytes = 1 shl 17
import tables

const primeBases = [2'i64, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
```

`primeBases` drives both Miller-Rabin and the small-factor shortcut.

The table stores one order per reduced divisor.

**Modular power and primality.** Miller-Rabin is deterministic for the statement range with these bases.

```nim
proc powerModulo(baseValue, exponentValue, modulus: int64): int64 =
  var powerResult = 1'i64 mod modulus
  var factor = baseValue mod modulus
  var exponentLeft = exponentValue
  while exponentLeft > 0:
    if (exponentLeft and 1) == 1:
      powerResult = mulMod(powerResult, factor, modulus)
    factor = mulMod(factor, factor, modulus)
    exponentLeft = exponentLeft shr 1
  return powerResult

proc isPrimeNumber(candidate: int64): bool =
  if candidate < 2:
    return false
  for baseValue in primeBases:
    if candidate == baseValue:
      return true
    if candidate mod baseValue == 0:
      return false
  var oddPart = candidate - 1
  var shiftCount = 0
  while (oddPart and 1) == 0:
    oddPart = oddPart shr 1
    shiftCount += 1
  for baseValue in primeBases:
    var observed = powerModulo(baseValue, oddPart, candidate)
    if observed == 1 or observed == candidate - 1:
      continue
    var roundIndex = 1
    var witnessPassed = false
    while roundIndex < shiftCount:
      observed = mulMod(observed, observed, candidate)
      if observed == candidate - 1:
        witnessPassed = true
        break
      roundIndex += 1
    if not witnessPassed:
      return false
  return true
```

`powerModulo` reduces after every product, so no intermediate value overflows.

The witness loop is the standard strong-pseudoprime test.

**Factor collection.** Pollard rho splits composites; recursion stops at prime factors.

```nim
proc pollardFactor(value: int64): int64 =
  if (value and 1) == 0:
    return 2
  if value mod 3 == 0:
    return 3
  var constantValue = 1'i64
  while true:
    var tortoise = 2'i64
    var hare = 2'i64
    var foundFactor = 1'i64
    var stepCount = 0
    while foundFactor == 1 and stepCount < 100000:
      tortoise = (mulMod(tortoise, tortoise, value) + constantValue) mod value
      hare = (mulMod(hare, hare, value) + constantValue) mod value
      hare = (mulMod(hare, hare, value) + constantValue) mod value
      var difference = tortoise - hare
      if difference < 0:
        difference = -difference
      foundFactor = gcdIntegers(difference, value)
      stepCount += 1
    if foundFactor > 1 and foundFactor < value:
      return foundFactor
    constantValue += 1
```

The cycle starts with `x = y = 2` and advances the hare twice per step.

A bounded step count restarts with a new constant instead of looping forever.

**Order of ten.** The totient is reduced by every prime factor that still leaves a valid power.

```nim
proc orderOfTen(reducedDivisor: int64): int64 =
  let modulusValue = 9 * reducedDivisor
  var modulusFactors = newSeq[int64]()
  collectFactors(reducedDivisor, modulusFactors)
  modulusFactors.add 3
  modulusFactors.add 3
  sortFactors(modulusFactors)
  var phiValue = modulusValue
  var previousPrime = 0'i64
  for primeFactor in modulusFactors:
    if primeFactor != previousPrime:
      phiValue = phiValue div primeFactor * (primeFactor - 1)
      previousPrime = primeFactor
  var phiFactors = newSeq[int64]()
  collectFactors(phiValue, phiFactors)
  sortFactors(phiFactors)
  var exponentValue = phiValue
  previousPrime = 0
  for primeFactor in phiFactors:
    if primeFactor == previousPrime:
      continue
    previousPrime = primeFactor
    while exponentValue mod primeFactor == 0 and
          powerModulo(10, exponentValue div primeFactor, modulusValue) == 1:
      exponentValue = exponentValue div primeFactor
  return exponentValue
```

The totient starts at `9 d'` and is corrected once per distinct prime.

Reducing only while the power still equals one leaves the true order.

**Case loop.** Every divisor and digit produces one candidate length.

```nim
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. int(caseCount) - 1:
  let maxDigits = nextInt(inputData, scanPos)
  let divisorCount = int(nextInt(inputData, scanPos))
  var divisors = newSeq[int64](divisorCount)
  for divisorIndex in 0 .. divisorCount - 1:
    divisors[divisorIndex] = nextInt(inputData, scanPos)
  var bestLength = 1'i64
  var bestDigit = 0'i64
  for divisor in divisors:
    for digit in 1 .. 9:
      let digitValue = int64(digit)
      let sharedFactor = gcdIntegers(divisor, digitValue)
      let reducedDivisor = divisor div sharedFactor
      if reducedDivisor mod 2 == 0 or reducedDivisor mod 5 == 0:
        continue
      if reducedDivisor == 1:
        let candidateLength = maxDigits
        if candidateLength > bestLength or
           (candidateLength == bestLength and digitValue > bestDigit):
          bestLength = candidateLength
          bestDigit = digitValue
        continue
      let periodLength = cachedOrder(reducedDivisor)
      let candidateLength = (maxDigits div periodLength) * periodLength
      if candidateLength >= 1 and
         (candidateLength > bestLength or
          (candidateLength == bestLength and digitValue > bestDigit)):
        bestLength = candidateLength
        bestDigit = digitValue
  appendOutput($bestLength & " " & $bestDigit)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

The reduced divisor one means every length works for that digit.

The `bestLength = 1, bestDigit = 0` start is the zero fallback.

## Complexity

Factoring dominates each divisor.

| phase | time | space |
|---|---|---|
| input | one pass over all tokens | one input string |
| factor `d'` | expected `O(d'^(1/4))` Pollard steps | one factor list |
| totient | one pass over distinct primes | one factor list |
| order | one modular power per prime factor | a few integers |
| candidates | at most `9R` order lookups | one small table |

| measure | Big O |
|---|---|
| time | `O(R log d * M(log d))` expected, with fast 128-bit products |
| space | `O(R)` factors plus a cache of orders |

Trying every length up to `K` would cost `O(K)` per divisor, which is impossible at `10^9`.
