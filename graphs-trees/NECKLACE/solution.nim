{.push checks: off.}
{.passC: "-O3".}

import math

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const distanceScale = 1000000
const slackUnits = 4
const radiusCeiling = 9999 * distanceScale

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value

proc nextCoordinate(inputData: string, scanPos: var int): float =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9') and
      inputData[scanPos] != '-' and inputData[scanPos] != '.':
    scanPos += 1
  var signValue = 1.0
  if scanPos < inputData.len and inputData[scanPos] == '-':
    signValue = -1.0
    scanPos += 1
  var wholePart = 0.0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    wholePart = wholePart * 10.0 + float(int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  if scanPos < inputData.len and inputData[scanPos] == '.':
    scanPos += 1
    var fractionScale = 0.1
    while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
      wholePart += float(int(inputData[scanPos]) - firstDigitValue) * fractionScale
      fractionScale = fractionScale / 10.0
      scanPos += 1
  return signValue * wholePart

proc appendMicro(microValue: int, outputBuffer: var string) =
  outputBuffer.add $(microValue div distanceScale)
  outputBuffer.add '.'
  var fractionValue = microValue mod distanceScale
  var fractionDigits: array[6, char]
  for digitIndex in countdown(5, 0):
    fractionDigits[digitIndex] = char(firstDigitValue + fractionValue mod 10)
    fractionValue = fractionValue div 10
  for digitIndex in 0 .. 5:
    outputBuffer.add fractionDigits[digitIndex]

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var pointX: seq[float]
var pointY: seq[float]
var scaledDistance: seq[seq[int]]
var edgeFrom: seq[int]
var edgeTo: seq[int]
var edgeWeight: seq[int]
var nodeDist: seq[int]

var outputBuffer = ""
var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let pointCount = nextInt(inputData, scanPos)
  pointX.setLen(pointCount)
  pointY.setLen(pointCount)
  for pointIndex in 0 ..< pointCount:
    pointX[pointIndex] = nextCoordinate(inputData, scanPos)
    pointY[pointIndex] = nextCoordinate(inputData, scanPos)
  scaledDistance.setLen(pointCount)
  for rowIndex in 0 ..< pointCount:
    scaledDistance[rowIndex].setLen(pointCount)
  for rowIndex in 0 ..< pointCount:
    for columnIndex in 0 ..< pointCount:
      let deltaX = pointX[rowIndex] - pointX[columnIndex]
      let deltaY = pointY[rowIndex] - pointY[columnIndex]
      let rawDistance = int(sqrt(deltaX * deltaX + deltaY * deltaY) *
          float(distanceScale) + 0.5)
      scaledDistance[rowIndex][columnIndex] = 2 * ((rawDistance + 1) div 2)
  edgeFrom.setLen(0)
  edgeTo.setLen(0)
  edgeWeight.setLen(0)
  for pointIndex in 0 ..< pointCount:
    let nextIndex = (pointIndex + 1) mod pointCount
    let lowerBound = scaledDistance[pointIndex][nextIndex] - slackUnits
    edgeFrom.add pointIndex
    edgeTo.add pointCount + nextIndex
    edgeWeight.add -lowerBound
    edgeFrom.add nextIndex
    edgeTo.add pointCount + pointIndex
    edgeWeight.add -lowerBound
  for leftIndex in 0 ..< pointCount:
    for rightIndex in leftIndex + 2 ..< pointCount:
      if leftIndex == 0 and rightIndex == pointCount - 1:
        continue
      let upperBound = scaledDistance[leftIndex][rightIndex] + slackUnits
      edgeFrom.add pointCount + rightIndex
      edgeTo.add leftIndex
      edgeWeight.add upperBound
      edgeFrom.add pointCount + leftIndex
      edgeTo.add rightIndex
      edgeWeight.add upperBound
  for pointIndex in 0 ..< pointCount:
    edgeFrom.add pointIndex
    edgeTo.add pointCount + pointIndex
    edgeWeight.add 0
    edgeFrom.add pointCount + pointIndex
    edgeTo.add pointIndex
    edgeWeight.add 2 * radiusCeiling
  let nodeCount = 2 * pointCount + 1
  nodeDist.setLen(nodeCount)
  for nodeIndex in 0 ..< nodeCount:
    nodeDist[nodeIndex] = 0
  var passIndex = 0
  while passIndex < nodeCount:
    var changed = false
    for edgeIndex in 0 ..< edgeFrom.len:
      let candidateDist = nodeDist[edgeFrom[edgeIndex]] + edgeWeight[edgeIndex]
      if candidateDist < nodeDist[edgeTo[edgeIndex]]:
        nodeDist[edgeTo[edgeIndex]] = candidateDist
        changed = true
    if not changed:
      break
    passIndex += 1
  for pointIndex in 0 ..< pointCount:
    let microRadius = (nodeDist[pointIndex] - nodeDist[pointCount + pointIndex]) div 2
    appendMicro(microRadius, outputBuffer)
    outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
outputBuffer.setLen 0
