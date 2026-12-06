{.push checks: off.}
{.passC: "-O3".}

import algorithm

const flushBlockBytes = 1 shl 17
const maxNodes = 50
const unreachableCost = 1000000000

type
  HeapItem = object
    cost: int
    estimate: int
    node: int
    pathId: int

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

var edgeWeights: array[maxNodes + 1, array[maxNodes + 1, int]]
var distanceToGoal: array[maxNodes + 1, int]
var goalNode = 0
var nodeCount = 0
var pathStarts = newSeq[int](0)
var pathLengths = newSeq[int](0)
var pathSequences = newSeq[int](0)
var pathMasks = newSeq[uint64](0)

proc lexLessPath(firstId: int, secondId: int): bool =
  let firstStart = pathStarts[firstId]
  let secondStart = pathStarts[secondId]
  let firstLength = pathLengths[firstId]
  let secondLength = pathLengths[secondId]
  let commonLength = min(firstLength, secondLength)
  var position = 0
  while position < commonLength:
    let firstValue = pathSequences[firstStart + position]
    let secondValue = pathSequences[secondStart + position]
    if firstValue != secondValue:
      return firstValue < secondValue
    position += 1
  return firstLength <= secondLength

proc comparePathOrder(firstId: int, secondId: int): int =
  let firstStart = pathStarts[firstId]
  let secondStart = pathStarts[secondId]
  let firstLength = pathLengths[firstId]
  let secondLength = pathLengths[secondId]
  let commonLength = min(firstLength, secondLength)
  var position = 0
  while position < commonLength:
    let firstValue = pathSequences[firstStart + position]
    let secondValue = pathSequences[secondStart + position]
    if firstValue != secondValue:
      if firstValue < secondValue:
        return -1
      return 1
    position += 1
  if firstLength < secondLength:
    return -1
  if firstLength > secondLength:
    return 1
  return 0

proc heapLess(firstItem: HeapItem, secondItem: HeapItem): bool =
  if firstItem.estimate != secondItem.estimate:
    return firstItem.estimate < secondItem.estimate
  let firstIsGoal = firstItem.node == goalNode
  let secondIsGoal = secondItem.node == goalNode
  if firstIsGoal != secondIsGoal:
    return firstIsGoal
  if firstItem.cost != secondItem.cost:
    return firstItem.cost < secondItem.cost
  return lexLessPath(firstItem.pathId, secondItem.pathId)

proc pushItem(heap: var seq[HeapItem], item: HeapItem) =
  heap.add item
  var index = heap.len - 1
  while index > 0:
    let parentIndex = (index - 1) div 2
    if heapLess(heap[index], heap[parentIndex]):
      swap heap[index], heap[parentIndex]
      index = parentIndex
    else:
      break

proc popItem(heap: var seq[HeapItem]): HeapItem =
  result = heap[0]
  let lastIndex = heap.len - 1
  heap[0] = heap[lastIndex]
  heap.setLen(lastIndex)
  var index = 0
  while true:
    let leftChild = 2 * index + 1
    let rightChild = leftChild + 1
    var smallestIndex = index
    if leftChild < heap.len and heapLess(heap[leftChild], heap[smallestIndex]):
      smallestIndex = leftChild
    if rightChild < heap.len and heapLess(heap[rightChild], heap[smallestIndex]):
      smallestIndex = rightChild
    if smallestIndex == index:
      break
    swap heap[index], heap[smallestIndex]
    index = smallestIndex

proc findGoalDistances() =
  var visited: array[maxNodes + 1, bool]
  for node in 1 .. nodeCount:
    distanceToGoal[node] = unreachableCost
    visited[node] = false
  distanceToGoal[goalNode] = 0
  for step in 1 .. nodeCount:
    var chosenNode = 0
    var bestDistance = unreachableCost
    for node in 1 .. nodeCount:
      if not visited[node] and distanceToGoal[node] < bestDistance:
        bestDistance = distanceToGoal[node]
        chosenNode = node
    if chosenNode == 0:
      break
    visited[chosenNode] = true
    for predecessor in 1 .. nodeCount:
      let edgeLength = edgeWeights[predecessor][chosenNode]
      if edgeLength > 0 and not visited[predecessor]:
        let candidate = bestDistance + edgeLength
        if candidate < distanceToGoal[predecessor]:
          distanceToGoal[predecessor] = candidate

proc appendPathFromId(pathId: int) =
  let pathStart = pathStarts[pathId]
  let pathLength = pathLengths[pathId]
  var pathText = ""
  for position in 0 .. pathLength - 1:
    if position > 0:
      pathText.add '-'
    pathText.add $pathSequences[pathStart + position]
  appendOutput(pathText)
  outputBuffer.add '\n'

while true:
  let datasetNodes = nextInt(inputData, scanPos)
  let datasetEdges = nextInt(inputData, scanPos)
  let wantedRank = nextInt(inputData, scanPos)
  let startNode = nextInt(inputData, scanPos)
  goalNode = nextInt(inputData, scanPos)
  if datasetNodes == 0 and datasetEdges == 0 and wantedRank == 0 and
     startNode == 0 and goalNode == 0:
    break
  nodeCount = datasetNodes
  for fromNode in 1 .. nodeCount:
    for toNode in 1 .. nodeCount:
      edgeWeights[fromNode][toNode] = 0
  for edgeIndex in 0 .. datasetEdges - 1:
    let fromNode = nextInt(inputData, scanPos)
    let toNode = nextInt(inputData, scanPos)
    let edgeLength = nextInt(inputData, scanPos)
    edgeWeights[fromNode][toNode] = edgeLength
  findGoalDistances()
  pathStarts.setLen(0)
  pathLengths.setLen(0)
  pathSequences.setLen(0)
  pathMasks.setLen(0)
  pathStarts.add 0
  pathLengths.add 1
  pathSequences.add startNode
  pathMasks.add uint64(1) shl uint64(startNode)
  var heap = newSeq[HeapItem](0)
  pushItem(heap, HeapItem(cost: 0, estimate: distanceToGoal[startNode],
                          node: startNode, pathId: 0))
  var foundCount = 0
  var collectedPaths = newSeq[int](0)
  var blockCost = 0
  var blockActive = false
  var answerPathId = -1
  while heap.len > 0 and answerPathId < 0:
    let currentItem = popItem(heap)
    if currentItem.node == goalNode:
      if not blockActive:
        blockActive = true
        blockCost = currentItem.cost
      collectedPaths.add currentItem.pathId
    else:
      for neighbour in 1 .. nodeCount:
        let edgeLength = edgeWeights[currentItem.node][neighbour]
        if edgeLength == 0 or distanceToGoal[neighbour] >= unreachableCost:
          continue
        let neighbourBit = uint64(1) shl uint64(neighbour)
        if (pathMasks[currentItem.pathId] and neighbourBit) != 0:
          continue
        let newPathId = pathStarts.len
        let newCost = currentItem.cost + edgeLength
        let parentStart = pathStarts[currentItem.pathId]
        let parentLength = pathLengths[currentItem.pathId]
        pathStarts.add pathSequences.len
        pathLengths.add parentLength + 1
        for offset in 0 .. parentLength - 1:
          pathSequences.add pathSequences[parentStart + offset]
        pathSequences.add neighbour
        pathMasks.add pathMasks[currentItem.pathId] or neighbourBit
        pushItem(heap, HeapItem(cost: newCost,
                                estimate: newCost + distanceToGoal[neighbour],
                                node: neighbour, pathId: newPathId))
    if blockActive and (heap.len == 0 or heap[0].estimate > blockCost):
      sort(collectedPaths, comparePathOrder)
      if foundCount + collectedPaths.len >= wantedRank:
        answerPathId = collectedPaths[wantedRank - foundCount - 1]
      else:
        foundCount += collectedPaths.len
        collectedPaths.setLen 0
        blockActive = false
  if answerPathId >= 0:
    appendPathFromId(answerPathId)
  else:
    appendOutput("None")
    outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
