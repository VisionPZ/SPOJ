{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  maxWeavers = 105
  maxPiles = 405
  maxNodes = 510
  maxEdges = 82000
  infiniteFlow = 1'i64 shl 50
  successLine = "Suiting Success\n"
  failureLine = "Lonesome Willy\n"

var
  edgeHead = newSeq[int](maxNodes)
  currentEdge = newSeq[int](maxNodes)
  nodeLevel = newSeq[int](maxNodes)
  bfsQueue = newSeq[int](maxNodes)
  stackNode = newSeq[int](maxNodes)
  stackEdge = newSeq[int](maxNodes)
  edgeTo = newSeq[int](maxEdges)
  edgeNext = newSeq[int](maxEdges)
  edgeCap = newSeq[int64](maxEdges)
  edgeCount = 0

  weaverX = newSeq[int64](maxWeavers)
  weaverY = newSeq[int64](maxWeavers)
  weaverFibers = newSeq[int64](maxWeavers)
  weaverRadiusSq = newSeq[int64](maxWeavers)
  rivalCapacity = newSeq[int64](maxWeavers)
  rivalNodeId = newSeq[int](maxWeavers)

  pileX = newSeq[int64](maxPiles)
  pileY = newSeq[int64](maxPiles)
  pileFibers = newSeq[int64](maxPiles)
  pileHandled = newSeq[bool](maxPiles)
  pileNodeId = newSeq[int](maxPiles)
  pileReachMatrix = newSeq[bool](maxPiles * maxWeavers)

proc nextInt(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = int(inputData[scanPos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int64(digit)
    inc scanPos
  result = value

proc resetGraph(nodeCount: int) =
  for nodeIndex in 0 ..< nodeCount:
    edgeHead[nodeIndex] = -1
  edgeCount = 0

proc addEdge(fromNode: int, toNode: int, capacity: int64) =
  edgeTo[edgeCount] = toNode
  edgeCap[edgeCount] = capacity
  edgeNext[edgeCount] = edgeHead[fromNode]
  edgeHead[fromNode] = edgeCount
  inc edgeCount
  edgeTo[edgeCount] = fromNode
  edgeCap[edgeCount] = 0
  edgeNext[edgeCount] = edgeHead[toNode]
  edgeHead[toNode] = edgeCount
  inc edgeCount

proc buildLevelGraph(nodeCount: int, sourceNode: int, sinkNode: int): bool =
  for nodeIndex in 0 ..< nodeCount:
    nodeLevel[nodeIndex] = -1
  nodeLevel[sourceNode] = 0
  var queueHead = 0
  var queueTail = 0
  bfsQueue[queueTail] = sourceNode
  inc queueTail
  while queueHead < queueTail:
    let currNode = bfsQueue[queueHead]
    inc queueHead
    var edgeIndex = edgeHead[currNode]
    while edgeIndex != -1:
      let nextNode = edgeTo[edgeIndex]
      if edgeCap[edgeIndex] > 0 and nodeLevel[nextNode] == -1:
        nodeLevel[nextNode] = nodeLevel[currNode] + 1
        if nextNode == sinkNode:
          return true
        bfsQueue[queueTail] = nextNode
        inc queueTail
      edgeIndex = edgeNext[edgeIndex]
  result = nodeLevel[sinkNode] != -1

proc pushBlockingFlow(nodeCount: int, sourceNode: int, sinkNode: int): int64 =
  for nodeIndex in 0 ..< nodeCount:
    currentEdge[nodeIndex] = edgeHead[nodeIndex]
  var pushedTotal: int64 = 0
  var stackTop = 0
  stackNode[0] = sourceNode
  while stackTop >= 0:
    let currNode = stackNode[stackTop]
    if currNode == sinkNode:
      var bottleneck = infiniteFlow
      for stepIndex in 0 ..< stackTop:
        let usedEdge = stackEdge[stepIndex]
        if edgeCap[usedEdge] < bottleneck:
          bottleneck = edgeCap[usedEdge]
      var rewindTop = stackTop
      for stepIndex in 0 ..< stackTop:
        let usedEdge = stackEdge[stepIndex]
        edgeCap[usedEdge] = edgeCap[usedEdge] - bottleneck
        edgeCap[usedEdge xor 1] = edgeCap[usedEdge xor 1] + bottleneck
        if edgeCap[usedEdge] == 0 and rewindTop > stepIndex:
          rewindTop = stepIndex
      pushedTotal = pushedTotal + bottleneck
      stackTop = rewindTop
      continue
    var edgeIndex = currentEdge[currNode]
    var foundNext = false
    while edgeIndex != -1:
      let nextNode = edgeTo[edgeIndex]
      if edgeCap[edgeIndex] > 0 and nodeLevel[nextNode] == nodeLevel[currNode] + 1:
        currentEdge[currNode] = edgeIndex
        stackEdge[stackTop] = edgeIndex
        inc stackTop
        stackNode[stackTop] = nextNode
        foundNext = true
        break
      edgeIndex = edgeNext[edgeIndex]
    if not foundNext:
      currentEdge[currNode] = -1
      nodeLevel[currNode] = -1
      dec stackTop
  result = pushedTotal

proc computeMaxFlow(nodeCount: int, sourceNode: int, sinkNode: int): int64 =
  var totalFlow: int64 = 0
  while buildLevelGraph(nodeCount, sourceNode, sinkNode):
    totalFlow = totalFlow + pushBlockingFlow(nodeCount, sourceNode, sinkNode)
  result = totalFlow

proc solveCase(weaverCount: int, pileCount: int): bool =
  let willyX = weaverX[0]
  let willyY = weaverY[0]
  let willyRadiusSq = weaverRadiusSq[0]
  var willyTotal = weaverFibers[0]
  for pileIndex in 0 ..< pileCount:
    let dx = pileX[pileIndex] - willyX
    let dy = pileY[pileIndex] - willyY
    if dx * dx + dy * dy <= willyRadiusSq:
      willyTotal = willyTotal + pileFibers[pileIndex]
      pileHandled[pileIndex] = true
    else:
      pileHandled[pileIndex] = false
  if weaverCount <= 1:
    return true
  for rivalIndex in 1 ..< weaverCount:
    let allowedExtra = willyTotal - weaverFibers[rivalIndex]
    if allowedExtra < 0:
      return false
    rivalCapacity[rivalIndex] = allowedExtra
  for pileIndex in 0 ..< pileCount:
    if pileHandled[pileIndex]:
      continue
    var reachCount = 0
    var firstRival = -1
    let rowOffset = pileIndex * maxWeavers
    let currentPileX = pileX[pileIndex]
    let currentPileY = pileY[pileIndex]
    for rivalIndex in 1 ..< weaverCount:
      let dx = currentPileX - weaverX[rivalIndex]
      let dy = currentPileY - weaverY[rivalIndex]
      if dx * dx + dy * dy <= weaverRadiusSq[rivalIndex]:
        pileReachMatrix[rowOffset + rivalIndex] = true
        if reachCount == 0:
          firstRival = rivalIndex
        inc reachCount
      else:
        pileReachMatrix[rowOffset + rivalIndex] = false
    if reachCount == 0:
      pileHandled[pileIndex] = true
    elif reachCount == 1:
      rivalCapacity[firstRival] = rivalCapacity[firstRival] - pileFibers[pileIndex]
      if rivalCapacity[firstRival] < 0:
        return false
      pileHandled[pileIndex] = true
  var remainingNeeded: int64 = 0
  var activeRivalCount = 0
  var totalRivalSlack: int64 = 0
  let sourceNode = 0
  let sinkNode = 1
  var nodeCount = 2
  for rivalIndex in 1 ..< weaverCount:
    if rivalCapacity[rivalIndex] > 0:
      rivalNodeId[rivalIndex] = nodeCount
      inc nodeCount
      inc activeRivalCount
      totalRivalSlack = totalRivalSlack + rivalCapacity[rivalIndex]
    else:
      rivalNodeId[rivalIndex] = -1
  var activePileCount = 0
  for pileIndex in 0 ..< pileCount:
    if pileHandled[pileIndex]:
      continue
    pileNodeId[pileIndex] = nodeCount
    inc nodeCount
    inc activePileCount
    remainingNeeded = remainingNeeded + pileFibers[pileIndex]
  if remainingNeeded == 0:
    return true
  if activeRivalCount == 0 or totalRivalSlack < remainingNeeded:
    return false
  resetGraph(nodeCount)
  for rivalIndex in 1 ..< weaverCount:
    if rivalNodeId[rivalIndex] != -1:
      addEdge(rivalNodeId[rivalIndex], sinkNode, rivalCapacity[rivalIndex])
  for pileIndex in 0 ..< pileCount:
    if pileHandled[pileIndex]:
      continue
    let currentPileNode = pileNodeId[pileIndex]
    let rowOffset = pileIndex * maxWeavers
    var positiveNeighborCount = 0
    for rivalIndex in 1 ..< weaverCount:
      if pileReachMatrix[rowOffset + rivalIndex] and rivalNodeId[rivalIndex] != -1:
        addEdge(currentPileNode, rivalNodeId[rivalIndex], pileFibers[pileIndex])
        inc positiveNeighborCount
    if positiveNeighborCount == 0:
      return false
    addEdge(sourceNode, currentPileNode, pileFibers[pileIndex])
  if activePileCount == 0:
    return true
  let matchedFlow = computeMaxFlow(nodeCount, sourceNode, sinkNode)
  result = matchedFlow == remainingNeeded

proc main() =
  var inputData = ""
  var line = ""
  while readLine(stdin, line):
    inputData.add(line)
    inputData.add('\n')
  var scanPos = 0
  let testCaseCount = int(nextInt(inputData, scanPos))
  var outputBuffer = ""
  for caseIndex in 0 ..< testCaseCount:
    let weaverCount = int(nextInt(inputData, scanPos))
    let pileCount = int(nextInt(inputData, scanPos))
    for weaverIndex in 0 ..< weaverCount:
      weaverX[weaverIndex] = nextInt(inputData, scanPos)
      weaverY[weaverIndex] = nextInt(inputData, scanPos)
      weaverFibers[weaverIndex] = nextInt(inputData, scanPos)
      let radius = nextInt(inputData, scanPos)
      weaverRadiusSq[weaverIndex] = radius * radius
    for pileIndex in 0 ..< pileCount:
      pileX[pileIndex] = nextInt(inputData, scanPos)
      pileY[pileIndex] = nextInt(inputData, scanPos)
      pileFibers[pileIndex] = nextInt(inputData, scanPos)
    if solveCase(weaverCount, pileCount):
      outputBuffer.add(successLine)
    else:
      outputBuffer.add(failureLine)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
