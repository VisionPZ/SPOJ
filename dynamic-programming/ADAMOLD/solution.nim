{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const infiniteCost = int64(1) shl 62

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

var bloomCount = 0
var separatorCount = 0
var bloomValues: seq[int64]
var costRowStart: seq[int]
var segmentCosts: seq[int64]
var previousCosts: seq[int64]
var currentCosts: seq[int64]

proc readInput() =
  bloomCount = nextInt(inputData, scanPos)
  separatorCount = nextInt(inputData, scanPos)
  bloomValues = newSeq[int64](bloomCount)
  for valueIndex in 0 .. bloomCount - 1:
    bloomValues[valueIndex] = int64(nextInt(inputData, scanPos))

proc countChanges(): int =
  var changeCount = 0
  for valueIndex in 1 .. bloomCount - 1:
    if bloomValues[valueIndex] != bloomValues[valueIndex - 1]:
      changeCount += 1
  return changeCount

proc buildSegmentCosts() =
  costRowStart = newSeq[int](bloomCount + 1)
  for rightIndex in 1 .. bloomCount:
    costRowStart[rightIndex] = costRowStart[rightIndex - 1] + rightIndex - 1
  segmentCosts = newSeq[int64](costRowStart[bloomCount] + bloomCount)
  for rightIndex in 1 .. bloomCount:
    let rightValue = bloomValues[rightIndex - 1]
    let rowStart = costRowStart[rightIndex]
    let previousRowStart = costRowStart[rightIndex - 1]
    var addedCost: int64 = 0
    for leftIndex in countdown(rightIndex - 1, 0):
      addedCost = addedCost + (bloomValues[leftIndex] xor rightValue)
      segmentCosts[rowStart + leftIndex] =
        segmentCosts[previousRowStart + leftIndex] + addedCost

proc segmentCost(leftIndex: int, rightIndex: int): int64 =
  return segmentCosts[costRowStart[rightIndex] + leftIndex]

proc fillRow(rightLow: int, rightHigh: int, optLow: int, optHigh: int) =
  if rightLow > rightHigh:
    return
  let middleIndex = (rightLow + rightHigh) div 2
  var bestCost = infiniteCost
  var bestSplit = optLow
  var upperSplit = optHigh
  if upperSplit > middleIndex - 1:
    upperSplit = middleIndex - 1
  var splitIndex = optLow
  while splitIndex <= upperSplit:
    let candidateCost = previousCosts[splitIndex] + segmentCost(splitIndex, middleIndex)
    if candidateCost < bestCost:
      bestCost = candidateCost
      bestSplit = splitIndex
    splitIndex += 1
  currentCosts[middleIndex] = bestCost
  fillRow(rightLow, middleIndex - 1, optLow, bestSplit)
  fillRow(middleIndex + 1, rightHigh, bestSplit, optHigh)

proc reportAnswer(answer: int64) =
  appendOutput($answer)
  outputBuffer.add '\n'
  stdout.write outputBuffer
  outputBuffer.setLen 0

proc solve() =
  readInput()
  if separatorCount >= countChanges():
    reportAnswer(0)
    return
  buildSegmentCosts()
  previousCosts = newSeq[int64](bloomCount + 1)
  currentCosts = newSeq[int64](bloomCount + 1)
  for rightIndex in 1 .. bloomCount:
    previousCosts[rightIndex] = segmentCost(0, rightIndex)
  var segmentIndex = 2
  while segmentIndex <= separatorCount + 1 and previousCosts[bloomCount] > 0:
    fillRow(segmentIndex, bloomCount, segmentIndex - 1, bloomCount - 1)
    for rightIndex in 0 .. bloomCount:
      let carriedCost = currentCosts[rightIndex]
      currentCosts[rightIndex] = previousCosts[rightIndex]
      previousCosts[rightIndex] = carriedCost
    segmentIndex += 1
  reportAnswer(previousCosts[bloomCount])

solve()
