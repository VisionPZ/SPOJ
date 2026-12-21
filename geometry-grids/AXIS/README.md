# AXIS — Axis of Symmetry (SPOJ)

<https://www.spoj.com/problems/AXIS/>

## Problem

A finite set of points in the plane has an axis of symmetry when a line reflects the set onto itself. Given N distinct points, decide whether at least one such line exists.

Input holds several test cases. Each starts with N, then N lines of `X Y`. The input ends with `-1`. Output is one line `Y` or `N` per case.

| Item | Bound |
|---|---|
| Points N | 3 to 1000 |
| Coordinates | -2000 to 2000 |
| Judge limit | 3.033 s, 1536 MB, 50000 B source |

The sample input:

```
4
-10 0
10 0
10 10
10 -10
4
-10 0
10 1
10 10
10 -10
6
-1000 30
-100 20
-10 10
1000 30
100 20
10 10
-1
```

The sample output:

```
Y
N
Y
```

## Idea

Fold the set of points like a paper figure: an axis is a crease where both halves land on each other. Every crease must pass through the center of mass, because folding permutes the points and leaves their average fixed.

So shift the points so the centroid sits at the origin, and only lines through the origin remain. Take one point p farthest from the origin. Under any symmetry, p lands on another point q at the same distance. That gives every candidate axis: the line through p when q = p, and the perpendicular bisector of p and q otherwise. Test each candidate by reflecting every point and checking that the result is in the set.

The candidate count is at most the number of points at p's radius, so a case costs `O(N^2 log N)` in the worst case and `O(N log N)` typically. Trying every line through every pair of points costs `O(N^3)` checks.

The takeaway: the farthest point and the centroid shrink an infinite family of lines to at most N candidates.

## Why It Works

1. A reflection permutes the point set, so it fixes the centroid. Every axis passes through the centroid.
2. After shifting the centroid to the origin, an axis is a line through the origin.
3. The farthest point p maps to a point q with the same distance from the origin, because the reflection preserves distances.
4. If q = p, the axis passes through p, so it is the line from the origin through p.
5. If q != p, the axis is the perpendicular bisector of p and q, which passes through the origin because both points have the same length.
6. These candidates cover every possible axis, so a set has an axis exactly when one candidate reflects the set onto itself.
7. For a candidate direction u, the reflection of v is `q = 2 * (v·u) / (u·u) * u - v`. The program rounds a floating guess and then verifies `(v + q)` parallel to u and `(v - q)` perpendicular to u with exact integers.
8. The two integer checks uniquely determine q, so a wrong guess can never pass.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `scaled` | `N * point - centroidSum`, centroid moved to the origin |
| `farthestSquared` | largest squared distance from the origin |
| `direction` | normalized candidate axis direction |
| `norm` | `dx * dx + dy * dy` |
| `dot` | `vx * dx + vy * dy` |
| `reflected` | `2 * dot / norm * u - v` |

The table lists the exact quantities of one candidate test.

A script trace of the first two sample cases follows:

```
points [(-10, 0), (10, 0), (10, 10), (10, -10)] centroid ('20/4', '0/4')
scaled [(-60, 0), (20, 0), (20, 40), (20, -40)] farthest (-60, 0) candidates [(1, 0)]
  direction (1,0): axis
  verdict Y

points [(-10, 0), (10, 1), (10, 10), (10, -10)] centroid ('20/4', '1/4')
scaled [(-60, -1), (20, 3), (20, 39), (20, -41)] farthest (-60, -1) candidates [(60, 1)]
  direction (60,1): not an axis
  verdict N
```

The first set folds along the horizontal line, and the second has no crease.

## Code

**Integer scan.** The scanner keeps the sign for negative coordinates.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  if scanPos >= inputData.len:
    return -1
  var sign = 1
  if inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value
```

The end-of-input guard returns -1, so a missing terminator still ends the loop. Any whitespace separates tokens.

**Exact candidate test.** A float guess finds the reflected point, and integer identities confirm it.

```nim
proc isAxis(dx, dy: int64, count: int): bool =
  let norm = dx * dx + dy * dy
  for index in 0..<count:
    let vx = pointX[index]
    let vy = pointY[index]
    let dot = vx * dx + vy * dy
    let scale = 2.0 * float64(dot) / float64(norm)
    let qx = int64(round(scale * float64(dx) - float64(vx)))
    let qy = int64(round(scale * float64(dy) - float64(vy)))
    if (vx + qx) * dy != (vy + qy) * dx:
      return false
    if (vx - qx) * dx + (vy - qy) * dy != 0:
      return false
    if not containsPoint(qx, qy, count):
      return false
  true
```

The parallel and perpendicular identities have small products, at most about `6 * 10^13`, so 64-bit arithmetic is exact. A failure exits at the first bad point.

**Candidate directions.** Only points at the farthest radius matter.

```nim
    if index == farthestIndex:
      dx = pointX[index]
      dy = pointY[index]
      if dx == 0 and dy == 0:
        continue
    else:
      dx = pointY[farthestIndex] - pointY[index]
      dy = pointX[index] - pointX[farthestIndex]
    let divisor = gcdValue(dx, dy)
    if divisor != 0:
      dx = dx div divisor
      dy = dy div divisor
    if dx < 0 or (dx == 0 and dy < 0):
      dx = -dx
      dy = -dy
```

The direction is reduced by the gcd and flipped to a canonical sign, so duplicates collapse. The bisector direction is perpendicular to the segment from p to q.

**Verdict.** The first passing candidate ends the case.

```nim
    if isAxis(dx, dy, pointCount):
      foundAxis = true
      break
  if foundAxis:
    outputBuffer.add "Y\n"
  else:
    outputBuffer.add "N\n"
  pointCount = nextInt()
stdout.write outputBuffer
```

All cases are buffered and written once.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and shift | `O(N)` | `O(N)` |
| Sort points | `O(N log N)` | `O(N)` |
| Farthest point | `O(N)` | `O(1)` |
| Candidate tests | `O(C * N log N)` | `O(1)` |

Here C is the number of points at the farthest radius, at most N.

| Measure | Big O |
|---|---|
| Time | `O(N^2 log N)` worst case |
| Space | `O(N)` |

Trying every pair line is `O(N^3)`, which is why the centroid and farthest point matter.
