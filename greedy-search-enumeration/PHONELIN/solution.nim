{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const flowInfinity: int64 = 1 shl 60

type FlowEdge = object
  target: int
  nextEdge: int
  capacity: int64

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextSignedInt(data: string, pos: var int): int =
  while pos < data.len and data[pos] != '-' and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var negative = false
  if pos < data.len and data[pos] == '-':
    negative = true
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  if negative:
    return -value
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc bestProfit(rangeLimit: int, cityPositions: seq[int], towerLocations: seq[int],
                towerCosts: seq[int]): int64 =
  let towerCount = towerLocations.len
  var paymentTower = newSeq[int](0)
  var paymentPrevious = newSeq[int](0)
  var paymentWeight = newSeq[int64](0)
  for cityIndex in 0 .. cityPositions.len - 1:
    let cityX = cityPositions[cityIndex]
    var nearestIndex = -1
    for towerIndex in 0 .. towerCount - 1:
      if towerLocations[towerIndex] < cityX:
        nearestIndex = towerIndex
      else:
        break
    var chainIndex = nearestIndex
    var previousPayment = -1
    while chainIndex >= 0:
      let distance = cityX - towerLocations[chainIndex]
      if distance > rangeLimit:
        break
      paymentTower.add chainIndex
      paymentPrevious.add previousPayment
      paymentWeight.add int64(rangeLimit - distance)
      previousPayment = paymentTower.len - 1
      chainIndex -= 4
  let paymentCount = paymentTower.len
  let sourceNode = towerCount + paymentCount
  let sinkNode = sourceNode + 1
  let nodeCount = sinkNode + 1
  var edgeHead = newSeq[int](nodeCount)
  for nodeIndex in 0 .. nodeCount - 1:
    edgeHead[nodeIndex] = -1
  var edges = newSeq[FlowEdge](0)
  proc addDirected(frm: int, to: int, capacity: int64) =
    edges.add FlowEdge(target: to, nextEdge: edgeHead[frm], capacity: capacity)
    edgeHead[frm] = edges.len - 1
  proc addLink(frm: int, to: int, capacity: int64) =
    addDirected(frm, to, capacity)
    addDirected(to, frm, 0)
  var positiveTotal: int64 = 0
  for towerIndex in 0 .. towerCount - 1:
    if towerCosts[towerIndex] > 0:
      addLink(towerIndex, sinkNode, int64(towerCosts[towerIndex]))
  for paymentIndex in 0 .. paymentCount - 1:
    let paymentNode = towerCount + paymentIndex
    addLink(paymentNode, paymentTower[paymentIndex], flowInfinity)
    if paymentPrevious[paymentIndex] >= 0:
      addLink(paymentNode, towerCount + paymentPrevious[paymentIndex], flowInfinity)
    if paymentWeight[paymentIndex] > 0:
      positiveTotal = positiveTotal + paymentWeight[paymentIndex]
      addLink(sourceNode, paymentNode, paymentWeight[paymentIndex])
  var level = newSeq[int](nodeCount)
  var iteratorEdge = newSeq[int](nodeCount)
  var queue = newSeq[int](nodeCount)
  proc breadthFirst(): bool =
    for nodeIndex in 0 .. nodeCount - 1:
      level[nodeIndex] = -1
    var queueHead = 0
    var queueTail = 0
    level[sourceNode] = 0
    queue[queueTail] = sourceNode
    queueTail += 1
    while queueHead < queueTail:
      let currentNode = queue[queueHead]
      queueHead += 1
      var edgeIndex = edgeHead[currentNode]
      while edgeIndex != -1:
        let targetNode = edges[edgeIndex].target
        if edges[edgeIndex].capacity > 0 and level[targetNode] == -1:
          level[targetNode] = level[currentNode] + 1
          queue[queueTail] = targetNode
          queueTail += 1
        edgeIndex = edges[edgeIndex].nextEdge
    return level[sinkNode] != -1
  proc sendFlow(currentNode: int, pushed: int64): int64 =
    if currentNode == sinkNode:
      return pushed
    while iteratorEdge[currentNode] != -1:
      let edgeIndex = iteratorEdge[currentNode]
      let targetNode = edges[edgeIndex].target
      if edges[edgeIndex].capacity > 0 and level[targetNode] == level[currentNode] + 1:
        let accepted = sendFlow(targetNode, min(pushed, edges[edgeIndex].capacity))
        if accepted > 0:
          edges[edgeIndex].capacity = edges[edgeIndex].capacity - accepted
          edges[edgeIndex xor 1].capacity = edges[edgeIndex xor 1].capacity + accepted
          return accepted
      iteratorEdge[currentNode] = edges[edgeIndex].nextEdge
    return 0
  var totalFlow: int64 = 0
  while breadthFirst():
    for nodeIndex in 0 .. nodeCount - 1:
      iteratorEdge[nodeIndex] = edgeHead[nodeIndex]
    while true:
      let pushed = sendFlow(sourceNode, flowInfinity)
      if pushed == 0:
        break
      totalFlow = totalFlow + pushed
  return positiveTotal - totalFlow

while true:
  let rangeLimit = nextSignedInt(inputData, scanPos)
  let cityCount = nextSignedInt(inputData, scanPos)
  let towerCount = nextSignedInt(inputData, scanPos)
  if rangeLimit == -1 and cityCount == -1 and towerCount == -1:
    break
  var cityPositions = newSeq[int](cityCount)
  for cityIndex in 0 .. cityCount - 1:
    cityPositions[cityIndex] = nextSignedInt(inputData, scanPos)
  var towerLocations = newSeq[int](towerCount)
  var towerCosts = newSeq[int](towerCount)
  for towerIndex in 0 .. towerCount - 1:
    towerLocations[towerIndex] = nextSignedInt(inputData, scanPos)
    towerCosts[towerIndex] = nextSignedInt(inputData, scanPos)
  for towerIndex in 1 .. towerCount - 1:
    var earlierIndex = towerIndex
    while earlierIndex > 0 and towerLocations[earlierIndex - 1] > towerLocations[earlierIndex]:
      swap towerLocations[earlierIndex - 1], towerLocations[earlierIndex]
      swap towerCosts[earlierIndex - 1], towerCosts[earlierIndex]
      earlierIndex -= 1
  let profit = bestProfit(rangeLimit, cityPositions, towerLocations, towerCosts)
  appendOutput($profit)
  appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0
