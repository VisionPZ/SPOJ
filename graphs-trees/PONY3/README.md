# PONY3 — Discords Dilemma (SPOJ)

https://www.spoj.com/problems/PONY3/

## Problem

Each test case gives `N` boats. Boat `i` arrives uniformly at random inside `[0, a_i]` minutes, independent of the other boats. Print the expected wait time for the first boat to arrive.

Input begins with `T`, the number of test cases. Each test case gives `N`, followed by integers `a_1` through `a_N`.

Print one line per test case, rounded half up to six decimal places.

| Parameter | Constraint |
| --- | --- |
| `T` | `1 <= T <= 100` |
| `N` | `1 <= N <= 100` |
| `a_i` | `1 <= a_i <= 1000` |
| Product limit | `N * max{a_i} <= 10000` |
| Time / Memory / Source | `1 s` / `1536 MB` / `50000 B` |

Sample input:

```text
4
1
5
3
49 50 51
3
50 50 50
3
2 7 19
```

Sample output:

```text
2.500000
12.495000
12.500000
0.874687
```

## Idea

Think of the wait time as integrating the chance that no boat has arrived yet. Let `m = min(a_i)`. Boat `i` is still absent at time `t <= m` with probability `(a_i - t) / a_i`.

Expanding `prod(a_i - t)` in powers of `t` causes heavy cancellation when `N = 100`. Substituting `v = m - t` turns every factor into `d_i + v`, where `d_i = a_i - m >= 0`. Every coefficient stays non-negative, and exact base-`10^9` integers remove floating-point rounding drift.

## Why It Works

1. The expected wait time of the minimum arrival time is `E[W] = integral from 0 to m of prod((a_i - t) / a_i) dt`.
2. Setting `v = m - t` gives `integral from 0 to m of prod(d_i + v) dv` divided by `prod(a_i)`, where `d_i = a_i - m >= 0`.
3. Boats with `d_i = 0` only contribute a factor of `v`, counted in `minCount`.
4. Multiplying the remaining factors builds `sum(poly[k] * v^k)` with non-negative integer coefficients.
5. Integrating term by term yields `sum(poly[k] * m^(k + minCount + 1) / (k + minCount + 1))`.
6. Scaling numerator and denominator by `L = lcm(1, ..., N + 1)` keeps every division exact inside unsigned big integers.
7. Because `E[W] <= m / (N + 1) <= 500`, repeated subtraction finds the integer part and six decimal digits.
8. Checking `2 * remainder >= scaledDenom` applies exact round-half-up formatting, matching Java `System.out.printf("%.6f\n", answer)`.

| Term | Meaning |
| --- | --- |
| `minBoat` | Minimum arrival limit `m` across the `N` boats |
| `minCount` | Count of boats with `a_i == m` |
| `poly[k]` | Coefficient of `v^k` in `prod_{d_i > 0} (d_i + v)` |
| `fullLcm` | `lcm(1, 2, ..., N + 1)` used to clear integration denominators |
| `scaledDenom` | Common denominator `fullLcm * prod(a_i)` |

Worked example on sample case 4 (`N = 3`, `a = [2, 7, 19]`):

| Step | Action | Result |
| --- | --- | --- |
| Shifts | `m = 2`, `d = [0, 5, 17]` | `minCount = 1`, `denom = 266` |
| Polynomial | `(5 + v)(17 + v)` | `poly = [85, 22, 1]` |
| Scale | `L = lcm(1, 2, 3, 4) = 12` | `scaledDenom = 3192` |
| Terms | `85*4*6 + 22*8*4 + 1*16*3` | `totalNum = 2792` |
| Divide | `2792 / 3192 = 349 / 399` | `0.87468671679...` -> `0.874687` |

Under `N * max{a_i} <= 10000`, `prod(a_i)` stays at most `10^200` and `lcm(1..101)` stays at `43` digits. Each `BigUint` stores `40` base-`10^9` limbs (`360` digits), leaving wide headroom above the `246`-digit peak.

## Code

`buildLcmTable` precomputes `lcm(1..k)` up to `101` once before reading the input.

```nim
proc buildLcmTable(lcmTable: var array[maxBoats + 2, BigUint]) =
  setSmall(lcmTable[1], 1'u32)
  for value in 2 .. (maxBoats + 1):
    lcmTable[value] = lcmTable[value - 1]
    let v32 = uint32(value)
    let rem = modSmall(lcmTable[value], v32)
    let g = gcdUint(rem, v32)
    let needed = v32 div g
    if needed > 1'u32:
      mulSmall(lcmTable[value], needed)
```

For each test case, the solver builds `prod(d_i + v)` and tracks `prod(a_i)` in parallel.

```nim
    for idx in 0 ..< boatCount:
      let arrivalLimit = boats[idx]
      mulSmall(denom, uint32(arrivalLimit))
      let shiftVal = arrivalLimit - minBoat
      if shiftVal == 0:
        inc minCount
      else:
        let s32 = uint32(shiftVal)
        poly[polyLen] = poly[polyLen - 1]
        for k in countdown(polyLen - 1, 1):
          mulSmall(poly[k], s32)
          addBig(poly[k], poly[k - 1])
        mulSmall(poly[0], s32)
        inc polyLen
```

The integration loop clears each `k + minCount + 1` denominator with `fullLcm`.

```nim
    setSmall(totalNum, 0'u32)
    for k in 0 ..< polyLen:
      divSmall(fullLcm, uint32(k + minCount + 1), lcmPart)
      mulBig(poly[k], minPow, termProd)
      mulBig(termProd, lcmPart, termScaled)
      addBig(totalNum, termScaled)
      if k + 1 < polyLen:
        mulSmall(minPow, min32)
```

Long division extracts the integer part, six fractional digits, and exact round-half-up carry.

```nim
    var intPart = 0
    while cmpBig(totalNum, scaledDenom) >= 0:
      subBig(totalNum, scaledDenom)
      inc intPart

    var fracPart = 0
    for step in 0 ..< 6:
      mulSmall(totalNum, 10'u32)
      var digit = 0
      while cmpBig(totalNum, scaledDenom) >= 0:
        subBig(totalNum, scaledDenom)
        inc digit
      fracPart = fracPart * 10 + digit

    mulSmall(totalNum, 2'u32)
    if cmpBig(totalNum, scaledDenom) >= 0:
      inc fracPart
      if fracPart == 1000000:
        fracPart = 0
        inc intPart
```

## Complexity

Let `N <= 100` be the boat count and `L <= 40` be the number of base-`10^9` limbs.

| Phase | Time per test case | Space |
| --- | --- | --- |
| Precompute `lcmTable` (once) | `O(N * L)` | `O(N * L)` |
| Build `poly` and `denom` | `O(N^2 * L)` | `O(N * L)` |
| Exact integration sum | `O(N * L^2)` | `O(L)` |
| Division and rounding | `O((m / N + 6) * L)` | `O(L)` |
| Total per test case | `O(N^2 * L + N * L^2)` | `O(N * L)` |

Across `T = 100` worst-case distinct inputs (`N = 100`, `a_i = 1..100`), the Nim 0.19.4 binary finishes in `24 ms` under the `1 s` limit.
