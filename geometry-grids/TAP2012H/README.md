# TAP2012H — High Mountains (SPOJ)

https://www.spoj.com/problems/TAP2012H/

## Problem

Given `N` isosceles triangles resting on the x-axis, compute the area of their union so overlapping regions count once. Each triangle has base endpoints `I` and `D` and height `H`. Its apex sits at `((I + D) / 2, H)`.

The input contains one or more test cases and ends with `-1`. Each case begins with `N`, followed by `N` lines of three integers `I`, `D`, and `H`. No two triangles in a case share all three values. For each case, print the union area rounded to two decimal places, rounding half-cent ties up.

This table lists the stated limits.

| Item | Value |
| --- | --- |
| Mountains per case (`N`) | `1 <= N <= 1000` |
| Coordinates and height (`I`, `D`, `H`) | `1 <= I, D, H <= 10^5`, `I < D` |
| Time limit | `3 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The input ends at the `-1` sentinel with no fixed limit on case count.

Sample input:

```
4
4 5 1
2 4 2
3 5 3
3 7 2
1
1 2 1
2
10 20 20
20 40 10
2
15 25 20
20 40 10
7
99998 99999 25000
99998 100000 50000
99996 100000 100000
1 3 100000
2 5 100000
1 5 60000
1 99999 100000
5
2 3 10
4 5 6
6 8 11
12 14 3
1 13 2
-1
```

Sample output:

```
6.90
0.50
200.00
190.00
5000331093.88
28.91
```

## Idea

Think of overlapping paper mountain cutouts laid flat along a ruler. You only see the highest edge at each horizontal point, forming one continuous skyline of line segments.

Split each triangle into two sloping segments in doubled x-coordinates (`X = 2x`) so every apex sits on an integer. Merge segment halves with divide-and-conquer to build the exact upper envelope (the highest segment on each interval) using exact 128-bit integer comparisons. Sum the trapezoid areas scaled to cents inside a 128-bit binary fractional bracket. Run an exact big-integer rational sum only if that bracket crosses a half-cent tie.

Testing all pairs of segments takes `O(N^2)` work per case, while merging upper envelopes handles `2N` segments in `O(N alpha(N) log N)` time. The doubled-coordinate skyline replaces floating-point guessing with certified exact rounding.

## Why It Works

1. Doubling the x-axis (`X = 2x`) moves every base endpoint to `2I` and `2D` and every apex to `I + D`. Every triangle vertex is now an integer.
2. Each rising or falling side is a linear function `y(X) = (pX + q) / d` with `d = D - I > 0`. Two non-parallel sides cross at `X = (q2*d1 - q1*d2) / (p1*d2 - p2*d1)`.
3. Comparing two crossing coordinates or two heights at a crossing multiplies integers at most `8 * 10^25`. Signed and unsigned 128-bit arithmetic hold every comparison exactly.
4. When two segments tie in height at an interval start, the steeper slope wins on the right of that point. If slopes also tie, the segments overlap identically and the one extending farther right stays active.
5. Each envelope piece covers `[leftX, rightX]` with positive heights at both ends, so the trapezoid sum avoids cancellation. Dividing each piece to 128 fractional bits gives a lower sum and an upper sum separated by at most `inexactCount * 2^-128`.
6. If both bounds round to the same integer cent, that cent is exact. Otherwise the exact area sits inside an exact-tie window, and pairwise big-integer rational addition resolves the half-up tie without error.

This table lists every formula term in doubled coordinates (`X = 2x`).

| Term | Formula | Role |
| --- | --- | --- |
| Rising side | `p = H, q = -2IH, d = D - I` | Left slope from `(2I, 0)` to `(I + D, H)` |
| Falling side | `p = -H, q = 2DH, d = D - I` | Right slope from `(I + D, H)` to `(2D, 0)` |
| Crossing `X` | `(q2*d1 - q1*d2) / (p1*d2 - p2*d1)` | Exact rational split point between two sides |
| Piece cents | `25 * (y(leftX) + y(rightX)) * (rightX - leftX)` | Area scaled by `100` after halving `X` and `1/2` |

The numerator and denominator of each piece fit inside 256-bit unsigned integers.

This worked example traces the first sample case (`(4,5,1)`, `(2,4,2)`, `(3,5,3)`, `(3,7,2)`).

| Original `x` interval | Heights `[yL, yR]` | Exact piece area | Decimal |
| --- | --- | --- | --- |
| `[2, 3]` | `[0, 2]` | `1` | `1.0000` |
| `[3, 17/5]` | `[2, 6/5]` | `16/25` | `0.6400` |
| `[17/5, 11/3]` | `[6/5, 2]` | `32/75` | `0.4267` |
| `[11/3, 4]` | `[2, 3]` | `5/6` | `0.8333` |
| `[4, 9/2]` | `[3, 3/2]` | `9/8` | `1.1250` |
| `[9/2, 5]` | `[3/2, 2]` | `7/8` | `0.8750` |
| `[5, 7]` | `[2, 0]` | `2` | `2.0000` |
| Total | — | `69/10` | `6.9000` |

Summing the seven skyline pieces yields `69/10`, which rounds to `6.90`.

## Code

Exact segment intersection computes the rational crossing point `X = numer / denom` with a positive denominator.

```nim
proc intersectSegs(firstSeg, secondSeg: Seg, crossRat: var Rat): bool =
  var denom = firstSeg.slopeNum * secondSeg.slopeDen - secondSeg.slopeNum * firstSeg.slopeDen
  if denom == 0'i64:
    return false
  var numer = secondSeg.interceptNum * firstSeg.slopeDen - firstSeg.interceptNum * secondSeg.slopeDen
  if denom < 0'i64:
    denom = -denom
    numer = -numer
  if numer < 0'i64:
    return false
  crossRat = makeRat(numer, denom)
  return true
```

Both `denom` and `numer` fit in `int64` because `|p*d| <= 10^10` and `|q*d| <= 2 * 10^15`. The function rejects parallel lines and negative crossings, then reduces by GCD. Each call runs in `O(log denom)` time.

Height comparison breaks ties by slope so the winning segment stays on top immediately to the right of `pos`.

```nim
proc chooseHigherSegment(segs: seq[Seg], firstIdx, secondIdx: int32, pos: Rat): int32 =
  if firstIdx == secondIdx:
    return firstIdx
  let heightCmp = cmpHeightAt(segs[firstIdx], segs[secondIdx], pos)
  if heightCmp > 0:
    return firstIdx
  if heightCmp < 0:
    return secondIdx
  let slopeCmp = cmpSlope(segs[firstIdx], segs[secondIdx])
  if slopeCmp > 0:
    return firstIdx
  if slopeCmp < 0:
    return secondIdx
  if segs[firstIdx].xRight >= segs[secondIdx].xRight:
    return firstIdx
  return secondIdx
```

Comparing `y` at `pos` uses signed 128-bit multiplication to prevent overflow. Checking `xRight` last keeps collinear segments consistent across overlapping spans. Each call takes `O(1)` time.

The divide-and-conquer builder splits segments in half and merges adjacent envelopes.

```nim
proc buildEnvelope(segs: seq[Seg], loIdx, hiIdx: int, target: var seq[EnvPiece]) =
  if loIdx == hiIdx:
    target.setLen(0)
    target.add(EnvPiece(
      leftX: Rat(num: int64(segs[loIdx].xLeft), den: 1'i64),
      rightX: Rat(num: int64(segs[loIdx].xRight), den: 1'i64),
      segIdx: int32(loIdx)
    ))
    return
  let midIdx = (loIdx + hiIdx) shr 1
  var leftEnv: seq[EnvPiece] = @[]
  var rightEnv: seq[EnvPiece] = @[]
  buildEnvelope(segs, loIdx, midIdx, leftEnv)
  buildEnvelope(segs, midIdx + 1, hiIdx, rightEnv)
  mergeEnvelopes(segs, leftEnv, rightEnv, target)
```

Recursion depth stays at most `ceil(log2(2N)) = 11` for `N <= 1000`. Each merge sweeps both sorted lists once in linear time. Adjacent pieces sharing a segment merge inside `emitPiece`.

The certified rounding step checks whether the lower and upper 128-bit fractional bounds select the same cent.

```nim
  let upLo = sumFracLo + inexactCount
  let carryUpLo = if upLo < sumFracLo: 1'u64 else: 0'u64
  let upHi = sumFracHi + carryUpLo
  let carryUpHi = if upHi < sumFracHi: 1'u64 else: 0'u64
  let upInt = sumInt + carryUpHi
  let loRounded = sumInt + (if sumFracHi >= halfBit64: 1'u64 else: 0'u64)
  let upRounded = upInt + (if upHi >= halfBit64: 1'u64 else: 0'u64)
  if loRounded == upRounded:
    return loRounded
  return solveExactFallback(segs, env)
```

Adding `inexactCount` bounds the sum of all truncated remainders below `2^-128` each. Comparing `sumFracHi` and `upHi` against `halfBit64` (`2^127`) checks exact half-up rounding. Only exact or ultra-close ties reach `solveExactFallback`.

## Complexity

This table summarizes time and space cost per phase for `N` mountains (`M = 2N` segments).

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input scan | `O(input bytes)` | `O(input bytes)` |
| Upper envelope merge | `O(M alpha(M) log M)` | `O(M alpha(M))` |
| Certified area sum | `O(M alpha(M))` | `O(1)` |
| Exact tie fallback (rare) | Pairwise big-integer rational sum | Proportional to reduced fraction sizes |
| Buffered output | `O(output bytes)` | `256 KB` block buffer |

Here `alpha(M)` is the inverse Ackermann function, which stays at most `4` for `M <= 2000`. In contrast, enumerating every pairwise intersection spends `O(N^2)` work per case even when most crossings sit buried under taller mountains.

Total cost per case is `O(N alpha(N) log N)` time and `O(N alpha(N))` space, with exact certified half-up rounding.
