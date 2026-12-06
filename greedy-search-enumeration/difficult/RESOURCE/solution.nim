{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const largeCapacity = 1 shl 20
const walkPenalty = 1_000_000_000'i64
const largeDistance = 1_000_000_000_000_000'i64

type
  FlowEdge = object
    destination: int
    reverseIndex: int
    capacity: int
    cost: int64

proc readStreamBytes(): string =
  var resultText = ""
  var chunk = newString(1 shl 16)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLength = resultText.len
    resultText.setLen(oldLength + got)
    copyMem(addr resultText[oldLength], addr chunk[0], got)
  return resultText

var inputData = readStreamBytes()
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and data[pos] != '-' and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var sign = 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return sign * value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var flowGraph = newSeq[seq[FlowEdge]]()

proc addFlowEdge(sourceIndex, targetIndex, capacityValue: int, costValue: int64) =
  let forwardIndex = flowGraph[sourceIndex].len
  flowGraph[sourceIndex].add FlowEdge(destination: targetIndex, reverseIndex: flowGraph[targetIndex].len, capacity: capacityValue, cost: costValue)
  flowGraph[targetIndex].add FlowEdge(destination: sourceIndex, reverseIndex: forwardIndex, capacity: 0, cost: -costValue)

var heapDist = newSeq[int64]()
var heapNode = newSeq[int]()

proc heapPush(distValue: int64, nodeIndex: int) =
  heapDist.add distValue
  heapNode.add nodeIndex
  var child = heapDist.len - 1
  while child > 0:
    let parent = (child - 1) div 2
    if heapDist[child] < heapDist[parent]:
      swap heapDist[child], heapDist[parent]
      swap heapNode[child], heapNode[parent]
      child = parent
    else:
      break

proc heapPop(distResult: var int64, nodeResult: var int) =
  distResult = heapDist[0]
  nodeResult = heapNode[0]
  let lastIndex = heapDist.len - 1
  if lastIndex > 0:
    heapDist[0] = heapDist[lastIndex]
    heapNode[0] = heapNode[lastIndex]
  heapDist.setLen lastIndex
  heapNode.setLen lastIndex
  var parent = 0
  while true:
    let leftChild = parent * 2 + 1
    if leftChild >= heapDist.len:
      break
    let rightChild = leftChild + 1
    var smaller = leftChild
    if rightChild < heapDist.len and heapDist[rightChild] < heapDist[leftChild]:
      smaller = rightChild
    if heapDist[smaller] < heapDist[parent]:
      swap heapDist[parent], heapDist[smaller]
      swap heapNode[parent], heapNode[smaller]
      parent = smaller
    else:
      break

proc dfsAugment(u, sinkIndex, limit: int, potential: seq[int64],
                curEdge: var seq[int], inStack: var seq[bool],
                totalCost: var int64): int =
  if u == sinkIndex:
    return limit
  inStack[u] = true
  var pushed = 0
  let uPot = potential[u]
  while curEdge[u] < flowGraph[u].len and pushed < limit:
    let eIdx = curEdge[u]
    let v = flowGraph[u][eIdx].destination
    let cap = flowGraph[u][eIdx].capacity
    let cost = flowGraph[u][eIdx].cost
    if cap > 0 and not inStack[v] and cost + uPot - potential[v] == 0:
      let want = if limit - pushed < cap: limit - pushed else: cap
      let got = dfsAugment(v, sinkIndex, want, potential, curEdge, inStack, totalCost)
      if got > 0:
        flowGraph[u][eIdx].capacity -= got
        let revIdx = flowGraph[u][eIdx].reverseIndex
        flowGraph[v][revIdx].capacity += got
        totalCost += int64(got) * cost
        pushed += got
        if pushed == limit:
          break
    curEdge[u] += 1
  inStack[u] = false
  return pushed

proc cheapestFlow(sourceIndex, sinkIndex: int): int64 =
  let nodeCount = flowGraph.len
  var potential = newSeq[int64](nodeCount)
  var distance = newSeq[int64](nodeCount)
  var curEdge = newSeq[int](nodeCount)
  var inStack = newSeq[bool](nodeCount)
  var totalCost = 0'i64
  while true:
    for nodeIndex in 0 .. nodeCount - 1:
      distance[nodeIndex] = largeDistance
    distance[sourceIndex] = 0
    heapDist.setLen 0
    heapNode.setLen 0
    heapPush(0, sourceIndex)
    while heapDist.len > 0:
      var poppedDist = 0'i64
      var currentNode = 0
      heapPop(poppedDist, currentNode)
      if poppedDist != distance[currentNode]:
        continue
      let currentPot = potential[currentNode]
      for edgeIndex in 0 .. flowGraph[currentNode].len - 1:
        let edge = flowGraph[currentNode][edgeIndex]
        if edge.capacity > 0:
          let reduced = poppedDist + edge.cost + currentPot - potential[edge.destination]
          if reduced < distance[edge.destination]:
            distance[edge.destination] = reduced
            heapPush(reduced, edge.destination)
    if distance[sinkIndex] == largeDistance:
      break
    for nodeIndex in 0 .. nodeCount - 1:
      if distance[nodeIndex] < largeDistance:
        potential[nodeIndex] += distance[nodeIndex]
    for nodeIndex in 0 .. nodeCount - 1:
      curEdge[nodeIndex] = 0
      inStack[nodeIndex] = false
    discard dfsAugment(sourceIndex, sinkIndex, largeCapacity, potential, curEdge, inStack, totalCost)
  return totalCost

while true:
  let rowCount = nextInt(inputData, scanPos)
  let columnCount = nextInt(inputData, scanPos)
  let ticketCost = nextInt(inputData, scanPos)
  if rowCount == 0 and columnCount == 0 and ticketCost == 0:
    break
  let cellCount = rowCount * columnCount
  var heights = newSeq[int](cellCount)
  for cellIndex in 0 .. cellCount - 1:
    heights[cellIndex] = nextInt(inputData, scanPos)

  var componentOf = newSeq[int](cellCount)
  for cellIndex in 0 .. cellCount - 1:
    componentOf[cellIndex] = -1
  var componentHeights = newSeq[int]()
  var bfsQueue = newSeq[int](cellCount)
  for startCell in 0 .. cellCount - 1:
    if componentOf[startCell] != -1:
      continue
    let compId = componentHeights.len
    let baseHeight = heights[startCell]
    componentHeights.add baseHeight
    componentOf[startCell] = compId
    var qHead = 0
    var qTail = 0
    bfsQueue[qTail] = startCell
    qTail += 1
    while qHead < qTail:
      let cur = bfsQueue[qHead]
      qHead += 1
      let r = cur div columnCount
      let c = cur - r * columnCount
      if r > 0 and componentOf[cur - columnCount] == -1 and heights[cur - columnCount] == baseHeight:
        componentOf[cur - columnCount] = compId
        bfsQueue[qTail] = cur - columnCount
        qTail += 1
      if r + 1 < rowCount and componentOf[cur + columnCount] == -1 and heights[cur + columnCount] == baseHeight:
        componentOf[cur + columnCount] = compId
        bfsQueue[qTail] = cur + columnCount
        qTail += 1
      if c > 0 and componentOf[cur - 1] == -1 and heights[cur - 1] == baseHeight:
        componentOf[cur - 1] = compId
        bfsQueue[qTail] = cur - 1
        qTail += 1
      if c + 1 < columnCount and componentOf[cur + 1] == -1 and heights[cur + 1] == baseHeight:
        componentOf[cur + 1] = compId
        bfsQueue[qTail] = cur + 1
        qTail += 1

  let compCount = componentHeights.len
  let sourceNode = 0
  let hubNode = 2 * compCount + 1
  let sinkNode = 2 * compCount + 2
  flowGraph = newSeq[seq[FlowEdge]](sinkNode + 1)
  for graphIndex in 0 .. sinkNode:
    flowGraph[graphIndex] = newSeq[FlowEdge]()

  for compId in 0 .. compCount - 1:
    let inNode = 1 + compId
    let outNode = 1 + compCount + compId
    addFlowEdge(sourceNode, outNode, 1, 0)
    addFlowEdge(inNode, sinkNode, 1, 0)
    addFlowEdge(inNode, outNode, largeCapacity, 0)
    addFlowEdge(outNode, hubNode, largeCapacity, 0)
    addFlowEdge(hubNode, inNode, largeCapacity, walkPenalty)

  var edgeAdded = newSeq[bool](compCount * compCount)
  for rowIndex in 0 .. rowCount - 1:
    for columnIndex in 0 .. columnCount - 1:
      let cellIndex = rowIndex * columnCount + columnIndex
      let uComp = componentOf[cellIndex]
      let uHeight = componentHeights[uComp]
      if rowIndex + 1 < rowCount:
        let vComp = componentOf[cellIndex + columnCount]
        if uComp != vComp:
          let vHeight = componentHeights[vComp]
          if uHeight > vHeight and not edgeAdded[uComp * compCount + vComp]:
            edgeAdded[uComp * compCount + vComp] = true
            addFlowEdge(1 + compCount + uComp, 1 + vComp, largeCapacity, int64(uHeight - vHeight))
          elif vHeight > uHeight and not edgeAdded[vComp * compCount + uComp]:
            edgeAdded[vComp * compCount + uComp] = true
            addFlowEdge(1 + compCount + vComp, 1 + uComp, largeCapacity, int64(vHeight - uHeight))
      if columnIndex + 1 < columnCount:
        let vComp = componentOf[cellIndex + 1]
        if uComp != vComp:
          let vHeight = componentHeights[vComp]
          if uHeight > vHeight and not edgeAdded[uComp * compCount + vComp]:
            edgeAdded[uComp * compCount + vComp] = true
            addFlowEdge(1 + compCount + uComp, 1 + vComp, largeCapacity, int64(uHeight - vHeight))
          elif vHeight > uHeight and not edgeAdded[vComp * compCount + uComp]:
            edgeAdded[vComp * compCount + uComp] = true
            addFlowEdge(1 + compCount + vComp, 1 + uComp, largeCapacity, int64(vHeight - uHeight))

  let totalCost = cheapestFlow(sourceNode, sinkNode)
  let pathCount = totalCost div walkPenalty
  let effort = totalCost mod walkPenalty
  let rideCount = pathCount - 1
  let visitCost = rideCount * int64(ticketCost)
  appendOutput($visitCost)
  outputBuffer.add ' '
  appendOutput($effort)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
