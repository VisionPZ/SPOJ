{.push checks: off.}
{.passC: "-O3".}

import strutils
import math

const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const maxSegments = 14
const maxEndpoints = 28
const unreachable = 1e30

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc isRealCharacter(character: char): bool =
  return (character >= '0' and character <= '9') or character == '-' or
    character == '+' or character == '.' or character == 'e' or character == 'E'

proc nextReal(data: string, pos: var int): float64 =
  while pos < data.len and not isRealCharacter(data[pos]):
    pos += 1
  var token = ""
  while pos < data.len and isRealCharacter(data[pos]):
    token.add data[pos]
    pos += 1
  return parseFloat(token)

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var endpointDistance: array[maxEndpoints * maxEndpoints, float64]
var bestCost: seq[float64]

var caseNumber = 0
while true:
  let segmentCount = nextInt(inputData, scanPos)
  if segmentCount == 0:
    break
  caseNumber += 1
  let endpointCount = segmentCount * 2
  var endpointX: array[maxEndpoints, float64]
  var endpointY: array[maxEndpoints, float64]
  for segmentIndex in 0 .. segmentCount - 1:
    endpointX[segmentIndex * 2] = nextReal(inputData, scanPos)
    endpointY[segmentIndex * 2] = nextReal(inputData, scanPos)
    endpointX[segmentIndex * 2 + 1] = nextReal(inputData, scanPos)
    endpointY[segmentIndex * 2 + 1] = nextReal(inputData, scanPos)
  for firstEndpoint in 0 .. endpointCount - 1:
    for secondEndpoint in 0 .. endpointCount - 1:
      let deltaX = endpointX[firstEndpoint] - endpointX[secondEndpoint]
      let deltaY = endpointY[firstEndpoint] - endpointY[secondEndpoint]
      endpointDistance[firstEndpoint * maxEndpoints + secondEndpoint] =
        sqrt(deltaX * deltaX + deltaY * deltaY)
  var originalLength = 0.0
  for segmentIndex in 0 .. segmentCount - 1:
    originalLength += endpointDistance[(segmentIndex * 2) * maxEndpoints +
                                       segmentIndex * 2 + 1]
  let maskCount = 1 shl segmentCount
  let stateCount = maskCount * endpointCount * 2
  bestCost.setLen(stateCount)
  for stateIndex in 0 .. stateCount - 1:
    bestCost[stateIndex] = unreachable
  for segmentIndex in 0 .. segmentCount - 1:
    let stateBase = ((1 shl segmentIndex) * endpointCount + segmentIndex) * 2
    bestCost[stateBase] = 0.0
    bestCost[stateBase + 1] = 0.0
  let fullMask = maskCount - 1
  for usedMask in 1 .. fullMask:
    for lastSegment in 0 .. segmentCount - 1:
      let lastBit = 1 shl lastSegment
      if (usedMask and lastBit) == 0:
        continue
      for freeEnd in 0 .. 1:
        let currentCost = bestCost[(usedMask * endpointCount + lastSegment) * 2 + freeEnd]
        if currentCost >= unreachable:
          continue
        let freeEndpoint = lastSegment * 2 + freeEnd
        let distanceBase = freeEndpoint * maxEndpoints
        for nextSegment in 0 .. segmentCount - 1:
          let nextBit = 1 shl nextSegment
          if (usedMask and nextBit) != 0:
            continue
          let nextBase = ((usedMask or nextBit) * endpointCount + nextSegment) * 2
          let nearCost = currentCost + endpointDistance[distanceBase + nextSegment * 2]
          if nearCost < bestCost[nextBase + 1]:
            bestCost[nextBase + 1] = nearCost
          let farCost = currentCost + endpointDistance[distanceBase + nextSegment * 2 + 1]
          if farCost < bestCost[nextBase]:
            bestCost[nextBase] = farCost
  var shortestConnection = unreachable
  for lastSegment in 0 .. segmentCount - 1:
    for freeEnd in 0 .. 1:
      let finishedCost = bestCost[(fullMask * endpointCount + lastSegment) * 2 + freeEnd]
      if finishedCost < shortestConnection:
        shortestConnection = finishedCost
  let answer = originalLength + shortestConnection
  appendOutput("Case " & $caseNumber & ": " & formatFloat(answer, ffDecimal, 5))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
