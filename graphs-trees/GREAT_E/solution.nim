{.push checks: off.}
{.passC: "-O3".}

const infTime = 4_000_000_000_000_000_000'i64
const firstDigitCode = 48
const readChunkBytes = 1 shl 18
const flushBlockBytes = 1 shl 18

var headEdge: seq[int]
var edgeTo: seq[int]
var edgeNext: seq[int]
var edgeWeight: seq[int64]
var edgeLimit: seq[int64]
var latestTime: seq[int64]
var bfsQueue: seq[int]
var heapNode: seq[int]
var heapKey: seq[int64]
var edgeUsed = 0
var heapSize = 0

proc readAllStdin(): string =
  var inputData = newString(readChunkBytes)
  var inputLen = 0
  while true:
    let freeBytes = inputData.len - inputLen
    if freeBytes < readChunkBytes:
      var growBytes = inputData.len
      if growBytes < readChunkBytes:
        growBytes = readChunkBytes
      inputData.setLen(inputData.len + growBytes)
    let gotBytes = stdin.readBuffer(addr inputData[inputLen], readChunkBytes)
    if gotBytes <= 0:
      break
    inputLen += gotBytes
  inputData.setLen(inputLen)
  result = inputData

proc skipSpaces(inputData: string, scanPos: var int) =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos

proc readInt64(inputData: string, scanPos: var int): int64 =
  skipSpaces(inputData, scanPos)
  let dataLen = inputData.len
  var isNegative = false
  if scanPos < dataLen and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var value = 0'i64
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + int64(int(ch) - firstDigitCode)
    inc scanPos
  if isNegative:
    result = -value
  else:
    result = value

proc readDeadline(inputData: string, scanPos: var int): int64 =
  skipSpaces(inputData, scanPos)
  let dataLen = inputData.len
  if scanPos < dataLen and (inputData[scanPos] == 'I' or inputData[scanPos] == 'i'):
    while scanPos < dataLen and inputData[scanPos] > ' ':
      inc scanPos
    return infTime
  result = readInt64(inputData, scanPos)

proc addDirectedEdge(fromNode: int, toNode: int, weightVal: int64, limitVal: int64) =
  edgeTo[edgeUsed] = toNode
  edgeNext[edgeUsed] = headEdge[fromNode]
  edgeWeight[edgeUsed] = weightVal
  edgeLimit[edgeUsed] = limitVal
  headEdge[fromNode] = edgeUsed
  inc edgeUsed

proc ensureCapacity(nodeCount: int, maxDirectedEdges: int) =
  if headEdge.len < nodeCount:
    headEdge.setLen(nodeCount)
    latestTime.setLen(nodeCount)
    bfsQueue.setLen(nodeCount)
  if edgeTo.len < maxDirectedEdges:
    edgeTo.setLen(maxDirectedEdges)
    edgeNext.setLen(maxDirectedEdges)
    edgeWeight.setLen(maxDirectedEdges)
    edgeLimit.setLen(maxDirectedEdges)
  if heapNode.len < maxDirectedEdges + 4:
    heapNode.setLen(maxDirectedEdges + 4)
    heapKey.setLen(maxDirectedEdges + 4)

proc heapPush(nodeId: int, priorityKey: int64) =
  inc heapSize
  var curIdx = heapSize
  if curIdx >= heapNode.len:
    let nextLen = heapNode.len * 2
    heapNode.setLen(nextLen)
    heapKey.setLen(nextLen)
  while curIdx > 1:
    let parentIdx = curIdx shr 1
    if heapKey[parentIdx] >= priorityKey:
      break
    heapNode[curIdx] = heapNode[parentIdx]
    heapKey[curIdx] = heapKey[parentIdx]
    curIdx = parentIdx
  heapNode[curIdx] = nodeId
  heapKey[curIdx] = priorityKey

proc heapPop(poppedNode: var int, poppedKey: var int64) =
  poppedNode = heapNode[1]
  poppedKey = heapKey[1]
  let lastNode = heapNode[heapSize]
  let lastKey = heapKey[heapSize]
  dec heapSize
  var curIdx = 1
  while true:
    let leftIdx = curIdx shl 1
    if leftIdx > heapSize:
      break
    var bestIdx = leftIdx
    let rightIdx = leftIdx + 1
    if rightIdx <= heapSize and heapKey[rightIdx] > heapKey[leftIdx]:
      bestIdx = rightIdx
    if heapKey[bestIdx] <= lastKey:
      break
    heapNode[curIdx] = heapNode[bestIdx]
    heapKey[curIdx] = heapKey[bestIdx]
    curIdx = bestIdx
  heapNode[curIdx] = lastNode
  heapKey[curIdx] = lastKey

proc solveCase(nodeCount: int, startNode: int, targetNode: int, maxWait: int64): int64 =
  if startNode == targetNode:
    return maxWait
  for i in 0 ..< nodeCount:
    latestTime[i] = 0'i64
  latestTime[targetNode] = infTime
  var queueHead = 0
  var queueTail = 0
  bfsQueue[queueTail] = targetNode
  inc queueTail
  while queueHead < queueTail:
    let curNode = bfsQueue[queueHead]
    inc queueHead
    var edgeIdx = headEdge[curNode]
    while edgeIdx != -1:
      if edgeLimit[edgeIdx] == infTime:
        let nextNode = edgeTo[edgeIdx]
        if latestTime[nextNode] < infTime:
          latestTime[nextNode] = infTime
          if nextNode == startNode:
            return maxWait
          bfsQueue[queueTail] = nextNode
          inc queueTail
      edgeIdx = edgeNext[edgeIdx]
  heapSize = 0
  for i in 0 ..< queueTail:
    let curNode = bfsQueue[i]
    var edgeIdx = headEdge[curNode]
    while edgeIdx != -1:
      let curLimit = edgeLimit[edgeIdx]
      if curLimit < infTime:
        let nextNode = edgeTo[edgeIdx]
        let candTime = curLimit - edgeWeight[edgeIdx]
        if candTime > latestTime[nextNode]:
          latestTime[nextNode] = candTime
          heapPush(nextNode, candTime)
      edgeIdx = edgeNext[edgeIdx]
  while heapSize > 0:
    var curNode = 0
    var curTime = 0'i64
    heapPop(curNode, curTime)
    if curTime != latestTime[curNode]:
      continue
    if curNode == startNode:
      if curTime < maxWait:
        return curTime
      return maxWait
    var edgeIdx = headEdge[curNode]
    while edgeIdx != -1:
      let nextNode = edgeTo[edgeIdx]
      var effLimit = curTime
      let curLimit = edgeLimit[edgeIdx]
      if curLimit < effLimit:
        effLimit = curLimit
      let candTime = effLimit - edgeWeight[edgeIdx]
      if candTime > latestTime[nextNode]:
        latestTime[nextNode] = candTime
        heapPush(nextNode, candTime)
      edgeIdx = edgeNext[edgeIdx]
  let finalTime = latestTime[startNode]
  if finalTime > maxWait:
    return maxWait
  result = finalTime

proc main() =
  let inputData = readAllStdin()
  var scanPos = 0
  let caseCount = int(readInt64(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes + 128)
  for caseIdx in 1 .. caseCount:
    let nodeCount = int(readInt64(inputData, scanPos))
    let edgeCount = int(readInt64(inputData, scanPos))
    let maxWait = readInt64(inputData, scanPos)
    ensureCapacity(nodeCount, edgeCount * 2)
    for i in 0 ..< nodeCount:
      headEdge[i] = -1
    edgeUsed = 0
    for i in 0 ..< edgeCount:
      let firstNode = int(readInt64(inputData, scanPos))
      let secondNode = int(readInt64(inputData, scanPos))
      let weightVal = readInt64(inputData, scanPos)
      let rawDeadline = readDeadline(inputData, scanPos)
      if firstNode == secondNode:
        continue
      var limitVal = infTime
      if rawDeadline < infTime:
        limitVal = rawDeadline - 1
        if limitVal - weightVal <= 0:
          continue
      addDirectedEdge(firstNode, secondNode, weightVal, limitVal)
      addDirectedEdge(secondNode, firstNode, weightVal, limitVal)
    let startNode = int(readInt64(inputData, scanPos))
    let targetNode = int(readInt64(inputData, scanPos))
    let bestWait = solveCase(nodeCount, startNode, targetNode, maxWait)
    outputBuffer.add("Case #")
    outputBuffer.add($caseIdx)
    if bestWait > 0:
      outputBuffer.add(": Primo can escape in ")
      outputBuffer.add($bestWait)
      outputBuffer.add(" minute(s)\n")
    else:
      outputBuffer.add(": Primo can't escape\n")
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
