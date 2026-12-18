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
