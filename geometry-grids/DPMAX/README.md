# DPMAX — Dot Product Maximization (SPOJ)

<https://www.spoj.com/problems/DPMAX/>

## Problem

Given a list of 2D vectors, find for each vector the largest dot product with any vector in the list, including itself. Each coordinate has at most three decimal places and fits in a fixed integer range once scaled by 1000.

Input starts with one integer `N`, followed by `N` lines holding real pairs `xi` and `yi`. Output prints `N` lines, giving the maximum dot product for each input vector rounded to three decimal places.

The bounds from the statement:

| Item | Bound |
|---|---|
| Vector count `N` | `1 <= N <= 200000` |
| Coordinate magnitude | `0 <= |xi|, |yi| <= 100000` (3 decimal places) |
| Judge limit | 100 ms (0.100s–0.600s), 50000 B source |

The 100 ms minimum limit with `N = 200000` forbids quadratic search and forces fast input and output.

The sample case:

```
4
0.000 1.000
0.000 2.000
1.000 1.000
0.000 0.000
```

```
2.000
4.000
2.000
0.000
```

## Idea

Slide a flat ruler perpendicular to a query direction across pins on a board; the last pin the ruler touches gives the largest dot product. The outer pins form the convex hull (the tightest rubber band around all points). We split the hull into upper and lower chains, sort points with radix sort, and binary-search each query.

A naive loop tests every pair of vectors and performs up to 40 billion products for `N = 200000`. Checking only one hull chain per query cuts each answer to at most 18 integer comparisons.

## Why It Works

Exact integer math and monotone edge slopes guarantee both speed and precision.

1. Pairing a vector with itself yields `x^2 + y^2 >= 0`, so every answer is non-negative.
2. Scaling each coordinate by `1000` turns every coordinate into an `int32` inside `[-10^8, 10^8]`.
3. Every dot product `queryX * pointX + queryY * pointY` fits in `int64` with magnitude at most `2 * 10^16`.
4. Every cross product stays within `[-8 * 10^16, 8 * 10^16]`, well below the `int64` limit.
5. Grouping equal `x` coordinates keeps only `groupMaxY` for the upper hull and `groupMinY` for the lower hull.
6. Upper hull slopes strictly decrease from left to right, so the edge dot change flips from positive to negative at most once.
7. Lower hull slopes strictly increase from left to right, so the same sign flip holds for queries with negative `queryY`.
8. Adding `roundHalf` (`500`) and dividing by `fracBase` (`1000`) applies exact half-up rounding to three decimal places without floating-point drift.

The key terms in the program:

| Term | Meaning |
|---|---|
| `coordScale` | factor `1000` converting decimal inputs to exact integers |
| `coordOffset` | shift `100000000` making `shiftedKey` non-negative for radix sorting |
| `upperHull` | convex top boundary kept strictly clockwise from left to right |
| `lowerHull` | convex bottom boundary kept strictly counter-clockwise from left to right |
| `roundHalf` | `500`, half of one scaled unit for exact integer rounding |

Exact integer scaling keeps every comparison, product, and `.0005` rounding boundary free of binary float error.

A script-traced run on the sample input:

```
upperHull: [(0.0, 2.0), (1.0, 1.0)]
lowerHull: [(0.0, 0.0), (1.0, 1.0)]
q=(0.000,1.000) -> edgeDelta=-1.000 -> pick=(0.000,2.000) -> 2.000
q=(0.000,2.000) -> edgeDelta=-2.000 -> pick=(0.000,2.000) -> 4.000
q=(1.000,1.000) -> edgeDelta=0.000 -> pick=(0.000,2.000) -> 2.000
q=(0.000,0.000) -> zero -> 0.000
```

Each positive `queryY` checks one upper-hull edge difference, and the zero vector returns `0.000` directly.

## Code

**Exact fixed-point parser.** Reads each signed coordinate directly into a scaled `int32` value.

```nim
proc nextCoord(data: string, pos: var int): int32 =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  var negative = false
  if pos < data.len:
    if data[pos] == '-':
      negative = true
      pos += 1
    elif data[pos] == '+':
      pos += 1
  var wholePart = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    wholePart = wholePart * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  var fracPart = 0
  if pos < data.len and data[pos] == '.':
    pos += 1
    var fracScale = 100
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      if fracScale > 0:
        fracPart += (int(data[pos]) - firstDigitValue) * fracScale
        fracScale = fracScale div 10
      pos += 1
  var scaled = wholePart * coordScale + fracPart
  if negative:
    scaled = -scaled
  return int32(scaled)
```

The loop scans every character once and skips blank lines, tabs, CRLF endings, and optional `+` signs. Missing trailing fraction digits scale by `fracScale`, and `-0.000` collapses cleanly to `0`.

**Two-pass radix sort.** Orders all points by `x` in linear time using 14-bit buckets.

```nim
var scratch = newSeq[Point](pointCount)
for i in 0..<pointCount:
  let point = queries[i]
  let shiftedKey = uint32(int(point.x) + coordOffset)
  let destIndex = countLow[shiftedKey and uint32(radixMask)]
  countLow[shiftedKey and uint32(radixMask)] = destIndex + 1
  scratch[destIndex] = point

var sortedPoints = newSeq[Point](pointCount)
for i in 0..<pointCount:
  let point = scratch[i]
  let shiftedKey = uint32(int(point.x) + coordOffset)
  let destIndex = countHigh[shiftedKey shr radixShift]
  countHigh[shiftedKey shr radixShift] = destIndex + 1
  sortedPoints[destIndex] = point
```

Both scatter loops run `pointCount` iterations after histograms fill during input parsing. Shifting by `coordOffset` maps `[-10^8, 10^8]` into `[0, 2 * 10^8]`, which fits inside 28 bits (`2` passes of `14` bits).

**Upper and lower hull builder.** Groups duplicate `x` values and enforces strict convexity with `int64` cross products.

```nim
while scanIndex < pointCount:
  let groupX = sortedPoints[scanIndex].x
  var groupMinY = sortedPoints[scanIndex].y
  var groupMaxY = groupMinY
  scanIndex += 1
  while scanIndex < pointCount and sortedPoints[scanIndex].x == groupX:
    let nextY = sortedPoints[scanIndex].y
    if nextY < groupMinY:
      groupMinY = nextY
    if nextY > groupMaxY:
      groupMaxY = nextY
    scanIndex += 1
  while upperCount >= 2 and crossProduct(upperHull[upperCount - 2], upperHull[upperCount - 1], groupX, groupMaxY) >= 0:
    upperCount -= 1
  upperHull[upperCount] = Point(x: groupX, y: groupMaxY)
  upperCount += 1
  while lowerCount >= 2 and crossProduct(lowerHull[lowerCount - 2], lowerHull[lowerCount - 1], groupX, groupMinY) <= 0:
    lowerCount -= 1
  lowerHull[lowerCount] = Point(x: groupX, y: groupMinY)
  lowerCount += 1
```

Each distinct `x` enters each chain once and leaves at most once, so hull construction runs in linear time. Dropping collinear middle points ensures edge slopes strictly change across every adjacent pair.

**Hull binary search.** Finds the vertex maximizing the dot product with exact edge differences.

```nim
proc bestDotOnHull(hull: openArray[Point], hullCount: int, queryX, queryY: int64): int64 {.inline.} =
  var leftIndex = 0
  var rightIndex = hullCount - 1
  while leftIndex < rightIndex:
    let midIndex = (leftIndex + rightIndex) shr 1
    let edgeDx = int64(hull[midIndex + 1].x) - int64(hull[midIndex].x)
    let edgeDy = int64(hull[midIndex + 1].y) - int64(hull[midIndex].y)
    if queryX * edgeDx + queryY * edgeDy > 0:
      leftIndex = midIndex + 1
    else:
      rightIndex = midIndex
  return queryX * int64(hull[leftIndex].x) + queryY * int64(hull[leftIndex].y)
```

Passing `openArray[Point]` avoids copying the hull sequence on every call. Each query performs at most `ceil(log2(hullCount))` integer checks with no division and no floating-point math.

**Query dispatch and rounding.** Selects the active chain or extreme `x` coordinate, then emits exact fixed-point text.

```nim
for i in 0..<pointCount:
  let queryX = int64(queries[i].x)
  let queryY = int64(queries[i].y)
  var bestDot: int64
  if queryY > 0:
    bestDot = bestDotOnHull(upperHull, upperCount, queryX, queryY)
  elif queryY < 0:
    bestDot = bestDotOnHull(lowerHull, lowerCount, queryX, queryY)
  elif queryX > 0:
    bestDot = queryX * int64(maxCoordX)
  elif queryX < 0:
    bestDot = queryX * int64(minCoordX)
  else:
    bestDot = 0
  appendScaledDot(bestDot)
```

Horizontal queries skip binary search entirely and multiply by `maxCoordX` or `minCoordX`. The `appendScaledDot` helper formats `(rawDot + roundHalf) div fracBase` into `outputBuf` and flushes in 256 KiB blocks.

## Complexity

The cost splits across four linear passes and one logarithmic query phase.

| Phase | Time | Space |
|---|---|---|
| Input read and parse | `O(input bytes + N)` | `O(input bytes + N)` |
| Two-pass radix sort | `O(N + B)` with `B = 16384` | `O(N + B)` |
| Monotone hull build | `O(N)` | `O(N)` |
| Query binary search | `O(N log H)` for hull size `H <= N` | `O(1)` extra |
| Buffered output | `O(N)` | `256 KiB` buffer |

Because `B` is a fixed constant and `H <= N`, binary search dominates only on nearly circular point sets.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(N log N)` |
| Space | `O(N)` |

The naive `O(N^2)` scan checks 40 billion pairs at `N = 200000`, whereas the hull search finishes well inside the 100 ms limit.
