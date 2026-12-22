{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import algorithm

const firstDigitValue = 48
const coordinateOffset = 1000
const coordinateSpan = 2048
const edgeSpan = 1024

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

var outputBuffer = ""

while true:
  let vertexCount = nextInt()
  if vertexCount < 3:
    break
  let triangleCount = vertexCount - 2

  var rawPoints = newSeq[int](triangleCount * 3)
  var pointCursor = 0
  for _ in 0..<triangleCount:
    for _ in 0..2:
      let coordX = nextInt()
      let coordY = nextInt()
      rawPoints[pointCursor] = packPoint(coordX, coordY)
      inc pointCursor

  var uniquePoints = newSeq[int](rawPoints.len)
  for i in 0..<rawPoints.len:
    uniquePoints[i] = rawPoints[i]
  sort(uniquePoints, cmp[int])
  var uniqueCount = 0
  for i in 0..<uniquePoints.len:
    if i == 0 or uniquePoints[i] != uniquePoints[i - 1]:
      uniquePoints[uniqueCount] = uniquePoints[i]
      inc uniqueCount
  uniquePoints.setLen(uniqueCount)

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

  var firstNeighbor = newSeq[int](uniqueCount)
  var secondNeighbor = newSeq[int](uniqueCount)
  for i in 0..<uniqueCount:
    firstNeighbor[i] = -1
    secondNeighbor[i] = -1
  var runStart = 0
  while runStart < edgeKeys.len:
    var runEnd = runStart
    while runEnd < edgeKeys.len and edgeKeys[runEnd] == edgeKeys[runStart]:
      inc runEnd
    if runEnd - runStart == 1:
      let lowVertex = edgeKeys[runStart] div edgeSpan
      let highVertex = edgeKeys[runStart] mod edgeSpan
      if firstNeighbor[lowVertex] == -1:
        firstNeighbor[lowVertex] = highVertex
      else:
        secondNeighbor[lowVertex] = highVertex
      if firstNeighbor[highVertex] == -1:
        firstNeighbor[highVertex] = lowVertex
      else:
        secondNeighbor[highVertex] = lowVertex
    runStart = runEnd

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

  var startIndex = 0
  for step in 1..<uniqueCount:
    let candidate = polygonOrder[step]
    let best = polygonOrder[startIndex]
    let candidatePacked = uniquePoints[candidate]
    let bestPacked = uniquePoints[best]
    if pointX(candidatePacked) < pointX(bestPacked) or
       (pointX(candidatePacked) == pointX(bestPacked) and
        pointY(candidatePacked) < pointY(bestPacked)):
      startIndex = step

  for offset in 0..<uniqueCount:
    let vertexPacked = uniquePoints[polygonOrder[(startIndex + offset) mod uniqueCount]]
    if offset > 0:
      outputBuffer.add ' '
    outputBuffer.add $pointX(vertexPacked)
    outputBuffer.add ' '
    outputBuffer.add $pointY(vertexPacked)
  outputBuffer.add '\n'

stdout.write outputBuffer
