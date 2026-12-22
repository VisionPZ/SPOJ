# SKIING — Alpine Skiing (SPOJ)

<https://www.spoj.com/problems/SKIING/>

## Problem

Given `N` ski racers, each racer `i` finishes uniformly at random in the real interval `[A_i, B_i]`. Compute the probability that racer `0` finishes with the smallest time.

Input holds `N` on the first line, followed by `N` lines each containing `A_i` and `B_i`. Print the win probability with absolute error at most `10^-6`.

The bounds from the statement:

| Item | Bound |
|---|---|
| Racers `N` | `1 <= N <= 300` |
| Interval endpoints | `0 < A_i < B_i < 1000` |
| Error tolerance | absolute error `<= 10^-6` |
| Judge limit | `1000 ms`, `50000 B` source |

The small `N <= 300` allows exact polynomial integration over every interval piece.

The sample cases:

```
2
1.000 5.000
2.500 3.000
```

```
0.437500
```

```
4
3.500 17.300
12.700 21.200
2.900 15.000
1.000 20.000
```

```
0.263541
```

## Idea

Racer `0` wins when `T_0 < T_i` for every other racer `i`. Think of slicing the time range of racer `0` into flat strips where no new racer enters.

Cut `[A_0, min(B_0, min B_i)]` at every other racer start `A_i` inside that range. On each strip `[u, v]`, every active racer contributes one linear survival factor `(B_i - t) / (B_i - A_i)`.

Multiply those linear factors in the Bernstein basis instead of power form `t^k`. Every Bernstein coefficient stays between `0` and `1` with zero subtraction, so cancellation cannot happen.

## Why It Works

1. Any time `t >= min B_i` has zero chance of winning because racer `i` already finished.
2. No `B_i` lies strictly inside `[A_0, R]`, where `R = min(B_0, min_{i>=1} B_i)`.
3. Therefore only start points `A_i` split `[A_0, R]`, leaving at most `N` strips.
4. On strip `[u, v]`, write `t = u + s(v - u)` with `s` in `[0, 1]`. Each active factor equals `p(1 - s) + qs` with `0 <= q < p <= 1`.
5. Each Bernstein basis function integrates to `1 / (d + 1)` on `[0, 1]`. Summing the coefficients gives the exact strip integral.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `leftBound`, `rightBound` | `A_0` and `min(B_0, min_{i>=1} B_i)` |
| `leftProb`, `rightProb` | `(B_i - u) / (B_i - A_i)` and `(B_i - v) / (B_i - A_i)` |
| `coeffs[k]` | degree-`m` Bernstein coefficient for term `k` |
| `integralSum` | sum of `(v - u) * sum(coeffs) / (d + 1)` |

Dividing `integralSum` by `B_0 - A_0` produces the exact win probability.

A script-traced worked example from `gen.py --trace` on sample 2:

```
bounds L=3.500 R=15.000 span0=13.800
seg [3.500, 12.700] active=[2, 3] deg=2 part=0.258557
seg [12.700, 15.000] active=[1, 2, 3] deg=3 part=0.004984
total=0.2635412171
```

The two strip totals add up to `0.2635412171`, which rounds to the sample output `0.263541`.

## Code

**Interval splitting and Bernstein integration.** This function slices the winning range and integrates the active survival product on each strip.

```nim
proc solveWinProbability(racerCount: int, startTimes: seq[float64], finishTimes: seq[float64]): float64 =
  if racerCount <= 1:
    return 1.0
  let leftBound = startTimes[0]
  var rightBound = finishTimes[0]
  for racerIndex in 1..<racerCount:
    if finishTimes[racerIndex] < rightBound:
      rightBound = finishTimes[racerIndex]
  if rightBound <= leftBound:
    return 0.0

  var breakpoints: seq[float64] = @[]
  breakpoints.add leftBound
  breakpoints.add rightBound
  for racerIndex in 1..<racerCount:
    let startPos = startTimes[racerIndex]
    if startPos > leftBound and startPos < rightBound:
      breakpoints.add startPos
  insertionSort(breakpoints)

  var uniquePoints: seq[float64] = @[]
  uniquePoints.add breakpoints[0]
  for pointIndex in 1..<breakpoints.len:
    if breakpoints[pointIndex] > uniquePoints[uniquePoints.len - 1]:
      uniquePoints.add breakpoints[pointIndex]

  var coeffs: array[maxRacers, float64]
  var integralSum = 0.0
  for segIndex in 0..<(uniquePoints.len - 1):
    let segLeft = uniquePoints[segIndex]
    let segRight = uniquePoints[segIndex + 1]
    let segWidth = segRight - segLeft
    var degree = 0
    coeffs[0] = 1.0
    for racerIndex in 1..<racerCount:
      if startTimes[racerIndex] <= segLeft and finishTimes[racerIndex] >= segRight:
        let span = finishTimes[racerIndex] - startTimes[racerIndex]
        let leftProb = (finishTimes[racerIndex] - segLeft) / span
        let rightProb = (finishTimes[racerIndex] - segRight) / span
        degree += 1
        let invDegree = 1.0 / float64(degree)
        let leftStep = leftProb * invDegree
        let rightStep = rightProb * invDegree
        coeffs[degree] = rightProb * coeffs[degree - 1]
        var coeffIndex = degree - 1
        while coeffIndex >= 1:
          coeffs[coeffIndex] =
            float64(degree - coeffIndex) * leftStep * coeffs[coeffIndex] +
            float64(coeffIndex) * rightStep * coeffs[coeffIndex - 1]
          coeffIndex -= 1
        coeffs[0] = leftProb * coeffs[0]
    var polySum = 0.0
    for coeffIndex in 0..degree:
      polySum += coeffs[coeffIndex]
    integralSum += segWidth * polySum / float64(degree + 1)

  let firstSpan = finishTimes[0] - startTimes[0]
  return integralSum / firstSpan
```

Updating `coeffIndex` downward lets one fixed array hold the entire polynomial without extra copies. Checking `rightBound <= leftBound` catches disjoint or touching loss cases early.

**Fixed-precision formatter.** This helper prints the probability to ten decimal places without importing `strformat` or `strutils`.

```nim
proc formatFixed10(rawValue: float64): string =
  var clamped = rawValue
  if clamped < 0.0:
    clamped = 0.0
  if clamped > 1.0:
    clamped = 1.0
  let scaled = int64(clamped * 10000000000.0 + 0.5)
  if scaled >= 10000000000'i64:
    return "1.0000000000"
  result = "0."
  var place = 1000000000'i64
  var rem = scaled
  for digitIndex in 0..<10:
    let digit = rem div place
    result.add char(firstDigitValue + int(digit))
    rem = rem - digit * place
    place = place div 10
```

Clamping guards against rounding past `0` or `1`, and scaling by `10^10` stays well inside `int64`. Ten decimal digits leave four extra digits beyond the judge limit.

## Complexity

The cost breaks down across three small phases.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Sort breakpoints | `O(N^2)` insertion sort | `O(N)` |
| Strip integration | `O(N^3)` worst case | `O(N)` |
| Output | one buffered write | fixed block buffer |

Even at `N = 300`, the worst case executes about `4.5 * 10^6` floating-point multiply-adds.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(N^3)` |
| Space | `O(N)` |

Power-basis expansion also runs in `O(N^3)` time but loses accuracy from alternating signs at high degree. Bernstein updates avoid all cancellation while keeping the worst-case runtime near `4 ms`.
