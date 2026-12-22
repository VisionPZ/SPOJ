# SPOINTS — Separate Points (SPOJ)

https://www.spoj.com/problems/SPOINTS/

## Problem

You receive distinct black and white points on a 2D plane. Decide whether a straight line misses every point and puts all black points on one side and all white points on the other.

Input holds multiple datasets and ends with `0 0`. Each dataset begins with `blackCount` and `whiteCount`, followed by `blackCount` black points and `whiteCount` white points. Output prints `YES` or `NO` on its own line for each dataset.

The table below lists the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Black points `n` | `1 <= n <= 100` |
| White points `m` | `1 <= m <= 100` |
| Coordinates `xi, yi` | `0 <= xi, yi <= 10000` (integers) |
| Duplicate points | none allowed |
| Input end marker | `0 0` |
| Time / Memory / Source | 1000 ms / 1536 MB / 50000 B |

Every cross product stays at or below `2 * 10^8`, so 64-bit integer math stays exact.

Sample input:

```text
3 3
100 700
200 200
600 600
500 100
500 300
800 500
3 3
100 300
400 600
400 100
600 400
500 900
300 300
3 4
300 300
500 300
400 600
100 100
200 900
500 900
800 100
1 2
300 300
100 100
500 500
1 1
100 100
200 100
2 2
0 0
500 700
1000 1400
1500 2100
2 2
0 0
1000 1000
1000 0
0 1000
3 3
0 100
4999 102
10000 103
5001 102
10000 102
0 101
3 3
100 100
200 100
100 200
0 0
400 0
0 400
3 3
2813 1640
2583 2892
2967 1916
541 3562
9298 3686
7443 7921
0 0
```

Sample output:

```text
YES
NO
NO
NO
YES
YES
NO
NO
NO
YES
```

## Idea

Imagine stretching a rubber band around all black points and a second band around all white points. A straight line separates the colors if and only if those two bands never touch or overlap.

Each band is a convex hull (the smallest enclosing convex shape) built by Andrew's monotone chain. Exact 64-bit integer cross products then test point-in-hull and edge-edge intersections. Checking raw slopes with floating point breaks on near-parallel lines.

Exact integer hull intersection handles triangles, collinear segments, and single points with one rule.

## Why It Works

1. Any straight line separating two finite point sets also separates their convex hulls.
2. If the two closed hulls are disjoint, the separating hyperplane theorem guarantees a strict separating line.
3. Two closed convex hulls intersect if and only if a vertex of one lies inside the other, or two edges intersect.
4. Andrew's monotone chain drops collinear middle points (`crossProduct <= 0`). A single point gives length `1`, collinear points give a segment of length `2`, and all other sets give a counter-clockwise polygon.
5. Comparing signs of `crossProduct` values avoids multiplication overflow and division rounding.

The table below lists each geometric check and its formula.

| Helper | Formula or Rule | Role |
| :--- | :--- | :--- |
| `crossProduct` | `(first.x - origin.x) * (second.y - origin.y) - (first.y - origin.y) * (second.x - origin.x)` | signed turn direction |
| `onSegment` | `crossProduct == 0` and query inside endpoint box | collinear touch check |
| `pointInHull` | length `1` equality, length `2` `onSegment`, length `>= 3` all turns `>= 0` | vertex containment |
| `segmentsIntersect` | opposite endpoint signs on both segments, or `onSegment` touch | proper and improper crossing |

These four integer helpers eliminate floating-point tolerance bugs across every degenerate shape.

Worked example from sample dataset 1 (answer `YES`):

- `blackHull = [(100, 700), (200, 200), (600, 600)]`.
- `whiteHull = [(500, 100), (800, 500), (500, 300)]`.
- Every black vertex has at least one negative turn against `whiteHull`:
  - `(100, 700)` gives `[340000, -200000, -80000]`.
  - `(200, 200)` gives `[150000, -30000, -60000]`.
  - `(600, 600)` gives `[110000, -70000, 20000]`.
- Every white vertex also has a negative turn against `blackHull`, and no edge pair crosses.

Worked example from sample dataset 8 (answer `NO`):

- `blackHull = [(0, 100), (10000, 103), (4999, 102)]`.
- `whiteHull = [(0, 101), (10000, 102), (5001, 102)]`.
- Edge `(0, 100)-(10000, 103)` gives `+10000` for `(0, 101)` and `-10000` for `(10000, 102)`.
- Edge `(0, 101)-(10000, 102)` gives `-10000` for `(0, 100)` and `+10000` for `(10000, 103)`.
- Both pairs show opposite signs, so the two edges cross and the output is `NO`.

## Code

Fast input scanner and integer helpers:

```nim
proc hasNextInt(buffer: string, scanPos: var int): bool =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  return scanPos < totalLength

proc nextInt(buffer: string, scanPos: var int): int =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLength and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + (int(buffer[scanPos]) - firstDigitValue)
    inc scanPos
  result = value
```

`hasNextInt` skips spaces, tabs, and blank lines so EOF ends cleanly even without a trailing newline. `nextInt` parses non-negative integers directly from `inputData` without allocating token strings. Coordinates stay inside `0..10000`, so no minus branch is needed.

Orientation and segment intersection:

```nim
proc crossProduct(origin, firstPoint, secondPoint: Point): int64 =
  result = (firstPoint.x - origin.x) * (secondPoint.y - origin.y) -
           (firstPoint.y - origin.y) * (secondPoint.x - origin.x)

proc onSegment(segStart, segEnd, query: Point): bool =
  if crossProduct(segStart, segEnd, query) != 0:
    return false
  let minX = min(segStart.x, segEnd.x)
  let maxX = max(segStart.x, segEnd.x)
  let minY = min(segStart.y, segEnd.y)
  let maxY = max(segStart.y, segEnd.y)
  result = query.x >= minX and query.x <= maxX and query.y >= minY and query.y <= maxY

proc hasOppositeSigns(firstValue, secondValue: int64): bool =
  result = (firstValue > 0 and secondValue < 0) or (firstValue < 0 and secondValue > 0)

proc segmentsIntersect(firstStart, firstEnd, secondStart, secondEnd: Point): bool =
  let firstSideA = crossProduct(firstStart, firstEnd, secondStart)
  let firstSideB = crossProduct(firstStart, firstEnd, secondEnd)
  let secondSideA = crossProduct(secondStart, secondEnd, firstStart)
  let secondSideB = crossProduct(secondStart, secondEnd, firstEnd)
  if hasOppositeSigns(firstSideA, firstSideB) and hasOppositeSigns(secondSideA, secondSideB):
    return true
  if firstSideA == 0 and onSegment(firstStart, firstEnd, secondStart):
    return true
  if firstSideB == 0 and onSegment(firstStart, firstEnd, secondEnd):
    return true
  if secondSideA == 0 and onSegment(secondStart, secondEnd, firstStart):
    return true
  if secondSideB == 0 and onSegment(secondStart, secondEnd, firstEnd):
    return true
  result = false
```

`crossProduct` runs in `int64` to hold differences up to `2 * 10^8` with zero overflow. `hasOppositeSigns` avoids multiplying two cross products. The four `onSegment` checks catch touching endpoints and overlapping collinear edges.

Monotone chain convex hull builder:

```nim
proc buildConvexHull(points: var seq[Point], pointCount: int): seq[Point] =
  points.setLen(pointCount)
  sort(points, comparePoints)
  var uniquePoints = newSeqOfCap[Point](pointCount)
  for i in 0 ..< pointCount:
    let current = points[i]
    if uniquePoints.len == 0 or
       current.x != uniquePoints[uniquePoints.len - 1].x or
       current.y != uniquePoints[uniquePoints.len - 1].y:
      uniquePoints.add current
  if uniquePoints.len <= 2:
    return uniquePoints
  var hull = newSeqOfCap[Point](uniquePoints.len + 1)
  for i in 0 ..< uniquePoints.len:
    let current = uniquePoints[i]
    while hull.len >= 2 and crossProduct(hull[hull.len - 2], hull[hull.len - 1], current) <= 0:
      hull.setLen(hull.len - 1)
    hull.add current
  let lowerLimit = hull.len + 1
  for step in 0 ..< uniquePoints.len - 1:
    let current = uniquePoints[uniquePoints.len - 2 - step]
    while hull.len >= lowerLimit and crossProduct(hull[hull.len - 2], hull[hull.len - 1], current) <= 0:
      hull.setLen(hull.len - 1)
    hull.add current
  hull.setLen(hull.len - 1)
  result = hull
```

Sorting takes `O(k log k)` for `k` points, and each point enters and leaves `hull` at most once. Using `<= 0` removes collinear interior points, so collinear sets collapse to two endpoints. `lowerLimit` prevents the upper pass from erasing the lower hull.

Hull intersection check:

```nim
proc pointInHull(query: Point, hull: seq[Point]): bool =
  if hull.len == 1:
    return query.x == hull[0].x and query.y == hull[0].y
  if hull.len == 2:
    return onSegment(hull[0], hull[1], query)
  for i in 0 ..< hull.len:
    let nextIndex = (i + 1) mod hull.len
    if crossProduct(hull[i], hull[nextIndex], query) < 0:
      return false
  result = true

proc edgeCountOf(hull: seq[Point]): int =
  if hull.len <= 1:
    return 0
  if hull.len == 2:
    return 1
  result = hull.len

proc hullsIntersect(blackHull, whiteHull: seq[Point]): bool =
  for i in 0 ..< blackHull.len:
    if pointInHull(blackHull[i], whiteHull):
      return true
  for i in 0 ..< whiteHull.len:
    if pointInHull(whiteHull[i], blackHull):
      return true
  let blackEdgeCount = edgeCountOf(blackHull)
  let whiteEdgeCount = edgeCountOf(whiteHull)
  for blackEdge in 0 ..< blackEdgeCount:
    let blackStart = blackHull[blackEdge]
    let blackEnd = blackHull[(blackEdge + 1) mod blackHull.len]
    for whiteEdge in 0 ..< whiteEdgeCount:
      let whiteStart = whiteHull[whiteEdge]
      let whiteEnd = whiteHull[(whiteEdge + 1) mod whiteHull.len]
      if segmentsIntersect(blackStart, blackEnd, whiteStart, whiteEnd):
        return true
  result = false
```

`pointInHull` handles single points, segments, and counter-clockwise polygons in separate branches. `edgeCountOf` keeps a length-2 segment from testing the same edge twice. The nested loop runs at most `100 * 100` segment checks per dataset.

Bulk input and buffered output driver:

```nim
proc solve() =
  var inputData = newStringOfCap(1 shl 16)
  var line = ""
  while readLine(stdin, line):
    inputData.add line
    inputData.add '\n'
  var scanPos = 0
  var blackPoints = newSeq[Point](100)
  var whitePoints = newSeq[Point](100)
  var outputBuffer = newStringOfCap(flushBlockBytes + 16)
  while hasNextInt(inputData, scanPos):
    let blackCount = nextInt(inputData, scanPos)
    let whiteCount = nextInt(inputData, scanPos)
    if blackCount == 0 and whiteCount == 0:
      break
    blackPoints.setLen(blackCount)
    for i in 0 ..< blackCount:
      let x = int64(nextInt(inputData, scanPos))
      let y = int64(nextInt(inputData, scanPos))
      blackPoints[i] = Point(x: x, y: y)
    whitePoints.setLen(whiteCount)
    for i in 0 ..< whiteCount:
      let x = int64(nextInt(inputData, scanPos))
      let y = int64(nextInt(inputData, scanPos))
      whitePoints[i] = Point(x: x, y: y)
    let blackHull = buildConvexHull(blackPoints, blackCount)
    let whiteHull = buildConvexHull(whitePoints, whiteCount)
    if hullsIntersect(blackHull, whiteHull):
      outputBuffer.add "NO\n"
    else:
      outputBuffer.add "YES\n"
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

`solve` loads stdin into one string before scanning and reuses `blackPoints` and `whitePoints` across datasets. Answers accumulate in `outputBuffer` and flush every `flushBlockBytes` (`262144` bytes), with one final flush after the loop.

## Complexity

Per dataset with `n` black points, `m` white points, and hull sizes `hb <= n` and `hw <= m`:

The table below breaks down time and extra space per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(n + m)` | `O(input bytes)` |
| Hull construction | `O(n log n + m log m)` | `O(n + m)` |
| Point-in-hull checks | `O(hb * hw)` | `O(1)` |
| Edge-edge checks | `O(hb * hw)` | `O(1)` |
| Buffered output | `O(1)` per dataset | `O(flushBlockBytes)` |
| Total per dataset | `O(n log n + m log m + hb * hw)` | `O(n + m)` |

Testing every candidate line across pairs of points takes `O((n + m)^3)` per dataset, which does far more work than checking the two hulls.

With `n, m <= 100`, every dataset finishes in a few thousand exact integer operations.
