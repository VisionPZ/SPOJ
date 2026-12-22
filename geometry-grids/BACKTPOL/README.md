# BACKTPOL — Back To The Polygon (SPOJ)

<https://www.spoj.com/problems/BACKTPOL/>

## Problem

A simple polygon is handed over only as the triangles that tile it. The triangles come in arbitrary order. Recover the polygon's corner list, clockwise, starting from the corner with the smallest x (then the smallest y).

Input holds several test cases. Each case starts with N, the polygon's edge count, followed by N-2 lines of six integers: the coordinates of one triangle's three corners. A final line with -1 ends the input. Output is one line per case with the 2N integers `x0 y0 x1 y1 ...` of the polygon in clockwise order.

| Item | Bound |
|---|---|
| Polygon edges N | 3 to 500 |
| Coordinates | -1000 to 1000 |
| Coordinates per triangle | 6 integers on one line |
| Test cases | unbounded, terminated by -1 |
| Judge limit | 0.2 s, 1536 MB, 50000 B source |

N at most 500 keeps every per-case structure small, and the tight time limit rewards a single linear scan.

The sample input:

```
5
0 0 10 9 10 0
10 9 0 9 0 0
10 9 0 9 5 13
3
0 1 1 1 1 0
10
-1 -2 2 -2 2 -1
-1 -2 0 -1 -2 3
-2 3 2 3 1 2
0 -1 2 1 1 2
-1 -2 2 -1 0 -1
2 1 0 -1 2 0
2 3 2 2 1 2
0 -1 -2 3 1 2
-1
```

The sample output:

```
0 0 0 9 5 13 10 9 10 0
0 1 1 1 1 0
-2 3 2 3 2 2 1 2 2 1 2 0 0 -1 2 -1 2 -2 -1 -2
```

## Idea

Think of the triangles as jigsaw pieces. A side buried between two pieces is invisible from outside, while a side on the rim touches one piece only. The polygon is exactly that rim: the sides that appear once.

The program counts every undirected side over all N-2 triangles. Sides with count one are linked into a cycle, and the cycle is walked. The shoelace sum then tells the turn direction: a positive sum means counterclockwise, so the walk is reversed. A final rotation puts the smallest (x, y) corner first. Sorting the corners and the sides costs `O(N log N)` per case.

Gluing triangles one at a time in input order needs a search for the touching piece at every step, which is `O(N^2)` or worse.

The takeaway: counting sides turns reconstruction into one sort plus one walk.

## Why It Works

1. Every side of a triangle in a triangulation is either outline, used by one triangle, or an inner diagonal, used by exactly two.
2. So the sides counted once are exactly the N outline sides.
3. A simple polygon has one closed outline, so each corner has exactly two outline neighbors. Walking from any corner without stepping back visits all N corners.
4. Corners of a simple polygon are distinct, so a sorted list of packed coordinate pairs gives one id per corner.
5. The shoelace sum is positive for counterclockwise order and negative for clockwise order, so reversing on a positive sum yields clockwise.
6. The statement fixes the first corner as the smallest x, then the smallest y, so one rotation makes the answer unique.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `packPoint` | combines a coordinate pair into one non-negative integer key |
| `edgeKeys` | sorted side keys, each `lowVertex * edgeSpan + highVertex` |
| `twiceArea` | shoelace sum over the walk; negative means clockwise |
| `firstNeighbor`, `secondNeighbor` | the two outline neighbors of each corner |

The table names the quantities that drive the reconstruction.

A script-traced example on a square cut by one diagonal:

```
polygon [(0, 0), (2, 0), (2, 2), (0, 2)]
triangles 2
  triangle ((0, 2), (0, 0), (2, 0))
  triangle ((2, 0), (2, 2), (0, 2))
  side (0, 0) - (0, 2) appears 1 time(s)
  side (0, 0) - (2, 0) appears 1 time(s)
  side (0, 2) - (2, 0) appears 2 time(s)
  side (0, 2) - (2, 2) appears 1 time(s)
  side (2, 0) - (2, 2) appears 1 time(s)
boundary walk [(0, 0), (0, 2), (2, 2), (2, 0)]
twiceArea -8 -> clockwise -> keep
start vertex (smallest x, then y) (0, 0)
answer 0 0 0 2 2 2 2 0
```

The shared diagonal (0, 2)-(2, 0) drops out of the count, and the four rim sides rebuild the square.

## Code

**Input scan.** The whole stream is read once, then a hand scanner walks it.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] != '-' and
        (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and
        inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  sign * value
```

The scanner skips any separator and keeps a minus sign, so negative coordinates and the -1 sentinel both parse. It costs one pass over the input.

**Packing and id lookup.** A coordinate pair becomes one integer, and a binary search turns it into a corner id.

```nim
proc packPoint(coordX, coordY: int): int =
  (coordX + coordinateOffset) * coordinateSpan + (coordY + coordinateOffset)

proc pointX(packed: int): int =
  packed div coordinateSpan - coordinateOffset

proc pointY(packed: int): int =
  packed mod coordinateSpan - coordinateOffset

proc lowerBound(sortedValues: seq[int], target: int): int =
  var low = 0
  var high = sortedValues.len
  while low < high:
    let middle = (low + high) div 2
    if sortedValues[middle] < target:
      low = middle + 1
    else:
      high = middle
  low
```

The offset keeps keys non-negative, and the span 2048 is wider than the 2001 possible coordinate values. Each lookup is `O(log N)`.

**Side counting.** Each triangle contributes three packed sides, and a sorted run of length one marks an outline side.

```nim
  var edgeKeys = newSeq[int](triangleCount * 3)
  var edgeCursor = 0
  pointCursor = 0
  for _ in 0..<triangleCount:
    var vertexIds: array[3, int]
    for k in 0..2:
      vertexIds[k] = lowerBound(uniquePoints, rawPoints[pointCursor])
      inc pointCursor
    for k in 0..2:
      let firstVertex = vertexIds[k]
      let secondVertex = vertexIds[(k + 1) mod 3]
      let lowVertex = min(firstVertex, secondVertex)
      let highVertex = max(firstVertex, secondVertex)
      edgeKeys[edgeCursor] = lowVertex * edgeSpan + highVertex
      inc edgeCursor
  sort(edgeKeys, cmp[int])
```

A side shared by two triangles appears twice in the sorted list, so its run has length two and is dropped. Sorting 3(N-2) keys costs `O(N log N)`.

**Boundary walk.** Runs of length one fill the two neighbor slots, and the walk never steps back.

```nim
  var polygonOrder = newSeq[int](uniqueCount)
  polygonOrder[0] = 0
  var previousVertex = -1
  var currentVertex = 0
  for step in 1..<uniqueCount:
    var nextVertex = firstNeighbor[currentVertex]
    if nextVertex == previousVertex:
      nextVertex = secondNeighbor[currentVertex]
    polygonOrder[step] = nextVertex
    previousVertex = currentVertex
    currentVertex = nextVertex
```

Each corner has degree two, so the only choice is between the previous corner and the other neighbor. The walk costs `O(N)`.

**Orientation, start and output.** The shoelace sum fixes the direction, then the smallest corner is rotated to the front.

```nim
  var twiceArea = 0
  for step in 0..<uniqueCount:
    let currentIndex = polygonOrder[step]
    let nextIndex = polygonOrder[(step + 1) mod uniqueCount]
    twiceArea += pointX(uniquePoints[currentIndex]) * pointY(uniquePoints[nextIndex]) -
                pointX(uniquePoints[nextIndex]) * pointY(uniquePoints[currentIndex])
  if twiceArea > 0:
    var left = 0
    var right = uniqueCount - 1
    while left < right:
      let saved = polygonOrder[left]
      polygonOrder[left] = polygonOrder[right]
      polygonOrder[right] = saved
      inc left
      dec right
```

The shoelace sum uses the decoded coordinates, and reversing a positive (counterclockwise) walk yields the required clockwise order. All values are integers, so there is no rounding.

## Complexity

The table breaks the work into one input pass and one sort-and-walk pass per case.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Point sort | `O(N log N)` | `O(N)` |
| Side sort | `O(N log N)` | `O(N)` |
| Walk and normalize | `O(N)` | `O(N)` |
| Output | `O(N)` per case | `O(N)` |

Every phase is linear or linearithmic in N, so a 500-corner polygon stays far below the limit.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(total input bytes + cases * N log N)` |
| Space | `O(input bytes + N)` |

Gluing triangles by searching for shared sides is `O(N^2)` per case; the sorted-side count is `O(N log N)` and independent of the triangle order.
