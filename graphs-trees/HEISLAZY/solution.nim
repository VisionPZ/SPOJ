{.push checks: off.}
{.passC: "-O3".}

import math

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxCatapultCount = 100
const maxNodeCount = maxCatapultCount + 2
const squareSafeCoord = 2000000000'i64
const squareSafeStrength = 3000000000'i64
const infiniteDist = 1.0e300

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc hasNextInt(data: string, pos: var int): bool =
  while pos < data.len:
    let ch = data[pos]
    if (ch >= '0' and ch <= '9') or ch == '-' or ch == '+':
      return true
    pos += 1
  return false

proc nextInt64(data: string, pos: var int): int64 =
  while pos < data.len:
    let ch = data[pos]
    if (ch >= '0' and ch <= '9') or ch == '-' or ch == '+':
      break
    pos += 1
  var isNegative = false
  if pos < data.len:
    if data[pos] == '-':
      isNegative = true
      pos += 1
    elif data[pos] == '+':
      pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10'i64 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  if isNegative:
    return -value
  return value

var outputBuffer = ""

proc appendDistance(distance: float64) =
  let roundedCents = int64(floor(distance * 100.0 + 0.5))
  let wholePart = roundedCents div 100'i64
  let fracPart = roundedCents mod 100'i64
  outputBuffer.add $wholePart
  outputBuffer.add '.'
  if fracPart < 10'i64:
    outputBuffer.add '0'
  outputBuffer.add $fracPart
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc edgeWalkDist(fromX, fromY, toX, toY, strength: int64): float64 =
  let deltaX = fromX - toX
  let deltaY = fromY - toY
  let absDeltaX = if deltaX < 0'i64: -deltaX else: deltaX
  let absDeltaY = if deltaY < 0'i64: -deltaY else: deltaY
  let withinSquareBound = absDeltaX <= squareSafeCoord and absDeltaY <= squareSafeCoord
  var distSq: int64 = 0'i64
  var directDist: float64
  if withinSquareBound:
    distSq = absDeltaX * absDeltaX + absDeltaY * absDeltaY
    directDist = sqrt(float64(distSq))
  else:
    directDist = hypot(float64(absDeltaX), float64(absDeltaY))
  if strength <= 0'i64:
    return directDist
  var jumpDist: float64
  if withinSquareBound and strength <= squareSafeStrength:
    let strengthSq = strength * strength
    let diffSq = if distSq >= strengthSq: distSq - strengthSq else: strengthSq - distSq
    jumpDist = float64(diffSq) / (directDist + float64(strength))
  else:
    jumpDist = abs(directDist - float64(strength))
  if jumpDist < directDist:
    return jumpDist
  return directDist

var nodeX: array[maxNodeCount, int64]
var nodeY: array[maxNodeCount, int64]
var nodeStrength: array[maxNodeCount, int64]
var minDist: array[maxNodeCount, float64]
var visited: array[maxNodeCount, bool]

proc shortestWalkDist(catapultCount: int): float64 =
  let targetIndex = catapultCount + 1
  minDist[0] = 0.0
  visited[0] = true
  for idx in 1..targetIndex:
    minDist[idx] = edgeWalkDist(nodeX[0], nodeY[0], nodeX[idx], nodeY[idx], 0'i64)
    visited[idx] = false
  for step in 1..targetIndex:
    var bestNode = -1
    var bestDist = infiniteDist
    for idx in 1..targetIndex:
      if not visited[idx] and minDist[idx] < bestDist:
        bestDist = minDist[idx]
        bestNode = idx
    if bestNode == -1 or bestNode == targetIndex:
      return bestDist
    visited[bestNode] = true
    let curX = nodeX[bestNode]
    let curY = nodeY[bestNode]
    let curStrength = nodeStrength[bestNode]
    for nextNode in 1..targetIndex:
      if not visited[nextNode]:
        let stepDist = edgeWalkDist(curX, curY, nodeX[nextNode], nodeY[nextNode], curStrength)
        let candDist = bestDist + stepDist
        if candDist < minDist[nextNode]:
          minDist[nextNode] = candDist
  return minDist[targetIndex]

while hasNextInt(inputData, scanPos):
  let catapultCount = int(nextInt64(inputData, scanPos))
  if catapultCount < 0:
    break
  nodeX[0] = nextInt64(inputData, scanPos)
  nodeY[0] = nextInt64(inputData, scanPos)
  nodeStrength[0] = 0'i64
  let targetIndex = catapultCount + 1
  nodeX[targetIndex] = nextInt64(inputData, scanPos)
  nodeY[targetIndex] = nextInt64(inputData, scanPos)
  nodeStrength[targetIndex] = 0'i64
  for idx in 1..catapultCount:
    nodeX[idx] = nextInt64(inputData, scanPos)
    nodeY[idx] = nextInt64(inputData, scanPos)
    nodeStrength[idx] = nextInt64(inputData, scanPos)
  appendDistance(shortestWalkDist(catapultCount))

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
