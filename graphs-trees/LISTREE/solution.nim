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

proc segmentSet(tree: var seq[int], size: int, pos: int, value: int) =
  var node = pos + size
  if value > tree[node]:
    tree[node] = value
  node = node shr 1
  while node > 0:
    var best = tree[node shl 1]
    if tree[node shl 1 or 1] > best:
      best = tree[node shl 1 or 1]
    tree[node] = best
    node = node shr 1

proc segmentRange(tree: seq[int], size: int, left: int, right: int): int =
  if left > right:
    return 0
  var low = left + size
  var high = right + size + 1
  var best = 0
  while low < high:
    if (low and 1) == 1:
      if tree[low] > best:
        best = tree[low]
      low += 1
    if (high and 1) == 1:
      high -= 1
      if tree[high] > best:
        best = tree[high]
    low = low shr 1
    high = high shr 1
  return best

proc coverUpdate(tree: var seq[int], size: int, left: int, right: int, value: int) =
  var low = left + size
  var high = right + size + 1
  while low < high:
    if (low and 1) == 1:
      if value > tree[low]:
        tree[low] = value
      low += 1
    if (high and 1) == 1:
      high -= 1
      if value > tree[high]:
        tree[high] = value
    low = low shr 1
    high = high shr 1

proc coverQuery(tree: seq[int], size: int, pos: int): int =
  var node = pos + size
  var best = 0
  while node > 0:
    if tree[node] > best:
      best = tree[node]
    node = node shr 1
  return best

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. caseCount:
  let vertexCount = nextInt(inputData, scanPos)
  var treeHead = newSeq[int](vertexCount + 1)
  for vertexIndex in 0 .. vertexCount:
    treeHead[vertexIndex] = -1
  var treeNext = newSeq[int](2 * (vertexCount - 1) + 2)
  var treeTo = newSeq[int](2 * (vertexCount - 1) + 2)
  var edgeCursor = 0
  for edgeIndex in 0 .. vertexCount - 2:
    let firstVertex = nextInt(inputData, scanPos)
    let secondVertex = nextInt(inputData, scanPos)
    treeTo[edgeCursor] = secondVertex
    treeNext[edgeCursor] = treeHead[firstVertex]
    treeHead[firstVertex] = edgeCursor
    edgeCursor += 1
    treeTo[edgeCursor] = firstVertex
    treeNext[edgeCursor] = treeHead[secondVertex]
    treeHead[secondVertex] = edgeCursor
    edgeCursor += 1

  var parentVertex = newSeq[int](vertexCount + 1)
  var entryPos = newSeq[int](vertexCount + 1)
  var exitPos = newSeq[int](vertexCount + 1)
  var preorder = newSeq[int](vertexCount)
  var stack = newSeq[int](vertexCount)
  var stackTop = 0
  stack[0] = 1
  stackTop = 1
  var orderCount = 0
  while stackTop > 0:
    stackTop -= 1
    let vertex = stack[stackTop]
    entryPos[vertex] = orderCount
    preorder[orderCount] = vertex
    orderCount += 1
    var edge = treeHead[vertex]
    while edge != -1:
      let neighbor = treeTo[edge]
      if neighbor != parentVertex[vertex]:
        parentVertex[neighbor] = vertex
        stack[stackTop] = neighbor
        stackTop += 1
      edge = treeNext[edge]

  for orderIndex in countdown(vertexCount - 1, 0):
    let vertex = preorder[orderIndex]
    exitPos[vertex] = entryPos[vertex]
    var edge = treeHead[vertex]
    while edge != -1:
      let neighbor = treeTo[edge]
      if neighbor != parentVertex[vertex] and exitPos[neighbor] > exitPos[vertex]:
        exitPos[vertex] = exitPos[neighbor]
      edge = treeNext[edge]

  var segmentSize = 1
  while segmentSize < vertexCount:
    segmentSize = segmentSize shl 1
  var prefixTree = newSeq[int](2 * segmentSize)
  var exitTree = newSeq[int](2 * segmentSize)
  var ancestorTree = newSeq[int](2 * segmentSize)
  var parentValue = newSeq[int](vertexCount + 1)
  var parentState = newSeq[int](vertexCount + 1)
  var childState = newSeq[int](vertexCount + 1)
  var answer = 1

  for vertex in 1 .. vertexCount:
    var outside = coverQuery(ancestorTree, segmentSize, entryPos[vertex])
    var candidate = segmentRange(exitTree, segmentSize, 0, entryPos[vertex] - 1)
    if candidate > outside:
      outside = candidate
    candidate = segmentRange(prefixTree, segmentSize, exitPos[vertex] + 1, vertexCount - 1)
    if candidate > outside:
      outside = candidate
    candidate = segmentRange(prefixTree, segmentSize, entryPos[vertex], exitPos[vertex])
    var chainHere = 1
    if outside > candidate:
      chainHere += outside
    else:
      chainHere += candidate
    if chainHere > answer:
      answer = chainHere
    parentState[vertex] = 1 + outside
    var bestFirst = 0
    var bestSecond = 0
    var firstCount = 0
    var edge = treeHead[vertex]
    while edge != -1:
      let neighbor = treeTo[edge]
      if neighbor != parentVertex[vertex]:
        childState[neighbor] = 1 + segmentRange(prefixTree, segmentSize, entryPos[neighbor], exitPos[neighbor])
        if childState[neighbor] > bestFirst:
          bestSecond = bestFirst
          bestFirst = childState[neighbor]
          firstCount = 1
        elif childState[neighbor] == bestFirst:
          firstCount += 1
        elif childState[neighbor] > bestSecond:
          bestSecond = childState[neighbor]
      edge = treeNext[edge]
    if bestFirst > 1:
      parentValue[vertex] = bestFirst
    else:
      parentValue[vertex] = 1
    edge = treeHead[vertex]
    while edge != -1:
      let neighbor = treeTo[edge]
      if neighbor != parentVertex[vertex]:
        var continueValue = bestFirst
        if childState[neighbor] == bestFirst and firstCount == 1:
          continueValue = bestSecond
        if parentState[vertex] > continueValue:
          continueValue = parentState[vertex]
        if continueValue < 1:
          continueValue = 1
        coverUpdate(ancestorTree, segmentSize, entryPos[neighbor], exitPos[neighbor], continueValue)
      edge = treeNext[edge]
    segmentSet(prefixTree, segmentSize, entryPos[vertex], parentValue[vertex])
    segmentSet(exitTree, segmentSize, exitPos[vertex], parentValue[vertex])

  appendOutput($answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
