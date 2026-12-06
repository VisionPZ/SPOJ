{.push checks: off.}
{.passC: "-O3".}

const inputBlockBytes = 1 shl 20
const outputBlockBytes = 1 shl 21
const digitMark = 48

var outputBuffer = newString(outputBlockBytes)
var outputBytes = cast[ptr UncheckedArray[char]](addr outputBuffer[0])
var outputPos = 0

proc flushOutput() =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputPos)
    outputPos = 0

proc appendChar(value: char) =
  if outputPos + 24 > outputBuffer.len:
    flushOutput()
  outputBytes[outputPos] = value
  outputPos += 1

const digitPair = block:
  var table: array[100, array[2, char]]
  for pairValue in 0 .. 99:
    table[pairValue][0] = char(pairValue div 10 + digitMark)
    table[pairValue][1] = char(pairValue mod 10 + digitMark)
  table

proc appendInt(value: int64) =
  if outputPos + 24 > outputBuffer.len:
    flushOutput()
  var digitBuffer: array[24, char]
  var digitCount = 0
  if value == 0:
    digitBuffer[0] = '0'
    digitCount = 1
  else:
    var remaining = uint64(value)
    while remaining >= 100'u64:
      let pairValue = int(remaining mod 100'u64)
      remaining = remaining div 100'u64
      digitBuffer[digitCount] = digitPair[pairValue][1]
      digitBuffer[digitCount + 1] = digitPair[pairValue][0]
      digitCount += 2
    let tailValue = int(remaining)
    if tailValue >= 10:
      digitBuffer[digitCount] = digitPair[tailValue][1]
      digitBuffer[digitCount + 1] = digitPair[tailValue][0]
      digitCount += 2
    else:
      digitBuffer[digitCount] = char(tailValue + digitMark)
      digitCount += 1
  var digitIndex = digitCount - 1
  while digitIndex >= 0:
    outputBytes[outputPos] = digitBuffer[digitIndex]
    outputPos += 1
    digitIndex -= 1

proc nextInt(bytes: ptr UncheckedArray[char], length: int, pos: var int): int {.inline.} =
  while pos < length and (bytes[pos] < '0' or bytes[pos] > '9'):
    pos += 1
  var value = 0
  while pos < length and bytes[pos] >= '0' and bytes[pos] <= '9':
    value = value * 10 + int(bytes[pos]) - digitMark
    pos += 1
  return value

proc farthestWalk(nodeCount: int, head: seq[int32], neighborNode: seq[int32], nextEdge: seq[int32], edgeWeight: seq[int64], startNode: int, distances: var seq[int64]): int =
  for nodeIndex in 0 .. nodeCount:
    distances[nodeIndex] = -1
  var walkStack = newSeq[int32](nodeCount + 1)
  var stackTop = 0
  walkStack[0] = int32(startNode)
  distances[startNode] = 0
  var farthestNode = startNode
  while stackTop >= 0:
    let currentNode = int(walkStack[stackTop])
    stackTop -= 1
    if distances[currentNode] > distances[farthestNode]:
      farthestNode = currentNode
    var edgeIndex = head[currentNode]
    while edgeIndex != -1:
      let neighbor = int(neighborNode[edgeIndex])
      if distances[neighbor] < 0:
        distances[neighbor] = distances[currentNode] + edgeWeight[edgeIndex]
        stackTop += 1
        walkStack[stackTop] = int32(neighbor)
      edgeIndex = nextEdge[edgeIndex]
  return farthestNode

proc run() =
  var inputData = newString(inputBlockBytes)
  let declaredSize = stdin.getFileSize()
  if declaredSize > int64(inputData.len):
    inputData.setLen(int(declaredSize) + 8)
  var totalBytes = 0
  while true:
    if totalBytes == inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = stdin.readBuffer(addr inputData[totalBytes], inputData.len - totalBytes)
    if bytesRead <= 0:
      break
    totalBytes = totalBytes + bytesRead
  inputData.setLen(totalBytes)
  let inputBytes = cast[ptr UncheckedArray[char]](unsafeAddr inputData[0])
  let inputLength = inputData.len

  var scanPos = 0
  let caseCount = nextInt(inputBytes, inputLength, scanPos)
  for caseIndex in 0 .. caseCount - 1:
    let nodeCount = nextInt(inputBytes, inputLength, scanPos)
    var head = newSeq[int32](nodeCount + 1)
    for nodeIndex in 0 .. nodeCount:
      head[nodeIndex] = -1
    let edgeSlots = 2 * (nodeCount - 1)
    var neighborNode = newSeq[int32](edgeSlots)
    var nextEdge = newSeq[int32](edgeSlots)
    var edgeWeight = newSeq[int64](edgeSlots)
    var edgeIndex = 0
    for edgeNumber in 0 .. nodeCount - 2:
      let firstNode = nextInt(inputBytes, inputLength, scanPos)
      let secondNode = nextInt(inputBytes, inputLength, scanPos)
      let dogCount = int64(nextInt(inputBytes, inputLength, scanPos))
      neighborNode[edgeIndex] = int32(secondNode)
      edgeWeight[edgeIndex] = dogCount
      nextEdge[edgeIndex] = head[firstNode]
      head[firstNode] = int32(edgeIndex)
      edgeIndex += 1
      neighborNode[edgeIndex] = int32(firstNode)
      edgeWeight[edgeIndex] = dogCount
      nextEdge[edgeIndex] = head[secondNode]
      head[secondNode] = int32(edgeIndex)
      edgeIndex += 1
    var fromFirstEnd = newSeq[int64](nodeCount + 1)
    var fromSecondEnd = newSeq[int64](nodeCount + 1)
    let firstEnd = farthestWalk(nodeCount, head, neighborNode, nextEdge, edgeWeight, 1, fromFirstEnd)
    let secondEnd = farthestWalk(nodeCount, head, neighborNode, nextEdge, edgeWeight, firstEnd, fromFirstEnd)
    discard farthestWalk(nodeCount, head, neighborNode, nextEdge, edgeWeight, secondEnd, fromSecondEnd)
    for nodeIndex in 1 .. nodeCount:
      if nodeIndex > 1:
        appendChar(' ')
      if fromFirstEnd[nodeIndex] > fromSecondEnd[nodeIndex]:
        appendInt(fromFirstEnd[nodeIndex])
      else:
        appendInt(fromSecondEnd[nodeIndex])
    appendChar('\n')

  flushOutput()

run()
