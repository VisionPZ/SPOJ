{.push checks: off.}
{.passC: "-O3".}

const
  maxIslands = 100
  maxHalfEdges = 2000
  maxForestEdges = 200
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  minusChar = '-'
  newlineChar = '\n'

var
  inputData = ""
  lineBuffer = ""
  outputBuffer = ""
  scanPos = 0

  headEdge: array[maxIslands, int]
  edgeTarget: array[maxHalfEdges, int]
  edgeNext: array[maxHalfEdges, int]
  edgeBridge: array[maxHalfEdges, bool]
  edgeCount = 0

  discoveryTime: array[maxIslands, int]
  lowLink: array[maxIslands, int]
  stackNode: array[maxIslands, int]
  stackParentEdge: array[maxIslands, int]
  stackNextEdge: array[maxIslands, int]

  componentOf: array[maxIslands, int]
  componentSize: array[maxIslands, int]
  componentGood: array[maxIslands, bool]
  bfsQueue: array[maxIslands, int]

  forestHead: array[maxIslands, int]
  forestTarget: array[maxForestEdges, int]
  forestNext: array[maxForestEdges, int]
  forestEdgeCount = 0

  forestVisited: array[maxIslands, bool]
  forestDegree: array[maxIslands, int]
  forestAlive: array[maxIslands, bool]
  treeNodes: array[maxIslands, int]
  pruneQueue: array[maxIslands, int]

proc readNextInt(data: string, cursor: var int, parsedValue: var int): bool =
  let dataLen = data.len
  while cursor < dataLen:
    let currentChar = data[cursor]
    if currentChar == minusChar or (currentChar >= '0' and currentChar <= '9'):
      break
    cursor += 1
  if cursor >= dataLen:
    return false
  var isNegative = false
  if data[cursor] == minusChar:
    isNegative = true
    cursor += 1
  var accumulator = 0
  while cursor < dataLen:
    let digitChar = data[cursor]
    if digitChar < '0' or digitChar > '9':
      break
    accumulator = accumulator * 10 + (int(digitChar) - firstDigitValue)
    cursor += 1
  if isNegative:
    parsedValue = -accumulator
  else:
    parsedValue = accumulator
  return true

proc appendAnswer(answerValue: int) =
  outputBuffer.add $answerValue
  outputBuffer.add newlineChar
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc addGraphEdge(firstIsland: int, secondIsland: int) =
  edgeTarget[edgeCount] = secondIsland
  edgeNext[edgeCount] = headEdge[firstIsland]
  edgeBridge[edgeCount] = false
  headEdge[firstIsland] = edgeCount
  edgeCount += 1

  edgeTarget[edgeCount] = firstIsland
  edgeNext[edgeCount] = headEdge[secondIsland]
  edgeBridge[edgeCount] = false
  headEdge[secondIsland] = edgeCount
  edgeCount += 1

proc addForestEdge(firstComp: int, secondComp: int) =
  forestTarget[forestEdgeCount] = secondComp
  forestNext[forestEdgeCount] = forestHead[firstComp]
  forestHead[firstComp] = forestEdgeCount
  forestEdgeCount += 1

  forestTarget[forestEdgeCount] = firstComp
  forestNext[forestEdgeCount] = forestHead[secondComp]
  forestHead[secondComp] = forestEdgeCount
  forestEdgeCount += 1

proc solveCase(islandCount: int): int =
  for idx in 0 ..< islandCount:
    discoveryTime[idx] = -1
    lowLink[idx] = 0
    componentOf[idx] = -1

  var visitClock = 0
  for startIsland in 0 ..< islandCount:
    if discoveryTime[startIsland] != -1:
      continue
    var stackTop = 0
    discoveryTime[startIsland] = visitClock
    lowLink[startIsland] = visitClock
    visitClock += 1
    stackNode[stackTop] = startIsland
    stackParentEdge[stackTop] = -1
    stackNextEdge[stackTop] = headEdge[startIsland]
    stackTop += 1

    while stackTop > 0:
      let frameIdx = stackTop - 1
      let currentIsland = stackNode[frameIdx]
      let currentEdge = stackNextEdge[frameIdx]
      if currentEdge != -1:
        stackNextEdge[frameIdx] = edgeNext[currentEdge]
        if currentEdge == stackParentEdge[frameIdx]:
          continue
        let neighbor = edgeTarget[currentEdge]
        if discoveryTime[neighbor] != -1:
          if discoveryTime[neighbor] < lowLink[currentIsland]:
            lowLink[currentIsland] = discoveryTime[neighbor]
        else:
          discoveryTime[neighbor] = visitClock
          lowLink[neighbor] = visitClock
          visitClock += 1
          stackNode[stackTop] = neighbor
          stackParentEdge[stackTop] = currentEdge xor 1
          stackNextEdge[stackTop] = headEdge[neighbor]
          stackTop += 1
      else:
        let incomingEdge = stackParentEdge[frameIdx]
        stackTop -= 1
        if incomingEdge != -1:
          let parentIsland = edgeTarget[incomingEdge]
          if lowLink[currentIsland] < lowLink[parentIsland]:
            lowLink[parentIsland] = lowLink[currentIsland]
          if lowLink[currentIsland] > discoveryTime[parentIsland]:
            edgeBridge[incomingEdge] = true
            edgeBridge[incomingEdge xor 1] = true

  var componentCount = 0
  for startIsland in 0 ..< islandCount:
    if componentOf[startIsland] != -1:
      continue
    var queueHead = 0
    var queueTail = 0
    componentOf[startIsland] = componentCount
    bfsQueue[queueTail] = startIsland
    queueTail += 1
    while queueHead < queueTail:
      let currentIsland = bfsQueue[queueHead]
      queueHead += 1
      var currentEdge = headEdge[currentIsland]
      while currentEdge != -1:
        if not edgeBridge[currentEdge]:
          let neighbor = edgeTarget[currentEdge]
          if componentOf[neighbor] == -1:
            componentOf[neighbor] = componentCount
            bfsQueue[queueTail] = neighbor
            queueTail += 1
        currentEdge = edgeNext[currentEdge]
    componentSize[componentCount] = queueTail
    componentGood[componentCount] = queueTail >= 3
    componentCount += 1

  for compIdx in 0 ..< componentCount:
    forestHead[compIdx] = -1
    forestVisited[compIdx] = false
    forestDegree[compIdx] = 0
    forestAlive[compIdx] = false
  forestEdgeCount = 0

  var halfEdgeIdx = 0
  while halfEdgeIdx < edgeCount:
    if edgeBridge[halfEdgeIdx]:
      let compFirst = componentOf[edgeTarget[halfEdgeIdx xor 1]]
      let compSecond = componentOf[edgeTarget[halfEdgeIdx]]
      if compFirst != compSecond:
        addForestEdge(compFirst, compSecond)
        forestDegree[compFirst] += 1
        forestDegree[compSecond] += 1
    halfEdgeIdx += 2

  var badTreeCount = 0
  var isolatedVertexCount = 0
  var isolatedEdgeCount = 0
  var totalLeafSlots = 0

  for startComp in 0 ..< componentCount:
    if forestVisited[startComp]:
      continue
    var treeNodeCount = 0
    var badNodeCount = 0
    var walkIdx = 0
    forestVisited[startComp] = true
    treeNodes[treeNodeCount] = startComp
    treeNodeCount += 1
    while walkIdx < treeNodeCount:
      let currentComp = treeNodes[walkIdx]
      walkIdx += 1
      if not componentGood[currentComp]:
        badNodeCount += 1
      var currentEdge = forestHead[currentComp]
      while currentEdge != -1:
        let neighborComp = forestTarget[currentEdge]
        if not forestVisited[neighborComp]:
          forestVisited[neighborComp] = true
          treeNodes[treeNodeCount] = neighborComp
          treeNodeCount += 1
        currentEdge = forestNext[currentEdge]

    if badNodeCount == 0:
      continue

    badTreeCount += 1
    if treeNodeCount == 1:
      isolatedVertexCount += 1
    elif treeNodeCount == 2 and badNodeCount == 2:
      isolatedEdgeCount += 1

    var pruneHead = 0
    var pruneTail = 0
    var aliveCount = treeNodeCount
    for nodePos in 0 ..< treeNodeCount:
      let currentComp = treeNodes[nodePos]
      forestAlive[currentComp] = true
      if componentGood[currentComp] and forestDegree[currentComp] <= 1:
        pruneQueue[pruneTail] = currentComp
        pruneTail += 1

    while pruneHead < pruneTail:
      let prunedComp = pruneQueue[pruneHead]
      pruneHead += 1
      if not forestAlive[prunedComp]:
        continue
      forestAlive[prunedComp] = false
      aliveCount -= 1
      var currentEdge = forestHead[prunedComp]
      while currentEdge != -1:
        let neighborComp = forestTarget[currentEdge]
        if forestAlive[neighborComp]:
          forestDegree[neighborComp] -= 1
          if componentGood[neighborComp] and forestDegree[neighborComp] <= 1:
            pruneQueue[pruneTail] = neighborComp
            pruneTail += 1
        currentEdge = forestNext[currentEdge]

    if aliveCount == 1:
      totalLeafSlots += 2
    else:
      for nodePos in 0 ..< treeNodeCount:
        let currentComp = treeNodes[nodePos]
        if forestAlive[currentComp] and forestDegree[currentComp] <= 1:
          totalLeafSlots += 1

  if badTreeCount == 0:
    return 0
  if badTreeCount == 1 and (isolatedVertexCount == 1 or isolatedEdgeCount == 1):
    return 2
  if badTreeCount == 2 and isolatedVertexCount == 2:
    return 3
  return (totalLeafSlots + 1) div 2

while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add newlineChar

var islandCount = 0
var routeCount = 0
while readNextInt(inputData, scanPos, islandCount):
  if not readNextInt(inputData, scanPos, routeCount):
    break
  if islandCount == -1 and routeCount == -1:
    break
  for idx in 0 ..< islandCount:
    headEdge[idx] = -1
  edgeCount = 0
  for routeIdx in 0 ..< routeCount:
    var firstIsland = 0
    var secondIsland = 0
    if not readNextInt(inputData, scanPos, firstIsland):
      break
    if not readNextInt(inputData, scanPos, secondIsland):
      break
    addGraphEdge(firstIsland - 1, secondIsland - 1)
  appendAnswer(solveCase(islandCount))

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
