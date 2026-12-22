# FNINJA — Fruit Ninja (SPOJ)

https://www.spoj.com/problems/FNINJA/

## Problem

Given a collection of circles on an infinite flat plane, find the maximum number of circles a single straight line can cut or touch.
Circles can overlap, and each circle has integer center coordinates and a positive integer radius.

Input starts with `T`, the number of test cases.
Each test case gives `N`, followed by `N` lines containing three integers `Xi`, `Yi`, and `Ri`.

Print one line per test case formatted as `Case #X: Y`, where `X` starts at `1` and `Y` is the maximum count.
The answer stays unchanged even if every radius increases by `10^-5`.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1` to `50` |
| Circles per case `N` | `1` to `1000` |
| Center coordinates `Xi, Yi` | `-1000` to `1000` |
| Radius `Ri` | `1` to `1000` |
| Time limit | `21170 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

These small integer limits allow packing each circle into a single 32-bit key to merge duplicates without hashing.

Sample input:

```
2
4
-2 5 1
5 5 1
-3 2 1
0 1 1
4
-4 5 1
3 2 1
-5 3 1
4 -3 1
```

Sample output:

```
Case #1: 3
Case #2: 2
```

## Idea

Imagine rolling a straight ruler around the edge of one coin while keeping it pressed against the rim.
Any best line can slide sideways until it rests tangent to at least one circle without losing a single hit.

We fix each unique circle as the pivot and sweep the outward normal angle from `0` to `2 * pi`.
Every other circle marks one or two angular intervals where the tangent line still cuts or touches it.

We sort the interval endpoints with a single-byte bucket pass followed by a local sort and track the peak overlap.
Checking every common tangent pair against all circles takes cubic time, while the angular sweep runs in `O(N^2 log N)` time.

That single sweep turns a continuous line-search problem into counting overlapping arcs around a circle.

## Why It Works

1. Let `n(theta) = (cos(theta), sin(theta))` be the outward unit normal of a line tangent to pivot circle `i`.
   The line satisfies `n(theta) * (p - ci) = ri`, where `ci` is the center and `ri` is the radius.
2. Any line hitting a non-empty subset `S` can shift parallel along `n` until it hits the tightest upper bound `min(n * cj + rj)`.
   That shifted line is tangent to some circle `i` in `S` and still hits every circle in `S`.
3. Tangent line `theta` hits circle `j` when `ri - rj <= d * cos(theta - alpha) <= ri + rj`.
   Here `d` is the center distance and `alpha` is the direction from `ci` to `cj`.
4. Exact integer checks classify concentric, nested, overlapping, and disjoint pairs before any trigonometry runs.
   Using `arctan2(sqrt(distSq - rDiffSq), rDiff)` avoids cancellation near tangency.
5. Each angle maps to a 53-bit integer tick packed above a leave flag and a 10-bit duplicate weight.
   Because entering uses bit `0` and leaving uses bit `1`, enters process before leaves at equal angles.
6. Widening each interval by `15000` ticks (about `1.05e-11` radians) shifts line distances by at most `3e-8`.
   That margin absorbs floating-point rounding while staying far below the `1e-5` stability guarantee.
7. Two guards prevent double-counting when widened arcs meet across `alpha` or `alpha + pi`.
   Overlapping back ends merge into one arc, and full-circle arcs add directly to `baseCount`.

This table defines the main terms used in the sweep.

| Term | Meaning |
| --- | --- |
| `centerTicks` | Polar direction from pivot `i` to circle `j`, scaled to 53 bits |
| `a1Ticks` | Half-angle bound from `ri - rj` |
| `a2Ticks` | Inner excluded half-angle bound from `ri + rj` when disjoint |
| `LeaveBit` | Bit `10` flag separating enter (`0`) from leave (`1`) events |
| `baseCount` | Weight of circles hit at angle `0` or across the full circle |

Every circle contributes at most two intervals, so the sweep holds at most `4 * N` events per pivot.

In the first sample, circle `2` at `(5, 5, 1)` serves as a pivot against the other three circles.
This table lists the angular intervals (in degrees) produced around circle `2`.

| Target circle | Distance | Direction | First arc | Second arc |
| --- | --- | --- | --- | --- |
| Circle `1` at `(-2, 5, 1)` | `7.00` | `180.00` | `[90.00, 106.60]` | `[253.40, 270.00]` |
| Circle `3` at `(-3, 2, 1)` | `8.54` | `200.56` | `[110.56, 124.09]` | `[277.02, 290.56]` |
| Circle `4` at `(0, 1, 1)` | `6.40` | `218.66` | `[128.66, 146.86]` | `[290.46, 308.66]` |

The second arcs for circles `3` and `4` overlap on `[290.46, 290.56]`, giving a maximum score of `3`.

## Code

Duplicate circle packing and merging:

```nim
  for idx in 0 ..< rawCount:
    let px = readInt() + CoordOffset
    let py = readInt() + CoordOffset
    let pr = readInt()
    rawKeys[idx] = (uint32(px) shl 21) or (uint32(py) shl 10) or uint32(pr)

  if rawCount <= 1:
    return rawCount

  sortRawKeys(rawCount)

  var uniqueCount = 0
  var idx = 0
  while idx < rawCount:
    let key = rawKeys[idx]
    var weight = 1
    inc idx
    while idx < rawCount and rawKeys[idx] == key:
      inc weight
      inc idx
    circleX[uniqueCount] = int64(key shr 21) - CoordOffset
    circleY[uniqueCount] = int64((key shr 10) and 2047'u32) - CoordOffset
    circleR[uniqueCount] = int64(key and 1023'u32)
    circleW[uniqueCount] = weight
    inc uniqueCount
```

Packing shifts `px` by `21`, `py` by `10`, and keeps `pr` in the low `10` bits without overflow.
Merging identical triples avoids redundant zero-distance checks and runs in `O(N^2)` worst case over at most `1000` items.

Cancellation-free angular bounds and wrap-around interval emission:

```nim
      var ang = arctan2(float64(dy), float64(dx))
      if ang < 0.0:
        ang += TwoPi
      let centerTicks = int64(ang * AngleScale + 0.5)

      let a1Rad =
        if rDiffSq == distSq:
          0.0
        else:
          arctan2(sqrt(float64(distSq - rDiffSq)), float64(rDiff))
      let a1Ticks = int64(a1Rad * AngleScale + 0.5)

      let rSum = ri + rj
      let rSumSq = rSum * rSum
      if distSq <= rSumSq:
        if a1Ticks + AngleEpsTicks >= HalfCircleTicks:
          baseCount += wj
        else:
          emitInterval(centerTicks - a1Ticks - AngleEpsTicks,
                       centerTicks + a1Ticks + AngleEpsTicks,
                       wj, evLen, baseCount)
      else:
        let a2Rad = arctan2(sqrt(float64(distSq - rSumSq)), float64(rSum))
        let a2Ticks = int64(a2Rad * AngleScale + 0.5)
        if a2Ticks <= AngleEpsTicks:
          if a1Ticks + AngleEpsTicks >= HalfCircleTicks:
            baseCount += wj
          else:
            emitInterval(centerTicks - a1Ticks - AngleEpsTicks,
                         centerTicks + a1Ticks + AngleEpsTicks,
                         wj, evLen, baseCount)
        elif a1Ticks + AngleEpsTicks >= HalfCircleTicks:
          emitInterval(centerTicks + a2Ticks - AngleEpsTicks,
                       centerTicks + int64(AngleMod) - a2Ticks + AngleEpsTicks,
                       wj, evLen, baseCount)
        else:
          emitInterval(centerTicks - a1Ticks - AngleEpsTicks,
                       centerTicks - a2Ticks + AngleEpsTicks,
                       wj, evLen, baseCount)
          emitInterval(centerTicks + a2Ticks - AngleEpsTicks,
                       centerTicks + a1Ticks + AngleEpsTicks,
                       wj, evLen, baseCount)
```

Each pair runs in constant time using exact integer squares before taking square roots.
Checking `a2Ticks` and `HalfCircleTicks` merges widened arcs that touch so no circle counts twice.

Top-byte bucket pass with insertion sort and heapsort fallback:

```nim
proc sortEvents(evLen: int) =
  for b in 0 ..< BucketCount:
    bucketCounts[b] = 0
  for idx in 0 ..< evLen:
    inc bucketCounts[int(eventsBuf[idx] shr 56)]
  var running = 0
  for b in 0 ..< BucketCount:
    bucketStarts[b] = running
    bucketOffsets[b] = running
    running += bucketCounts[b]
  for idx in 0 ..< evLen:
    let ev = eventsBuf[idx]
    let bucket = int(ev shr 56)
    let dest = bucketOffsets[bucket]
    sortedBuf[dest] = ev
    bucketOffsets[bucket] = dest + 1
  for b in 0 ..< BucketCount:
    let lo = bucketStarts[b]
    let hi = bucketOffsets[b]
    if hi - lo > 1:
      sortBucket(lo, hi)
```

The `BucketCount = 256` pass partitions the top `8` angle bits in linear time.
Small buckets up to `32` items use insertion sort, while larger buckets switch to heapsort to bound worst-case time.

## Complexity

This table summarizes time and space cost per test case with `N` circles and `M <= 4 * N` sweep events.

| Phase | Time | Extra space |
| --- | --- | --- |
| Read and merge duplicates | `O(N^2)` worst case | `O(N)` |
| Build angular events per pivot | `O(N)` | `O(N)` |
| Sort events and sweep per pivot | `O(N log N)` | `O(N)` |
| Full test case | `O(N^2 log N)` | `O(N)` |
| Total for `T` test cases | `O(T * N^2 log N)` | `O(N)` |

Testing every pair of common tangents against all circles takes `O(T * N^3)` time, which grows about `90` times slower at `N = 1000`.
Static arrays keep peak working memory linear in `N`, plus fixed input and output buffers of `256 KiB` each.
