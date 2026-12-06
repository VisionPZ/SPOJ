import strutils

{.passC: "-O3".}
{.push checks: off.}

const flushBlockBytes = 1 shl 17
const missingValue = -1e100
const radixBits = 16
const radixSize = 1 shl radixBits
const radixMask = radixSize - 1

type DayRate = object
  moneRate: float
  luckRate: float
  shareRate: float

var inputData = ""
var inputChunk = newString(1 shl 20)
while true:
  let bytesRead = stdin.readBuffer(addr inputChunk[0], inputChunk.len)
  if bytesRead <= 0:
    break
  let oldLength = inputData.len
  inputData.setLen(oldLength + bytesRead)
  copyMem(addr inputData[oldLength], addr inputChunk[0], bytesRead)

var scanPos = 0

proc nextInt(data: string, pos: var int): int {.inline.} =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextReal(data: string, pos: var int): float {.inline.} =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-' and data[pos] != '.':
    pos += 1
  var sign = 1.0
  if data[pos] == '-':
    sign = -1.0
    pos += 1
  var value = 0.0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10.0 + float(int(data[pos]) - 48)
    pos += 1
  if pos < data.len and data[pos] == '.':
    pos += 1
    var scale = 0.1
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      value += float(int(data[pos]) - 48) * scale
      scale *= 0.1
      pos += 1
  if pos < data.len and (data[pos] == 'e' or data[pos] == 'E'):
    pos += 1
    var exponentSign = 1
    if data[pos] == '-':
      exponentSign = -1
      pos += 1
    elif data[pos] == '+':
      pos += 1
    var exponent = 0
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      exponent = exponent * 10 + int(data[pos]) - 48
      pos += 1
    var factor = 1.0
    for step in 1 .. exponent:
      factor *= 10.0
    if exponentSign < 0:
      value = value / factor
    else:
      value = value * factor
  return sign * value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var radixSource: seq[uint64] = @[]
var radixTarget: seq[uint64] = @[]
var bucketCounts = newSeq[int](radixSize)

proc sortCoordinates(values: var seq[float]) =
  let count = values.len
  if radixSource.len < count:
    radixSource.setLen(count)
    radixTarget.setLen(count)
  for i in 0 ..< count:
    radixSource[i] = cast[uint64](values[i])
  var source = radixSource
  var target = radixTarget
  var shift = 0
  while shift < 64:
    for i in 0 ..< radixSize:
      bucketCounts[i] = 0
    for i in 0 ..< count:
      bucketCounts[int((source[i] shr uint64(shift)) and uint64(radixMask))] += 1
    var total = 0
    for i in 0 ..< radixSize:
      let oldCount = bucketCounts[i]
      bucketCounts[i] = total
      total += oldCount
    for i in 0 ..< count:
      let bucket = int((source[i] shr uint64(shift)) and uint64(radixMask))
      target[bucketCounts[bucket]] = source[i]
      bucketCounts[bucket] += 1
    swap(source, target)
    shift += radixBits
  for i in 0 ..< count:
    values[i] = cast[float](source[i])

type HullLine = object
  slope: float
  intercept: float

proc insertHullLine(tree: var seq[HullLine], coordinates: seq[float],
                    incomingLine: HullLine) =
  var newLine = incomingLine
  var nodeIndex = 1
  var leftIndex = 0
  var rightIndex = coordinates.len - 1
  while true:
    let middleIndex = (leftIndex + rightIndex) div 2
    let middleValue = coordinates[middleIndex]
    if newLine.slope * middleValue + newLine.intercept >
       tree[nodeIndex].slope * middleValue + tree[nodeIndex].intercept:
      swap tree[nodeIndex], newLine
    if leftIndex == rightIndex:
      return
    if newLine.slope == tree[nodeIndex].slope:
      return
    if newLine.slope > tree[nodeIndex].slope:
      nodeIndex = nodeIndex * 2 + 1
      leftIndex = middleIndex + 1
    else:
      nodeIndex = nodeIndex * 2
      rightIndex = middleIndex

proc queryHull(tree: seq[HullLine], coordinates: seq[float],
               targetCoordinate: float, targetIndex: int): float =
  var bestValue = 0.0
  var nodeIndex = 1
  var leftIndex = 0
  var rightIndex = coordinates.len - 1
  while true:
    let value = tree[nodeIndex].slope * targetCoordinate + tree[nodeIndex].intercept
    if value > bestValue:
      bestValue = value
    if leftIndex == rightIndex:
      return bestValue
    let middleIndex = (leftIndex + rightIndex) div 2
    if targetIndex <= middleIndex:
      nodeIndex = nodeIndex * 2
      rightIndex = middleIndex
    else:
      nodeIndex = nodeIndex * 2 + 1
      leftIndex = middleIndex + 1

proc findCoordinate(coordinates: seq[float], target: float): int =
  var lowIndex = 0
  var highIndex = coordinates.len - 1
  while lowIndex <= highIndex:
    let middleIndex = (lowIndex + highIndex) div 2
    if coordinates[middleIndex] == target:
      return middleIndex
    if coordinates[middleIndex] < target:
      lowIndex = middleIndex + 1
    else:
      highIndex = middleIndex - 1
  return 0

var dayRates: seq[DayRate] = @[]
var coordinates: seq[float] = @[]
var hullTree: seq[HullLine] = @[]

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let dayCount = nextInt(inputData, scanPos)
  let startingCapital = nextReal(inputData, scanPos)
  dayRates.setLen(dayCount)
  coordinates.setLen(dayCount)
  for dayIndex in 0 ..< dayCount:
    let moneRate = nextReal(inputData, scanPos)
    let luckRate = nextReal(inputData, scanPos)
    let shareRate = nextReal(inputData, scanPos)
    dayRates[dayIndex] = DayRate(moneRate: moneRate, luckRate: luckRate, shareRate: shareRate)
    if luckRate > 0.0:
      coordinates[dayIndex] = moneRate / luckRate
    else:
      coordinates[dayIndex] = 1e100
  sortCoordinates(coordinates)
  var uniqueCount = 0
  for i in 0 ..< dayCount:
    if uniqueCount == 0 or coordinates[i] != coordinates[uniqueCount - 1]:
      coordinates[uniqueCount] = coordinates[i]
      uniqueCount += 1
  coordinates.setLen(uniqueCount)
  let treeSize = uniqueCount * 4 + 4
  if hullTree.len < treeSize:
    hullTree.setLen(treeSize)
  for nodeIndex in 0 ..< treeSize:
    hullTree[nodeIndex] = HullLine(slope: 0.0, intercept: 0.0)
  var bestCapital = startingCapital
  var highestSlope = missingValue
  for dayIndex in 0 ..< dayCount:
    let moneRate = dayRates[dayIndex].moneRate
    let luckRate = dayRates[dayIndex].luckRate
    let shareRate = dayRates[dayIndex].shareRate
    var candidateCapital = bestCapital
    if luckRate > 0.0:
      let targetCoordinate = moneRate / luckRate
      let coordinateIndex = findCoordinate(coordinates, targetCoordinate)
      let hullValue = queryHull(hullTree, coordinates, targetCoordinate, coordinateIndex)
      let soldCapital = hullValue * luckRate
      if soldCapital > candidateCapital:
        candidateCapital = soldCapital
    elif moneRate > 0.0:
      let soldCapital = highestSlope * moneRate
      if soldCapital > candidateCapital:
        candidateCapital = soldCapital
    bestCapital = candidateCapital
    let exchangeValue = moneRate * shareRate + luckRate
    if exchangeValue > 0.0 and bestCapital > 0.0:
      let newSlope = bestCapital * shareRate / exchangeValue
      let newIntercept = bestCapital / exchangeValue
      let newLine = HullLine(slope: newSlope, intercept: newIntercept)
      insertHullLine(hullTree, coordinates, newLine)
      if newSlope > highestSlope:
        highestSlope = newSlope
  appendOutput(formatFloat(bestCapital, ffDecimal, 3))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0

{.pop.}
