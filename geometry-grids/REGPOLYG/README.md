# REGPOLYG — Regular Convex Polygon (SPOJ)

https://www.spoj.com/problems/REGPOLYG/

## Problem

Three points lie on the vertices of a regular convex polygon (equal sides and equal interior angles under 180 degrees).
Find the smallest number of vertices that this polygon must have.

Each test case has three lines, each holding two coordinates `x` and `y`.
Input ends with a line containing `END`.
Print one line per test case with the minimum vertex count.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Coordinates `x, y` | `-10000` to `10000` |
| Coordinate precision | `10^-6` |
| Minimum pairwise distance | `1` |
| Maximum vertex count | `1000` |
| Time limit | `1000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Sample input:

```
-1385.736326 -146.954822
430.000292 -2041.361203
1162.736034 478.316025
0.000000 4147.000000
-4147.000000 0.000000
0.000000 -4147.000000
END
```

Sample output:

```
3
4
```

## Idea

The three given corners split the polygon's circle into equal-sized clock ticks.
The smallest valid polygon is the fewest ticks that land cleanly on all three triangle angles at once.

We compute the three interior angles of the triangle with `arctan2` and divide each angle by `PI`.
Then we scan `candidateSides` from `3` to `1000`.
We return the first count where all three scaled angles sit within `angleTolerance` of a positive integer.

A circumcenter search with floating-point GCD amplifies rounding errors when one arc is tiny.
Direct integer-multiple checks stay fixed and bounded.

## Why It Works

1. Any three vertices of a regular `N`-gon lie on its unique circumcircle at integer multiples of `2 * PI / N`.
2. By the inscribed angle theorem, each interior angle of the triangle equals half of its opposite central arc.
   Each interior angle therefore equals `k * PI / N` for a positive integer `k`.
3. Even for an obtuse triangle, the three interior angles sum to `PI` and the three integers sum to `N`.
   The polygon accepts `N` if and only if `N * angle / PI` is an integer for all three corners.
4. For any true minimal `N <= 1000` and any smaller `candidateSides < N`, the three residues modulo `N` cannot be `(-1, +1, 0)`.
   At least one scaled angle misses the nearest integer by at least `2 / N >= 0.002`.
5. Coordinates rounded to six decimals shift each side's direction by at most `sqrt(2) * 10^-6` radians when pairwise distances are at least `1`.
   Each angle shifts by at most `2 * sqrt(2) * 10^-6` radians, which scales to at most `0.0009003` at `N = 1000`.
6. The threshold `angleTolerance = 0.001` sits in the gap between `0.0009003` and `0.0010997`.
   It accepts the true `N` and rejects every smaller candidate.
7. Using `arctan2(abs(cross), dot)` avoids cancellation near `0` and `PI` where `arccos` loses half its precision.

This table defines the key values in the angle test.

| Symbol | Meaning |
| --- | --- |
| `ratioOne`, `ratioTwo`, `ratioThree` | Triangle interior angles divided by `PI` |
| `candidateSides` | Trial vertex count from `3` to `999` |
| `angleTolerance` | Allowed distance `0.001` from a positive integer |
| `maxVertices` | Upper bound and fallback answer `1000` |

Every angle check runs with three multiplies and three rounding tests.

This table traces the two sample cases and one near-equilateral `1000`-gon trap.

| Case | Ratios (`angle / PI`) | First trial `n` | Scaled values | Result |
| --- | --- | --- | --- | --- |
| Sample 1 | `0.333333, 0.333333, 0.333333` | `3` | `1.000000, 1.000000, 1.000000` | `3` |
| Sample 2 | `0.250000, 0.500000, 0.250000` | `4` | `1.000000, 2.000000, 1.000000` | `4` |
| Trap `(0, 333, 666)` | `0.333000, 0.333000, 0.334000` | `3` | `0.999000, 0.999000, 1.002000` | `1000` |

On the trap case, `n = 3` misses integer `1` by `0.002` at the third angle, so the loop rejects `3` and reaches `1000`.

## Code

Cancellation-free interior angle at corner `(cornerX, cornerY)`:

```nim
proc vertexAngle(firstX, firstY, cornerX, cornerY, secondX, secondY: float64): float64 {.inline.} =
  let legOneX = firstX - cornerX
  let legOneY = firstY - cornerY
  let legTwoX = secondX - cornerX
  let legTwoY = secondY - cornerY
  let crossMagnitude = abs(legOneX * legTwoY - legOneY * legTwoX)
  let dotProduct = legOneX * legTwoX + legOneY * legTwoY
  arctan2(crossMagnitude, dotProduct)
```

Using `abs(crossMagnitude)` handles both clockwise and counterclockwise point orders without branching.
`arctan2` keeps full floating-point precision for narrow obtuse triangles near `180` degrees.
Each call takes constant time.

Integer-multiple check and linear vertex-count search:

```nim
proc isMultipleOfStep(scaledValue: float64): bool {.inline.} =
  let nearestStep = floor(scaledValue + 0.5)
  nearestStep >= 1.0 and abs(scaledValue - nearestStep) < angleTolerance

proc minimumVertexCount(ratioOne, ratioTwo, ratioThree: float64): int {.inline.} =
  for candidateSides in 3..<maxVertices:
    let sideScale = float64(candidateSides)
    if isMultipleOfStep(sideScale * ratioOne) and
       isMultipleOfStep(sideScale * ratioTwo) and
       isMultipleOfStep(sideScale * ratioThree):
      return candidateSides
  return maxVertices
```

`nearestStep >= 1.0` stops a tiny angle from rounding to zero.
Short-circuiting rejects most candidates on `ratioOne` alone.
The loop runs at most `997` iterations and falls back to `maxVertices` (`1000`).

Bulk buffered input and block-flushed output loop:

```nim
proc main() =
  let inputData = readEntireInput()
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  while true:
    skipWhitespace(inputData, scanPos)
    if scanPos >= inputData.len or inputData[scanPos] == 'E':
      break
    let pointOneX = parseCoordinate(inputData, scanPos)
    let pointOneY = parseCoordinate(inputData, scanPos)
    let pointTwoX = parseCoordinate(inputData, scanPos)
    let pointTwoY = parseCoordinate(inputData, scanPos)
    let pointThreeX = parseCoordinate(inputData, scanPos)
    let pointThreeY = parseCoordinate(inputData, scanPos)
    let ratioOne = vertexAngle(pointTwoX, pointTwoY, pointOneX, pointOneY, pointThreeX, pointThreeY) * inversePi
    let ratioTwo = vertexAngle(pointOneX, pointOneY, pointTwoX, pointTwoY, pointThreeX, pointThreeY) * inversePi
    let ratioThree = vertexAngle(pointOneX, pointOneY, pointThreeX, pointThreeY, pointTwoX, pointTwoY) * inversePi
    let vertexCount = minimumVertexCount(ratioOne, ratioTwo, ratioThree)
    outputBuffer.add($vertexCount)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

`parseCoordinate` reads signs, decimal digits, and exponents directly from `inputData` without allocating tokens.
`outputBuffer` flushes once per `flushBlockBytes` (`262144` bytes) to cap output memory and system calls.
Checking `inputData[scanPos] == 'E'` stops cleanly at `END` even without a trailing newline.

## Complexity

Let `T` be the number of test cases and `M = maxVertices = 1000`.
Each phase runs in bounded time per test case.

| Phase | Time | Extra space |
| --- | --- | --- |
| Bulk read and coordinate parsing | `O(input bytes)` | `O(input bytes)` |
| Angle calculation | `O(T)` | `O(1)` |
| Candidate scan (`3..M`) | `O(T * M)` | `O(1)` |
| Buffered output | `O(output bytes)` | `O(flushBlockBytes)` |

Total time is `O(input bytes + T * M)` and extra space is `O(input bytes + flushBlockBytes)`.
This avoids building circumcenters or running floating-point GCD chains that can lose precision on small arcs.
