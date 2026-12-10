{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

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

let platformLength = nextInt(inputData, scanPos)
let platformDepth = nextInt(inputData, scanPos)
let blockCount = nextInt(inputData, scanPos)

var gridSize = 1
var treeDepth = 0
while gridSize < platformLength or gridSize < platformDepth:
  gridSize *= 2
  treeDepth += 1

let nodeStride = 2 * gridSize
let totalSlots = nodeStride * nodeStride

var coverTag = newSeq[int32](totalSlots)
var coverMax = newSeq[int32](totalSlots)
var supportTag = newSeq[int32](totalSlots)
var supportMax = newSeq[int32](totalSlots)

proc pushSlot(tag, tree: var seq[int32], base, node: int) {.inline.} =
  let pending = tag[base + node]
  if pending > 0:
    let leftChild = 2 * node
    let rightChild = leftChild + 1
    if pending > tag[base + leftChild]: tag[base + leftChild] = pending
    if pending > tree[base + leftChild]: tree[base + leftChild] = pending
    if pending > tag[base + rightChild]: tag[base + rightChild] = pending
    if pending > tree[base + rightChild]: tree[base + rightChild] = pending

proc pullSlot(tag, tree: var seq[int32], base, node: int) {.inline.} =
  var highest = tree[base + 2 * node]
  if tree[base + 2 * node + 1] > highest: highest = tree[base + 2 * node + 1]
  if tag[base + node] > highest: highest = tag[base + node]
  tree[base + node] = highest

proc raiseRange(tag, tree: var seq[int32], base, queryLow, queryHigh, value: int) =
  var leftIndex = queryLow + gridSize
  var rightIndex = queryHigh + gridSize
  for level in countdown(treeDepth, 1):
    if ((leftIndex shr level) shl level) != leftIndex:
      pushSlot(tag, tree, base, leftIndex shr level)
    if ((rightIndex shr level) shl level) != rightIndex:
      pushSlot(tag, tree, base, (rightIndex - 1) shr level)
  let startLeft = leftIndex
  let startRight = rightIndex
  while leftIndex < rightIndex:
    if (leftIndex and 1) == 1:
      if value > int(tag[base + leftIndex]): tag[base + leftIndex] = int32(value)
      if value > int(tree[base + leftIndex]): tree[base + leftIndex] = int32(value)
      leftIndex += 1
    if (rightIndex and 1) == 1:
      rightIndex -= 1
      if value > int(tag[base + rightIndex]): tag[base + rightIndex] = int32(value)
      if value > int(tree[base + rightIndex]): tree[base + rightIndex] = int32(value)
    leftIndex = leftIndex shr 1
    rightIndex = rightIndex shr 1
  leftIndex = startLeft
  rightIndex = startRight
  for level in 1 .. treeDepth:
    if ((leftIndex shr level) shl level) != leftIndex:
      pullSlot(tag, tree, base, leftIndex shr level)
    if ((rightIndex shr level) shl level) != rightIndex:
      pullSlot(tag, tree, base, (rightIndex - 1) shr level)

proc bestRange(tag, tree: var seq[int32], base, queryLow, queryHigh: int): int =
  var leftIndex = queryLow + gridSize
  var rightIndex = queryHigh + gridSize
  for level in countdown(treeDepth, 1):
    if ((leftIndex shr level) shl level) != leftIndex:
      pushSlot(tag, tree, base, leftIndex shr level)
    if ((rightIndex shr level) shl level) != rightIndex:
      pushSlot(tag, tree, base, (rightIndex - 1) shr level)
  var highest = 0
  while leftIndex < rightIndex:
    if (leftIndex and 1) == 1:
      if int(tree[base + leftIndex]) > highest:
        highest = int(tree[base + leftIndex])
      leftIndex += 1
    if (rightIndex and 1) == 1:
      rightIndex -= 1
      if int(tree[base + rightIndex]) > highest:
        highest = int(tree[base + rightIndex])
    leftIndex = leftIndex shr 1
    rightIndex = rightIndex shr 1
  return highest

proc raiseRectangle(node, lowEdge, highEdge, queryLeft, queryRight,
                    queryTop, queryBottom, value: int) =
  if queryRight <= lowEdge or queryLeft >= highEdge:
    return
  let base = node * nodeStride
  raiseRange(supportTag, supportMax, base, queryTop, queryBottom, value)
  if queryLeft <= lowEdge and highEdge <= queryRight:
    raiseRange(coverTag, coverMax, base, queryTop, queryBottom, value)
    return
  let middleEdge = (lowEdge + highEdge) div 2
  raiseRectangle(2 * node, lowEdge, middleEdge, queryLeft, queryRight,
                 queryTop, queryBottom, value)
  raiseRectangle(2 * node + 1, middleEdge, highEdge, queryLeft, queryRight,
                 queryTop, queryBottom, value)

proc bestRectangle(node, lowEdge, highEdge, queryLeft, queryRight,
                   queryTop, queryBottom: int): int =
  if queryRight <= lowEdge or queryLeft >= highEdge:
    return 0
  let base = node * nodeStride
  if queryLeft <= lowEdge and highEdge <= queryRight:
    return bestRange(supportTag, supportMax, base, queryTop, queryBottom)
  var highest = bestRange(coverTag, coverMax, base, queryTop, queryBottom)
  let middleEdge = (lowEdge + highEdge) div 2
  let other = bestRectangle(2 * node, lowEdge, middleEdge, queryLeft, queryRight,
                            queryTop, queryBottom)
  if other > highest:
    highest = other
  let last = bestRectangle(2 * node + 1, middleEdge, highEdge, queryLeft, queryRight,
                           queryTop, queryBottom)
  if last > highest:
    highest = last
  return highest

for blockIndex in 0 .. blockCount - 1:
  let blockLength = nextInt(inputData, scanPos)
  let blockDepth = nextInt(inputData, scanPos)
  let blockHeight = nextInt(inputData, scanPos)
  let startX = nextInt(inputData, scanPos)
  let startY = nextInt(inputData, scanPos)
  let supportHeight = bestRectangle(1, 0, gridSize, startX, startX + blockLength,
                                    startY, startY + blockDepth)
  raiseRectangle(1, 0, gridSize, startX, startX + blockLength,
                 startY, startY + blockDepth, supportHeight + blockHeight)

appendOutput($(int(supportMax[nodeStride + 1])))
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
