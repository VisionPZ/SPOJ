# ECLIPSE — Eclipse (SPOJ)

<https://www.spoj.com/problems/ECLIPSE/>

## Problem

Three spheres float in space: a star, a moon that blocks its light, and a planet that may fall in the shadow.

Each case is three lines, each line holding x y z r for one body, in the order star, moon, planet. A line holding -1 ends the input. For every case report one of five verdicts, in this order:

| condition | verdict |
|---|---|
| every point of the planet is inside the dark cone | `Entire total solar eclipse` |
| some point of the planet is inside the dark cone | `Part total solar eclipse` |
| every point of the planet is inside the light cone | `Entire partial solar eclipse` |
| some point of the planet is inside the light cone | `Part partial solar eclipse` |
| the planet misses both cones | `No solar eclipse` |

| item | bound |
|---|---|
| radius | 1 to 1000000 |
| center coordinates | 0 to 1000000000 |
| bodies | at least 1 unit apart |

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

Light from the star passes the moon and forms two cones around the star-to-moon axis. The dark inner cone is the umbra; the lighter outer cone is the penumbra.

Both cones are tangent to the star and to the moon, so the half-angle follows the common tangent line, not the center-to-center ratio. Slice along any plane through the axis: each cone becomes a pair of lines. A planet point at axial position t and sideways distance s then lies inside a cone exactly when one signed expression is nonnegative.

The same signed expression answers the whole-sphere question for free. The cones are convex, so the planet ball is entirely inside when its center is inside and the signed distance to the wall is at least the planet radius. When the center is outside, the ball still crosses the wall when the center-to-boundary distance is at most the planet radius.

No sampling and no search are needed: one distance per cone settles the case.

## Why It Works

1. Take the unit axis from star to moon. Let d be the center distance, t the planet center's axial position measured from the moon, and s its sideways distance from the axis.
2. Penumbra. `penumbraSum` is star radius plus moon radius. `penumbraSin` is sum/d and `penumbraCos` is sqrt(d² - sum²)/d. The common tangent touches the moon at `penumbraTouchT` and `penumbraTouchS`, and `penumbraSigned` is the signed distance from the planet center to the penumbra wall, positive inside.
3. Umbra. `umbraGap` is star radius minus moon radius, and `umbraSin`, `umbraCos`, `umbraTouchT`, `umbraTouchS`, `umbraSigned` follow the same pattern for the umbra wall.
4. `frontClear` rejects points behind the tangent plane, so a planet on the far side of the moon is never called eclipsed.
5. Entire test. The planet is wholly inside a cone when its center is inside and the signed wall distance is at least `planetRadius`. This covers both `Entire total solar eclipse` and `Entire partial solar eclipse`.
6. Part test. With the center outside, the planet still meets the cone when the distance from the center to the boundary is at most `planetRadius`. When the star radius is larger than the moon radius the umbra closes at an apex and the boundary is a segment, measured by `distanceToSegment`; otherwise the boundary is a ray, measured by `distanceToRay`. The penumbra is always a ray.
7. Verdict order. Total ranks before partial, so a planet touching the umbra is reported as total even when it also touches the penumbra.

| term | meaning |
|---|---|
| `penumbraSin` | sine of the penumbra half-angle |
| `penumbraCos` | cosine of the penumbra half-angle |
| `penumbraTouchT` | axial coordinate of the penumbra tangent point on the moon |
| `penumbraTouchS` | sideways coordinate of the penumbra tangent point on the moon |
| `penumbraSigned` | signed distance from the planet center to the penumbra wall |
| `umbraSin` | sine of the umbra half-angle |
| `umbraCos` | cosine of the umbra half-angle |
| `umbraTouchT` | axial coordinate of the umbra tangent point on the moon |
| `umbraTouchS` | sideways coordinate of the umbra tangent point on the moon |
| `umbraSigned` | signed distance from the planet center to the umbra wall |

Worked example. A script applied to the first sample case gives d ≈ 157800.82, t ≈ 316.22, and s ≈ 2.00. The penumbra wall distance is 1.40 and the umbra wall distance is -1.40. The planet radius is 7, so the center sits outside the umbra while its surface reaches 1.40 units in, which is less than 7. Star radius 700 is larger than moon radius 2, so the umbra closes and the boundary is a segment; the center-to-segment distance is also 1.40, at most 7. The verdict is `Part total solar eclipse`.

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

import math

const flushBlockBytes = 1 shl 17
const inputChunkBytes = 1 shl 16
const boundaryTolerance = 1e-6

var inputData = ""
var inputChunk: array[inputChunkBytes, char]
var bytesRead = readBuffer(stdin, addr inputChunk[0], inputChunk.len)
while bytesRead > 0:
  let previousLength = inputData.len
  inputData.setLen(previousLength + bytesRead)
  copyMem(addr inputData[previousLength], addr inputChunk[0], bytesRead)
  bytesRead = readBuffer(stdin, addr inputChunk[0], inputChunk.len)

var scanPos = 0

proc nextInt(data: string, pos: var int, value: var int64): bool =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  if pos >= data.len:
    return false
  var signValue: int64 = 1
  if data[pos] == '-':
    signValue = -1
    pos += 1
  var parsedValue: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    parsedValue = parsedValue * 10 + int64(int(data[pos]) - 48)
    pos += 1
  value = signValue * parsedValue
  return true
```

```nim
type SpacePoint = tuple[xPos: float, yPos: float, zPos: float]

proc subtractPoints(firstPoint, secondPoint: SpacePoint): SpacePoint =
  return (xPos: firstPoint.xPos - secondPoint.xPos,
          yPos: firstPoint.yPos - secondPoint.yPos,
          zPos: firstPoint.zPos - secondPoint.zPos)

proc dotProduct(firstPoint, secondPoint: SpacePoint): float =
  return firstPoint.xPos * secondPoint.xPos +
         firstPoint.yPos * secondPoint.yPos +
         firstPoint.zPos * secondPoint.zPos

proc vectorLength(vectorValue: SpacePoint): float =
  return sqrt(dotProduct(vectorValue, vectorValue))

proc scaleVector(vectorValue: SpacePoint, factor: float): SpacePoint =
  return (xPos: vectorValue.xPos * factor,
          yPos: vectorValue.yPos * factor,
          zPos: vectorValue.zPos * factor)

proc distanceToSegment(pointT, pointS, firstT, firstS,
                       secondT, secondS: float): float =
  let edgeT = secondT - firstT
  let edgeS = secondS - firstS
  let offsetT = pointT - firstT
  let offsetS = pointS - firstS
  let projection = edgeT * offsetT + edgeS * offsetS
  if projection <= 0.0:
    return sqrt(offsetT * offsetT + offsetS * offsetS)
  let edgeLengthSquared = edgeT * edgeT + edgeS * edgeS
  if projection >= edgeLengthSquared:
    let farT = pointT - secondT
    let farS = pointS - secondS
    return sqrt(farT * farT + farS * farS)
  let ratio = projection / edgeLengthSquared
  let nearT = pointT - (firstT + ratio * edgeT)
  let nearS = pointS - (firstS + ratio * edgeS)
  return sqrt(nearT * nearT + nearS * nearS)

proc distanceToRay(pointT, pointS, originT, originS,
                   directionT, directionS: float): float =
  let offsetT = pointT - originT
  let offsetS = pointS - originS
  var ratio = (offsetT * directionT + offsetS * directionS) /
              (directionT * directionT + directionS * directionS)
  if ratio < 0.0:
    ratio = 0.0
  let nearT = pointT - (originT + ratio * directionT)
  let nearS = pointS - (originS + ratio * directionS)
  return sqrt(nearT * nearT + nearS * nearS)
```

```nim
proc frontClear(axialPosition, sidewaysDistance,
                touchT, touchS: float): bool =
  if sidewaysDistance >= touchS:
    return axialPosition >= touchT - boundaryTolerance
  return axialPosition >= -boundaryTolerance

proc classifyEclipse(starCenter: SpacePoint, starRadius: float,
                     moonCenter: SpacePoint, moonRadius: float,
                     planetCenter: SpacePoint, planetRadius: float): string =
  let axisVector = subtractPoints(moonCenter, starCenter)
  let axisDistanceSquared = dotProduct(axisVector, axisVector)
  let centerDistance = sqrt(axisDistanceSquared)
  let axisUnit = scaleVector(axisVector, 1.0 / centerDistance)
  let moonToPlanet = subtractPoints(planetCenter, moonCenter)
  let axialPosition = dotProduct(moonToPlanet, axisUnit)
  let sidewaysDistance = vectorLength(
    subtractPoints(moonToPlanet, scaleVector(axisUnit, axialPosition)))

  let penumbraSum = starRadius + moonRadius
  let penumbraSin = penumbraSum / centerDistance
  let penumbraCos = sqrt(axisDistanceSquared -
                         penumbraSum * penumbraSum) / centerDistance
  let penumbraTouchT = -moonRadius * penumbraSin
  let penumbraTouchS = moonRadius * penumbraCos
  let penumbraSigned = moonRadius + axialPosition * penumbraSin -
                       sidewaysDistance * penumbraCos

  let umbraGap = starRadius - moonRadius
  let umbraSin = umbraGap / centerDistance
  let umbraCos = sqrt(axisDistanceSquared -
                      umbraGap * umbraGap) / centerDistance
  let umbraTouchT = moonRadius * umbraSin
  let umbraTouchS = moonRadius * umbraCos
  let umbraSigned = moonRadius - axialPosition * umbraSin -
                    sidewaysDistance * umbraCos

  let insideUmbra = umbraSigned >= -boundaryTolerance and
                    frontClear(axialPosition, sidewaysDistance,
                               umbraTouchT, umbraTouchS)
  let insidePenumbra = penumbraSigned >= -boundaryTolerance and
                       frontClear(axialPosition, sidewaysDistance,
                                  penumbraTouchT, penumbraTouchS)
```

```nim
  if insideUmbra and umbraSigned >= planetRadius - boundaryTolerance:
    return "Entire total solar eclipse"

  var partTotal = insideUmbra
  if not partTotal:
    var lateralDistance: float
    if starRadius > moonRadius:
      lateralDistance = distanceToSegment(axialPosition, sidewaysDistance,
                                          umbraTouchT, umbraTouchS,
                                          moonRadius / umbraSin, 0.0)
    else:
      lateralDistance = distanceToRay(axialPosition, sidewaysDistance,
                                      umbraTouchT, umbraTouchS,
                                      umbraCos, -umbraSin)
    partTotal = lateralDistance <= planetRadius + boundaryTolerance
  if partTotal:
    return "Part total solar eclipse"

  if insidePenumbra and penumbraSigned >= planetRadius - boundaryTolerance:
    return "Entire partial solar eclipse"

  var partPartial = insidePenumbra
  if not partPartial:
    partPartial = distanceToRay(axialPosition, sidewaysDistance,
                                penumbraTouchT, penumbraTouchS,
                                penumbraCos, penumbraSin) <=
                  planetRadius + boundaryTolerance
  if partPartial:
    return "Part partial solar eclipse"
  return "No solar eclipse"
```

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var bodyValues: array[12, int64]
while true:
  var firstValue: int64 = 0
  if not nextInt(inputData, scanPos, firstValue):
    break
  if firstValue == -1:
    break
  bodyValues[0] = firstValue
  var completeCase = true
  for valueIndex in 1..11:
    if not nextInt(inputData, scanPos, bodyValues[valueIndex]):
      completeCase = false
      break
  if not completeCase:
    break
  let starCenter: SpacePoint =
    (xPos: float(bodyValues[0]), yPos: float(bodyValues[1]), zPos: float(bodyValues[2]))
  let moonCenter: SpacePoint =
    (xPos: float(bodyValues[4]), yPos: float(bodyValues[5]), zPos: float(bodyValues[6]))
  let planetCenter: SpacePoint =
    (xPos: float(bodyValues[8]), yPos: float(bodyValues[9]), zPos: float(bodyValues[10]))
  let verdict = classifyEclipse(starCenter, float(bodyValues[3]),
                                moonCenter, float(bodyValues[7]),
                                planetCenter, float(bodyValues[11]))
  appendOutput(verdict)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

## Complexity

Per case: twelve integer reads, a fixed number of vector operations, and three square roots. No loop depends on the geometry, so a case is constant work.

For C cases the run costs O(C) time and O(1) working memory beyond the input and output buffers.
