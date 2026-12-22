# PARTPLNE — Partitioning the plane (SPOJ)

<https://www.spoj.com/problems/PARTPLNE/>

## Problem

Select five distinct points from `4K + 5` given points in general position: one center `O` and four arms `A`, `B`, `C`, `D`.

Rays from `O` to the four arms split the remaining `4K` points into four open regions of `K` points each. No central angle may be a reflex angle.

Find the minimum sum of absolute cotangents of the four central angles and print it with six decimal places. Print `Impossible` when no valid choice exists.

Input gives `T <= 4` test cases, each with `K <= 100` and integer coordinates in `[0, 10^6]`.

## Idea

Fix the center `O` and sort the other `4K + 4` points counter-clockwise around `O`.

Because no three points are collinear, all `4K + 4` rays are distinct. Every valid choice puts `K` points inside each open sector. The four arms therefore sit `s = K + 1` steps apart cyclically.

The table lists the vector checks used for consecutive arms `v0`, `v1`, `v2`, `v3`.

| Quantity | Formula | Role |
| --- | --- | --- |
| Cross product | `v_r.x * v_{r+1}.y - v_r.y * v_{r+1}.x` | Positive iff the CCW angle lies in `(0, pi)` |
| Dot product | `v_r.x * v_{r+1}.x + v_r.y * v_{r+1}.y` | Gives the cotangent numerator up to sign |
| Cotangent term | `abs(dot) / cross` | Contributes to the exact rational sum |

Each arm angle is tested with exact 64-bit integer products, and candidate sums keep integer quotients separate from fractional remainders.

## Why It Works

Sorting the vectors around `O` uses two half-planes (`y > 0` or `(y == 0 and x > 0)` first, then the remaining half). Within one half-plane, `a` precedes `b` iff `cross(a, b) > 0`.

The four selected arms wrap around the sorted list once in steps of `K + 1`, so their CCW angles sum to `2 * pi`. Each angle is strictly less than `pi` iff its cross product with the next arm is positive.

When all four cross products are positive, `abs(dot) / cross` equals `abs(cot(theta))` for each angle. Splitting each ratio into `quot = num div den` and `rem = num mod den` avoids precision loss when `abs(cot(theta))` reaches `10^12`.

A `float64` difference separates candidates quickly when the gap exceeds `1e-11`. Closer comparisons and final six-digit round-half-to-even formatting run on exact fixed-width 384-bit integers (`array[6, uint64]`).

All coordinate differences lie in `[-10^6, 10^6]`, so every dot product and cross product lies in `[-2 * 10^12, 2 * 10^12]`. Each denominator product stays below `2^164`, and comparison cross-products stay below `2^331`, fitting inside six 64-bit limbs.

## Code

The solver partitions vectors around `centerPt` into upper and lower half-planes and mergesorts each half using integer cross products:

```nim
    mergeSortHalf(0, upperCount)
    mergeSortHalf(upperCount, totalVecs)
    for startIdx in 0..<stepSize:
      let vec0 = sortedVecs[startIdx]
      let vec1 = sortedVecs[startIdx + stepSize]
      let cross0 = vec0.x * vec1.y - vec0.y * vec1.x
      if cross0 <= 0'i64:
        continue
      let vec2 = sortedVecs[startIdx + stepSize + stepSize]
      let cross1 = vec1.x * vec2.y - vec1.y * vec2.x
      if cross1 <= 0'i64:
        continue
      let vec3 = sortedVecs[startIdx + stepSize + stepSize + stepSize]
      let cross2 = vec2.x * vec3.y - vec2.y * vec3.x
      if cross2 <= 0'i64:
        continue
      let cross3 = vec3.x * vec0.y - vec3.y * vec0.x
      if cross3 <= 0'i64:
        continue
```

When two candidates are within `1e-11`, `isBetter` switches to exact 384-bit rational cross-multiplication:

```nim
  let baseQuot = if cand.quotSum < best.quotSum: cand.quotSum else: best.quotSum
  let candExtra = uint64(cand.quotSum - baseQuot)
  let bestExtra = uint64(best.quotSum - baseQuot)
  let candFrac = buildFraction(candExtra, cand.rems, cand.dens)
  let bestFrac = buildFraction(bestExtra, best.rems, best.dens)
  let leftProd = mulBig(candFrac.num, bestFrac.den)
  let rightProd = mulBig(bestFrac.num, candFrac.den)
  return cmpBig(leftProd, rightProd) < 0
```

At the end of each test case, `formatCandidate` scales the exact remainder sum by `1000000` and applies round-half-to-even:

```nim
  let frac = buildFraction(0'u64, cand.rems, cand.dens)
  let scaledNum = mulU64(frac.num, ScaleFactor)
  let divRes = divModBig(scaledNum, frac.den)
  var scaledQuot = divRes.quot
  let twiceRem = mulU64(divRes.rem, 2'u64)
  let cmpHalf = cmpBig(twiceRem, frac.den)
  if cmpHalf > 0 or (cmpHalf == 0 and (scaledQuot and 1'u64) == 1'u64):
    inc scaledQuot
```

## Complexity

Let `N = 4K + 5 <= 405` be the point count per test case, and let `T <= 4` be the case count.

- **Time:** `O(T * N^2 log N)` — each center mergesorts `N - 1` vectors and scans `K + 1` arm quadruples in `O(N)`.
- **Space:** `O(N)` — fixed arrays hold points, sorted vectors, merge scratch space, and buffered I/O.
