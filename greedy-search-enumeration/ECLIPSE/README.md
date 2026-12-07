# ECLIPSE — Eclipse (SPOJ)

<https://www.spoj.com/problems/ECLIPSE/>

## Problem

A star, an occluder, and a target float in space. The occluder casts a shadow, and the task is to say how the shadow hits the target: all of it or part of it, in the dark core or the lighter fringe, or not at all.

Input holds several test cases. Each case is three lines with `x y z r` for the star, the occluder, then the target. A line holding `-1` ends the input. Print one verdict line per case.

| item | bound |
|---|---|
| radius | 1 to 1000000 |
| center coordinates | 0 to 1000000000 |
| body spacing | at least 1 unit of empty space |
| stability | moving any body by 1 unit never changes the answer |
| judge limit | 30000 ms, 1536 MB |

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

Picture a lamp shining past a ball. The ball blocks the light in two nested cones, like the beam of a flashlight with a bright rim and a dark center.

The dark core is the umbra, where the whole star is hidden. The lighter rim is the penumbra, where part of the star is hidden. Both are cones tangent to the star and the occluder.

The trick is to place the target in a flat map of the shadow. Measure the target center along the star-to-occluder axis (`t`) and across it (`s`). Each cone wall becomes a straight line in that map, and a signed distance to the line says inside or outside.

A surface sampler would miss a thin crossing and waste time. Two cone tests settle a case in constant time.

## Why It Works

1. Put the axis from the star through the occluder. The axis unit vector is `(Moon - Star) / d` with `d` the center distance.
2. The penumbra wall tilts by `sinAlpha = (R + r) / d`. It touches the occluder at `(t, s) = (-r sinAlpha, r cosAlpha)`, which sits on the lit side of the occluder.
3. The umbra wall tilts by `sinBeta = (R - r) / d`, a signed value. It touches the occluder at `(r sinBeta, r cosBeta)`.
4. The signed distance to a wall is linear in `t` and `s`: `r + t sinAlpha - s cosAlpha` for the penumbra, `r - t sinBeta - s cosBeta` for the umbra. The normal has length 1, so the value is a true distance.
5. A target is fully inside a cone when its center is inside and the signed distance is at least its radius `q`. It touches the cone when the center is within `q` of the side line.
6. The side line is a segment when the umbra narrows to an apex at `t = r / sinBeta`. It is a ray when the umbra widens or stays a cylinder.
7. The front guard matters. A point between the star and the occluder is lit, so the cone test only applies behind the wall touch point, or behind the occluder center when the point is below the touch radius.
8. Verdicts follow the stated priority: entire total, part total, entire partial, part partial, none.

| term | meaning |
|---|---|
| `d` | distance between the star and the occluder centers |
| `t` | target center position along the axis, from the occluder |
| `s` | target center distance from the axis |
| `sinAlpha`, `cosAlpha` | penumbra tilt and its cosine |
| `sinBeta`, `cosBeta` | umbra tilt and its cosine |
| `penumbraTouchT`, `penumbraTouchS` | penumbra wall touch point on the occluder |
| `umbraTouchT`, `umbraTouchS` | umbra wall touch point on the occluder |
| `penumbraSigned`, `umbraSigned` | signed distance from the target center to each wall |

For the first sample case the centers give `d ≈ 157800.8`, `t ≈ 316.2`, and `s ≈ 2.0`. The penumbra tilt is `sinAlpha ≈ 0.004449`, so the penumbra wall sits at `s ≈ 3.4068` and the target center is inside it. The umbra wall sits at `s ≈ 0.6013`, so the target center is `1.4027` outside the umbra. That gap is below the target radius `7`, so the target crosses into the core. The verdict is `Part total solar eclipse`.

The second sample case gives `us ≈ 30.73` against a radius of `1`, so the whole target sits in the umbra. The verdict is `Entire total solar eclipse`.

## Code

**Input and buffers.** Reads the whole stream once and parses signed integers by hand.

```nim
{.push checks: off.}
{.passC: "-O3".}

import math

const flushBlockBytes = 1 shl 17
const boundaryTolerance = 1e-6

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
```

The minus branch recognizes the `-1` sentinel.
Verdicts collect in one buffer and flush in 128 KiB blocks.
Coordinates are parsed as integers and converted to doubles later.

**Space vectors.** Small helpers keep the axis algebra short.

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
```

Only the axis vector, its length, and the target offset are needed.
The dot product serves both length and projection.
Every helper returns a value and mutates nothing.

**Meridian distances and the front guard.** Closest-point routines for the cone side lines.

```nim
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

proc frontClear(axialPosition, sidewaysDistance,
                touchT, touchS: float): bool =
  if sidewaysDistance >= touchS:
    return axialPosition >= touchT - boundaryTolerance
  return axialPosition >= -boundaryTolerance
```

The segment routine clamps the projection at both ends.
The ray routine clamps at the touch point only.
The guard rejects the lit front of the occluder.

**Cone classification.** The two tangent cones decide all five verdicts.

```nim
proc classifyEclipse(starCenter: SpacePoint, starRadius: float,
                     moonCenter: SpacePoint, moonRadius: float,
                     planetCenter: SpacePoint, planetRadius: float): string =
  let axisVector = subtractPoints(moonCenter, starCenter)
  let centerDistance = vectorLength(axisVector)
  let axisUnit = scaleVector(axisVector, 1.0 / centerDistance)
  let moonToPlanet = subtractPoints(planetCenter, moonCenter)
  let axialPosition = dotProduct(moonToPlanet, axisUnit)
  let sidewaysDistance = vectorLength(
    subtractPoints(moonToPlanet, scaleVector(axisUnit, axialPosition)))

  let penumbraSum = starRadius + moonRadius
  let penumbraSin = penumbraSum / centerDistance
  let penumbraCos = sqrt(centerDistance * centerDistance -
                         penumbraSum * penumbraSum) / centerDistance
  let penumbraTouchT = -moonRadius * penumbraSin
  let penumbraTouchS = moonRadius * penumbraCos
  let penumbraSigned = moonRadius + axialPosition * penumbraSin -
                       sidewaysDistance * penumbraCos

  let umbraGap = starRadius - moonRadius
  let umbraSin = umbraGap / centerDistance
  let umbraCos = sqrt(centerDistance * centerDistance -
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

The touch points come from the tangent lines, not from the equator.
The front guard removes false hits between the star and the occluder.
A total verdict is tested before a partial one.

**Driver.** Twelve integers per case, one verdict line per case.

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
  let starCenter: SpacePoint =
    (xPos: float(firstValue), yPos: float(secondValue), zPos: float(thirdValue))
  let moonCenter: SpacePoint =
    (xPos: float(fifthValue), yPos: float(sixthValue), zPos: float(seventhValue))
  let planetCenter: SpacePoint =
    (xPos: float(ninthValue), yPos: float(tenthValue), zPos: float(eleventhValue))
  let verdict = classifyEclipse(starCenter, float(fourthValue),
                                moonCenter, float(eighthValue),
                                planetCenter, float(twelfthValue))
  appendOutput(verdict)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The loop stops at the sentinel.
The output buffer flushes only when it fills.
The final flush writes the last block.

## Complexity

Each case uses a constant number of arithmetic steps. No loop depends on the number of bodies.

| phase | time | space |
|---|---|---|
| input read | one pass over the whole stream | one input string |
| per case | fixed arithmetic and a few square roots | fixed-size numbers |
| output | one buffered write per 128 KiB | one block buffer |

| measure | Big O |
|---|---|
| time | O(1) per case, O(n) total |
| space | O(n) for the input and output buffers |

A surface sampler would spend many steps per case and still miss a thin crossing.
