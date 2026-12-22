# CHEFFEB — Bogosort (SPOJ)

https://www.spoj.com/problems/CHEFFEB/

## Problem

You start with a permutation of numbers `1` through `n` where no element sits in its sorted position. Each step randomly shuffles all unfixed elements, then locks any matching prefix and any matching suffix. Find the expected number of shuffles to sort the sequence as an irreducible fraction.

Input begins with `t`, the number of test cases. Each following line holds one integer `n`. Output prints the reduced fraction for each case, or an integer when the denominator is `1`.

The table below lists the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `t` | `1 <= t <= 175` |
| Sequence length `n` | `2 <= n <= 175` |
| Initial state | no element in its sorted position |
| Time / Memory / Source | 1000 ms / 1536 MB / 10000 B |

At `n = 175`, the numerator has 369 digits and the denominator has 365 digits.

Sample input:

```text
3
2
6
10
```

Sample output:

```text
2
1826/189
877318/35343
```

## Idea

Think of the unfixed middle like a loose zipper shrinking from both ends after every shake. Only the count `k` of remaining unfixed elements affects future shuffles, so the state collapses to one integer `k`.

Taking second differences of the Markov recurrence turns an `O(n^2)` sum into a three-term step. Each step tracks one numerator and one odd double factorial `(2n - 3)!!` in unsigned base-`10^9` limbs. The naive quadratic recurrence recomputes every earlier state and needs big-integer greatest common divisor calls.

Tracking the double factorial cuts fraction reduction to dividing by odd primes up to `2n - 3`.

## Why It Works

1. A uniform shuffle of `n` elements hits the sorted order with probability `1 / n!`.
2. For any remaining length `k` with `2 <= k <= n`, there are `n - k + 1` ways to split `n - k` fixed positions between prefix and suffix.
3. Inclusion-exclusion counts middle permutations with neither endpoint fixed: `c(k) = k! - 2(k - 1)! + (k - 2)!`.
4. The remaining case `k = 1` cannot occur because `n - 1` fixed elements force the last element into place.
5. Moving the `k = n` term left yields `(2n - 3)(n - 2)! E[n] = n! + sum_{k=2}^{n-1} (n - k + 1) c(k) E[k]`.
6. Taking second differences cancels the entire sum and divides evenly by `(n - 2)(n - 3)!`.
7. The simplified recurrence is `(2n - 3) E[n] = 2(n - 1) E[n - 1] - E[n - 2] + n^2 - 3n + 3` for `n >= 4`.
8. Every numerator term `2(n - 1) num[n - 1]` is at least `10` times `(2n - 5) num[n - 2]`, so subtraction stays non-negative.
9. The denominator always divides `(2n - 3)!!`, so its prime factors are odd primes at most `2n - 3`.

The table below lists each term in the integer recurrence.

| Symbol | Formula | Role |
| :--- | :--- | :--- |
| `doubleFact[n]` | `(2n - 3)!!` | common denominator for `E[n]` |
| `termA` | `2(n - 1) * prevOneNum` | scaled previous numerator |
| `termB` | `(2n - 5) * prevTwoNum` | scaled numerator from two steps back |
| `polyCoeff` | `n^2 - 3n + 3` | inhomogeneous recurrence factor |
| `termC` | `polyCoeff * doubleFact[n - 1]` | lifts constant term onto common denominator |
| `currentNum` | `termA - termB + termC` | unreduced numerator over `doubleFact[n]` |

This integer form avoids all fraction additions inside the loop.

Worked example for `n = 2..6` starting from `prevTwoNum = 2`, `doubleFact[2] = 1`, `prevOneNum = 10`, `doubleFact[3] = 3`:

- `n = 4`: `termA = 6 * 10 = 60`, `termB = 3 * 2 = 6`, `termC = 7 * 3 = 21`, `currentNum = 75`, `doubleFact = 15`. Canceling `3` and `5` gives `5`.
- `n = 5`: `termA = 8 * 75 = 600`, `termB = 5 * 10 = 50`, `termC = 13 * 15 = 195`, `currentNum = 745`, `doubleFact = 105`. Canceling `5` gives `149/21`.
- `n = 6`: `termA = 10 * 745 = 7450`, `termB = 7 * 75 = 525`, `termC = 21 * 105 = 2205`, `currentNum = 9130`, `doubleFact = 945`. Canceling `5` gives `1826/189`.

Base `10^9` stores up to `371` digits in `42` `int64` limbs. The largest factor `polyCoeff` is `30103`, and `30103 * 10^9` stays far below `2^63`.

## Code

Each block below comes verbatim from `solution.nim`.

Input scanner walks the raw buffer and parses non-negative integers without token allocation:

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let totalLength = inputData.len
  while scanPos < totalLength and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value
```

It skips blank lines, tabs, leading zeros, and missing final newlines in one linear pass.

Combined subtraction and addition computes `termA - termB + termC` in one limb sweep:

```nim
proc subAddBig(positiveA, negativeB, positiveC: BigUint): BigUint =
  var maxLen = positiveA.limbs.len
  if negativeB.limbs.len > maxLen:
    maxLen = negativeB.limbs.len
  if positiveC.limbs.len > maxLen:
    maxLen = positiveC.limbs.len
  result.limbs = newSeq[int64](maxLen)
  var borrow = 0'i64
  var carry = 0'i64
  for i in 0 ..< maxLen:
    let limbA = if i < positiveA.limbs.len: positiveA.limbs[i] else: 0'i64
    let limbB = if i < negativeB.limbs.len: negativeB.limbs[i] else: 0'i64
    let limbC = if i < positiveC.limbs.len: positiveC.limbs[i] else: 0'i64
    var diff = limbA - limbB - borrow
    if diff < 0'i64:
      diff = diff + limbBase
      borrow = 1'i64
    else:
      borrow = 0'i64
    let total = diff + limbC + carry
    if total >= limbBase:
      result.limbs[i] = total - limbBase
      carry = 1'i64
    else:
      result.limbs[i] = total
      carry = 0'i64
  if carry > 0'i64:
    result.limbs.add(carry)
  trimBig(result)
```

Separate `borrow` and `carry` bits keep each limb inside `[0, limbBase - 1]` with no signed big integers.

Fraction reduction divides out each odd prime factor of `doubleFact` while it divides the numerator:

```nim
proc reduceAndFormat(numerator, denominator: BigUint, oddPrimes: seq[int],
                     primeExponents: array[0 .. maxOddValue, int],
                     upperFactor: int): string =
  var reducedNum = copyBig(numerator)
  var reducedDen = copyBig(denominator)
  for idx in 0 ..< oddPrimes.len:
    let prime = oddPrimes[idx]
    if prime > upperFactor:
      break
    var remaining = primeExponents[prime]
    let prime64 = int64(prime)
    while remaining > 0 and modSmallBig(reducedNum, prime64) == 0'i64:
      divSmallInPlace(reducedNum, prime64)
      divSmallInPlace(reducedDen, prime64)
      dec remaining
  result = formatBig(reducedNum)
  if not isOneBig(reducedDen):
    result.add('/')
    result.add(formatBig(reducedDen))
```

This loop skips big-integer GCD because `primeExponents` holds the exact factorization of the denominator.

The recurrence loop steps from `4` up to `highestN` and formats only queried sizes:

```nim
  for sizeValue in 4 .. highestN:
    let termA = mulSmallBig(prevOneNum, int64(2 * (sizeValue - 1)))
    let termB = mulSmallBig(prevTwoNum, int64(2 * sizeValue - 5))
    let polyCoeff = int64(sizeValue * sizeValue - 3 * sizeValue + 3)
    let termC = mulSmallBig(doubleFact, polyCoeff)
    let currentNum = subAddBig(termA, termB, termC)
    let oddFactor = 2 * sizeValue - 3
    doubleFact = mulSmallBig(doubleFact, int64(oddFactor))
    addFactorExponents(oddFactor, oddPrimes, primeExponents)
    if needed[sizeValue]:
      answers[sizeValue] = reduceAndFormat(currentNum, doubleFact, oddPrimes,
                                           primeExponents, oddFactor)
    prevTwoNum = prevOneNum
    prevOneNum = currentNum
```

Updating `primeExponents` from `2 * sizeValue - 3` avoids refactoring the growing denominator on each step.

## Complexity

Let `N` be the largest queried `n` (`N <= 175`). Let `L` be the limb count (`L = O(N log N / 9)`). Let `P` be the odd prime count up to `2N - 3` (`P <= 68`).

The table below lists time and space by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan and query marking | `O(input bytes + t)` | `O(t + N)` |
| Odd prime sieve up to `2N - 3` | `O(N log log N)` | `O(N)` |
| Recurrence step across `4..N` | `O(N * L)` | `O(L)` |
| Prime cancellation and formatting | `O(N * (P + N / log N) * L)` | `O(N * L)` |
| Buffered output write | `O(output bytes)` | `O(flushBlockBytes)` |
| **Total** | **`O(N^2 * L)`** | **`O(N * L)`** |

Naive Markov summation uses `O(N^2)` fraction additions and big-integer GCD calls per step, which grows much slower than small-prime cancellation.

With `N <= 175`, `L <= 42`, and `P <= 68`, the entire precomputation and output fit comfortably inside the limits.
