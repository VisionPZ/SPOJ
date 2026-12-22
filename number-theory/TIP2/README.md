# TIP2 — Totient in permutation (medium) (SPOJ)

<https://www.spoj.com/problems/TIP2/>

## Problem

For each query limit `M`, find the integer `N` with `1 < N < M` whose Euler totient `phi(N)` uses the same base-10 digits as `N` in some order, and minimizes the ratio `N / phi(N)`. If two values tie on ratio, print the larger `N`; if none exists, print `No solution.`.

Input starts with `T`, the number of test cases. Each of the next `T` lines holds one integer `M`.

Output prints one line per query containing the winning `N` (with no leading zeros) or `No solution.`.

This table lists the problem constraints and judge limits.

| Item | Bound |
|---|---|
| Test cases `T` | `1 < T < 10^2` |
| Query limit `M` | `1 < M < 10^12` |
| Time limit | 3 s |
| Memory limit | 1536 MB |
| Source limit | 10000 B |

Every answer stays strictly below its query limit `M`.

Sample input:

```
3
22
222
2222
```

Sample output:

```
21
63
291
```

## Idea

Think of searching for a balanced rectangle of a given maximum area: two nearly equal prime sides make the ratio closest to 1.

For every `M` above `25000`, the solver searches prime pairs `(pVal, qVal)` near `sqrt(M - 1)` from largest `pVal` downward and tightens exact lower and upper bounds on `qVal`. Small queries up to `25000` use a precomputed totient sieve, and sorting queries descending reuses the last winning `N` whenever it still fits below the next `M`.

A direct totient sieve up to `10^12` would need terabytes of memory and time.

## Why It Works

1. Any number `N` and its digit permutation `phi(N)` share the same remainder modulo `9`. For a prime pair `N = pVal * qVal`, `N - phi(N) = pVal + qVal - 1`, so valid pairs satisfy `(pVal + qVal) mod 9 == 1`.
2. Primes cannot win because `p - 1` never matches `p mod 9`. Prime powers `p^e` (`e >= 2`) require `p = 3` and give ratio `3 / 2 = 1.5`, which loses to `20617 / 20176` once `M > 20617`.
3. Any integer below `M` with three or more prime factors (counted with multiplicity) has a smallest prime factor `p <= cbrt(M - 1)`. Its ratio exceeds `p / (p - 1) >= c / (c - 1)`. When `intCbrt(maxCand) * bestD <= bestN`, no such number can tie or beat the current semiprime best.
4. For a fixed `pVal`, increasing `qVal` strictly lowers `N / phi(N)`. Walking `qVal` downward stops at the first permutation match because every smaller `qVal` produces a worse ratio.
5. For `N < 10^12`, cross-multiplied ratios like `N * bestP` reach `10^24` and overflow 64-bit integers. Comparing `(N - phi(N)) * bestP` against `(bestN - bestP) * phi(N)` with exact 128-bit products (`mul128` and `cmpMul`) eliminates both overflow and floating-point rounding error.
6. When queries are sorted descending, if a winning `N` for a larger query satisfies `N < lim` for the next smaller query `lim`, then `N` remains optimal inside the smaller interval `(1, lim)` with the same tie-break rule.

This table lists the terms used by the bounding algebra.

| Term | Meaning |
|---|---|
| `maxCand` | `M - 1`, largest legal candidate `N` |
| `bestN`, `bestP` | best candidate `N` and its `phi(N)` |
| `bestD` | `bestN - bestP`, exact numerator of `(N / phi(N)) - 1` |
| `numVal` | `bestN * (pVal - 1)` |
| `denVal` | `bestP * pVal` |
| `gapVal` | `numVal - denVal`, positive when `pVal` can still beat `bestN` |
| `qMin` | `ceil(numVal / gapVal)`, smallest `qVal` able to tie or beat `bestN` |
| `qMax` | `floor(maxCand / pVal)`, largest `qVal` keeping `pVal * qVal < M` |

When `cmpMul(maxCand, gapVal, pVal, numVal) < 0`, no smaller `pVal` can improve the ratio and the outer loop stops.

This table traces concrete query limits and their exact optimal answers.

| `M` | `N` | `phi(N)` | Factorization | `N - phi(N)` | Ratio `N / phi(N)` |
|---|---|---|---|---|---|
| 21 | No solution. | - | - | - | - |
| 22 | 21 | 12 | `3 * 7` | 9 | 1.750000000 |
| 63 | 21 | 12 | `3 * 7` | 9 | 1.750000000 |
| 64 | 63 | 36 | `3^2 * 7` | 27 | 1.750000000 |
| 222 | 63 | 36 | `3^2 * 7` | 27 | 1.750000000 |
| 2222 | 291 | 192 | `3 * 97` | 99 | 1.515625000 |
| 2818 | 2817 | 1872 | `3^2 * 313` | 945 | 1.504807692 |
| 10000000 | 8319823 | 8313928 | `2339 * 3557` | 5895 | 1.000709051 |
| 1000000000000 | 999969830467 | 999967830496 | `998513 * 1001459` | 1999971 | 1.000002000 |

Notice how `63` beats `21` on equal ratio at `M = 64`, while `2817` (`3^2 * 313`) shows why small `M` values need the exact totient sieve.

## Code

**Exact 128-bit ratio comparison.** Avoids 64-bit overflow when comparing `N / phi(N)` for values up to `10^12`.

```nim
proc mul128(valA, valB: uint64): tuple[hi, lo: uint64] =
  let aLo = valA and 0xFFFFFFFF'u64
  let aHi = valA shr 32
  let bLo = valB and 0xFFFFFFFF'u64
  let bHi = valB shr 32
  let pLo = aLo * bLo
  let mA = aHi * bLo
  let mB = aLo * bHi
  let carry = (pLo shr 32) + (mA and 0xFFFFFFFF'u64) + (mB and 0xFFFFFFFF'u64)
  (aHi * bHi + (mA shr 32) + (mB shr 32) + (carry shr 32), (pLo and 0xFFFFFFFF'u64) or (carry shl 32))

proc cmpMul(a1, b1, a2, b2: uint64): int =
  let prodL = mul128(a1, b1)
  let prodR = mul128(a2, b2)
  if prodL.hi != prodR.hi: return if prodL.hi < prodR.hi: -1 else: 1
  if prodL.lo != prodR.lo: return if prodL.lo < prodR.lo: -1 else: 1
  0
```

Splitting each 64-bit operand into 32-bit halves computes an exact 128-bit product with no overflow. Both functions run in `O(1)`.

**Digit permutation check.** Rejects mismatched digit counts immediately before checking the ten counters.

```nim
proc isPerm(leftNum, rightNum: uint64): bool =
  var counts: array[10, int]
  var leftVal = leftNum
  var rightVal = rightNum
  while leftVal > 0'u64 and rightVal > 0'u64:
    let nextL = leftVal div 10'u64
    let nextR = rightVal div 10'u64
    inc counts[int(leftVal - nextL * 10'u64)]
    dec counts[int(rightVal - nextR * 10'u64)]
    leftVal = nextL
    rightVal = nextR
  if leftVal != rightVal: return false
  for digit in 0 .. 9:
    if counts[digit] != 0: return false
  true
```

Walking both numbers together stops unequal-length pairs before scanning `counts`. Cost is `O(log10 N)`.

**Bounded semiprime search.** Walks `pVal` downward from `sqrt(M - 1)` and checks only primes `qVal` inside `[qMin, qMax]` with `(pVal + qVal) mod 9 == 1`.

```nim
proc solveQuery(lim: uint64): uint64 =
  if lim <= 21'u64: return 0'u64
  let maxCand = lim - 1'u64
  if maxCand <= uint64(SmallLim): return uint64(sBestN[int(maxCand)])
  var bestN = uint64(sBestN[SmallLim])
  var bestP = uint64(sBestP[SmallLim])
  var bestD = bestN - bestP
  var pIdx = upperPrime(intSqrt(maxCand))
  while pIdx >= 0:
    let pVal = uint64(primes[pIdx])
    if pVal < 3'u64: break
    let numVal = bestN * (pVal - 1'u64)
    let denVal = bestP * pVal
    if numVal <= denVal: break
    let gapVal = numVal - denVal
    if cmpMul(maxCand, gapVal, pVal, numVal) < 0: break
    var qMin = (numVal - 1'u64) div gapVal + 1'u64
    if qMin <= pVal: qMin = pVal + 1'u64
    let qMax = maxCand div pVal
    if qMin > qMax:
      dec pIdx; continue
    let mod9 = (10'u64 - (pVal mod 9'u64)) mod 9'u64
    var hit = false
    if qMax > uint64(SieveLim):
      let mod18 = if (mod9 and 1'u64) == 1'u64: mod9 else: mod9 + 9'u64
      var qVal = qMax
      let rem18 = qVal mod 18'u64
      qVal -= (if rem18 >= mod18: rem18 - mod18 else: rem18 + 18'u64 - mod18)
      let stopQ = if qMin > uint64(SieveLim): qMin else: uint64(SieveLim) + 1'u64
      while qVal >= stopQ:
        if isPrime64(qVal) and tryPair(pVal, qVal, bestN, bestP, bestD):
          hit = true; break
        if qVal < 18'u64: break
        qVal -= 18'u64
    if not hit and qMin <= uint64(SieveLim):
      var qIdx = upperPrime(if qMax < uint64(SieveLim): qMax else: uint64(SieveLim))
      while qIdx > pIdx:
        let qVal = uint64(primes[qIdx])
        if qVal < qMin: break
        if qVal mod 9'u64 == mod9 and tryPair(pVal, qVal, bestN, bestP, bestD): break
        dec qIdx
    dec pIdx
  if intCbrt(maxCand) * bestD > bestN: return scanTotients(int(maxCand), false)
  bestN
```

The `isPrime64` branch handles any `qVal` past `SieveLim` using deterministic Miller-Rabin bases `2, 3, 5, 7, 11, 13, 17`. The final `intCbrt` guard falls back to a full totient sieve if a semiprime proof ever fails.

**Descending query reuse.** Sorts query indices by descending `M` so close queries reuse the previous optimal `N`.

```nim
  var lastBest = 0'u64
  for idx in 0 ..< total:
    let qIdx = order[idx]
    let lim = queries[qIdx]
    if lastBest > 0'u64 and lastBest < lim: answers[qIdx] = lastBest
    else:
      lastBest = solveQuery(lim); answers[qIdx] = lastBest
```

Because `lastBest` is optimal in the larger range, it stays optimal in any smaller range that still contains it. That avoids repeated prime searches on clustered inputs.

## Complexity

This table breaks down time and space across each phase of the program (`S = 1.2 * 10^6` sieve limit, `K = 25000` small totient limit, `T` queries, `W` checked prime pairs per uncached query).

| Phase | Time | Space |
|---|---|---|
| Prime sieve up to `S` | `O(S log log S)` | `O(S)` |
| Small totient prefix up to `K` | `O(K log log K)` | `O(K)` |
| Sorting queries | `O(T^2)` | `O(T)` |
| Answering queries | `O(T * W * log10 M)` | `O(1)` |

This table summarizes the overall asymptotic bounds.

| Measure | Big O |
|---|---|
| Time | `O(S log log S + T^2 + T * W * log10 M)` |
| Space | `O(S + T)` |

A naive full sieve up to `M < 10^12` needs `O(M)` time and space, which exceeds both judge limits by orders of magnitude. Fixed tables keep memory near 2 MB, and tight ratio bounds keep `W` tiny even at `M = 10^12`.
