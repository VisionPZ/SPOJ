{.push checks: off.}
{.passC: "-O3".}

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
