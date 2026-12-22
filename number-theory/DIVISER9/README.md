# DIVISER9 — Divisors VI (SPOJ)

<https://www.spoj.com/problems/DIVISER9/>

## Problem

A number has some count of odd divisors. The task is to print the smallest number with exactly N odd divisors, reduced modulo 1000000007. Input is one N per line; Output is one answer per line.

| Item | Bound |
|---|---|
| N | 0 < N < 10^14 |
| Lines per file | 100 |
| Printed answer | modulo 1000000007 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The huge N bound drives the design: the program never builds the answer, only its exponents.

The sample input:

```
3
1024
```

The sample output:

```
9
97947700
```

For N = 3 the odd divisors 1, 3, 9 make 9 the smallest choice. For N = 1024 the answer is 25097947875, which is 97947700 modulo 1000000007.

## Idea

The factor 2 never helps. Odd divisors ignore every power of 2, so the smallest answer is odd.

Think of N as a bag of multiplicative pieces. If the answer is 3^e1 * 5^e2 * 7^e3 ..., then N = (e1+1)(e2+1)(e3+1). Each factor of N is one exponent plus one. A larger exponent belongs on a smaller prime, so factors only need to be tried in non-increasing order.

The program walks the factorizations of N into factors of at least 2, assigns them to 3, 5, 7, ... in order, and keeps the smallest value. The walk is a branch and bound. A greedy seed sets an upper bound, and an AM-GM floor cuts each branch early.

The naive way builds candidate numbers and counts divisors, which dies at once because the answer can have 10^13 digits. The takeaway: factor the requested divisor count, not the answer.

## Why It Works

1. Write the answer as M = 2^a * m with m odd. The odd divisors of M are exactly the divisors of m, so a = 0 is smallest.
2. For m = 3^e1 * 5^e2 * ..., the divisor count is (e1+1)(e2+1)..., so the factors e_i+1 multiply to N.
3. If e_i < e_j for i < j, swapping them lowers m because the smaller prime gets the larger exponent. So one non-increasing chain covers the best case.
4. Every factorization of N into factors of at least 2 gives a legal chain, so the minimum over all chains is the answer.
5. The AM-GM floor is a true lower bound for the rest of a branch, so pruning with it can never drop the winner.
6. The greedy seed is a legal chain, so it is a safe upper bound from the first step.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `remaining` | unfactored part of N |
| `maxFactor` | last chosen factor; the next one may not exceed it |
| `factor` | one factor of N, equal to an exponent plus one |
| `chosen` | factors picked so far, largest first |
| `bestLog` | logarithm of the smallest value seen |
| `lowerBound` | AM-GM floor for the rest of a branch |

The table names each quantity in the search.

A script trace for the second sample value:

```
N = 1024
factorizations of N into factors >= 2: 42
  factors (4, 4, 2, 2, 2, 2, 2, 2) -> number 25097947875
  factors (4, 2, 2, 2, 2, 2, 2, 2, 2) -> number 29113619535
  factors (4, 4, 4, 2, 2, 2, 2) -> number 53469541125
winner: (4, 4, 2, 2, 2, 2, 2, 2) = 25097947875
25097947875 mod 1000000007 = 97947700
```

The winner uses eight factors: exponents 3, 3, 1, 1, 1, 1, 1, 1 on the first eight odd primes.

## Code

**Input scan.** One buffer holds all of stdin, and the scanner walks it by index.

```nim
proc nextNumber(): int64 =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + int64(int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

Any non-digit is a separator, so spaces, tabs, CRLF and blank lines all parse. The scan costs one pass over the input bytes.

**Prime sieve.** Primes up to 10^7 cover every factor of N below 10^14.

```nim
var isComposite = newSeq[bool](sieveLimit + 1)
var smallPrimes: seq[int] = @[]
for value in 2..sieveLimit:
  if not isComposite[value]:
    smallPrimes.add value
    if value <= sieveLimit div value:
      var multiple = value * value
      while multiple <= sieveLimit:
        isComposite[multiple] = true
        multiple += value
```

Each composite is marked once per prime factor, the classic sieve cost.

**Chain bookkeeping.** `consume` moves a factor's prime pieces in or out of the remaining count.

```nim
proc consume(factorValue: int64, direction: int) =
  var reduced = factorValue
  for index in 0..<valueFactors.len:
    let prime = valueFactors[index][0]
    while reduced mod prime == 0:
      reduced = reduced div prime
      remainingCounts[index] = remainingCounts[index] - direction
```

The same call with direction -1 undoes it, so backtracking restores the state exactly.

**AM-GM floor.** For k remaining factors the cheapest possible log cost is bounded below.

```nim
proc lowerBound(remaining: int64, primeIndex: int): float =
  if remaining <= 1:
    return 0.0
  var productOfLogs = 1.0
  var logSum = 0.0
  var position = 0
  result = 1e300
  for index in countdown(valueFactors.len - 1, 0):
    for _ in 0..<remainingCounts[index]:
      let term = primeLogs[primeIndex + position]
      productOfLogs *= term
      logSum += term
      inc position
      let mu = pow(float(remaining) * productOfLogs, 1.0 / float(position))
      let candidate = float(position) * mu - logSum
      if candidate < result:
        result = candidate
```

For a fixed count k, the real minimum is k times a geometric mean, minus a sum of logs. The smallest such floor over k is a valid bound.

**Branch and bound.** Factors are tried in increasing order, so a good chain appears early.

```nim
proc search(remaining: int64, maxFactor: int64, logSum: float,
    chosen: var seq[int64]) =
  if logSum + lowerBound(remaining, chosen.len) >= bestLog:
    return
  if remaining == 1:
    bestLog = logSum
    bestFactors = @chosen
    return
  for factor in divisorList:
    if factor < 2:
      continue
    if factor > maxFactor:
      break
    if remaining mod factor != 0:
      continue
    consume(factor, 1)
    chosen.add factor
    let reduced = remaining div factor
    search(reduced, min(factor, reduced),
        logSum + float(factor - 1) * primeLogs[chosen.len - 1], chosen)
    chosen.setLen(chosen.len - 1)
    consume(factor, -1)
```

The bound check runs before every descent, and `maxFactor` keeps the chain non-increasing. Each node costs the size of the remaining divisor list.

**Greedy seed.** Splitting N into its prime factors gives a legal chain at once.

```nim
  var seedFactors: seq[int64] = @[]
  for index in countdown(valueFactors.len - 1, 0):
    for _ in 0..<remainingCounts[index]:
      seedFactors.add valueFactors[index][0]
  var seedLog = 0.0
  for index in 0..<seedFactors.len:
    seedLog += float(seedFactors[index] - 1) * primeLogs[index]
  bestLog = seedLog
  bestFactors = seedFactors
```

A tight starting bound is what makes the pruning bite on the first branch.

**Answer modulo.** A fast power folds each exponent into the result.

```nim
proc modPow(base: int64, exponent: int64): int64 =
  var currentBase = base mod answerModulo
  var currentExponent = exponent
  result = 1
  while currentExponent > 0:
    if (currentExponent and 1) == 1:
      result = (result * currentBase) mod answerModulo
    currentBase = (currentBase * currentBase) mod answerModulo
    currentExponent = currentExponent shr 1
```

Exponents reach 10^14, so square-and-multiply is required; a plain loop would never finish.

**Output.** Answers collect in one buffer and flush once.

```nim
while scanPos < inputData.len:
  let value = nextNumber()
  if value <= 0:
    continue
  outputBuffer.add $solve(value)
  outputBuffer.add '\n'

stdout.write outputBuffer
```

The output is at most 100 short lines, so a single write is enough.

## Complexity

The cost splits into a one-time sieve, a factorization per N, and a pruned search per N.

| Phase | Time | Space |
|---|---|---|
| Read | O(input bytes) | O(input bytes) |
| Sieve | O(10^7 log log 10^7) | 10 MB |
| Factor N | O(primes up to sqrt(N)) worst | O(log N) |
| Search | pruned partition tree of N | O(divisors of N) |
| Output | O(lines) | O(lines) |

The sieve dominates memory and the search dominates time.

| Measure | Big O |
|---|---|
| Time | O(sqrt(max N) log log sqrt(max N)) + O(100 * pruned search) |
| Space | O(10^7) sieve plus O(divisors of N) |

Enumerating every partition without a bound is exponential in the prime factors of N; the seed and the AM-GM floor keep the visited tree small.
