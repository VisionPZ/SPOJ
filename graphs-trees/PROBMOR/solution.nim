{.push checks: off.}
{.passC: "-O3".}

const
  maxPoints = 100
  maxNodes = maxPoints + 1
  maxDirectedEdges = maxPoints * maxPoints
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  firstDigitValue = 48
  maxFlowLimit = high(int64)

var
  baseCapacity: array[maxNodes, array[maxNodes, int64]]
  adjNodes: array[maxNodes, array[maxNodes, int]]
  adjCount: array[maxNodes, int]
  visited: array[maxNodes, bool]
  discTime: array[maxNodes, int]
  lowLink: array[maxNodes, int]
  isCutVertex: array[maxNodes, bool]
  dfsNodeStack: array[maxNodes, int]
  dfsParentStack: array[maxNodes, int]
  dfsEdgeStack: array[maxNodes, int]
  edgeHead: array[maxNodes, int]
  edgeNext: array[maxDirectedEdges, int]
  edgeTo: array[maxDirectedEdges, int]
  edgeRev: array[maxDirectedEdges, int]
  edgeOrigCap: array[maxDirectedEdges, int64]
  edgeCap: array[maxDirectedEdges, int64]
  edgeCount: int
  level: array[maxNodes, int]
  workEdge: array[maxNodes, int]
  bfsQueue: array[maxNodes, int]
  candidates: array[maxNodes, int]
  flowResults: array[maxNodes, int64]
  outputBuffer: string

proc readAllStdin(): string =
  var chunk = newString(readChunkBytes)
  result = newStringOfCap(flushBlockBytes)
  while true:
    let gotBytes = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + gotBytes)
    copyMem(addr result[oldLen], addr chunk[0], gotBytes)

proc nextInt(inputData: string, scanPos: var int, parsedValue: var int64): bool =
  let totalLen = inputData.len
  while scanPos < totalLen and int(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos >= totalLen:
    return false
  var value: int64 = 0
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int64(digit)
    inc scanPos
  parsedValue = value
  return true

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc maybeFlush() =
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc addUndirectedEdge(firstNode, secondNode: int, capacity: int64) =
  let forwardIdx = edgeCount
  let backwardIdx = edgeCount + 1
  edgeTo[forwardIdx] = secondNode
  edgeRev[forwardIdx] = backwardIdx
  edgeOrigCap[forwardIdx] = capacity
  edgeNext[forwardIdx] = edgeHead[firstNode]
  edgeHead[firstNode] = forwardIdx
  edgeTo[backwardIdx] = firstNode
  edgeRev[backwardIdx] = forwardIdx
  edgeOrigCap[backwardIdx] = capacity
  edgeNext[backwardIdx] = edgeHead[secondNode]
  edgeHead[secondNode] = backwardIdx
  edgeCount = edgeCount + 2

proc buildLevelGraph(sourcePoint, sinkPoint, pointCount: int): bool =
  for node in 1..pointCount:
    level[node] = -1
  var headIdx = 0
  var tailIdx = 0
  level[sourcePoint] = 0
  bfsQueue[tailIdx] = sourcePoint
  inc tailIdx
  while headIdx < tailIdx:
    let currentNode = bfsQueue[headIdx]
    inc headIdx
    var edgeIdx = edgeHead[currentNode]
    while edgeIdx != -1:
      let nextNode = edgeTo[edgeIdx]
      if edgeCap[edgeIdx] > 0 and level[nextNode] == -1:
        level[nextNode] = level[currentNode] + 1
        if nextNode == sinkPoint:
          return true
        bfsQueue[tailIdx] = nextNode
        inc tailIdx
      edgeIdx = edgeNext[edgeIdx]
  return false

proc pushFlow(currentNode, sinkPoint: int, flowLimit: int64): int64 =
  if currentNode == sinkPoint or flowLimit == 0:
    return flowLimit
  var totalSent: int64 = 0
  var remaining = flowLimit
  var edgeIdx = workEdge[currentNode]
  while edgeIdx != -1:
    workEdge[currentNode] = edgeIdx
    let nextNode = edgeTo[edgeIdx]
    if edgeCap[edgeIdx] > 0 and level[nextNode] == level[currentNode] + 1:
      var stepBound = remaining
      if edgeCap[edgeIdx] < stepBound:
        stepBound = edgeCap[edgeIdx]
      let pushed = pushFlow(nextNode, sinkPoint, stepBound)
      if pushed > 0:
        edgeCap[edgeIdx] = edgeCap[edgeIdx] - pushed
        let revIdx = edgeRev[edgeIdx]
        edgeCap[revIdx] = edgeCap[revIdx] + pushed
        totalSent = totalSent + pushed
        remaining = remaining - pushed
        if remaining == 0:
          return totalSent
    edgeIdx = edgeNext[edgeIdx]
  workEdge[currentNode] = -1
  if totalSent == 0:
    level[currentNode] = -1
  return totalSent

proc computeMaxFlow(sourcePoint, sinkPoint, pointCount: int): int64 =
  if not visited[sinkPoint]:
    return 0
  for edgeIdx in 0..<edgeCount:
    edgeCap[edgeIdx] = edgeOrigCap[edgeIdx]
  var totalFlow: int64 = 0
  while buildLevelGraph(sourcePoint, sinkPoint, pointCount):
    for node in 1..pointCount:
      workEdge[node] = edgeHead[node]
    while true:
      let pushed = pushFlow(sourcePoint, sinkPoint, maxFlowLimit)
      if pushed == 0:
        break
      totalFlow = totalFlow + pushed
  return totalFlow

proc findCutVertices(sourcePoint, pointCount: int) =
  for node in 1..pointCount:
    visited[node] = false
    isCutVertex[node] = false
  var timer = 0
  var stackTop = 0
  visited[sourcePoint] = true
  inc timer
  discTime[sourcePoint] = timer
  lowLink[sourcePoint] = timer
  dfsNodeStack[stackTop] = sourcePoint
  dfsParentStack[stackTop] = 0
  dfsEdgeStack[stackTop] = 0
  inc stackTop
  while stackTop > 0:
    let frameIdx = stackTop - 1
    let currentNode = dfsNodeStack[frameIdx]
    let parentNode = dfsParentStack[frameIdx]
    let neighborIdx = dfsEdgeStack[frameIdx]
    if neighborIdx < adjCount[currentNode]:
      dfsEdgeStack[frameIdx] = neighborIdx + 1
      let nextNode = adjNodes[currentNode][neighborIdx]
      if nextNode == parentNode:
        continue
      if not visited[nextNode]:
        visited[nextNode] = true
        inc timer
        discTime[nextNode] = timer
        lowLink[nextNode] = timer
        dfsNodeStack[stackTop] = nextNode
        dfsParentStack[stackTop] = currentNode
        dfsEdgeStack[stackTop] = 0
        inc stackTop
      elif discTime[nextNode] < lowLink[currentNode]:
        lowLink[currentNode] = discTime[nextNode]
    else:
      dec stackTop
      if parentNode != 0:
        if lowLink[currentNode] < lowLink[parentNode]:
          lowLink[parentNode] = lowLink[currentNode]
        if parentNode != sourcePoint and lowLink[currentNode] >= discTime[parentNode]:
          isCutVertex[parentNode] = true

proc sortDescending(itemCount: int) =
  for i in 1..<itemCount:
    let keyValue = flowResults[i]
    var shiftIdx = i - 1
    while shiftIdx >= 0 and flowResults[shiftIdx] < keyValue:
      flowResults[shiftIdx + 1] = flowResults[shiftIdx]
      dec shiftIdx
    flowResults[shiftIdx + 1] = keyValue

proc solve() =
  let inputData = readAllStdin()
  var scanPos = 0
  outputBuffer = newStringOfCap(flushBlockBytes + 128)
  var caseNumber = 0
  var rawPoints: int64 = 0
  var rawTunnels: int64 = 0
  while nextInt(inputData, scanPos, rawPoints) and nextInt(inputData, scanPos, rawTunnels):
    let pointCount = int(rawPoints)
    let tunnelCount = int(rawTunnels)
    for row in 1..pointCount:
      adjCount[row] = 0
      edgeHead[row] = -1
      for col in 1..pointCount:
        baseCapacity[row][col] = 0
    for edgeIdx in 0..<tunnelCount:
      var rawFirst: int64 = 0
      var rawSecond: int64 = 0
      var tunnelCapacity: int64 = 0
      if not nextInt(inputData, scanPos, rawFirst):
        break
      if not nextInt(inputData, scanPos, rawSecond):
        break
      if not nextInt(inputData, scanPos, tunnelCapacity):
        break
      let firstNode = int(rawFirst)
      let secondNode = int(rawSecond)
      if firstNode == secondNode:
        continue
      baseCapacity[firstNode][secondNode] = baseCapacity[firstNode][secondNode] + tunnelCapacity
      baseCapacity[secondNode][firstNode] = baseCapacity[secondNode][firstNode] + tunnelCapacity
    var rawSource: int64 = 1
    discard nextInt(inputData, scanPos, rawSource)
    let sourcePoint = int(rawSource)
    edgeCount = 0
    for firstNode in 1..pointCount:
      for secondNode in (firstNode + 1)..pointCount:
        let combinedCap = baseCapacity[firstNode][secondNode]
        if combinedCap > 0:
          adjNodes[firstNode][adjCount[firstNode]] = secondNode
          inc adjCount[firstNode]
          adjNodes[secondNode][adjCount[secondNode]] = firstNode
          inc adjCount[secondNode]
          addUndirectedEdge(firstNode, secondNode, combinedCap)
    findCutVertices(sourcePoint, pointCount)
    var candidateCount = 0
    for node in 1..pointCount:
      if node != sourcePoint and isCutVertex[node]:
        candidates[candidateCount] = node
        inc candidateCount
    if candidateCount == 0:
      for node in 1..pointCount:
        if node != sourcePoint:
          candidates[candidateCount] = node
          inc candidateCount
    for idx in 0..<candidateCount:
      flowResults[idx] = computeMaxFlow(sourcePoint, candidates[idx], pointCount)
    sortDescending(candidateCount)
    inc caseNumber
    if caseNumber > 1:
      outputBuffer.add('\n')
    outputBuffer.add("Case ")
    outputBuffer.add($caseNumber)
    outputBuffer.add("\n\nPoints: ")
    outputBuffer.add($candidateCount)
    outputBuffer.add('\n')
    for idx in 0..<candidateCount:
      outputBuffer.add($flowResults[idx])
      outputBuffer.add('\n')
    maybeFlush()
  flushOutput()

solve()
