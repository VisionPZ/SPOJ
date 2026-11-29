# TFOSS — Fossil in the Ice (SPOJ)

<https://www.spoj.com/problems/TFOSS/>

## Problem

Given the probe coordinates for each cave, print the square of the largest distance between any two probes.

Input: `t`, a blank line, then for each case `n` and `n` lines `x y`, with a blank line between cases. Output: one integer per case, the squared maximum distance.

| Item | Bound |
|---|---|
| Cases `t` | at most 20 |
| Probes `n` | at most 100000 |
| Coordinate | -50000000 to 50000000 |
| Judge limit | 1 s, 1536 MB |

The sample in and out:

```
5

1
2 -3

4
0 0
-2 2
2 2
1 0

6
-4 2
2 2
5 0
0 5
6 1
-1 -1

10
0 0
5 1
9 2
12 3
14 4
15 5
16 7
17 10
18 14
19 19

10
2 -3
-1 2
0 5
-5 -1
-4 2
4 0
1 3
4 3
-3 -4
0 -2

```

```
0
16
101
722
98
```

## Idea

Only the outermost probes can be farthest apart, like checking the corners of a fence instead of every post inside it. The program builds the convex hull with a monotone chain, then walks antipodal pairs around the hull with rotating calipers. The hull keeps only boundary points; the calipers advance one pointer around the polygon, so each edge is examined once. Checking every pair of probes costs `O(n^2)`, which is impossible at 100000 probes.

## Why It Works

1. A point inside the convex hull cannot be farther from any point than some hull vertex is, so the diameter belongs to a hull pair.
2. The monotone chain keeps clockwise turns popped, so the remaining vertices form the hull in counterclockwise order.
3. For a fixed hull edge, the farthest vertex moves monotonically around the hull, letting one pointer replace a linear scan.
4. Squared distance avoids a square root and stays exact in 64-bit integers, since each coordinate difference is at most 100000000.

| Term | Meaning |
|---|---|
| `cross` | signed area of the turn from one point to two others |
| `lowerSize` | number of vertices on the lower hull |
| `upperSize` | next free slot while adding the upper hull |
| `antipodal` | hull vertex currently farthest from the active edge |
| `distanceSquared` | exact squared distance in `int64` |

The table names the quantities used by the two loops.

Trace for the fourth sample case:

```
hull vertices: all ten probes, from (0,0) up to (19,19)
edge (0,0)->(5,1), farthest vertex (19,19)
distance squared = 19*19 + 19*19 = 722
pair (0,0),(18,14) gives 18*18 + 14*14 = 520
answer = 722
```

The trace matches the sample's fourth answer and shows that only hull pairs matter.

## Code

`firstDigitValue` maps a digit byte to its value. `flushBlockBytes` sets the 256 KiB output block.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
```

Both are constants, so per-case setup stays empty.

**Signed reader.** The scanner accepts minus signs and skips blank lines.

```nim
proc nextInt(inputData: string, scanPos: var int): int64 =
  while scanPos < inputData.len and ((inputData[scanPos] < '0' or inputData[scanPos] > '9') and inputData[scanPos] != '-'):
    scanPos += 1
  var negative = false
  if scanPos < inputData.len and inputData[scanPos] == '-':
    negative = true
    scanPos += 1
  var value = 0.int64
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  if negative:
    return -value
  return value
```

The sign branch is required because coordinates can be negative.

**Sort key.** Points are ordered by x, then y.

```nim
proc comparePoint(leftPoint, rightPoint: Point): int =
  if leftPoint.x < rightPoint.x: return -1
  if leftPoint.x > rightPoint.x: return 1
  if leftPoint.y < rightPoint.y: return -1
  if leftPoint.y > rightPoint.y: return 1
  return 0
```

The explicit comparator works on both target compilers.

**Turn and distance.** Both use 64-bit arithmetic.

```nim
proc cross(origin, firstPoint, secondPoint: Point): int64 =
  return (firstPoint.x - origin.x) * (secondPoint.y - origin.y) -
         (firstPoint.y - origin.y) * (secondPoint.x - origin.x)

proc distanceSquared(leftPoint, rightPoint: Point): int64 =
  let deltaX = leftPoint.x - rightPoint.x
  let deltaY = leftPoint.y - rightPoint.y
  return deltaX * deltaX + deltaY * deltaY
```

A cross product of two coordinate differences stays within 2 * 10^16, below the `int64` limit.

**Convex hull.** Lower and upper chains are built in one flat array.

```nim
proc convexHull(points: seq[Point]): seq[Point] =
  if points.len == 1:
    var single: seq[Point]
    single.add points[0]
    return single
  var hull = newSeq[Point](points.len * 2)
  var lowerSize = 0
  for pointIndex in 0 .. points.len - 1:
    let current = points[pointIndex]
    while lowerSize >= 2 and cross(hull[lowerSize - 2], hull[lowerSize - 1], current) <= 0:
      lowerSize -= 1
    hull[lowerSize] = current
    lowerSize += 1
  var upperSize = lowerSize
  for pointIndex in countdown(points.len - 2, 0):
    let current = points[pointIndex]
    while upperSize > lowerSize and cross(hull[upperSize - 2], hull[upperSize - 1], current) <= 0:
      upperSize -= 1
    hull[upperSize] = current
    upperSize += 1
  hull.setLen upperSize - 1
  return hull
```

The upper loop never pops below `lowerSize`, so it cannot destroy the lower chain. The repeated first vertex is removed at the end.

**Diameter.** Rotating calipers checks each antipodal pair.

```nim
proc diameter(hull: seq[Point]): int64 =
  let hullCount = hull.len
  if hullCount == 1:
    return 0
  if hullCount == 2:
    return distanceSquared(hull[0], hull[1])
  var best = 0.int64
  var antipodal = 1
  for vertex in 0 .. hullCount - 1:
    let nextVertex = (vertex + 1) mod hullCount
    while abs(cross(hull[vertex], hull[nextVertex], hull[(antipodal + 1) mod hullCount])) >
          abs(cross(hull[vertex], hull[nextVertex], hull[antipodal])):
      antipodal = (antipodal + 1) mod hullCount
    best = max(best, distanceSquared(hull[vertex], hull[antipodal]))
    best = max(best, distanceSquared(hull[nextVertex], hull[antipodal]))
  return best
```

The `while` recomputes the next antipodal index on every step. One and two point cases are handled directly.

**Driver.** One read of all input, one buffered write of all answers.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""
let caseCount = int(nextInt(inputData, scanPos))
for _ in 1 .. caseCount:
  let pointCount = int(nextInt(inputData, scanPos))
  var points: seq[Point]
  for pointIndex in 0 .. pointCount - 1:
    let coordinateX = nextInt(inputData, scanPos)
    let coordinateY = nextInt(inputData, scanPos)
    points.add Point(x: coordinateX, y: coordinateY)
  sort(points, comparePoint)
  let answer = diameter(convexHull(points))
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
```

Blank lines in the input are ignored by the scanner. Each answer is appended as digits, never written per line.

## Complexity

Sorting dominates the hull, and the calipers add one linear pass.

| Phase | Time | Space |
|---|---|---|
| Input read | one digit pass over the buffer | input bytes |
| Sort | `O(n log n)` comparisons | `n` points |
| Hull | `O(n)` turns | two times `n` slots |
| Calipers | `O(h)` antipodal moves | hull vertices |
| Output | one write per 256 KiB block | block buffer |

The table shows that no pairwise distance loop remains.

| Measure | Big O |
|---|---|
| Time | `O(n log n)` per case |
| Space | `O(n)` |

Checking all pairs costs `O(n^2)` and cannot finish at 100000 probes.

