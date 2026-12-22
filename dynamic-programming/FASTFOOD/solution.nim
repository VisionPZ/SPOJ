{.push checks: off.}
{.passC: "-O3".}

const
  ChunkSize = 1 shl 18
  NodeShift = 18
  NodeMask = (1'i64 shl NodeShift) - 1
  InfDist = 1_000_000_000_000_000_000'i64

proc readAllInput(): string =
  result = newString(1 shl 20)
  var totalRead = 0
  while true:
    if result.len - totalRead < ChunkSize:
      result.setLen(result.len * 2)
    let gotBytes = stdin.readBuffer(addr result[totalRead], result.len - totalRead)
    if gotBytes <= 0:
      break
    totalRead += gotBytes
  result.setLen(totalRead)

proc nextInt(inputData: string, inputLen: int, scanPos: var int): int =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < inputLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (ord(ch) - ord('0'))
    inc scanPos
  result = value

proc runDijkstra(
  sourceNode: int,
  nodeCount: int,
  headEdge: seq[int32],
  edgeTo: seq[int32],
  edgeWeight: seq[int32],
  edgeNext: seq[int32],
  distances: var seq[int64],
  minHeap: var seq[int64]
) =
  for i in 1 .. nodeCount:
    distances[i] = InfDist
  distances[sourceNode] = 0
  var heapSize = 1
  minHeap[0] = int64(sourceNode)
  while heapSize > 0:
    let topEntry = minHeap[0]
    dec heapSize
    if heapSize > 0:
      let lastEntry = minHeap[heapSize]
      var parentIndex = 0
      while true:
        let leftChild = (parentIndex shl 1) + 1
        if leftChild >= heapSize:
          break
        var bestChild = leftChild
        let rightChild = leftChild + 1
        if rightChild < heapSize and minHeap[rightChild] < minHeap[leftChild]:
          bestChild = rightChild
        if lastEntry <= minHeap[bestChild]:
          break
        minHeap[parentIndex] = minHeap[bestChild]
        parentIndex = bestChild
      minHeap[parentIndex] = lastEntry
    let currentDist = topEntry shr NodeShift
    let currentNode = int(topEntry and NodeMask)
    if currentDist != distances[currentNode]:
      continue
    var edgeIndex = int(headEdge[currentNode])
    while edgeIndex != -1:
      let neighborNode = int(edgeTo[edgeIndex])
      let candidateDist = currentDist + int64(edgeWeight[edgeIndex])
      if candidateDist < distances[neighborNode]:
        distances[neighborNode] = candidateDist
        if heapSize == minHeap.len:
          minHeap.setLen(minHeap.len * 2)
        let newEntry = (candidateDist shl NodeShift) or int64(neighborNode)
        var childIndex = heapSize
        inc heapSize
        while childIndex > 0:
          let parentIndex = (childIndex - 1) shr 1
          if minHeap[parentIndex] <= newEntry:
            break
          minHeap[childIndex] = minHeap[parentIndex]
          childIndex = parentIndex
        minHeap[childIndex] = newEntry
      edgeIndex = int(edgeNext[edgeIndex])

proc sortNodesByDist(
  nodes: var seq[int32],
  scratch: var seq[int32],
  distances: seq[int64],
  nodeCount: int
) =
  var maxDist: int64 = 0
  for i in 0 ..< nodeCount:
    let distValue = distances[int(nodes[i])]
    if distValue > maxDist:
      maxDist = distValue
  var bucketCounts: array[256, int]
  var bitShift = 0
  while bitShift == 0 or (bitShift < 64 and (maxDist shr bitShift) > 0):
    for i in 0 .. 255:
      bucketCounts[i] = 0
    for i in 0 ..< nodeCount:
      let bucketIndex = int((distances[int(nodes[i])] shr bitShift) and 255)
      inc bucketCounts[bucketIndex]
    var runningTotal = 0
    for i in 0 .. 255:
      let countHere = bucketCounts[i]
      bucketCounts[i] = runningTotal
      runningTotal += countHere
    for i in 0 ..< nodeCount:
      let nodeId = nodes[i]
      let bucketIndex = int((distances[int(nodeId)] shr bitShift) and 255)
      scratch[bucketCounts[bucketIndex]] = nodeId
      inc bucketCounts[bucketIndex]
    swap(nodes, scratch)
    bitShift += 8

proc bitUpdate(fenwick: var seq[int64], startIndex: int, rankCount: int, distValue: int64) =
  var treeIndex = startIndex
  while treeIndex <= rankCount:
    if distValue < fenwick[treeIndex]:
      fenwick[treeIndex] = distValue
    treeIndex += treeIndex and (-treeIndex)

proc bitQuery(fenwick: seq[int64], startIndex: int): int64 =
  var bestValue = InfDist
  var treeIndex = startIndex
  while treeIndex > 0:
    if fenwick[treeIndex] < bestValue:
      bestValue = fenwick[treeIndex]
    treeIndex -= treeIndex and (-treeIndex)
  result = bestValue

proc flushOutput(outputBuffer: var string, outputPos: var int) =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputPos)
    outputPos = 0

proc main() =
  let inputData = readAllInput()
  let inputLen = inputData.len
  var scanPos = 0

  let nodeCount = nextInt(inputData, inputLen, scanPos)
  if nodeCount <= 0:
    return
  let aptA = nextInt(inputData, inputLen, scanPos)
  let aptB = nextInt(inputData, inputLen, scanPos)
  let aptC = nextInt(inputData, inputLen, scanPos)
  let edgeCount = nextInt(inputData, inputLen, scanPos)

  var headEdge = newSeq[int32](nodeCount + 1)
  for i in 1 .. nodeCount:
    headEdge[i] = -1

  let dirEdgeCapacity = edgeCount * 2
  var edgeTo = newSeq[int32](dirEdgeCapacity)
  var edgeWeight = newSeq[int32](dirEdgeCapacity)
  var edgeNext = newSeq[int32](dirEdgeCapacity)
  var nextEdgeSlot = 0

  for i in 0 ..< edgeCount:
    let x = nextInt(inputData, inputLen, scanPos)
    let y = nextInt(inputData, inputLen, scanPos)
    let roadLength = nextInt(inputData, inputLen, scanPos)
    edgeTo[nextEdgeSlot] = int32(y)
    edgeWeight[nextEdgeSlot] = int32(roadLength)
    edgeNext[nextEdgeSlot] = headEdge[x]
    headEdge[x] = int32(nextEdgeSlot)
    inc nextEdgeSlot
    edgeTo[nextEdgeSlot] = int32(x)
    edgeWeight[nextEdgeSlot] = int32(roadLength)
    edgeNext[nextEdgeSlot] = headEdge[y]
    headEdge[y] = int32(nextEdgeSlot)
    inc nextEdgeSlot

  var distA = newSeq[int64](nodeCount + 1)
  var distB = newSeq[int64](nodeCount + 1)
  var distC = newSeq[int64](nodeCount + 1)
  var minHeap = newSeq[int64](dirEdgeCapacity + 16)

  runDijkstra(aptA, nodeCount, headEdge, edgeTo, edgeWeight, edgeNext, distA, minHeap)
  runDijkstra(aptB, nodeCount, headEdge, edgeTo, edgeWeight, edgeNext, distB, minHeap)
  runDijkstra(aptC, nodeCount, headEdge, edgeTo, edgeWeight, edgeNext, distC, minHeap)

  var orderByB = newSeq[int32](nodeCount)
  var orderByA = newSeq[int32](nodeCount)
  var scratch = newSeq[int32](nodeCount)
  for i in 0 ..< nodeCount:
    orderByB[i] = int32(i + 1)
    orderByA[i] = int32(i + 1)

  sortNodesByDist(orderByB, scratch, distB, nodeCount)

  var rankB = newSeq[int32](nodeCount + 1)
  var rankCount = 0
  var prevDistB: int64 = -1
  for i in 0 ..< nodeCount:
    let nodeId = int(orderByB[i])
    let currentDistB = distB[nodeId]
    if i == 0 or currentDistB != prevDistB:
      inc rankCount
      prevDistB = currentDistB
    rankB[nodeId] = int32(rankCount)

  sortNodesByDist(orderByA, scratch, distA, nodeCount)

  var fenwick = newSeq[int64](rankCount + 1)
  for i in 1 .. rankCount:
    fenwick[i] = InfDist

  var isBad = newSeq[bool](nodeCount + 1)
  var groupPos = 0
  while groupPos < nodeCount:
    let currentDistA = distA[int(orderByA[groupPos])]
    var groupEnd = groupPos + 1
    while groupEnd < nodeCount and distA[int(orderByA[groupEnd])] == currentDistA:
      inc groupEnd
    for i in groupPos ..< groupEnd:
      let nodeId = int(orderByA[i])
      let nodeRankB = int(rankB[nodeId])
      if nodeRankB > 1 and bitQuery(fenwick, nodeRankB - 1) < distC[nodeId]:
        isBad[nodeId] = true
    for i in groupPos ..< groupEnd:
      let nodeId = int(orderByA[i])
      bitUpdate(fenwick, int(rankB[nodeId]), rankCount, distC[nodeId])
    groupPos = groupEnd

  let queryCount = nextInt(inputData, inputLen, scanPos)
  var outputBuffer = newString(ChunkSize)
  var outputPos = 0

  for i in 0 ..< queryCount:
    let queryNode = nextInt(inputData, inputLen, scanPos)
    if outputPos + 4 > outputBuffer.len:
      flushOutput(outputBuffer, outputPos)
    if isBad[queryNode]:
      outputBuffer[outputPos] = 'N'
      outputBuffer[outputPos + 1] = 'O'
      outputBuffer[outputPos + 2] = '\n'
      outputPos += 3
    else:
      outputBuffer[outputPos] = 'Y'
      outputBuffer[outputPos + 1] = 'E'
      outputBuffer[outputPos + 2] = 'S'
      outputBuffer[outputPos + 3] = '\n'
      outputPos += 4

  flushOutput(outputBuffer, outputPos)

main()
{.pop.}
