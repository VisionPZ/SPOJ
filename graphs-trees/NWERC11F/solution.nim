{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxGridDim = 50
  maxInteriorDim = maxGridDim - 2
  maxInteriorCells = maxInteriorDim * maxInteriorDim
  maxNodes = maxInteriorCells + 2
  maxUndirectedEdges = maxInteriorCells + 2 * maxInteriorCells
  maxDirectedEdges = maxUndirectedEdges * 2 + 16
  infiniteFlow = 1_000_000_000

var
  headEdge = newSeq[int](maxNodes)
  currentEdge = newSeq[int](maxNodes)
  nodeLevel = newSeq[int](maxNodes)
  bfsQueue = newSeq[int](maxNodes)
  edgeTo = newSeq[int](maxDirectedEdges)
  edgeNext = newSeq[int](maxDirectedEdges)
  edgeCap = newSeq[int](maxDirectedEdges)
  gridCells = newSeq[char](maxGridDim * maxGridDim)
  edgeCount = 0

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return value

proc nextPatch(inputData: string, scanPos: var int): char =
  let inputLength = inputData.len
  while scanPos < inputLength and inputData[scanPos] != '.' and inputData[scanPos] != '#':
    inc scanPos
  if scanPos < inputLength:
    let patchChar = inputData[scanPos]
    inc scanPos
    return patchChar
  return '#'

proc resetGraph(nodeCount: int) =
  for nodeIndex in 0 ..< nodeCount:
    headEdge[nodeIndex] = -1
  edgeCount = 0

proc addEdge(fromNode, toNode, forwardCap, reverseCap: int) =
  edgeTo[edgeCount] = toNode
  edgeCap[edgeCount] = forwardCap
  edgeNext[edgeCount] = headEdge[fromNode]
  headEdge[fromNode] = edgeCount
  inc edgeCount
  edgeTo[edgeCount] = fromNode
  edgeCap[edgeCount] = reverseCap
  edgeNext[edgeCount] = headEdge[toNode]
  headEdge[toNode] = edgeCount
  inc edgeCount

proc buildLevelGraph(nodeCount, sourceNode, sinkNode: int): bool =
  for nodeIndex in 0 ..< nodeCount:
    nodeLevel[nodeIndex] = -1
  var queueHead = 0
  var queueTail = 0
  nodeLevel[sourceNode] = 0
  bfsQueue[queueTail] = sourceNode
  inc queueTail
  while queueHead < queueTail:
    let activeNode = bfsQueue[queueHead]
    inc queueHead
    let nextLevel = nodeLevel[activeNode] + 1
    var edgeIndex = headEdge[activeNode]
    while edgeIndex != -1:
      if edgeCap[edgeIndex] > 0:
        let neighborNode = edgeTo[edgeIndex]
        if nodeLevel[neighborNode] == -1:
          nodeLevel[neighborNode] = nextLevel
          if neighborNode == sinkNode:
            return true
          bfsQueue[queueTail] = neighborNode
          inc queueTail
      edgeIndex = edgeNext[edgeIndex]
  return false

proc pushBlockingFlow(activeNode, sinkNode, incomingLimit: int): int =
  if activeNode == sinkNode:
    return incomingLimit
  var pushedTotal = 0
  var remainingLimit = incomingLimit
  var edgeIndex = currentEdge[activeNode]
  while edgeIndex != -1 and remainingLimit > 0:
    currentEdge[activeNode] = edgeIndex
    let residualCap = edgeCap[edgeIndex]
    let neighborNode = edgeTo[edgeIndex]
    if residualCap > 0 and nodeLevel[neighborNode] == nodeLevel[activeNode] + 1:
      let stepLimit = min(remainingLimit, residualCap)
      let sentFlow = pushBlockingFlow(neighborNode, sinkNode, stepLimit)
      if sentFlow > 0:
        edgeCap[edgeIndex] -= sentFlow
        edgeCap[edgeIndex xor 1] += sentFlow
        pushedTotal += sentFlow
        remainingLimit -= sentFlow
    edgeIndex = edgeNext[edgeIndex]
  if pushedTotal == 0:
    nodeLevel[activeNode] = -1
  else:
    currentEdge[activeNode] = edgeIndex
  return pushedTotal

proc maxFlowDinic(nodeCount, sourceNode, sinkNode: int): int =
  var totalFlow = 0
  while buildLevelGraph(nodeCount, sourceNode, sinkNode):
    for nodeIndex in 0 ..< nodeCount:
      currentEdge[nodeIndex] = headEdge[nodeIndex]
    while true:
      let augmented = pushBlockingFlow(sourceNode, sinkNode, infiniteFlow)
      if augmented == 0:
        break
      totalFlow += augmented
  return totalFlow

proc solveCase(gridWidth, gridHeight, digCost, fillCost, boundaryCost: int): int =
  var baseCost = 0
  for rowIndex in 0 ..< gridHeight:
    let rowOffset = rowIndex * gridWidth
    let onRowBorder = (rowIndex == 0 or rowIndex == gridHeight - 1)
    for colIndex in 0 ..< gridWidth:
      let onColBorder = (colIndex == 0 or colIndex == gridWidth - 1)
      if (onRowBorder or onColBorder) and gridCells[rowOffset + colIndex] == '.':
        baseCost += fillCost

  let interiorWidth = gridWidth - 2
  let interiorHeight = gridHeight - 2
  if interiorWidth <= 0 or interiorHeight <= 0:
    return baseCost

  let interiorCount = interiorWidth * interiorHeight
  let sourceNode = interiorCount
  let sinkNode = interiorCount + 1
  let nodeCount = interiorCount + 2
  resetGraph(nodeCount)

  for rowIndex in 1 ..< gridHeight - 1:
    let gridRowOffset = rowIndex * gridWidth
    let nodeRowOffset = (rowIndex - 1) * interiorWidth
    for colIndex in 1 ..< gridWidth - 1:
      let cellNode = nodeRowOffset + (colIndex - 1)
      var holePenalty = 0
      var grassPenalty = 0
      if gridCells[gridRowOffset + colIndex] == '#':
        holePenalty = digCost
      else:
        grassPenalty = fillCost

      if rowIndex == 1:
        holePenalty += boundaryCost
      if rowIndex == gridHeight - 2:
        holePenalty += boundaryCost
      if colIndex == 1:
        holePenalty += boundaryCost
      if colIndex == gridWidth - 2:
        holePenalty += boundaryCost

      let sharedCost = min(holePenalty, grassPenalty)
      baseCost += sharedCost
      holePenalty -= sharedCost
      grassPenalty -= sharedCost

      if holePenalty > 0:
        addEdge(sourceNode, cellNode, holePenalty, 0)
      if grassPenalty > 0:
        addEdge(cellNode, sinkNode, grassPenalty, 0)

      if colIndex + 1 < gridWidth - 1:
        addEdge(cellNode, cellNode + 1, boundaryCost, boundaryCost)
      if rowIndex + 1 < gridHeight - 1:
        addEdge(cellNode, cellNode + interiorWidth, boundaryCost, boundaryCost)

  return baseCost + maxFlowDinic(nodeCount, sourceNode, sinkNode)

proc runProgram() =
  var inputData = ""
  var inputLine = ""
  while stdin.readLine(inputLine):
    inputData.add(inputLine)
    inputData.add('\n')

  var scanPos = 0
  let testCaseCount = nextInt(inputData, scanPos)
  var outputBuffer = ""

  for caseIndex in 0 ..< testCaseCount:
    let gridWidth = nextInt(inputData, scanPos)
    let gridHeight = nextInt(inputData, scanPos)
    let digCost = nextInt(inputData, scanPos)
    let fillCost = nextInt(inputData, scanPos)
    let boundaryCost = nextInt(inputData, scanPos)
    for rowIndex in 0 ..< gridHeight:
      let rowOffset = rowIndex * gridWidth
      for colIndex in 0 ..< gridWidth:
        gridCells[rowOffset + colIndex] = nextPatch(inputData, scanPos)

    let minCost = solveCase(gridWidth, gridHeight, digCost, fillCost, boundaryCost)
    outputBuffer.add($minCost)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

runProgram()
