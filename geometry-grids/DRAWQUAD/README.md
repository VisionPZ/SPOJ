# DRAWQUAD — Drawing Quadrilaterals (SPOJ)

<https://www.spoj.com/problems/DRAWQUAD/>

## Problem

A wall holds N points. Pick 4 of them as corners of a simple quadrilateral (a closed four-sided shape whose opposite sides do not cross) and paint its inside. What is the largest painted area?

Each test case starts with N, then N lines holding X Y. The input ends with a line holding -1. For each case print one line with the best area, using exactly one decimal digit and rounding ties up.

| Item | Bound |
|---|---|
| Points per case N | 4 to 1000 |
| Coordinates | -10^7 to 10^7 |
| Point locations | all different, not all collinear |
| Judge limit | 6.986 s, 1536 MB, 50000 B source |

The sample input:

```
6
-100 0
100 0
-100 50
0 55
0 -65
1 1
4
-1 0
10000 0
0 0
0 1
-1
```

The sample output:

```
12000.0
5000.5
```

## Idea

A quadrilateral is hinged on one diagonal: that diagonal splits it into two triangles, and the area is the two triangle areas added.

So fix two points as the diagonal. Every other point sits left or right of that line, and the best partner on each side is the point farthest from the line. One pass over all points records the largest and smallest signed cross product. When those have opposite signs, both sides hold a point, and their difference is twice the area.

Two observations shrink the work:

1. **Only hull corners can be the farthest points.** The cross product is linear in the point, so its maximum and minimum over the whole set are reached at a corner of the convex hull. The side probes never need an interior point.
2. **When the hull has 4 or more corners, the answer is the largest quadrilateral inscribed in the hull.** A convex choice can never beat the best hull quadrilateral (moving a corner to a hull corner cannot shrink the area), and a dented choice never beats the largest triangle, which is itself no larger than the best hull quadrilateral.

So the program builds the convex hull once. If it has at least 4 corners it finds the maximum-area quadrilateral on the hull with rotating calipers in `O(h^2)`. If the hull is a triangle (every point lies inside it) it runs the diagonal scan over all `O(N^2)` pairs, probing only the three hull corners.

Takeaway: hinge the shape on a diagonal, keep only hull corners as probes, and the heavy case becomes a convex-hull problem.

## Why It Works

1. Every simple quadrilateral, dented or not, has a diagonal with the other two corners on opposite sides.
2. The signed cross product of a point against the diagonal is twice the signed triangle area.
3. Opposite sides mean opposite signs, so twice the quadrilateral area is `maxCross - minCross`.
4. For a fixed diagonal the two triangles are independent, so each takes its own extreme point.
5. A linear function is extremal at a hull corner, so the extreme points are hull corners.
6. With 4 or more hull corners the best shape is convex and on the hull; with a triangle hull the scan over all diagonals still covers every quadrilateral.

| Term | Meaning |
|---|---|
| `deltaX`, `deltaY` | direction of the diagonal |
| `crossValue` | signed twice-area of the triangle formed by the diagonal and one point |
| `maxCross` | farthest point on the left side |
| `minCross` | farthest point on the right side |
| `bestTwiceArea` | best `maxCross - minCross` seen |

The table names the quantities in the scan.

A script trace on the points (0,0), (10,0), (0,10), (1,1):

```
diagonal (0, 0)-(10, 0): cross((0, 10))=100, cross((1, 1))=10 -> max 100 min 10 no point on one side
diagonal (0, 0)-(0, 10): cross((10, 0))=-100, cross((1, 1))=-10 -> max -10 min -100 no point on one side
diagonal (0, 0)-(1, 1): cross((10, 0))=-10, cross((0, 10))=10 -> max 10 min -10 twice area 20
diagonal (10, 0)-(0, 10): cross((0, 0))=100, cross((1, 1))=80 -> max 100 min 80 no point on one side
diagonal (10, 0)-(1, 1): cross((0, 0))=10, cross((0, 10))=-80 -> max 10 min -80 twice area 90
diagonal (0, 10)-(1, 1): cross((0, 0))=-10, cross((10, 0))=80 -> max 80 min -10 twice area 90
best twice area: 90 area: 45.0
```

The diagonal from (10,0) to (1,1) puts one point on each side, and 90 / 2 = 45.0.

## Code

**Input.** Read the whole stream once, then pull numbers with a sign-aware scanner.

```nim
var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0
var inputExhausted = false

proc nextInt(): int64 =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  if scanPos >= inputData.len:
    inputExhausted = true
    return 0
  var sign = 1'i64
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + int64(int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value
```

`readLine` copies each line into one buffer, and `nextInt` walks it by index. The minus branch handles negative coordinates and the -1 terminator, so the scan is one pass over the input. If the stream ends early, `inputExhausted` stops the main loop instead of reading zeros forever.

**Per case.** Coordinates live in two flat sequences, reused across cases.

```nim
  pointX.setLen(pointCount)
  pointY.setLen(pointCount)
  for index in 0..<pointCount:
    pointX[index] = nextInt()
    pointY[index] = nextInt()
```

`setLen` keeps the old capacity, so later cases allocate nothing new.

**Hull.** Monotone chain over the sorted indices, dropping collinear points, leaves the corners in counter-clockwise order.

```nim
proc buildHull(pointCount: int): int =
  ...
  order.sort(proc (left, right: int): int = ...)
  var lower = newSeq[int](0)
  for position in 0..<pointCount:
    let current = order[position]
    while lower.len >= 2 and turn(lower[^2], lower[^1], current) <= 0:
      discard lower.pop()
    lower.add current
  ...
```

The `<= 0` test removes a point that lies on the last edge, so the hull keeps only true corners.

**Branch.** Triangle hull: scan every pair, probe the three corners.

```nim
  for first in 0..<pointCount:
    for second in first + 1..<pointCount:
      ...
      for corner in 0..<hullCount:
        let crossValue = deltaX * (hullY[corner] - ay) - deltaY * (hullX[corner] - ax)
        ...
      if maxCross > 0 and minCross < 0:
        let candidate = maxCross - minCross
```

Hull of at least four corners: rotating calipers. For each diagonal `(first, second)` the farthest corner on each side is tracked by a pointer that only moves forward as `second` advances.

```nim
  for first in 0..<hullCount:
    var left = first + 1
    var right = first + 3
    for second in first + 2..first + hullCount - 2:
      while left + 1 < second and
            triangleTwiceArea(..., left + 1, ...) >= triangleTwiceArea(..., left, ...):
        inc left
      ...
      let candidate =
        triangleTwiceArea(..., left, ...) + triangleTwiceArea(..., right, ...)
```

The hull is duplicated so indices wrap without a modulo in the hot loop.

**Output.** Twice the area is an integer, so the decimal digit is exact.

```nim
  outputBuffer.add $((bestTwiceArea div 2))
  if (bestTwiceArea mod 2) == 1:
    outputBuffer.add ".5"
  else:
    outputBuffer.add ".0"
  outputBuffer.add '\n'
```

An odd twice-area prints `.5` and an even one prints `.0`, so no rounding error can occur. One buffered write flushes every line at the end.

## Complexity

Let `h` be the number of hull corners.

| Phase | Time | Space |
|---|---|---|
| Read and parse | O(input bytes) | O(input bytes) |
| Hull | O(N log N) per case | O(N) |
| Hull has 4+ corners | O(h^2) per case | O(h) |
| Hull is a triangle | O(N^2) per case | O(N) |
| Output | O(cases) | O(cases) |

| Measure | Big O |
|---|---|
| Time | O(sum of (N log N + max(h^2, N^2 when h = 3)) over cases) |
| Space | O(N + input bytes) |

For a hull of many corners the calipers cost about `h^2` steps instead of the old `N^3`; for the worst triangle hull the scan is `3 N^2`. Both are far below the judge limit at N = 1000.
