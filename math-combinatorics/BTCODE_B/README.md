# BTCODE_B — Finding Minimum (SPOJ)

https://www.spoj.com/problems/BTCODE_B/

## Problem

You receive positive integer exponents, positive weights, and a target product `x`. Positive real variables satisfy `x1^k1 * x2^k2 * ... * xn^kn = x`. Find the minimum value of `a1 * x1^y1 + a2 * x2^y2 + ... + an * xn^yn`, rounded to the nearest integer.

Input starts with `t`, the number of test cases. Each case gives `n` and `x`, then line `k1 ... kn`, line `a1 ... an`, and line `y1 ... yn`. Output prints one rounded integer per line, and no case ends in `.5`.

The table below lists the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `t` | `t <= 25` |
| Variables `n` | `1 <= n <= 20` |
| Target product `x` | `1 <= x <= 1000000` |
| Arrays `ki, ai, yi` | `1 <= ki, ai, yi <= 20` |
| Variables `xi` | positive real numbers |
| Time / Memory / Source | 405 ms / 1536 MB / 50000 B |

Answers reach `20 * (10^6)^20 = 2 * 10^121`, so outputs span up to 122 digits.

Sample input:

```text
2
1 4
2
3
3
2 6
1 1
1 1
1 1
```

Sample output:

```text
24
5
```

## Idea

Think of the terms as parcels sharing one fixed budget measured by their product. Weighted AM-GM (the weighted arithmetic mean is at least the weighted geometric mean) locks the smallest sum directly in closed form.

Substitute `ui = ai * xi^yi` and weight `wi = ki / yi`, with total weight `W = sum(wi)`. The logarithm of the exact minimum follows in `O(n)` terms per case, and fixed-point binary arithmetic avoids 64-bit floating-point loss on 122-digit outputs. Naive search or `float64` loses either speed or all digits past 16.

Using the exact closed form with high-precision fixed-point math handles both accuracy and speed.

## Why It Works

1. Set `ui = ai * xi^yi` so `xi = (ui / ai)^(1 / yi)`.
2. The product constraint turns into `prod(ui^wi) = x * prod(ai^wi)` with `wi = ki / yi`.
3. Define `alpha_i = wi / W`, where `W = sum(wi)`, so `sum(alpha_i) = 1`.
4. Weighted AM-GM gives `sum(ui) = sum(alpha_i * (ui / alpha_i)) >= prod((ui / alpha_i)^alpha_i)`.
5. Equality holds when every `ui / alpha_i` matches one positive constant `C`, which yields `C = W * x^(1/W) * prod((ai / wi)^(wi/W))`.
6. Put weights over `commonDenom = lcm(y1, ..., yn)` so `termWeight_i = ki * (commonDenom / yi)` and `weightTotal = sum(termWeight_i)` stay exact in `uint64`.

The table below lists each symbol in the closed form.

| Symbol | Formula | Role |
| :--- | :--- | :--- |
| `commonDenom` | `lcm(y1, ..., yn)` | clears denominators (`<= 232792560`) |
| `termWeight` | `ki * (commonDenom / yi)` | exact numerator of `wi` |
| `weightTotal` | `sum(termWeight)` | exact numerator of `W` (`< 10^11`) |
| `netPower[m]` | signed sum of `termWeight` | combines `ln(ai) + ln(yi) - ln(ki)` for `m` in `1..20` |
| `lnAnswer` | `ln(weightTotal) - ln(commonDenom) + (commonDenom * ln(x) + sum) / weightTotal` | natural log of the minimum (`<= 279.31`) |

Grouping logs by integer value `1..20` reuses one precomputed table and cuts per-term log calls to zero.

Worked example (`x = 8`, `k = [1, 2]`, `a = [2, 3]`, `y = [2, 1]`):

- `commonDenom = lcm(2, 1) = 2`, `termWeight = [1, 4]`, `weightTotal = 5`, `W = 2.5`.
- `ln(x) = ln(8) = 2.07944154`.
- Term 0 has `w = 0.5`, `a * y / k = 4`, and `1 * ln(4) = 1.38629436`.
- Term 1 has `w = 2`, `a * y / k = 1.5`, and `4 * ln(1.5) = 1.62186043`.
- `lnAnswer = ln(5) - ln(2) + (2 * 2.07944154 + 1.38629436 + 1.62186043) / 5 = 2.34969831`.
- `exp(2.34969831) = 10.48240678`, which rounds to `10`.

Base precision uses 24 fractional limbs of 32 bits (768 fractional bits) plus 2 integer limbs (64 integer bits). The largest answer fits in 404 integer bits, leaving over 360 fractional bits for rounding. If the 96 bits below the half bit all match a `.5` tie, the solver doubles precision up to 192 fractional limbs.

## Code

Each block below comes verbatim from `solution.nim`.

Bulk input scanner skips control bytes and reads positive integers without allocating tokens:

```nim
proc nextInt(buffer: string, scanPos: var int): int =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLength and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + (int(buffer[scanPos]) - firstDigitValue)
    inc scanPos
  result = value
```

The loop handles blank lines, tabs, leading zeros, and missing final newlines in `O(bytes)` time.

High-precision multiplication uses `uint64` accumulators so each `uint32` limb product never overflows:

```nim
proc mulBig(left, right: BigFixed, fracLimbs: int): BigFixed =
  let totalLimbs = left.limbs.len
  var acc = newSeq[uint64](totalLimbs * 2)
  for i in 0 ..< totalLimbs:
    let leftLimb = uint64(left.limbs[i])
    if leftLimb == 0'u64:
      continue
    var carry = 0'u64
    for j in 0 ..< totalLimbs:
      let prod = leftLimb * uint64(right.limbs[j]) + acc[i + j] + carry
      acc[i + j] = prod and limbMask
      carry = prod shr limbBits
    var carryIdx = i + totalLimbs
    while carry != 0'u64 and carryIdx < acc.len:
      let total = acc[carryIdx] + carry
      acc[carryIdx] = total and limbMask
      carry = total shr limbBits
      inc carryIdx
  result.limbs = newSeq[uint32](totalLimbs)
  for i in 0 ..< totalLimbs:
    result.limbs[i] = uint32(acc[fracLimbs + i])
  if fracLimbs > 0 and (acc[fracLimbs - 1] and (1'u64 shl (limbBits - 1))) != 0'u64:
    var carry = 1'u64
    var roundIdx = 0
    while carry != 0'u64 and roundIdx < totalLimbs:
      let total = uint64(result.limbs[roundIdx]) + carry
      result.limbs[roundIdx] = uint32(total and limbMask)
      carry = total shr limbBits
      inc roundIdx
  result.negative = left.negative != right.negative
  if isZero(result):
    result.negative = false
```

Carrying inside the inner loop keeps each sum within `2^64 - 1`, and the round bit keeps error below one half ulp. Cost is `O(L^2)` for `L` limbs.

The logarithm reduces any positive integer into `[1/sqrt(2), sqrt(2)]` and evaluates the `atanh` series:

```nim
proc computeLnUint(raw: uint64, lnTwo: BigFixed, fracLimbs: int): BigFixed =
  if raw == 1'u64:
    return initBig(fracLimbs)
  var copy = raw
  var expTwo = 0
  while copy > 1'u64:
    copy = copy shr 1
    inc expTwo
  var reduced = shiftRightBits(fromUint64(raw, fracLimbs), expTwo)
  if toFloat64(reduced, fracLimbs) > sqrtTwoApprox:
    reduced = shiftRightBits(reduced, 1)
    inc expTwo
  let oneValue = fromUint64(1'u64, fracLimbs)
  var ratio = divBig(subBig(reduced, oneValue), addBig(reduced, oneValue), fracLimbs)
  let ratioNeg = ratio.negative
  ratio.negative = false
  let ratioSq = mulBig(ratio, ratio, fracLimbs)
  var term = ratio
  var acc = ratio
  var oddDivisor = 3'u32
  while true:
    term = mulBig(term, ratioSq, fracLimbs)
    if isZero(term):
      break
    acc = addMag(acc, divSmall(term, oddDivisor))
    oddDivisor = oddDivisor + 2'u32
  acc = shiftLeftBits(acc, 1)
  acc.negative = ratioNeg
  if isZero(acc):
    acc.negative = false
  result = addBig(acc, mulUint64(lnTwo, uint64(expTwo)))
```

Every term shares the same sign and shrinks by at least `34x`, so about `5` bits converge per step. Cost is `O(L^3)` per distinct integer `raw`.

The exponential scales the reduced argument down by `2^8`, sums the Taylor series, and squares eight times:

```nim
proc computeExpSmall(exponent: BigFixed, fracLimbs: int): BigFixed =
  let scaled = shiftRightBits(exponent, expSquareSteps)
  let isNeg = scaled.negative
  var scaledAbs = scaled
  scaledAbs.negative = false
  let oneValue = fromUint64(1'u64, fracLimbs)
  var term = oneValue
  var acc = oneValue
  var step = 1'u32
  while true:
    term = divSmall(mulBig(term, scaledAbs, fracLimbs), step)
    if isZero(term):
      break
    if isNeg and (step and 1'u32) == 1'u32:
      acc = subBig(acc, term)
    else:
      acc = addBig(acc, term)
    inc step
  for i in 0 ..< expSquareSteps:
    acc = mulBig(acc, acc, fracLimbs)
  result = acc
```

Dividing by `2^8` keeps the scaled argument small, so the series stops after about `55` terms at base precision.

The solver collects exact integer weights, evaluates `lnAnswer`, splits off `shiftTwo * ln(2)`, and checks guard bits:

```nim
proc solveCaseWithCache(targetX: uint64, ks, coeffs, ys: seq[int], cache: PrecisionCache, forceRound: bool): string =
  let fracLimbs = cache.fracLimbs
  var commonDenom = 1'u64
  for i in 0 ..< ys.len:
    let yVal = uint64(ys[i])
    commonDenom = (commonDenom div gcdUint64(commonDenom, yVal)) * yVal
  var weightTotal = 0'u64
  var netPower: array[1 .. maxCoeffValue, int64]
  for i in 0 ..< ks.len:
    let termWeight = uint64(ks[i]) * (commonDenom div uint64(ys[i]))
    weightTotal = weightTotal + termWeight
    netPower[coeffs[i]] = netPower[coeffs[i]] + int64(termWeight)
    netPower[ys[i]] = netPower[ys[i]] + int64(termWeight)
    netPower[ks[i]] = netPower[ks[i]] - int64(termWeight)
  let lnX = computeLnUint(targetX, cache.lnTwo, fracLimbs)
  var numeratorSum = mulUint64(lnX, commonDenom)
  for value in 2 .. maxCoeffValue:
    let powerCount = netPower[value]
    if powerCount == 0:
      continue
    var absCount: uint64
    if powerCount < 0:
      absCount = uint64(-powerCount)
    else:
      absCount = uint64(powerCount)
    var term = mulUint64(cache.lnSmall[value], absCount)
    if powerCount < 0:
      term.negative = true
    numeratorSum = addBig(numeratorSum, term)
  let lnWeightTotal = computeLnUint(weightTotal, cache.lnTwo, fracLimbs)
  let lnCommonDenom = computeLnUint(commonDenom, cache.lnTwo, fracLimbs)
  let scaledNumerator = divBig(numeratorSum, fromUint64(weightTotal, fracLimbs), fracLimbs)
  let lnAnswer = addBig(subBig(lnWeightTotal, lnCommonDenom), scaledNumerator)
  let approxRatio = toFloat64(lnAnswer, fracLimbs) / lnTwoApprox
  var shiftTwo = int(approxRatio)
  if approxRatio >= 0.0 and approxRatio - float64(shiftTwo) >= 0.5:
    inc shiftTwo
  elif approxRatio < 0.0 and float64(shiftTwo) - approxRatio >= 0.5:
    dec shiftTwo
  var shiftBig: BigFixed
  if shiftTwo >= 0:
    shiftBig = mulUint64(cache.lnTwo, uint64(shiftTwo))
  else:
    shiftBig = mulUint64(cache.lnTwo, uint64(-shiftTwo))
    shiftBig.negative = true
  let remainder = subBig(lnAnswer, shiftBig)
  let expPart = computeExpSmall(remainder, fracLimbs)
  result = formatRounded(expPart, shiftTwo, fracLimbs, forceRound)
```

Using `netPower` cancels repeated logs, and pulling out `shiftTwo * ln(2)` keeps `exp` near `1`. If `formatRounded` returns empty, `main` doubles `fracLimbs` and retries.

## Complexity

Let `L` be the number of 32-bit limbs (`L = 26` at base precision) and `V = 20` be the max array value.

The table below breaks down time and space by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(t * n)` | `O(input bytes)` |
| Precompute `ln(2)` and `ln(1..20)` | `O(V * L^3)` | `O(V * L)` |
| Per-case weights and log sum | `O(n + V * L + L^3)` | `O(L)` |
| Per-case `exp` and decimal format | `O(L^3)` | `O(L)` |
| Total | `O(t * (n + L^3) + V * L^3)` | `O(input bytes + V * L)` |

Since `t <= 25`, `n <= 20`, and `L = 26` stay tiny, total work stays constant and small. Multidimensional search over `n` real variables grows exponentially with `n` and still loses precision past `10^16`.

Closed-form weighted AM-GM paired with fixed-point binary math solves every legal case fast and exact to the last digit.
