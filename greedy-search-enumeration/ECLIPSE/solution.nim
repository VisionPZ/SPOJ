{.push checks: off.}
{.passC: "-O3".}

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
outputBuffer.setLen 0
