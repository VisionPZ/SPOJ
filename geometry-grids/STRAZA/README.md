# STRAZA — Guards in the Trenches (SPOJ)

https://www.spoj.com/problems/STRAZA/

## Problem

Three guards stand on a flat plane covered by straight trench segments.
Two guards see each other when trenches cover the entire straight line between them and no third guard blocks the view.
Count how many unordered sets of three guard spots let every guard see the other two.

The first line holds `N`, the number of trenches.
Each next line gives four integers `X1 Y1 X2 Y2` for the two endpoints of one trench.
Trenches can overlap and share endpoints, and coordinates start at zero in the first sample.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Trenches `N` | `1` to `20` |
| Coordinates `X1, Y1, X2, Y2` | Integers from `0` to `1000` |
| Time limit | `1000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Every input token is a non-negative integer, so the hand scanner reads digits directly.

Sample input:

```
6
0 0 1 0
0 0 0 1
1 0 1 1
0 1 1 1
0 0 1 1
1 0 0 1
```

Sample output:

```
8
```

## Idea

Think of merging chalk strokes on the same straight ruler into one solid stroke, then picking three strokes that enclose a triangle.
First we group collinear trenches, merge touching or overlapping pieces into maximal segments, and store each pair's crossing test.
Then we count every triple of merged segments that cross pairwise and do not meet at one shared point.

Checking segment triples takes constant time per triple with exact integer math.
It avoids building a vertex graph of up to 190 intersection points and avoids floating-point rounding bugs.

## Why It Works

1. Any valid guard placement is a non-collinear triangle whose three sides lie inside the trenches.
   A guard sitting on only one line could only see guards on that same line, which forces collinearity.
2. Zero-length segments hold no positive length between two distinct guards.
   The input loop skips them right away.
3. Crossing non-collinear trenches hit a line in finitely many points, so collinear trenches must cover each whole side.
   Merging collinear intervals whose ends overlap or touch yields disjoint closed segments.
4. Each triangle side lies inside a unique merged segment, so three merged segments uniquely name each triangle.
   Non-parallel lines intersect at one point per pair, and non-concurrency keeps the three corners distinct.
5. Each line reduces its direction vector by `computeGcd` and picks a unique sign (`unitX > 0`, or `unitX == 0` and `unitY == 1`).
   Its normal vector is `(-unitY, unitX)` and its line constant is `normX * startX + normY * startY`.
6. Along that line, `param = dirX * x + dirY * y` grows strictly with position.
   Two segments overlap or touch iff they share the same `(normalX, normalY, lineOffset)` and the next `paramLow` is at most the previous `paramHigh`.
7. In `segmentsCross`, Cramer's rule gives the crossing point as `(numX / det, numY / det)`.
   Scaling by `det > 0` keeps every range check in exact `int64` arithmetic without division or floats.
8. Coordinates in `[0, 1000]` bound `|det|` by `2 * 10^6` and `|numX|, |numY|` by `4 * 10^9`.
   Every intermediate product stays at or below `8 * 10^12`, over a million times smaller than `int64` max.

This table explains the key fields stored in `TrenchSegment`.

| Field | Meaning |
| --- | --- |
| `normalX`, `normalY` | Reduced integer normal vector of the line |
| `lineOffset` | Right-hand side `normalX * x + normalY * y` |
| `dirX`, `dirY` | Canonical unit step vector along the line |
| `paramLow`, `paramHigh` | Merged projection interval along `(dirX, dirY)` |

Together, these seven integers replace every floating-point coordinate and fraction object.

This table traces the second sample (`(5,1)-(7,1)`, `(1,1)-(5,1)`, `(4,0)-(4,4)`, `(7,0)-(3,4)`).

| Merged segment | Line equation | Merged interval |
| --- | --- | --- |
| Horizontal | `0*x + 1*y = 1` | `[1, 7]` |
| Vertical | `-1*x + 0*y = -4` | `[0, 4]` |
| Diagonal | `1*x + 1*y = 7` | `[-1, 7]` |

All three pairs cross inside their intervals at `(4, 1)`, `(6, 1)`, and `(4, 3)`, giving `1` triangle.

## Code

Exact integer GCD and strict lexicographical comparison for sorting collinear segments together:

```nim
proc absInt(value: int64): int64 {.inline.} =
  if value < 0: -value else: value

proc computeGcd(firstValue, secondValue: int64): int64 {.inline.} =
  var leftVal = absInt(firstValue)
  var rightVal = absInt(secondValue)
  while rightVal != 0:
    let remainder = leftVal mod rightVal
    leftVal = rightVal
    rightVal = remainder
  result = leftVal
```

Division-free segment crossing test and three-line concurrency test:

```nim
proc segmentsCross(firstSeg, secondSeg: TrenchSegment): bool {.inline.} =
  var det = firstSeg.normalX * secondSeg.normalY - secondSeg.normalX * firstSeg.normalY
  if det == 0:
    return false
  var numX = firstSeg.lineOffset * secondSeg.normalY - secondSeg.lineOffset * firstSeg.normalY
  var numY = firstSeg.normalX * secondSeg.lineOffset - secondSeg.normalX * firstSeg.lineOffset
  if det < 0:
    det = -det
    numX = -numX
    numY = -numY
  let firstParam = firstSeg.dirX * numX + firstSeg.dirY * numY
  if firstParam < firstSeg.paramLow * det or firstParam > firstSeg.paramHigh * det:
    return false
  let secondParam = secondSeg.dirX * numX + secondSeg.dirY * numY
  if secondParam < secondSeg.paramLow * det or secondParam > secondSeg.paramHigh * det:
    return false
  result = true

proc linesConcurrent(firstSeg, secondSeg, thirdSeg: TrenchSegment): bool {.inline.} =
  let det = firstSeg.normalX * secondSeg.normalY - secondSeg.normalX * firstSeg.normalY
  let numX = firstSeg.lineOffset * secondSeg.normalY - secondSeg.lineOffset * firstSeg.normalY
  let numY = firstSeg.normalX * secondSeg.lineOffset - secondSeg.normalX * firstSeg.lineOffset
  result = thirdSeg.normalX * numX + thirdSeg.normalY * numY == thirdSeg.lineOffset * det
```

Triple loop counting every mutually crossing, non-concurrent set of three merged segments:

```nim
  var triangleCount: int64 = 0
  for firstIdx in 0 ..< mergedCount:
    for secondIdx in (firstIdx + 1) ..< mergedCount:
      if not crossMatrix[firstIdx * mergedCount + secondIdx]:
        continue
      for thirdIdx in (secondIdx + 1) ..< mergedCount:
        if crossMatrix[firstIdx * mergedCount + thirdIdx] and crossMatrix[secondIdx * mergedCount + thirdIdx]:
          if not linesConcurrent(mergedSegments[firstIdx], mergedSegments[secondIdx], mergedSegments[thirdIdx]):
            inc triangleCount
```

## Complexity

Let `M` be the number of merged maximal segments (`M <= N <= 20`).
Sorting takes `O(N^2)` via insertion sort, merging takes `O(N)`, and precomputing `crossMatrix` takes `O(M^2)`.
Counting triples takes `O(M^3)` time and `O(M^2)` space.

At `N = 20`, the solver checks at most `1140` triples and uses only a few kilobytes of memory.
Exact `int64` arithmetic solves the hardest case with zero rounding error and wide headroom under the `1000 ms` limit.
