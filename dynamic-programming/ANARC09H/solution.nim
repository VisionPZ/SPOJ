{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import algorithm

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value

var outputBuffer = ""

proc flushIfFull() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc compareInts(left, right: int): int =
  if left < right: -1
  elif left > right: 1
  else: 0

var coordinateX = newSeq[int](0)
var coordinateY = newSeq[int](0)
var groupSizes = newSeq[int](0)
var prefixSum = newSeq[int](0)
var currentLayer = newSeq[int](0)
var nextLayer = newSeq[int](0)

proc collectGroupSizes(sortedCoordinates: seq[int]) =
  groupSizes.setLen 0
  var index = 0
  while index < sortedCoordinates.len:
    var endIndex = index
    while endIndex < sortedCoordinates.len and
        sortedCoordinates[endIndex] == sortedCoordinates[index]:
      inc endIndex
    groupSizes.add endIndex - index
    index = endIndex

proc solveRange(lowPosition, highPosition, lowPrevious, highPrevious,
    partCount, cityCount: int) =
  if lowPosition > highPosition:
    return
  let middlePosition = (lowPosition + highPosition) div 2
  var bestPrevious = lowPrevious
  var bestCost = high(int)
  let lastPrevious = min(highPrevious, middlePosition)
  for previous in lowPrevious..lastPrevious:
    let partCities = prefixSum[middlePosition] - prefixSum[previous]
    let cost = currentLayer[previous] + abs(partCount * partCities - cityCount)
    if cost < bestCost:
      bestCost = cost
      bestPrevious = previous
  nextLayer[middlePosition] = bestCost
  solveRange(lowPosition, middlePosition - 1, lowPrevious, bestPrevious,
      partCount, cityCount)
  solveRange(middlePosition + 1, highPosition, bestPrevious, highPrevious,
      partCount, cityCount)

proc minimumCost(partCount, cityCount: int): int =
  let groupTotal = groupSizes.len
  prefixSum.setLen(groupTotal + 1)
  prefixSum[0] = 0
  for index in 0..<groupTotal:
    prefixSum[index + 1] = prefixSum[index] + groupSizes[index]
  currentLayer.setLen(groupTotal + 1)
  for position in 0..groupTotal:
    currentLayer[position] = abs(partCount * prefixSum[position] - cityCount)
  nextLayer.setLen(groupTotal + 1)
  for parts in 2..partCount:
    solveRange(0, groupTotal, 0, groupTotal, partCount, cityCount)
    let savedLayer = currentLayer
    currentLayer = nextLayer
    nextLayer = savedLayer
  currentLayer[groupTotal]

proc greatestCommonDivisor(firstValue, secondValue: int): int =
  var leftValue = firstValue
  var rightValue = secondValue
  while rightValue != 0:
    let remainder = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainder
  leftValue

var caseIndex = 0
while true:
  let cityCount = nextInt()
  let sonCount = nextInt()
  if cityCount == 0 and sonCount == 0:
    break
  inc caseIndex
  coordinateX.setLen cityCount
  coordinateY.setLen cityCount
  for index in 0..<cityCount:
    coordinateX[index] = nextInt()
    coordinateY[index] = nextInt()
  sort(coordinateX, compareInts)
  sort(coordinateY, compareInts)
  collectGroupSizes(coordinateX)
  let horizontalCost = minimumCost(sonCount, cityCount)
  collectGroupSizes(coordinateY)
  let verticalCost = minimumCost(sonCount, cityCount)
  let bestCost = min(horizontalCost, verticalCost)
  let denominator = sonCount * sonCount
  let divisor = greatestCommonDivisor(bestCost, denominator)
  outputBuffer.add $(caseIndex)
  outputBuffer.add ". "
  outputBuffer.add $(bestCost div divisor)
  outputBuffer.add '/'
  outputBuffer.add $(denominator div divisor)
  outputBuffer.add '\n'
  flushIfFull()

stdout.write outputBuffer
outputBuffer.setLen 0
