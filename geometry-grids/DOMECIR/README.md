# DOMECIR — Dome of Circus (SPOJ)

https://www.spoj.com/problems/DOMECIR/

## Problem

Given `n` points `(xi, yi, zi)` in 3D space above the ground plane `z = 0`, find the smallest-volume upright circular cone centered at `(0, 0, 0)` that encloses or touches every point. Report the cone apex height `h` and base radius `r` to three decimal places.

Input starts with an integer `n`. Each of the next `n` lines gives three decimal numbers `xi`, `yi`, and `zi` with at most two digits after the decimal point. All `zi` values are positive, and at least one point has a nonzero `xi` or `yi`.

Output one line with two floating-point numbers `h` and `r`, separated by a single space, each formatted to three decimal digits.

This table lists the input bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Number of points `n` | `1 <= n <= 10,000` |
| Coordinate magnitude | `|xi|, |yi|, |zi| <= 1000`, `zi > 0` |
| Decimal precision in input | At most 2 digits after `.` |
| Output precision | 3 digits after `.` |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50,000 B |

Every valid input has `h > 0` and `r > 0`.

Sample input:

```text
3
1.00 0.00 1.00
0.00 1.50 0.50
-0.50 -0.50 1.00
```

Sample output:

```text
2.000 2.000
```

## Idea

Think of stretching a straight taut ribbon from the vertical pole down to the ground so it clears a silhouette of pegs from the side. Because the cone is symmetric around the `z`-axis, only each point's horizontal distance `d = sqrt(x^2 + y^2)` and height `z` matter.

The algorithm scales all coordinates by `100` to exact integers, discards dominated points, and builds the upper-right convex hull (the outer boundary curve leaning down and right). It then clamps each hull vertex's ideal slope to its adjacent edge slopes and picks the candidate with the smallest `r^2 * h` in `O(n log n)` time. Checking every point on a fine grid or running a low-precision search risks missing sharp slopes where a tiny radius error swings the height wildly.

One hull pass finds the exact global minimum volume.

## Why It Works

1. **Symmetry reduces 3D to 2D.** A point `(x, y, z)` lies inside or on the cone with apex `(0, 0, h)` and base radius `r` if and only if `d / r + z / h <= 1`, where `d = sqrt(x^2 + y^2)`.
2. **Exact integer scaling removes parse errors.** Multiplying every input coordinate by `100` yields exact integers `X`, `Y`, and `Z` with `|X|, |Y|, |Z| <= 100,000`, so `distSq = X^2 + Y^2 <= 2 * 10^10` fits safely in 64-bit integers.
3. **Only the upper-right convex hull can touch the cone wall.** If a point has smaller-or-equal `d` and smaller-or-equal `z` than another point, it is dominated. Among the remaining points, any vertex sitting on or below the chord between two neighbors cannot be the sole active constraint.
4. **Each hull vertex owns a slope interval.** Write a supporting line of slope magnitude `s = h / r > 0` as `z = h - s * d`. Ordering hull vertices by increasing `d` makes the edge slopes `edgeSlopes[i] = (z_i - z_{i+1}) / (d_{i+1} - d_i)` strictly increasing, so vertex `i` supports all points whenever `s` sits in `[edgeSlopes[i - 1], edgeSlopes[i]]`.
5. **Each vertex has one ideal slope.** For a line touching vertex `(d, z)` with `d > 0`, the cone volume proxy is `(z + s * d)^3 / s^2`. Its derivative equals zero at `s* = 2 * z / d`, giving `h = 3 * z` and `r = 1.5 * d`. Clamping `s*` to `[edgeSlopes[i - 1], edgeSlopes[i]]` yields the best feasible cone for vertex `i`, and a point with `d = 0` uses the right bound `edgeSlopes[0]`.
6. **Rationalizing the denominator avoids cancellation.** Because `d_{i+1} - d_i = (distSq_{i+1} - distSq_i) / (d_{i+1} + d_i)`, computing `edgeSlopes` uses only strictly positive integer differences and positive sums.

This table defines the key quantities in the formula.

| Term | Meaning |
| :--- | :--- |
| `d = sqrt(x^2 + y^2)` | Horizontal distance from the center pole `(0, 0, 0)` |
| `s = h / r` | Positive slant slope magnitude of the cone wall |
| `s* = 2 * z / d` | Unconstrained slope minimizing cone volume for one point |
| `candHeight = z + s * d` | Vertical intercept (apex height) of the supporting line |
| `candRadius = d + z / s` | Horizontal intercept (base radius) of the supporting line |
| `candVolume = r^2 * h` | Value proportional to the cone volume `(pi / 3) * r^2 * h` |

These positive formulas eliminate subtraction of nearly equal floating-point values.

### Worked Example

Consider Sample 3: `(1.00, 0.00, 1.00)`, `(0.00, 1.50, 0.50)`, and `(-0.50, -0.50, 1.00)`. This table traces each point after reduction and filtering.

| Point | `(d, z)` | Status | Clamped `s` | `(h, r)` | `r^2 * h` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `(1.00, 0.00, 1.00)` | `(1.00, 1.00)` | Kept as `P0` (`s* = 2.00`) | `1.00` | `(2.000, 2.000)` | `8.000` |
| `(0.00, 1.50, 0.50)` | `(1.50, 0.50)` | Kept as `P1` (`s* = 0.67`) | `1.00` | `(2.000, 2.000)` | `8.000` |
| `(-0.50, -0.50, 1.00)` | `(0.71, 1.00)` | Dominated by `P0` | — | — | — |

The single hull edge between `P0` and `P1` has slope `s0 = (1.00 - 0.50) / (1.50 - 1.00) = 1.00`. Both vertices clamp to `s = 1.00` and yield the answer `2.000 2.000`.

## Code

The program reads stdin once, parses scaled integers, builds the upper-right hull, checks every clamped vertex slope, and writes buffered output.

### Bulk Input Scanner

Reads every line into one buffer and parses integers and fixed-decimal coordinates into exact scaled `int64` values.

```nim
proc readInt(data: string, scanPos: var int): int =
  let dataLen = data.len
  while scanPos < dataLen and int(data[scanPos]) <= 32:
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digitCode = int(data[scanPos])
    if digitCode < firstDigitValue or digitCode > lastDigitValue:
      break
    value = value * 10 + (digitCode - firstDigitValue)
    inc scanPos
  result = value

proc readScaledCoord(data: string, scanPos: var int): int64 =
  let dataLen = data.len
  while scanPos < dataLen and int(data[scanPos]) <= 32:
    inc scanPos
  var isNegative = false
  if scanPos < dataLen:
    if data[scanPos] == '-':
      isNegative = true
      inc scanPos
    elif data[scanPos] == '+':
      inc scanPos
  var value: int64 = 0
  while scanPos < dataLen:
    let digitCode = int(data[scanPos])
    if digitCode < firstDigitValue or digitCode > lastDigitValue:
      break
    value = value * 10 + int64(digitCode - firstDigitValue)
    inc scanPos
  var scaleLeft = coordScaleSteps
  if scanPos < dataLen and data[scanPos] == '.':
    inc scanPos
    while scanPos < dataLen:
      let digitCode = int(data[scanPos])
      if digitCode < firstDigitValue or digitCode > lastDigitValue:
        break
      if scaleLeft > 1:
        value = value * 10 + int64(digitCode - firstDigitValue)
        scaleLeft = scaleLeft div 10
      inc scanPos
  while scaleLeft > 1:
    value = value * 10
    scaleLeft = scaleLeft div 10
  if isNegative:
    result = -value
  else:
    result = value
```

- `scanPos` advances monotonically across `inputData`, so scanning takes linear time `O(input bytes)`.
- Handling `-`, `+`, missing decimal digits, and whitespace skips avoids parser failures on edge formatting.
- Reading into `int64` prevents floating-point rounding drift before computing `distSq`.

### Cancellation-Free Slope and Sorting

Sorts points by decreasing `distSq` (tie-break decreasing `heightScaled`) and computes positive edge slopes without subtracting close square roots.

```nim
proc comparePointsDesc(leftPt, rightPt: PointKey): int =
  if leftPt.distSq != rightPt.distSq:
    if leftPt.distSq > rightPt.distSq: -1 else: 1
  elif leftPt.heightScaled != rightPt.heightScaled:
    if leftPt.heightScaled > rightPt.heightScaled: -1 else: 1
  else:
    0

proc computeEdgeSlope(leftPt, rightPt: HullPoint): float64 =
  let heightDiff = float64(leftPt.heightScaled - rightPt.heightScaled)
  let distSum = rightPt.distVal + leftPt.distVal
  let distSqDiff = float64(rightPt.distSq - leftPt.distSq)
  result = (heightDiff * distSum) / distSqDiff
```

- Every numerator and denominator factor stays strictly positive on the Pareto-filtered list.
- Using `rightPt.distSq - leftPt.distSq` keeps exact 64-bit integer precision even when two radii differ by `1`.
- Each slope call runs in constant time `O(1)`.

### Pareto Filter, Convex Hull, and Optimal Cone

Removes dominated points, builds the monotonic upper-right hull, clamps each vertex's optimal slope, and outputs the best `(h, r)`.

```nim
  points.sort(comparePointsDesc)

  var paretoDesc = newSeqOfCap[PointKey](pointCount)
  var maxHeightSeen: int64 = -1
  for i in 0 ..< pointCount:
    let candidate = points[i]
    if candidate.heightScaled > maxHeightSeen:
      maxHeightSeen = candidate.heightScaled
      paretoDesc.add candidate

  var hull = newSeqOfCap[HullPoint](paretoDesc.len)
  for i in countdown(paretoDesc.len - 1, 0):
    let key = paretoDesc[i]
    let currentPt = HullPoint(
      distSq: key.distSq,
      heightScaled: key.heightScaled,
      distVal: sqrt(float64(key.distSq))
    )
    while hull.len >= 2:
      let firstPt = hull[hull.len - 2]
      let midPt = hull[hull.len - 1]
      if computeEdgeSlope(firstPt, midPt) >= computeEdgeSlope(midPt, currentPt):
        hull.setLen(hull.len - 1)
      else:
        break
    hull.add currentPt

  let hullCount = hull.len
  var edgeSlopes = newSeq[float64](hullCount - 1)
  for i in 0 ..< hullCount - 1:
    edgeSlopes[i] = computeEdgeSlope(hull[i], hull[i + 1])

  var bestVolume = 1e300
  var bestHeight = 0.0
  var bestRadius = 0.0
  for i in 0 ..< hullCount:
    let vertexPt = hull[i]
    let heightVal = float64(vertexPt.heightScaled)
    var optimalSlope = 0.0
    if vertexPt.distSq == 0:
      optimalSlope = edgeSlopes[0]
    else:
      optimalSlope = (2.0 * heightVal) / vertexPt.distVal
      if i > 0 and optimalSlope < edgeSlopes[i - 1]:
        optimalSlope = edgeSlopes[i - 1]
      if i < hullCount - 1 and optimalSlope > edgeSlopes[i]:
        optimalSlope = edgeSlopes[i]
    let candHeight = heightVal + optimalSlope * vertexPt.distVal
    let candRadius = vertexPt.distVal + heightVal / optimalSlope
    let candVolume = candRadius * candRadius * candHeight
    if candVolume < bestVolume:
      bestVolume = candVolume
      bestHeight = candHeight / coordScaleFactor
      bestRadius = candRadius / coordScaleFactor
```

- Because at least one point has nonzero `x` or `y`, `distSq == 0` can only occur at index `0` with `hullCount >= 2`, so `edgeSlopes[0]` exists.
- Each point enters and leaves `hull` at most once, keeping the hull loop amortized `O(n)`.
- Dividing `candHeight` and `candRadius` by `100.0` at the end uses an exact power-of-ten float constant.

### Buffered Output

Appends the formatted answer to a pre-sized buffer and flushes in blocks before exit.

```nim
  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add formatFloat(bestHeight, ffDecimal, 3)
  outputBuffer.add ' '
  outputBuffer.add formatFloat(bestRadius, ffDecimal, 3)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)
  flushOutput(outputBuffer)
```

- `outputBuffer` avoids per-token writes and finishes with one flush of the exact formatted line.
- Writing `bestHeight` and `bestRadius` with `ffDecimal` and precision `3` matches the required output shape.
- This block runs in `O(1)` time and allocates a fixed buffer capped at `256 KiB`.

## Complexity

This table summarizes the time and space cost of each phase for `n` input points.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk read and coordinate parsing | `O(n)` | `O(n)` |
| Sort by `distSq` descending | `O(n log n)` | `O(n)` |
| Pareto filter and upper-right hull | `O(n)` | `O(n)` |
| Clamped vertex slope scan | `O(n)` | `O(n)` |
| Total | `O(n log n)` | `O(n)` |

Checking all `O(n^2)` point pairs directly to test every candidate edge cone takes quadratic time, which scales poorly at `n = 10,000`.
