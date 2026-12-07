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

proc frontClear(axialPosition, sidewaysDistance,
                touchT, touchS: float): bool =
  if sidewaysDistance >= touchS:
    return axialPosition >= touchT - boundaryTolerance
  return axialPosition >= -boundaryTolerance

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
