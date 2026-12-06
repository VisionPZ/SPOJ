{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const heavyUpdateCount = 3000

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
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let elementCount = nextInt(inputData, scanPos)
var currentValues = newSeq[int32](elementCount)
var initialValues = newSeq[int32](elementCount)
for elementIndex in 0 .. elementCount - 1:
  let value = int32(nextInt(inputData, scanPos))
  currentValues[elementIndex] = value
  initialValues[elementIndex] = value

let queryCount = nextInt(inputData, scanPos)
var queryType = newSeq[int32](queryCount)
var queryFirst = newSeq[int32](queryCount)
var querySecond = newSeq[int32](queryCount)
var queryThird = newSeq[int32](queryCount)
var updateCountPerPosition = newSeq[int32](elementCount)
for queryIndex in 0 .. queryCount - 1:
  let kind = nextInt(inputData, scanPos)
  queryType[queryIndex] = int32(kind)
  queryFirst[queryIndex] = int32(nextInt(inputData, scanPos))
  querySecond[queryIndex] = int32(nextInt(inputData, scanPos))
  if kind == 0:
    queryThird[queryIndex] = int32(nextInt(inputData, scanPos))
  else:
    updateCountPerPosition[int(queryFirst[queryIndex]) - 1] += 1

var heavySlot = newSeq[int32](elementCount)
for elementIndex in 0 .. elementCount - 1:
  heavySlot[elementIndex] = -1
var heavyPositions = newSeq[int32](0)
for elementIndex in 0 .. elementCount - 1:
  if int(updateCountPerPosition[elementIndex]) > heavyUpdateCount:
    heavySlot[elementIndex] = int32(heavyPositions.len)
    heavyPositions.add int32(elementIndex)

var possibleStart = newSeq[int](elementCount)
var possibleTotal = 0
for elementIndex in 0 .. elementCount - 1:
  possibleStart[elementIndex] = possibleTotal
  if heavySlot[elementIndex] >= 0:
    possibleTotal += 1
  else:
    possibleTotal += 1 + int(updateCountPerPosition[elementIndex])
var possibleValues = newSeq[int32](possibleTotal)
var nextFreeSlot = newSeq[int](elementCount)
for elementIndex in 0 .. elementCount - 1:
  possibleValues[possibleStart[elementIndex]] = initialValues[elementIndex]
  nextFreeSlot[elementIndex] = possibleStart[elementIndex] + 1
for queryIndex in 0 .. queryCount - 1:
  if queryType[queryIndex] == 1:
    let position = int(queryFirst[queryIndex]) - 1
    if heavySlot[position] < 0:
      possibleValues[nextFreeSlot[position]] = querySecond[queryIndex]
      nextFreeSlot[position] += 1

proc sortSmallRange(values: var seq[int32], start: int, length: int) =
  var currentIndex = start + 1
  let endIndex = start + length
  while currentIndex < endIndex:
    let key = values[currentIndex]
    var holeIndex = currentIndex
    while holeIndex > start and values[holeIndex - 1] > key:
      values[holeIndex] = values[holeIndex - 1]
      holeIndex -= 1
    values[holeIndex] = key
    currentIndex += 1

for elementIndex in 0 .. elementCount - 1:
  if heavySlot[elementIndex] >= 0:
    sortSmallRange(possibleValues, possibleStart[elementIndex], 1)
  else:
    sortSmallRange(possibleValues, possibleStart[elementIndex], 1 + int(updateCountPerPosition[elementIndex]))

let nodeCount = 2 * elementCount
var nodeStart = newSeq[int32](nodeCount)
var nodeListLength = newSeq[int32](nodeCount)
var nodeRangeLength = newSeq[int32](nodeCount)
for elementIndex in 0 .. elementCount - 1:
  let leafNode = elementCount + elementIndex
  if heavySlot[elementIndex] >= 0:
    nodeListLength[leafNode] = 1
  else:
    nodeListLength[leafNode] = int32(1 + int(updateCountPerPosition[elementIndex]))
  nodeRangeLength[leafNode] = 1
var nodeIndex = elementCount - 1
while nodeIndex >= 1:
  nodeListLength[nodeIndex] = nodeListLength[2 * nodeIndex] + nodeListLength[2 * nodeIndex + 1]
  nodeRangeLength[nodeIndex] = nodeRangeLength[2 * nodeIndex] + nodeRangeLength[2 * nodeIndex + 1]
  nodeIndex -= 1
var slotTotal = 0
nodeIndex = 0
while nodeIndex < nodeCount:
  nodeStart[nodeIndex] = int32(slotTotal)
  slotTotal += int(nodeListLength[nodeIndex])
  nodeIndex += 1

var nodeValues = newSeq[int32](slotTotal)
var nodeCounts = newSeq[int32](slotTotal)
var slotToParent = newSeq[int32](slotTotal)
for elementIndex in 0 .. elementCount - 1:
  let leafNode = elementCount + elementIndex
  let base = int(nodeStart[leafNode])
  let length = int(nodeListLength[leafNode])
  let sourceStart = possibleStart[elementIndex]
  var offset = 0
  while offset < length:
    nodeValues[base + offset] = possibleValues[sourceStart + offset]
    nodeCounts[base + offset] = 0
    offset += 1
  let initialValue = initialValues[elementIndex]
  var initialSlot = 0
  while nodeValues[base + initialSlot] != initialValue:
    initialSlot += 1
  nodeCounts[base + initialSlot] = 1

proc mergeNode(nodeIndex: int) =
  let leftNode = 2 * nodeIndex
  let rightNode = leftNode + 1
  var leftPos = int(nodeStart[leftNode])
  var rightPos = int(nodeStart[rightNode])
  let leftEnd = leftPos + int(nodeListLength[leftNode])
  let rightEnd = rightPos + int(nodeListLength[rightNode])
  let outBase = int(nodeStart[nodeIndex])
  var outPos = outBase
  while leftPos < leftEnd and rightPos < rightEnd:
    if nodeValues[leftPos] <= nodeValues[rightPos]:
      nodeValues[outPos] = nodeValues[leftPos]
      nodeCounts[outPos] = nodeCounts[leftPos]
      slotToParent[leftPos] = int32(outPos - outBase)
      leftPos += 1
    else:
      nodeValues[outPos] = nodeValues[rightPos]
      nodeCounts[outPos] = nodeCounts[rightPos]
      slotToParent[rightPos] = int32(outPos - outBase)
      rightPos += 1
    outPos += 1
  while leftPos < leftEnd:
    nodeValues[outPos] = nodeValues[leftPos]
    nodeCounts[outPos] = nodeCounts[leftPos]
    slotToParent[leftPos] = int32(outPos - outBase)
    leftPos += 1
    outPos += 1
  while rightPos < rightEnd:
    nodeValues[outPos] = nodeValues[rightPos]
    nodeCounts[outPos] = nodeCounts[rightPos]
    slotToParent[rightPos] = int32(outPos - outBase)
    rightPos += 1
    outPos += 1

nodeIndex = elementCount - 1
while nodeIndex >= 1:
  mergeNode(nodeIndex)
  nodeIndex -= 1

nodeIndex = 1
while nodeIndex < nodeCount:
  let base = int(nodeStart[nodeIndex])
  let length = int(nodeListLength[nodeIndex])
  var offset = 1
  while offset <= length:
    let parentOffset = offset + (offset and -offset)
    if parentOffset <= length:
      nodeCounts[base + parentOffset - 1] += nodeCounts[base + offset - 1]
    offset += 1
  nodeIndex += 1

proc lowerBoundNode(nodeIndex: int, target: int32): int =
  let base = int(nodeStart[nodeIndex])
  var lowIndex = 0
  var highIndex = int(nodeListLength[nodeIndex])
  while lowIndex < highIndex:
    let middleIndex = (lowIndex + highIndex) shr 1
    if nodeValues[base + middleIndex] < target:
      lowIndex = middleIndex + 1
    else:
      highIndex = middleIndex
  return lowIndex

proc fenwickPrefix(nodeIndex: int, count: int): int =
  let base = int(nodeStart[nodeIndex])
  var index = count
  var total = 0
  while index > 0:
    total += int(nodeCounts[base + index - 1])
    index -= index and -index
  return total

proc nodeContribution(nodeIndex: int, threshold: int32): int =
  let cut = lowerBoundNode(nodeIndex, threshold)
  let full = int(nodeRangeLength[nodeIndex])
  if cut == 0:
    return full
  if cut == int(nodeListLength[nodeIndex]):
    return 0
  return full - fenwickPrefix(nodeIndex, cut)

proc countAtLeast(leftPosition: int, rightPosition: int, threshold: int32): int =
  var leftNode = leftPosition + elementCount
  var rightNode = rightPosition + elementCount + 1
  var answer = 0
  while leftNode < rightNode:
    if (leftNode and 1) == 1:
      answer += nodeContribution(leftNode, threshold)
      leftNode += 1
    if (rightNode and 1) == 1:
      rightNode -= 1
      answer += nodeContribution(rightNode, threshold)
    leftNode = leftNode shr 1
    rightNode = rightNode shr 1
  return answer

proc assignValue(position: int, newValue: int32) =
  let oldValue = currentValues[position]
  if oldValue == newValue:
    return
  currentValues[position] = newValue
  var nodeIndex = position + elementCount
  var oldSlot = lowerBoundNode(nodeIndex, oldValue)
  var newSlot = lowerBoundNode(nodeIndex, newValue)
  while true:
    let base = int(nodeStart[nodeIndex])
    let length = int(nodeListLength[nodeIndex])
    var removeIndex = oldSlot + 1
    while removeIndex <= length:
      nodeCounts[base + removeIndex - 1] -= 1
      removeIndex += removeIndex and -removeIndex
    var insertIndex = newSlot + 1
    while insertIndex <= length:
      nodeCounts[base + insertIndex - 1] += 1
      insertIndex += insertIndex and -insertIndex
    if nodeIndex == 1:
      break
    oldSlot = int(slotToParent[base + oldSlot])
    newSlot = int(slotToParent[base + newSlot])
    nodeIndex = nodeIndex shr 1

for queryIndex in 0 .. queryCount - 1:
  if queryType[queryIndex] == 0:
    let leftPosition = int(queryFirst[queryIndex]) - 1
    let rightPosition = int(querySecond[queryIndex]) - 1
    let threshold = queryThird[queryIndex]
    var answer = countAtLeast(leftPosition, rightPosition, threshold)
    if heavyPositions.len > 0:
      for heavyEntry in 0 .. heavyPositions.len - 1:
        let position = int(heavyPositions[heavyEntry])
        if position >= leftPosition and position <= rightPosition:
          if currentValues[position] >= threshold:
            answer += 1
          if initialValues[position] >= threshold:
            answer -= 1
    appendOutput($answer)
    outputBuffer.add '\n'
  else:
    let position = int(queryFirst[queryIndex]) - 1
    if heavySlot[position] >= 0:
      currentValues[position] = querySecond[queryIndex]
    else:
      assignValue(position, querySecond[queryIndex])

stdout.write outputBuffer
outputBuffer.setLen 0
