{.push checks: off.}
{.passC: "-O3".}

import algorithm

const flushBlockBytes = 1 shl 17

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

let operationCount = nextInt(inputData, scanPos)
var operationCode = newSeq[int](operationCount)
var firstArgument = newSeq[int](operationCount)
var secondArgument = newSeq[int](operationCount)
var insertedKeys = newSeq[int](operationCount)
var insertedCount = 0

for operationIndex in 0 .. operationCount - 1:
  let code = nextInt(inputData, scanPos)
  operationCode[operationIndex] = code
  if code == 0:
    let insertedKey = nextInt(inputData, scanPos)
    let insertedWeight = nextInt(inputData, scanPos)
    firstArgument[operationIndex] = insertedKey
    secondArgument[operationIndex] = insertedWeight
    insertedKeys[insertedCount] = insertedKey
    insertedCount += 1
  elif code == 1:
    firstArgument[operationIndex] = nextInt(inputData, scanPos)
  else:
    firstArgument[operationIndex] = nextInt(inputData, scanPos)
    secondArgument[operationIndex] = nextInt(inputData, scanPos)

insertedKeys.setLen(insertedCount)
insertedKeys.sort(proc(firstKey, secondKey: int): int = cmp(firstKey, secondKey))
var uniqueCount = 0
for keyIndex in 0 .. insertedCount - 1:
  if uniqueCount == 0 or insertedKeys[uniqueCount - 1] != insertedKeys[keyIndex]:
    insertedKeys[uniqueCount] = insertedKeys[keyIndex]
    uniqueCount += 1
insertedKeys.setLen(uniqueCount)

proc keyPosition(targetKey: int): int =
  var lowIndex = 0
  var highIndex = uniqueCount - 1
  while lowIndex <= highIndex:
    let middleIndex = (lowIndex + highIndex) div 2
    if insertedKeys[middleIndex] == targetKey:
      return middleIndex
    elif insertedKeys[middleIndex] < targetKey:
      lowIndex = middleIndex + 1
    else:
      highIndex = middleIndex - 1
  return -1

var segmentSize = 1
while segmentSize < uniqueCount:
  segmentSize = segmentSize * 2

let treeSize = 2 * segmentSize
var maxWeight = newSeq[int](treeSize)
var bestPosition = newSeq[int](treeSize)
var prefixRecordCount = newSeq[int](treeSize)
var suffixRecordCount = newSeq[int](treeSize)
var pointWeight = newSeq[int](uniqueCount)

for treeIndex in 0 .. treeSize - 1:
  bestPosition[treeIndex] = -1

proc calcPrefix(nodeIndex, threshold: int): int =
  if maxWeight[nodeIndex] <= threshold:
    return 0
  var current = nodeIndex
  var recordCount = 0
  while current < segmentSize:
    let leftNode = current * 2
    if maxWeight[leftNode] <= threshold:
      current = leftNode + 1
    else:
      recordCount += prefixRecordCount[current] - prefixRecordCount[leftNode]
      current = leftNode
  return recordCount + 1

proc calcSuffix(nodeIndex, threshold: int): int =
  if maxWeight[nodeIndex] <= threshold:
    return 0
  var current = nodeIndex
  var recordCount = 0
  while current < segmentSize:
    let rightNode = current * 2 + 1
    if maxWeight[rightNode] <= threshold:
      current = rightNode - 1
    else:
      recordCount += suffixRecordCount[current] - suffixRecordCount[rightNode]
      current = rightNode
  return recordCount + 1

proc pullNode(nodeIndex: int) =
  let leftNode = nodeIndex * 2
  let rightNode = leftNode + 1
  if maxWeight[leftNode] >= maxWeight[rightNode]:
    maxWeight[nodeIndex] = maxWeight[leftNode]
    bestPosition[nodeIndex] = bestPosition[leftNode]
  else:
    maxWeight[nodeIndex] = maxWeight[rightNode]
    bestPosition[nodeIndex] = bestPosition[rightNode]
  prefixRecordCount[nodeIndex] = prefixRecordCount[leftNode] +
    calcPrefix(rightNode, maxWeight[leftNode])
  suffixRecordCount[nodeIndex] = suffixRecordCount[rightNode] +
    calcSuffix(leftNode, maxWeight[rightNode])

proc updateNode(position, value: int) =
  var current = segmentSize + position
  maxWeight[current] = value
  if value > 0:
    bestPosition[current] = position
    prefixRecordCount[current] = 1
    suffixRecordCount[current] = 1
  else:
    bestPosition[current] = -1
    prefixRecordCount[current] = 0
    suffixRecordCount[current] = 0
  current = current div 2
  while current >= 1:
    pullNode(current)
    current = current div 2

proc rangeBestPosition(queryLeft, queryRight: int): int =
  var leftIndex = queryLeft + segmentSize
  var rightIndex = queryRight + segmentSize
  var leftBest = -1
  var rightBest = -1
  while leftIndex <= rightIndex:
    if (leftIndex and 1) == 1:
      let candidate = bestPosition[leftIndex]
      if candidate >= 0 and (leftBest < 0 or pointWeight[candidate] > pointWeight[leftBest]):
        leftBest = candidate
      leftIndex += 1
    if (rightIndex and 1) == 0:
      let candidate = bestPosition[rightIndex]
      if candidate >= 0 and (rightBest < 0 or pointWeight[candidate] > pointWeight[rightBest]):
        rightBest = candidate
      rightIndex -= 1
    leftIndex = leftIndex div 2
    rightIndex = rightIndex div 2
  if leftBest < 0:
    return rightBest
  if rightBest < 0:
    return leftBest
  if pointWeight[leftBest] >= pointWeight[rightBest]:
    return leftBest
  return rightBest

proc nodeDepth(position: int): int =
  let ownWeight = pointWeight[position]
  var threshold = ownWeight
  var leftRecords = 0
  var current = segmentSize + position
  while current > 1:
    if (current and 1) == 1:
      let sibling = current - 1
      leftRecords += calcSuffix(sibling, threshold)
      if maxWeight[sibling] > threshold:
        threshold = maxWeight[sibling]
    current = current div 2
  threshold = ownWeight
  var rightRecords = 0
  current = segmentSize + position
  while current > 1:
    if (current and 1) == 0:
      let sibling = current + 1
      rightRecords += calcPrefix(sibling, threshold)
      if maxWeight[sibling] > threshold:
        threshold = maxWeight[sibling]
    current = current div 2
  return leftRecords + rightRecords

for operationIndex in 0 .. operationCount - 1:
  let code = operationCode[operationIndex]
  if code == 0:
    let position = keyPosition(firstArgument[operationIndex])
    pointWeight[position] = secondArgument[operationIndex]
    updateNode(position, secondArgument[operationIndex])
  elif code == 1:
    let position = keyPosition(firstArgument[operationIndex])
    pointWeight[position] = 0
    updateNode(position, 0)
  else:
    let firstPosition = keyPosition(firstArgument[operationIndex])
    let secondPosition = keyPosition(secondArgument[operationIndex])
    var lowPosition = firstPosition
    var highPosition = secondPosition
    if lowPosition > highPosition:
      let savedPosition = lowPosition
      lowPosition = highPosition
      highPosition = savedPosition
    let ancestorPosition = rangeBestPosition(lowPosition, highPosition)
    let answer = nodeDepth(firstPosition) + nodeDepth(secondPosition) -
                 2 * nodeDepth(ancestorPosition)
    appendOutput($answer)
    outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
