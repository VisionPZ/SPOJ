# ECLIPSE — Eclipse (SPOJ)

<https://www.spoj.com/problems/ECLIPSE/>

## Problem

A star and two spheres sit in space. The first sphere casts a shadow; decide whether the second sphere lands in the dark core (a total eclipse), in the lighter fringe (a partial eclipse), or in neither, and whether the whole second sphere is covered.

Input is a sequence of test cases. Each case is three lines, each line holding `x y z r` for one body: the star, the occluder, then the target. A line containing `-1` ends the input. Print one classification per case.

| item | bound |
|---|---|
| radius | 1 to 1000000 |
| center coordinates | 0 to 1000000000 |
| test cases | until the `-1` sentinel |
| judge limit | 30000 ms, 1536 MB |

Bodies are at least 1 unit apart. Moving the target by 1 unit never changes the answer, so the judge cases stay away from every boundary.

Sample input:

```
0 0 0 700
49900 1000 149700 2
50000 1000 150000 7
0 0 0 10
50 0 100 40
60 0 200 1
-1
```

Sample output:

```
Part total solar eclipse
Entire total solar eclipse
```

## Idea

Picture a lamp shining past a ball onto a second ball. The shadow is two cones around the line from the star to the occluder. The inner cone is the umbra; the outer cone is the penumbra.

Both cones are tangent to the two spheres. That tangency fixes the slope: it is `(R ± r) / sqrt(d² - (R ± r)²)`, not `(R ± r) / d`. A point is inside a cone when its sideways distance from the axis is below the cone radius at its axial position. A sphere is entirely inside a cone when the perpendicular distance from its center to the cone surface is at least its radius. It touches the cone when that distance is at most its radius.

A surface sampler would miss a thin crossing. The tangent-line distance is exact and constant time.

## Why It Works

1. Put the axis along the star-to-occluder line. Let `d` be the center distance, `t` the target's axial position measured from the occluder, and `s` its sideways distance from the axis.
2. The penumbra cone touches the star and the occluder on opposite sides. Its tangent slope is `(R + r) / sqrt(d² - (R + r)²)`. At axial position `t` its radius is `penumbraIntercept + penumbraSlope * t`, where `penumbraIntercept = r * d / sqrt(d² - (R + r)²)`.
3. The umbra cone touches them on the same side. When `R > r` it narrows to an apex at `t = r * d / (R - r)`, and its radius is `umbraIntercept - umbraSlope * t`. When `R <= r` it widens, and its radius is `umbraIntercept + umbraSlope * t`.
4. The tangent line does not pass through the occluder's equator. Its intercept is `r * d / sqrt(...)`, which is larger than `r` for close bodies. Replacing the square root with `d` overstates the cone angle when `d` is close to `R ± r`.
5. In the meridian plane each cone is a line. The signed distance from `(t, s)` to the line is `(lineRadius - s) / sqrt(1 + slope²)`.
6. A sphere of radius `q` is entirely inside a cone when its axial span stays inside the cone's legal range and the signed distance is at least `q`. It intersects the cone when the distance from its center to the truncated cone, including the apex and the base rim, is at most `q`.

| term | meaning |
|---|---|
| `axialPosition` | target center distance behind the occluder along the axis |
| `sidewaysDistance` | target center distance from the shadow axis |
| `penumbraIntercept` | penumbra radius where the axial position is zero |
| `penumbraSlope` | penumbra radius growth per axial unit |
| `penumbraDistance` | signed distance to the penumbra surface |
| `umbraIntercept` | umbra radius where the axial position is zero |
| `umbraSlope` | umbra radius change per axial unit |
| `umbraApex` | axial point where a narrowing umbra reaches zero radius |
| `umbraDistance` | signed distance to the umbra surface |

For the first sample case, the centers give `d ≈ 157801`, `t ≈ 316.2`, and `s ≈ 2.00`. The penumbra slope is about `0.004449` and the umbra slope about `0.004423`, so the umbra radius at the target is about `0.601`. The target center is `1.403` outside the umbra line, less than its radius `7`, so the sphere crosses the umbra surface. The answer is `Part total solar eclipse`.

## Code

**Input and vector tools.** The scanner reads signed integers, and the helpers build the axis frame.

```nim
import math

const flushBlockBytes = 1 shl 17
const geometryEpsilon = 1e-9

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var signValue = 1
  if pos < data.len and data[pos] == '-':
    signValue = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return signValue * value

type Point3 = tuple[xPos: float, yPos: float, zPos: float]

proc subtractPoints(firstPoint, secondPoint: Point3): Point3 =
  return (xPos: firstPoint.xPos - secondPoint.xPos,
          yPos: firstPoint.yPos - secondPoint.yPos,
          zPos: firstPoint.zPos - secondPoint.zPos)

proc dotProduct(firstPoint, secondPoint: Point3): float =
  return firstPoint.xPos * secondPoint.xPos +
         firstPoint.yPos * secondPoint.yPos +
         firstPoint.zPos * secondPoint.zPos

proc vectorLength(vectorValue: Point3): float =
  return sqrt(dotProduct(vectorValue, vectorValue))

proc scaleVector(vectorValue: Point3, factor: float): Point3 =
  return (xPos: vectorValue.xPos * factor,
          yPos: vectorValue.yPos * factor,
          zPos: vectorValue.zPos * factor)
```

The minus branch recognizes the `-1` sentinel.
Coordinates fit in double precision exactly.
The vector helpers keep the cone formulas short.

**Distance helpers.** The two closest-point routines handle a cone that ends at an apex or a base rim.

```nim
proc distanceToSegment(pointX, pointY, firstX, firstY, secondX, secondY: float): float =
  let edgeX = secondX - firstX
  let edgeY = secondY - firstY
  let offsetX = pointX - firstX
  let offsetY = pointY - firstY
  let projection = edgeX * offsetX + edgeY * offsetY
  if projection <= 0.0:
    return sqrt(offsetX * offsetX + offsetY * offsetY)
  let edgeLengthSquared = edgeX * edgeX + edgeY * edgeY
  if projection >= edgeLengthSquared:
    let farX = pointX - secondX
    let farY = pointY - secondY
    return sqrt(farX * farX + farY * farY)
  let ratio = projection / edgeLengthSquared
  let nearX = pointX - (firstX + ratio * edgeX)
  let nearY = pointY - (firstY + ratio * edgeY)
  return sqrt(nearX * nearX + nearY * nearY)

proc distanceToRay(pointX, pointY, originX, originY, directionX, directionY: float): float =
  let offsetX = pointX - originX
  let offsetY = pointY - originY
  var ratio = (offsetX * directionX + offsetY * directionY) /
              (directionX * directionX + directionY * directionY)
  if ratio < 0.0:
    ratio = 0.0
  let nearX = pointX - (originX + ratio * directionX)
  let nearY = pointY - (originY + ratio * directionY)
  return sqrt(nearX * nearX + nearY * nearY)
```

The segment routine clamps the projection at both ends.
The ray routine clamps the projection at its origin.
Both return the Euclidean distance from a point in the meridian plane.

**Cone classification.** The two tangent cones decide all five verdicts.

```nim
proc classifyEclipse(starCenter: Point3, starRadius: float,
                     moonCenter: Point3, moonRadius: float,
                     planetCenter: Point3, planetRadius: float): string =
  let axisVector = subtractPoints(moonCenter, starCenter)
  let centerDistance = vectorLength(axisVector)
  let axisUnit = scaleVector(axisVector, 1.0 / centerDistance)
  let moonToPlanet = subtractPoints(planetCenter, moonCenter)
  let axialPosition = dotProduct(moonToPlanet, axisUnit)
  let sidewaysVector = subtractPoints(moonToPlanet, scaleVector(axisUnit, axialPosition))
  let sidewaysDistance = vectorLength(sidewaysVector)

  let penumbraSum = starRadius + moonRadius
  let penumbraRoot = sqrt(centerDistance * centerDistance - penumbraSum * penumbraSum)
  let penumbraSlope = penumbraSum / penumbraRoot
  let penumbraIntercept = moonRadius * centerDistance / penumbraRoot
  let penumbraLineY = penumbraIntercept + penumbraSlope * axialPosition
  let penumbraDistance = (penumbraLineY - sidewaysDistance) /
                         sqrt(1.0 + penumbraSlope * penumbraSlope)

  var umbraSlope = 0.0
  var umbraIntercept = moonRadius
  var umbraApex = 0.0
  var umbraBounded = false
  if starRadius > moonRadius:
    let radiusGap = starRadius - moonRadius
    let umbraRoot = sqrt(centerDistance * centerDistance - radiusGap * radiusGap)
    umbraSlope = radiusGap / umbraRoot
    umbraIntercept = moonRadius * centerDistance / umbraRoot
    umbraApex = moonRadius * centerDistance / radiusGap
    umbraBounded = true
  elif starRadius < moonRadius:
    let radiusGap = moonRadius - starRadius
    let umbraRoot = sqrt(centerDistance * centerDistance - radiusGap * radiusGap)
    umbraSlope = radiusGap / umbraRoot
    umbraIntercept = moonRadius * centerDistance / umbraRoot
  else:
    umbraSlope = 0.0
    umbraIntercept = moonRadius

  var umbraLineY = umbraIntercept + umbraSlope * axialPosition
  if umbraBounded:
    umbraLineY = umbraIntercept - umbraSlope * axialPosition
  let umbraDistance = (umbraLineY - sidewaysDistance) /
                      sqrt(1.0 + umbraSlope * umbraSlope)

  var entireTotal = axialPosition - planetRadius > -geometryEpsilon
  if umbraDistance < planetRadius - geometryEpsilon:
    entireTotal = false
  if umbraBounded and umbraApex - axialPosition < planetRadius - geometryEpsilon:
    entireTotal = false
  if entireTotal:
    return "Entire total solar eclipse"

  var insideUmbra = axialPosition >= -geometryEpsilon and
                    sidewaysDistance <= umbraLineY + geometryEpsilon
  if umbraBounded and axialPosition > umbraApex + geometryEpsilon:
    insideUmbra = false
  var partTotal = insideUmbra
  if not partTotal:
    var nearest = distanceToSegment(axialPosition, sidewaysDistance,
                                    0.0, 0.0, 0.0, umbraIntercept)
    var lateralDistance: float
    if umbraBounded:
      lateralDistance = distanceToSegment(axialPosition, sidewaysDistance,
                                          0.0, umbraIntercept, umbraApex, 0.0)
    else:
      lateralDistance = distanceToRay(axialPosition, sidewaysDistance,
                                      0.0, umbraIntercept, 1.0, umbraSlope)
    if lateralDistance < nearest:
      nearest = lateralDistance
    partTotal = nearest <= planetRadius + geometryEpsilon
  if partTotal:
    return "Part total solar eclipse"

  var entirePartial = axialPosition - planetRadius > -geometryEpsilon
  if penumbraDistance < planetRadius - geometryEpsilon:
    entirePartial = false
  if entirePartial:
    return "Entire partial solar eclipse"

  var insidePenumbra = axialPosition >= -geometryEpsilon and
                       sidewaysDistance <= penumbraLineY + geometryEpsilon
  var partPartial = insidePenumbra
  if not partPartial:
    var nearest = distanceToSegment(axialPosition, sidewaysDistance,
                                    0.0, 0.0, 0.0, penumbraIntercept)
    let lateralDistance = distanceToRay(axialPosition, sidewaysDistance,
                                        0.0, penumbraIntercept, 1.0, penumbraSlope)
    if lateralDistance < nearest:
      nearest = lateralDistance
    partPartial = nearest <= planetRadius + geometryEpsilon
  if partPartial:
    return "Part partial solar eclipse"
  return "No solar eclipse"
```

The intercept and slope come from the tangent line, not from the equator.
The apex check is strict for an entire eclipse.
A total verdict wins over a partial verdict when both are possible.

**Driver.** Each group of three lines produces one line of output.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

while true:
  let firstValue = nextInt(inputData, scanPos)
  if firstValue == -1:
    break
  let secondValue = nextInt(inputData, scanPos)
  let thirdValue = nextInt(inputData, scanPos)
  let fourthValue = nextInt(inputData, scanPos)
  let fifthValue = nextInt(inputData, scanPos)
  let sixthValue = nextInt(inputData, scanPos)
  let seventhValue = nextInt(inputData, scanPos)
  let eighthValue = nextInt(inputData, scanPos)
  let ninthValue = nextInt(inputData, scanPos)
  let tenthValue = nextInt(inputData, scanPos)
  let eleventhValue = nextInt(inputData, scanPos)
  let twelfthValue = nextInt(inputData, scanPos)
  let starCenter: Point3 = (xPos: float(firstValue), yPos: float(secondValue), zPos: float(thirdValue))
  let moonCenter: Point3 = (xPos: float(fifthValue), yPos: float(sixthValue), zPos: float(seventhValue))
  let planetCenter: Point3 = (xPos: float(ninthValue), yPos: float(tenthValue), zPos: float(eleventhValue))
  let verdict = classifyEclipse(starCenter, float(fourthValue),
                                moonCenter, float(eighthValue),
                                planetCenter, float(twelfthValue))
  appendOutput(verdict)
  outputBuffer.add '\n'

stdout.write outputBuffer
```

The loop stops at the sentinel.
Twelve integers describe each case.
Verdicts collect in one output buffer.

## Complexity

Each test case uses a constant amount of arithmetic.

| phase | time | space |
|---|---|---|
| input read | one pass over all input | one input string |
| cone construction | a few square roots | fixed-size numbers |
| classification | a constant number of distance tests | block buffer |

The number of test cases is the only scaling factor.

| measure | Big O |
|---|---|
| time | O(1) per test case |
| space | O(1) beyond the input and output buffers |

A surface sampler would spend many steps per case and still miss thin crossings.
