{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const infiniteCapacity = 1_000_000_000_000_000'i64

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

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let stationCount = nextInt(inputData, scanPos)
let segmentCount = nextInt(inputData, scanPos)
let harbourStation = nextInt(inputData, scanPos) - 1
let warehouseStation = nextInt(inputData, scanPos) - 1

var stationCost = newSeq[int64](stationCount)
for stationIdx in 0..<stationCount:
  stationCost[stationIdx] = int64(nextInt(inputData, scanPos))

let nodeCount = stationCount * 2
let sourceNode = harbourStation
let sinkNode = warehouseStation + stationCount
let edgeCapacityLimit = (stationCount + segmentCount * 2) * 2

var headEdge = newSeq[int](nodeCount)
for nodeIdx in 0..<nodeCount:
  headEdge[nodeIdx] = -1

var edgeTo = newSeq[int](edgeCapacityLimit)
var edgeNext = newSeq[int](edgeCapacityLimit)
var edgeCap = newSeq[int64](edgeCapacityLimit)
var edgeCount = 0

proc addDirectedEdge(fromNode: int, toNode: int, capacity: int64) =
  edgeTo[edgeCount] = toNode
  edgeNext[edgeCount] = headEdge[fromNode]
  edgeCap[edgeCount] = capacity
  headEdge[fromNode] = edgeCount
  edgeCount += 1
  edgeTo[edgeCount] = fromNode
  edgeNext[edgeCount] = headEdge[toNode]
  edgeCap[edgeCount] = 0'i64
  headEdge[toNode] = edgeCount
  edgeCount += 1

for stationIdx in 0..<stationCount:
  addDirectedEdge(stationIdx, stationIdx + stationCount, stationCost[stationIdx])

for segmentIdx in 0..<segmentCount:
  let firstStation = nextInt(inputData, scanPos) - 1
  let secondStation = nextInt(inputData, scanPos) - 1
  addDirectedEdge(firstStation + stationCount, secondStation, infiniteCapacity)
  addDirectedEdge(secondStation + stationCount, firstStation, infiniteCapacity)

var nodeLevel = newSeq[int](nodeCount)
var nextArc = newSeq[int](nodeCount)
var bfsQueue = newSeq[int](nodeCount)

proc buildLevelGraph(): bool =
  for nodeIdx in 0..<nodeCount:
    nodeLevel[nodeIdx] = -1
  var queueHead = 0
  var queueTail = 0
  nodeLevel[sourceNode] = 0
  bfsQueue[queueTail] = sourceNode
  queueTail += 1
  while queueHead < queueTail:
    let currentNode = bfsQueue[queueHead]
    queueHead += 1
    var edgeIdx = headEdge[currentNode]
    while edgeIdx != -1:
      let targetNode = edgeTo[edgeIdx]
      if edgeCap[edgeIdx] > 0'i64 and nodeLevel[targetNode] == -1:
        nodeLevel[targetNode] = nodeLevel[currentNode] + 1
        bfsQueue[queueTail] = targetNode
        queueTail += 1
      edgeIdx = edgeNext[edgeIdx]
  return nodeLevel[sinkNode] != -1

proc pushBlockingFlow(currentNode: int, flowLimit: int64): int64 =
  if currentNode == sinkNode:
    return flowLimit
  var edgeIdx = nextArc[currentNode]
  while edgeIdx != -1:
    nextArc[currentNode] = edgeIdx
    let targetNode = edgeTo[edgeIdx]
    if edgeCap[edgeIdx] > 0'i64 and nodeLevel[targetNode] == nodeLevel[currentNode] + 1:
      let branchLimit = if flowLimit < edgeCap[edgeIdx]: flowLimit else: edgeCap[edgeIdx]
      let pushedFlow = pushBlockingFlow(targetNode, branchLimit)
      if pushedFlow > 0'i64:
        edgeCap[edgeIdx] -= pushedFlow
        edgeCap[edgeIdx xor 1] += pushedFlow
        return pushedFlow
    edgeIdx = edgeNext[edgeIdx]
  nextArc[currentNode] = -1
  nodeLevel[currentNode] = -1
  return 0'i64

while buildLevelGraph():
  for nodeIdx in 0..<nodeCount:
    nextArc[nodeIdx] = headEdge[nodeIdx]
  while pushBlockingFlow(sourceNode, infiniteCapacity) > 0'i64:
    discard

var reachable = newSeq[bool](nodeCount)
var reachHead = 0
var reachTail = 0
reachable[sourceNode] = true
bfsQueue[reachTail] = sourceNode
reachTail += 1
while reachHead < reachTail:
  let currentNode = bfsQueue[reachHead]
  reachHead += 1
  var edgeIdx = headEdge[currentNode]
  while edgeIdx != -1:
    let targetNode = edgeTo[edgeIdx]
    if edgeCap[edgeIdx] > 0'i64 and not reachable[targetNode]:
      reachable[targetNode] = true
      bfsQueue[reachTail] = targetNode
      reachTail += 1
    edgeIdx = edgeNext[edgeIdx]

var firstPrinted = true
for stationIdx in 0..<stationCount:
  if reachable[stationIdx] and not reachable[stationIdx + stationCount]:
    if not firstPrinted:
      outputBuffer.add ' '
    firstPrinted = false
    appendOutput($(stationIdx + 1))

outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
