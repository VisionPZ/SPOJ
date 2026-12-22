# PARCARD2 — Partition function (HARD) (SPOJ)

Problem URL: https://www.spoj.com/problems/PARCARD2/

## Problem

Given a non-negative integer `n`, count the distinct ways to write `n` as a sum of positive integers when order does not matter. This value is the integer partition function `p(n)`.

The input contains a single integer `n`. Print `p(n)` as one decimal integer followed by a newline.

The table below lists the input bounds and judge limits.

| Item | Constraint or limit |
| --- | --- |
| Input `n` | `0 <= n <= 10^8` |
| Max output size | `11132` decimal digits for `n = 10^8` |
| Time limit | `30 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The largest answer exceeds 11,000 digits, so arbitrary-precision arithmetic is required.

Sample input:

```text
2013
```

Sample output:

```text
6805659785780163657391920602286596663406217911
```

## Idea

Think of a large sum as a rough estimate sharpened by smaller and smaller corrections, like zooming in on a number one digit group at a time. The Hardy-Ramanujan-Rademacher (HRR) series writes `p(n)` as a convergent sum of exponential terms whose sizes drop rapidly as the index `k` grows.

Compute `pi` and `ln 2` once to full precision, then sum terms `k = 1 .. termLimit` using shrinking precision proportional to `1 / k`. Use the multiplicative decomposition of the Kloosterman sum `A_k(n)` to skip zero terms before evaluating any exponential or trigonometric function. A direct dynamic program takes `O(n * sqrt(n))` work, which reaches `10^12` steps for `n = 10^8`, while HRR needs only a few thousand terms.

## Why It Works

1. For `n <= 400`, Euler's pentagonal number theorem recurrence fits inside unsigned 64-bit integers and returns the exact count directly.
2. For `n > 400`, set `m = 24 * n - 1` and `x_k = pi * sqrt(m) / (6 * k)`. Rademacher's theorem expresses `p(n)` as the exact sum over `k >= 1` of `A_k(n) * sqrt(3 / k) * (2 / m) * F(x_k)`.
3. Here `F(x) = exp(x) * (1 - 1 / x) + exp(-x) * (1 + 1 / x) = 2 * (cosh(x) - sinh(x) / x)`. Whenever `x_k > ln(m) + 16`, the `exp(-x_k)` term stays well below rounding accuracy and is dropped.
4. By Whiteman's factorization and the Chinese Remainder Theorem, `A_k(n) / sqrt(k)` decomposes into a small integer coefficient times sines or cosines of rational multiples of `pi`.
5. Every prime factor `p >= 5` contributes zero whenever `1 - 24 * n` is a quadratic non-residue mod `p` (or divisible by `p` with exponent `>= 2`). More than half of all `k` vanish immediately with integer arithmetic only.
6. The `sqrt(k)` inside `A_k(n)` cancels the `1 / sqrt(k)` in the outer factor. Separating terms with and without `3 | k` keeps `sqrt(3)` outside the entire loop.
7. Because `p(n)` is an integer, stopping once Rademacher's remainder bound drops below `0.25` and rounding to the nearest integer guarantees the exact value.
8. High-precision `exp` and `cos`/`sin` use argument reduction by powers of two followed by baby-step giant-step Taylor evaluation on base-`2^32` limbs with Karatsuba multiplication.
9. Terms whose magnitude falls below `2^20` drop cleanly into standard 64-bit floating point (`float64`), eliminating arbitrary-precision work for the tail.

This table defines each term in the HRR sum.

| Term | Meaning |
| --- | --- |
| `m` | `24 * n - 1`, shifted argument of the series |
| `x_k` | `pi * sqrt(m) / (6 * k)`, exponential argument for index `k` |
| `A_k(n)` | Finite Kloosterman-type sum of roots of unity for denominator `k` |
| `F(x_k)` | `2 * (cosh(x_k) - sinh(x_k) / x_k)` |
| `termLimit` | Smallest `N` where Rademacher's remainder bound is under `0.25` |
| `maxPrec` | Base-`2^32` limb count covering `x_1 / ln 2` plus guard bits |

As `k` increases, `x_k` shrinks as `1 / k`, so both precision and runtime concentrate in the first few terms.

The table below shows the first six HRR terms for the sample input `n = 2013` (`m = 48311`, `x_1 = 115.0858`).

| `k` | `A_k(2013)` | `x_k` | Term contribution | Running sum |
| --- | --- | --- | --- | --- |
| `1` | `+1.000000` | `115.0858` | `+6.8057e+45` | `6.8057e+45` |
| `2` | `-1.000000` | `57.5429` | `-4.8750e+20` | `6.8057e+45` |
| `3` | `+1.969616` | `38.3619` | `+3.6330e+12` | `6.8057e+45` |
| `4` | `+0.765367` | `28.7714` | `+8.2851e+07` | `6.8057e+45` |
| `5` | `-1.381966` | `23.0172` | `-4.2023e+05` | `6.8057e+45` |
| `6` | `-1.285575` | `19.1810` | `-7.6295e+03` | `6.8057e+45` |

Each step cuts the correction sharply until the remaining terms fix the final integer digits of `6805659785780163657391920602286596663406217911`.

## Code

Karatsuba multiplication splits operands above 40 base-`2^32` limbs to accelerate full-precision steps.

```nim
proc mulKaraU(left: BigUint; right: BigUint): BigUint =
  let leftLen = left.len
  let rightLen = right.len
  if leftLen == 0 or rightLen == 0:
    return @[]
  if leftLen < KaraCutoff or rightLen < KaraCutoff:
    return mulSchoolSlice(left, 0, leftLen, right, 0, rightLen)
  let maxLen = (if leftLen > rightLen: leftLen else: rightLen)
  let splitLen = (maxLen + 1) shr 1
  let leftLow = sliceU(left, 0, splitLen)
  let leftHigh = sliceU(left, splitLen, leftLen - splitLen)
  let rightLow = sliceU(right, 0, splitLen)
  let rightHigh = sliceU(right, splitLen, rightLen - splitLen)
  if leftHigh.len == 0:
    var outVal = mulKaraU(leftLow, rightLow)
    let highPart = mulKaraU(leftLow, rightHigh)
    addShiftedU(outVal, highPart, splitLen)
    trimU(outVal)
    return outVal
  if rightHigh.len == 0:
    var outVal = mulKaraU(leftLow, rightLow)
    let highPart = mulKaraU(leftHigh, rightLow)
    addShiftedU(outVal, highPart, splitLen)
    trimU(outVal)
    return outVal
  let prodLow = mulKaraU(leftLow, rightLow)
  let prodHigh = mulKaraU(leftHigh, rightHigh)
  let leftSum = addU(leftLow, leftHigh)
  let rightSum = addU(rightLow, rightHigh)
  let prodMidSum = mulKaraU(leftSum, rightSum)
  let prodMidSub = subU(prodMidSum, prodLow)
  let prodMid = subU(prodMidSub, prodHigh)
  var outVal = newSeq[uint32](leftLen + rightLen + 2)
  addShiftedU(outVal, prodLow, 0)
  addShiftedU(outVal, prodMid, splitLen)
  addShiftedU(outVal, prodHigh, splitLen shl 1)
  trimU(outVal)
  return outVal
```

Splitting handles unbalanced sizes directly so mismatched operands never waste a recursive multiplication. The cost scales as `O(L^1.585)` for `L` limbs.

Binary splitting evaluates Chudnovsky's series for `pi` once before the main loop.

```nim
proc computePi(precLimbs: int): BigFloat =
  let work = precLimbs + 4
  let bits = work * LimbBits
  let terms = (bits div 47) + 4
  var pAll, qAll, tAll: BigUint
  var tSign: int
  chudSplit(0, terms, pAll, qAll, tAll, tSign)
  let qFloat = BigFloat(sign: 1, exp: 0, limbs: qAll)
  let tFloat = BigFloat(sign: tSign, exp: 0, limbs: tAll)
  let sq10005 = bfSqrt(bfFromUint(10005'u64), work)
  var num = bfMul(qFloat, sq10005, work)
  num = bfMulSmall(num, 426880'u32, work)
  return bfDiv(num, tFloat, precLimbs)
```

Each Chudnovsky term adds about 47 bits, so 37,000 bits need fewer than 800 terms. One final square root and division produce `pi` for every later step.

Rademacher's error bound finds the smallest safe cutoff `termLimit` by binary search.

```nim
proc rademacherError(nVal: float64; termLimit: int): float64 =
  let nf = float64(termLimit)
  let arg = RadC3 * sqrt(nVal) / nf
  if arg > 700.0:
    return 1e300
  return RadC1 / sqrt(nf) + RadC2 * sqrt(nf / (nVal - 1.0)) * sinh(arg)

proc findTermLimit(nVal: int64): int =
  let nf = float64(nVal)
  var hi = int(ceil(sqrt(nf))) + 16
  if hi < 32:
    hi = 32
  while rademacherError(nf, hi) >= 0.25:
    hi = hi shl 1
  var lo = 1
  while hi - lo > 1:
    let mid = (lo + hi) shr 1
    if rademacherError(nf, mid) < 0.25:
      hi = mid
    else:
      lo = mid
  return hi
```

Guarding `arg > 700.0` prevents floating-point overflow in `sinh` when `n` is large. Keeping the bound under `0.25` leaves wide margin for rounding to the exact integer.

The main solver chooses the fast pentagonal recurrence for small `n` and switches to adaptive-precision HRR for large `n`.

```nim
  for kVal in 1 .. termLimit:
    var desc: AkDesc
    buildAkDescClean(nVal, kVal, desc)
    if desc.coeff == 0'i64:
      continue
    let xkFloat = x1Float / float64(kVal)
    let termLog2 = (xkFloat - logM + 1.25) / Ln2Float
    if termLog2 < 20.0:
      var akF = float64(desc.coeff)
      for idx in 0 ..< desc.angleCount:
        akF *= evalTrigFloat(desc.angles[idx])
      var fVal = 0.0
      if xkFloat < 0.05:
        let x2 = xkFloat * xkFloat
        fVal = 2.0 * x2 * (1.0 / 3.0 + x2 * (1.0 / 30.0 + x2 / 840.0))
      else:
        let ex = exp(xkFloat)
        let emx = 1.0 / ex
        fVal = ex * (1.0 - 1.0 / xkFloat) + emx * (1.0 + 1.0 / xkFloat)
      let contrib = akF * fVal
      if desc.hasSqrt3:
        tailDiv3 += contrib
      else:
        tailNo3 += contrib
    else:
      var precBits = int(ceil(termLog2)) + 160
      if precBits < 128:
        precBits = 128
      var precLimbs = ((precBits + LimbBits - 1) div LimbBits) + 4
      if precLimbs > maxPrec:
        precLimbs = maxPrec
      let xkVal = bfDivSmall(x1Val, uint32(kVal), precLimbs)
      let expX = bfExp(xkVal, ln2Val, precLimbs)
      let invX = bfInv(xkVal, precLimbs)
      var fVal = bfMul(expX, bfSub(oneVal, invX, precLimbs), precLimbs)
      if xkFloat < logM + 16.0:
        let invExpX = bfInv(expX, precLimbs)
        let negTerm = bfMul(invExpX, bfAdd(oneVal, invX, precLimbs), precLimbs)
        fVal = bfAdd(fVal, negTerm, precLimbs)
      var akVal = bfFromInt(desc.coeff)
      for idx in 0 ..< desc.angleCount:
        let trigVal = evalTrigBf(desc.angles[idx], piVal, precLimbs)
        akVal = bfMul(akVal, trigVal, precLimbs)
      let contrib = bfMul(akVal, fVal, precLimbs)
      if desc.hasSqrt3:
        sumDiv3 = bfAdd(sumDiv3, contrib, maxPrec)
      else:
        sumNo3 = bfAdd(sumNo3, contrib, maxPrec)
```

Checking `desc.coeff == 0'i64` skips zero terms before any floating-point evaluation. Splitting `sumNo3` and `sumDiv3` defers the single `sqrt(3)` multiply until after the loop finishes.

Input reads into one buffer via `readBuffer` and parses digits by index. Output appends to a buffered string and writes once with a `1 shl 18` threshold.

## Complexity

Let `L = O(sqrt(n))` be the bit length of `p(n)` in base-`2^32` limbs (about `1169` limbs for `n = 10^8`), and let `M` be `termLimit` (about `3300` for `n = 10^8`). Let `alpha = log_2(3) ~= 1.585` be the Karatsuba exponent.

| Phase | Time | Space |
| --- | --- | --- |
| Constants `pi` and `ln 2` | `O(L^alpha * log L)` | `O(L)` |
| `A_k(n)` integer decomposition | `O(M * sqrt(M))` | `O(1)` |
| High-precision HRR terms (`prec ~ L / k`) | `O(sqrt(L) * L^alpha)` | `O(L)` |
| `float64` tail terms | `O(M)` | `O(1)` |
| Divide-and-conquer decimal output | `O(L^alpha * log L)` | `O(L)` |
| Total | `O(L^(alpha + 0.5))` = `O(n^1.04)` worst-case arithmetic | `O(L)` = `O(sqrt(n))` |

Because `sum_{k>=1} k^(-alpha)` converges, all high-precision terms after `k = 1` add only a small constant factor over the first term. By contrast, Euler's pentagonal recurrence needs `O(n * sqrt(n))` big-integer additions and far more memory.

For `n = 10^8`, memory stays under a few megabytes and the series finishes in a fraction of a second.
