{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const lastDigitValue = 57
const inputChunkBytes = 1 shl 20
const flushBlockBytes = 1 shl 18
const heapShift = 2
const outputPrefix = "Rafael will find his love for "
const outputSuffix = " RS2D.\n"

var inputBuffer: array[inputChunkBytes, char]
var inputPos = 0
var inputEnd = 0

proc refillBuffer() =
  inputEnd = stdin.readBuffer(addr inputBuffer[0], inputChunkBytes)
  inputPos = 0

proc nextInt(): int {.inline.} =
  var pos = inputPos
  var limit = inputEnd
  while true:
    if pos >= limit:
      refillBuffer()
      pos = 0
      limit = inputEnd
      if limit == 0:
        inputPos = 0
        return 0
    let code = int(inputBuffer[pos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    pos += 1
  var value = 0
  while true:
    if pos >= limit:
      refillBuffer()
      pos = 0
      limit = inputEnd
      if limit == 0:
        inputPos = 0
        return value
    let code = int(inputBuffer[pos])
    if code < firstDigitValue or code > lastDigitValue:
      inputPos = pos
      return value
    value = value * 10 + code - firstDigitValue
    pos += 1

var outputBuffer = ""

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var headEdge: seq[int32]
var headStamp: seq[int32]
var distValue: seq[int64]
var distStamp: seq[int32]
var edgeTo: seq[int32]
var edgeNext: seq[int32]
var edgeCost: seq[int32]
var heapNode: seq[int32]
var heapDist: seq[int64]
var currentStamp: int32 = 0

proc ensureNodes(count: int) =
  if headEdge.len <= count:
    let nextCap = count + 1
    headEdge.setLen nextCap
    headStamp.setLen nextCap
    distValue.setLen nextCap
    distStamp.setLen nextCap

proc ensureEdges(count: int) =
  if edgeTo.len < count:
    edgeTo.setLen count
    edgeNext.setLen count
    edgeCost.setLen count

proc solveInstance() =
  let nodeCount = nextInt()
  let edgeCount = nextInt()
  currentStamp += 1
  ensureNodes(nodeCount)
  ensureEdges(edgeCount)
  for edgeIndex in 0..<edgeCount:
    let fromNode = int32(nextInt())
    let toNode = int32(nextInt())
    let travelCost = int32(nextInt())
    edgeTo[edgeIndex] = toNode
    edgeCost[edgeIndex] = travelCost
    if headStamp[fromNode] == currentStamp:
      edgeNext[edgeIndex] = headEdge[fromNode]
    else:
      edgeNext[edgeIndex] = -1'i32
      headStamp[fromNode] = currentStamp
    headEdge[fromNode] = int32(edgeIndex)

  if nodeCount == 1:
    outputBuffer.add outputPrefix
    outputBuffer.add '0'
    outputBuffer.add outputSuffix
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
    return

  if heapNode.len < edgeCount + 2:
    heapNode.setLen edgeCount + 2
    heapDist.setLen edgeCount + 2

  distStamp[1] = currentStamp
  distValue[1] = 0'i64
  heapNode[0] = 1'i32
  heapDist[0] = 0'i64
  var heapSize = 1
  var answerCost = 0'i64
  let targetNode = int32(nodeCount)

  while heapSize > 0:
    let topNode = heapNode[0]
    let topDist = heapDist[0]
    heapSize -= 1
    if heapSize > 0:
      let lastNode = heapNode[heapSize]
      let lastDist = heapDist[heapSize]
      var hole = 0
      while true:
        let firstChild = (hole shl heapShift) + 1
        if firstChild >= heapSize:
          break
        var bestChild = firstChild
        var bestDist = heapDist[firstChild]
        if firstChild + 1 < heapSize and heapDist[firstChild + 1] < bestDist:
          bestDist = heapDist[firstChild + 1]
          bestChild = firstChild + 1
        if firstChild + 2 < heapSize and heapDist[firstChild + 2] < bestDist:
          bestDist = heapDist[firstChild + 2]
          bestChild = firstChild + 2
        if firstChild + 3 < heapSize and heapDist[firstChild + 3] < bestDist:
          bestDist = heapDist[firstChild + 3]
          bestChild = firstChild + 3
        if lastDist <= bestDist:
          break
        heapNode[hole] = heapNode[bestChild]
        heapDist[hole] = bestDist
        hole = bestChild
      heapNode[hole] = lastNode
      heapDist[hole] = lastDist

    if topDist != distValue[topNode]:
      continue
    if topNode == targetNode:
      answerCost = topDist
      break
    if headStamp[topNode] != currentStamp:
      continue
    var edgeIndex = headEdge[topNode]
    while edgeIndex >= 0'i32:
      let neighbor = edgeTo[edgeIndex]
      let candidateDist = topDist + int64(edgeCost[edgeIndex])
      if distStamp[neighbor] != currentStamp or candidateDist < distValue[neighbor]:
        distStamp[neighbor] = currentStamp
        distValue[neighbor] = candidateDist
        var hole = heapSize
        heapSize += 1
        while hole > 0:
          let parent = (hole - 1) shr heapShift
          if candidateDist >= heapDist[parent]:
            break
          heapNode[hole] = heapNode[parent]
          heapDist[hole] = heapDist[parent]
          hole = parent
        heapNode[hole] = neighbor
        heapDist[hole] = candidateDist
      edgeIndex = edgeNext[edgeIndex]

  outputBuffer.add outputPrefix
  outputBuffer.add $answerCost
  outputBuffer.add outputSuffix
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

let caseCount = nextInt()
for j in 0..<caseCount:
  solveInstance()
flushOutput()
