{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const impossibleCost = 1000000000

type RoadEdge = object
  edgeFrom: int
  edgeTo: int
  edgeWeight: int
  touchesCapital: bool

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value

proc appendOutput(outputBuffer: var string, text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc mergeEdges(edges: var seq[RoadEdge], buffer: var seq[RoadEdge], leftStart, middlePos, rightEnd: int) =
  var leftPos = leftStart
  var rightPos = middlePos
  var writePos = leftStart
  while leftPos < middlePos and rightPos < rightEnd:
    if edges[leftPos].edgeWeight <= edges[rightPos].edgeWeight:
      buffer[writePos] = edges[leftPos]
      leftPos += 1
    else:
      buffer[writePos] = edges[rightPos]
      rightPos += 1
    writePos += 1
  while leftPos < middlePos:
    buffer[writePos] = edges[leftPos]
    leftPos += 1
    writePos += 1
  while rightPos < rightEnd:
    buffer[writePos] = edges[rightPos]
    rightPos += 1
    writePos += 1

proc sortEdges(edges: var seq[RoadEdge]) =
  if edges.len < 2: return
  var buffer = newSeq[RoadEdge](edges.len)
  var blockSize = 1
  while blockSize < edges.len:
    var leftStart = 0
    while leftStart + blockSize < edges.len:
      let middlePos = leftStart + blockSize
      let rightEnd = min(leftStart + 2 * blockSize, edges.len)
      mergeEdges(edges, buffer, leftStart, middlePos, rightEnd)
      leftStart = leftStart + 2 * blockSize
    while leftStart < edges.len:
      buffer[leftStart] = edges[leftStart]
      leftStart += 1
    swap edges, buffer
    blockSize = blockSize * 2

proc findRoot(parents: var seq[int], node: int): int =
  var current = node
  while parents[current] != current:
    parents[current] = parents[parents[current]]
    current = parents[current]
  return current

proc solveCase(cityCount, roadCount, capitalLimit: int, scanPos: var int, inputData: string): string =
  if cityCount == 1:
    for roadIndex in 0..<roadCount:
      discard nextInt(inputData, scanPos)
      discard nextInt(inputData, scanPos)
      discard nextInt(inputData, scanPos)
    return "0"
  if capitalLimit == 0:
    for roadIndex in 0..<roadCount:
      discard nextInt(inputData, scanPos)
      discard nextInt(inputData, scanPos)
      discard nextInt(inputData, scanPos)
    return "NONE"

  var roadEdges = newSeq[RoadEdge](roadCount)
  for roadIndex in 0..<roadCount:
    let endpointA = nextInt(inputData, scanPos)
    let endpointB = nextInt(inputData, scanPos)
    let roadWeight = nextInt(inputData, scanPos)
    roadEdges[roadIndex].edgeFrom = endpointA
    roadEdges[roadIndex].edgeTo = endpointB
    roadEdges[roadIndex].edgeWeight = roadWeight
    roadEdges[roadIndex].touchesCapital = endpointA == 1 or endpointB == 1
  sortEdges(roadEdges)

  var parents = newSeq[int](cityCount + 1)
  for city in 1..cityCount: parents[city] = city
  var rootCost = newSeq[int](cityCount + 1)
  for city in 1..cityCount: rootCost[city] = impossibleCost
  var headNode = newSeq[int](cityCount + 1)
  for city in 1..cityCount: headNode[city] = -1
  var treeNeighbor = newSeq[int](2 * cityCount)
  var treeWeight = newSeq[int](2 * cityCount)
  var treeNext = newSeq[int](2 * cityCount)
  var treeCursor = 0
  var spanningCost = 0

  for roadEdge in roadEdges:
    if roadEdge.edgeFrom == roadEdge.edgeTo: continue
    if roadEdge.touchesCapital:
      let neighborCity = if roadEdge.edgeFrom == 1: roadEdge.edgeTo else: roadEdge.edgeFrom
      if roadEdge.edgeWeight < rootCost[neighborCity]: rootCost[neighborCity] = roadEdge.edgeWeight
    else:
      let rootA = findRoot(parents, roadEdge.edgeFrom)
      let rootB = findRoot(parents, roadEdge.edgeTo)
      if rootA != rootB:
        parents[rootA] = rootB
        spanningCost += roadEdge.edgeWeight
        treeNeighbor[treeCursor] = roadEdge.edgeTo
        treeWeight[treeCursor] = roadEdge.edgeWeight
        treeNext[treeCursor] = headNode[roadEdge.edgeFrom]
        headNode[roadEdge.edgeFrom] = treeCursor
        treeCursor += 1
        treeNeighbor[treeCursor] = roadEdge.edgeFrom
        treeWeight[treeCursor] = roadEdge.edgeWeight
        treeNext[treeCursor] = headNode[roadEdge.edgeTo]
        headNode[roadEdge.edgeTo] = treeCursor
        treeCursor += 1

  var componentSeen = newSeq[bool](cityCount + 1)
  var componentCount = 0
  for city in 2..cityCount:
    let componentRoot = findRoot(parents, city)
    if not componentSeen[componentRoot]:
      componentSeen[componentRoot] = true
      componentCount += 1
  if componentCount > capitalLimit: return "NONE"

  let maxTerminals = min(capitalLimit, cityCount - 1)
  let rowWidth = maxTerminals + 1
  var dpEmpty = newSeq[int]((cityCount + 1) * rowWidth)
  var dpRooted = newSeq[int]((cityCount + 1) * rowWidth)
  for position in 0..<dpEmpty.len:
    dpEmpty[position] = impossibleCost
    dpRooted[position] = impossibleCost
  var visited = newSeq[bool](cityCount + 1)
  var parentCity = newSeq[int](cityCount + 1)
  var traversalOrder = newSeq[int](0)
  var cityStack = newSeq[int](0)
  var nextEmpty = newSeq[int](rowWidth)
  var nextRooted = newSeq[int](rowWidth)
  var globalBest = newSeq[int](capitalLimit + 1)
  var nextGlobal = newSeq[int](capitalLimit + 1)
  for city in 0..capitalLimit: globalBest[city] = impossibleCost
  globalBest[0] = 0

  for startCity in 2..cityCount:
    if visited[startCity]: continue
    traversalOrder.setLen 0
    cityStack.setLen 0
    cityStack.add startCity
    visited[startCity] = true
    parentCity[startCity] = 0
    while cityStack.len > 0:
      let currentCity = cityStack.pop()
      traversalOrder.add currentCity
      var edgeIndex = headNode[currentCity]
      while edgeIndex != -1:
        let neighborCity = treeNeighbor[edgeIndex]
        if not visited[neighborCity]:
          visited[neighborCity] = true
          parentCity[neighborCity] = currentCity
          cityStack.add neighborCity
        edgeIndex = treeNext[edgeIndex]

    var orderPos = traversalOrder.len - 1
    while orderPos >= 0:
      let currentCity = traversalOrder[orderPos]
      let baseIndex = currentCity * rowWidth
      dpEmpty[baseIndex + 1] = 0
      if rootCost[currentCity] < impossibleCost: dpRooted[baseIndex + 1] = rootCost[currentCity]
      var edgeIndex = headNode[currentCity]
      while edgeIndex != -1:
        let childCity = treeNeighbor[edgeIndex]
        if parentCity[childCity] == currentCity:
          let childBase = childCity * rowWidth
          let cutWeight = treeWeight[edgeIndex]
          for terminalIndex in 0..maxTerminals:
            nextEmpty[terminalIndex] = impossibleCost
            nextRooted[terminalIndex] = impossibleCost
          for usedHere in 1..maxTerminals:
            let baseEmpty = dpEmpty[baseIndex + usedHere]
            let baseRooted = dpRooted[baseIndex + usedHere]
            if baseEmpty >= impossibleCost and baseRooted >= impossibleCost: continue
            for usedChild in 1..maxTerminals:
              let mergedCount = usedHere + usedChild - 1
              if mergedCount > maxTerminals: break
              let childEmpty = dpEmpty[childBase + usedChild]
              let childRooted = dpRooted[childBase + usedChild]
              if childEmpty < impossibleCost:
                if baseEmpty < impossibleCost and baseEmpty + childEmpty < nextEmpty[mergedCount]:
                  nextEmpty[mergedCount] = baseEmpty + childEmpty
                if baseRooted < impossibleCost and baseRooted + childEmpty < nextRooted[mergedCount]:
                  nextRooted[mergedCount] = baseRooted + childEmpty
              if childRooted < impossibleCost:
                if baseEmpty < impossibleCost:
                  if baseEmpty + childRooted < nextRooted[mergedCount]:
                    nextRooted[mergedCount] = baseEmpty + childRooted
                  if usedHere + usedChild <= maxTerminals and baseEmpty + childRooted - cutWeight < nextEmpty[usedHere + usedChild]:
                    nextEmpty[usedHere + usedChild] = baseEmpty + childRooted - cutWeight
                if baseRooted < impossibleCost:
                  if baseRooted + childRooted < nextRooted[mergedCount]:
                    nextRooted[mergedCount] = baseRooted + childRooted
                  if usedHere + usedChild <= maxTerminals and baseRooted + childRooted - cutWeight < nextRooted[usedHere + usedChild]:
                    nextRooted[usedHere + usedChild] = baseRooted + childRooted - cutWeight
          for terminalIndex in 1..maxTerminals:
            dpEmpty[baseIndex + terminalIndex] = nextEmpty[terminalIndex]
            dpRooted[baseIndex + terminalIndex] = nextRooted[terminalIndex]
        edgeIndex = treeNext[edgeIndex]
      orderPos -= 1

    for usedSoFar in 0..capitalLimit:
      nextGlobal[usedSoFar] = impossibleCost
    let componentRootBase = startCity * rowWidth
    let componentSize = min(maxTerminals, traversalOrder.len)
    for usedSoFar in 0..capitalLimit:
      if globalBest[usedSoFar] >= impossibleCost: continue
      for usedHere in 1..componentSize:
        let componentCost = dpRooted[componentRootBase + usedHere]
        if componentCost >= impossibleCost: continue
        if usedSoFar + usedHere > capitalLimit: break
        let candidate = globalBest[usedSoFar] + componentCost
        if candidate < nextGlobal[usedSoFar + usedHere]: nextGlobal[usedSoFar + usedHere] = candidate
    swap globalBest, nextGlobal

  var bestExtra = impossibleCost
  for usedSoFar in 0..capitalLimit:
    if globalBest[usedSoFar] < bestExtra: bestExtra = globalBest[usedSoFar]
  if bestExtra >= impossibleCost: return "NONE"
  return $(spanningCost + bestExtra)

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var outputBuffer = ""
for caseIndex in 0..<caseCount:
  let cityCount = nextInt(inputData, scanPos)
  let roadCount = nextInt(inputData, scanPos)
  let capitalLimit = nextInt(inputData, scanPos)
  appendOutput(outputBuffer, solveCase(cityCount, roadCount, capitalLimit, scanPos, inputData))
  outputBuffer.add '\n'
stdout.write outputBuffer
