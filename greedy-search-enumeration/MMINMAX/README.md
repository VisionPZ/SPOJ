# MMINMAX — Minimax Triangulation (SPOJ)

<https://www.spoj.com/problems/MMINMAX/>

## Problem

Cut a simple polygon into triangles without adding points, and keep the largest triangle as small as possible. The polygon may be dented, so a cut between two vertices is legal only when the whole cut stays inside the polygon.

The input starts with the scenario count. Each scenario gives the vertex count m and then m vertex pairs in border order. Output one line per scenario with the minimax area.

| item | bound |
|---|---|
| scenarios | positive integer |
| vertices m | 3 to 49 |
| coordinates x and y | 0 to 10000 |
| judge limit | 1000 ms, 1536 MB |

A triangulation uses m minus three chords and creates m minus two triangles. A chord must lie entirely inside the polygon, so a dent can make a straight cut illegal.

Sample input:

```
1
6
7 0
6 2
9 5
3 5
0 3
1 1
```

Sample output:

```
9.0
```

## Idea

Cutting a polygon is like slicing a cake: every cut must stay inside the cake, and each cut leaves two smaller pieces to balance.

A cut is legal when its open segment touches no vertex, crosses no border, and its midpoint lies inside the polygon. An interval DP stores the best worst-triangle area for every vertex chain closed by a legal cut.

Each transition tries one split and takes the maximum of three values: the new triangle and the two smaller chains. It then keeps the smallest maximum. Listing every triangulation grows by Catalan numbers and cannot finish at m = 49.

Check every cut once, then run the split DP on legal cuts only. That keeps the cubic cost and returns the true optimum.

## Why It Works

1. Border order means every triangle of a triangulation uses three vertices i < k < j and splits the chain i..j into two shorter chains.
2. A cut is legal when its open segment avoids every vertex and border edge, and its midpoint is inside. Those tests are exact for a simple polygon.
3. When all three sides of triangle (i, k, j) are legal, the triangle lies inside the polygon. A simple polygon has no hole for it to enclose.
4. The DP stores the least worst area per chain. Each candidate is the maximum of the triangle and both chains, and the minimum over k is optimal by induction on chain length.
5. Twice the area is an integer cross product, so one decimal digit is exact and the answer ends in .0 or .5.

The table maps each name to its role in the driver.

| term | meaning |
|---|---|
| `bestMaxAreas` | least worst doubled area for each vertex chain |
| `chainIsValid` | whether a straight cut between two vertices stays inside |
| `doubledTriangleArea` | twice the area of one triangle |
| `spanLength` | number of border steps in the current chain |
| `splitVertex` | vertex chosen as the triangle tip |
| `answerDoubled` | twice the final minimax area |
| `largeArea` | sentinel for an unprocessed chain |

The names above match the driver, so each fact maps to one line of code.

For the sample, the best legal triangulation uses triangles (0, 1, 5), (1, 2, 3), (1, 3, 5) and (3, 4, 5). Their doubled areas are 11, 18, 18 and 8, so the largest is 18 and the answer is 18 / 2 = 9.0.

The straight cut from vertex 0 to vertex 2 is rejected because its midpoint (8, 2.5) lies outside the polygon. The chain from 1 to 5 splits at 3: triangle (1, 3, 5) has doubled area 18, chain 1..3 has value 18 and chain 3..5 has value 8.

Twice an area stays integral because coordinates are integers. The sentinel is far larger than any triangle in a 10000 by 10000 box.

## Code

**Input and scanner.** The reader stores all bytes and parses digits by hand.

```nim
const flushBlockBytes = 1 shl 17
const largeArea = int64(1000000000000000000)

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The scanner skips every non-digit byte, so spaces, tabs and line endings need no special case. The output buffer flushes in 128 KiB blocks.

**Orientation and segment tests.** Three integer predicates decide how two segments touch.

```nim
proc orientationValue(firstX: int64, firstY: int64, secondX: int64, secondY: int64,
                      thirdX: int64, thirdY: int64): int64 =
  (secondX - firstX) * (thirdY - firstY) - (secondY - firstY) * (thirdX - firstX)

proc pointOnSegment(firstX: int64, firstY: int64, secondX: int64, secondY: int64,
                    pointX: int64, pointY: int64): bool =
  if orientationValue(firstX, firstY, secondX, secondY, pointX, pointY) != 0:
    return false
  return pointX >= min(firstX, secondX) and pointX <= max(firstX, secondX) and
         pointY >= min(firstY, secondY) and pointY <= max(firstY, secondY)

proc segmentsIntersect(firstX: int64, firstY: int64, secondX: int64, secondY: int64,
                       thirdX: int64, thirdY: int64, fourthX: int64, fourthY: int64): bool =
  let firstSide = orientationValue(firstX, firstY, secondX, secondY, thirdX, thirdY)
  let secondSide = orientationValue(firstX, firstY, secondX, secondY, fourthX, fourthY)
  let thirdSide = orientationValue(thirdX, thirdY, fourthX, fourthY, firstX, firstY)
  let fourthSide = orientationValue(thirdX, thirdY, fourthX, fourthY, secondX, secondY)
  if ((firstSide > 0 and secondSide < 0) or (firstSide < 0 and secondSide > 0)) and
     ((thirdSide > 0 and fourthSide < 0) or (thirdSide < 0 and fourthSide > 0)):
    return true
  if firstSide == 0 and pointOnSegment(firstX, firstY, secondX, secondY, thirdX, thirdY):
    return true
  if secondSide == 0 and pointOnSegment(firstX, firstY, secondX, secondY, fourthX, fourthY):
    return true
  if thirdSide == 0 and pointOnSegment(thirdX, thirdY, fourthX, fourthY, firstX, firstY):
    return true
  if fourthSide == 0 and pointOnSegment(thirdX, thirdY, fourthX, fourthY, secondX, secondY):
    return true
  return false
```

A zero orientation means three points are collinear. The inclusive branch catches a segment that touches a border without crossing it.

**Legal cut test.** A cut passes when no vertex sits on it, no border edge crosses it, and its midpoint is inside.

```nim
proc midpointInsidePolygon(vertexXs: seq[int64], vertexYs: seq[int64],
                           vertexCount: int, firstVertex: int, secondVertex: int): bool =
  let midX2 = vertexXs[firstVertex] + vertexXs[secondVertex]
  let midY2 = vertexYs[firstVertex] + vertexYs[secondVertex]
  var inside = false
  for edgeStart in 0 .. vertexCount - 1:
    let edgeEnd = (edgeStart + 1) mod vertexCount
    let startY2 = vertexYs[edgeStart] * 2
    let endY2 = vertexYs[edgeEnd] * 2
    if (startY2 > midY2) != (endY2 > midY2):
      let deltaY = endY2 - startY2
      let startX2 = vertexXs[edgeStart] * 2
      let endX2 = vertexXs[edgeEnd] * 2
      let crossX = startX2 * deltaY + (midY2 - startY2) * (endX2 - startX2)
      let targetX = midX2 * deltaY
      if deltaY > 0:
        if crossX > targetX:
          inside = not inside
      else:
        if crossX < targetX:
          inside = not inside
  return inside

proc chordIsValid(vertexXs: seq[int64], vertexYs: seq[int64], vertexCount: int,
                  firstVertex: int, secondVertex: int): bool =
  if (firstVertex + 1) mod vertexCount == secondVertex or
     (secondVertex + 1) mod vertexCount == firstVertex:
    return true
  let firstX = vertexXs[firstVertex]
  let firstY = vertexYs[firstVertex]
  let secondX = vertexXs[secondVertex]
  let secondY = vertexYs[secondVertex]
  for otherVertex in 0 .. vertexCount - 1:
    if otherVertex != firstVertex and otherVertex != secondVertex:
      if pointOnSegment(firstX, firstY, secondX, secondY,
                        vertexXs[otherVertex], vertexYs[otherVertex]):
        return false
  for edgeStart in 0 .. vertexCount - 1:
    let edgeEnd = (edgeStart + 1) mod vertexCount
    if edgeStart == firstVertex or edgeStart == secondVertex or
       edgeEnd == firstVertex or edgeEnd == secondVertex:
      continue
    if segmentsIntersect(firstX, firstY, secondX, secondY,
                         vertexXs[edgeStart], vertexYs[edgeStart],
                         vertexXs[edgeEnd], vertexYs[edgeEnd]):
      return false
  return midpointInsidePolygon(vertexXs, vertexYs, vertexCount, firstVertex, secondVertex)
```

The midpoint is handled in doubled coordinates, so the inside test stays exact in integers. Adjacent vertices are border edges and pass without a test.

**Interval DP and output.** Chains grow by span, and only legal chains enter the table.

```nim
proc doubledTriangleArea(firstX: int64, firstY: int64, secondX: int64, secondY: int64,
                         thirdX: int64, thirdY: int64): int64 =
  let crossProduct = orientationValue(firstX, firstY, secondX, secondY, thirdX, thirdY)
  if crossProduct < 0:
    return -crossProduct
  return crossProduct

let scenarioCount = nextInt(inputData, scanPos)
for scenarioIndex in 0 .. scenarioCount - 1:
  let vertexCount = nextInt(inputData, scanPos)
  var vertexXs = newSeq[int64](vertexCount)
  var vertexYs = newSeq[int64](vertexCount)
  for vertexIndex in 0 .. vertexCount - 1:
    vertexXs[vertexIndex] = int64(nextInt(inputData, scanPos))
    vertexYs[vertexIndex] = int64(nextInt(inputData, scanPos))
  var chainIsValid = newSeq[bool](vertexCount * vertexCount)
  for firstVertex in 0 .. vertexCount - 1:
    for secondVertex in firstVertex + 1 .. vertexCount - 1:
      chainIsValid[firstVertex * vertexCount + secondVertex] =
        chordIsValid(vertexXs, vertexYs, vertexCount, firstVertex, secondVertex)
  var bestMaxAreas = newSeq[int64](vertexCount * vertexCount)
  for stateIndex in 0 .. vertexCount * vertexCount - 1:
    bestMaxAreas[stateIndex] = largeArea
  for leftVertex in 0 .. vertexCount - 2:
    bestMaxAreas[leftVertex * vertexCount + leftVertex + 1] = 0
  for spanLength in 2 .. vertexCount - 1:
    for leftVertex in 0 .. vertexCount - spanLength - 1:
      let rightVertex = leftVertex + spanLength
      if not chainIsValid[leftVertex * vertexCount + rightVertex]:
        continue
      var smallestMaximum = largeArea
      for splitVertex in leftVertex + 1 .. rightVertex - 1:
        if not chainIsValid[leftVertex * vertexCount + splitVertex]:
          continue
        if not chainIsValid[splitVertex * vertexCount + rightVertex]:
          continue
        var candidate = doubledTriangleArea(
          vertexXs[leftVertex], vertexYs[leftVertex],
          vertexXs[splitVertex], vertexYs[splitVertex],
          vertexXs[rightVertex], vertexYs[rightVertex])
        let leftMaximum = bestMaxAreas[leftVertex * vertexCount + splitVertex]
        if leftMaximum > candidate:
          candidate = leftMaximum
        let rightMaximum = bestMaxAreas[splitVertex * vertexCount + rightVertex]
        if rightMaximum > candidate:
          candidate = rightMaximum
        if candidate < smallestMaximum:
          smallestMaximum = candidate
      bestMaxAreas[leftVertex * vertexCount + rightVertex] = smallestMaximum
  let answerDoubled = bestMaxAreas[vertexCount - 1]
  let wholePart = answerDoubled div 2
  if answerDoubled mod 2 == 0:
    appendOutput($wholePart & ".0\n")
  else:
    appendOutput($wholePart & ".5\n")
stdout.write outputBuffer
outputBuffer.setLen 0
```

Adjacent vertices form a chain with area zero. Shorter spans are ready before longer ones need them. The final entry covers the whole polygon.

## Complexity

The cut table runs first, then the DP fills one entry per legal chain and tries every split for it.

| phase | time | space |
|---|---|---|
| input read | one pass over m vertices | two coordinate arrays |
| cut checks | m squared pairs times m border tests | one table of m squared flags |
| interval DP | O(m cubed) split trials | one table of m squared areas |
| output | one line per scenario | block buffer |

The table shows that the cut checks and the split loop share the cubic bound.

| measure | Big O |
|---|---|
| time per scenario | O(m cubed) |
| space per scenario | O(m squared) |

At m = 49 the cut table tests 1176 vertex pairs and the DP tries 18424 split triples. Enumerating all triangulations would produce Catalan-sized work and time out.
