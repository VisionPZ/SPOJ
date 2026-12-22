{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 16
  outputFlushBytes = 1 shl 18

var inputData = ""
var chunkData = newString(readChunkBytes)
while true:
  let bytesRead = stdin.readBuffer(addr chunkData[0], readChunkBytes)
  if bytesRead == 0:
    break
  let oldLength = inputData.len
  inputData.setLen(oldLength + bytesRead)
  copyMem(addr inputData[oldLength], addr chunkData[0], bytesRead)

var scanPos = 0

proc nextInt(): int =
  let totalLength = inputData.len
  while scanPos < totalLength and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var value = 0
  while scanPos < totalLength:
    let digit = ord(inputData[scanPos]) - 48
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  return value

proc nextChar(): char =
  let totalLength = inputData.len
  while scanPos < totalLength and ord(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos < totalLength:
    result = inputData[scanPos]
    inc scanPos
  else:
    result = '\0'

var outputBuffer = newStringOfCap(outputFlushBytes)

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendText(text: string) =
  if outputBuffer.len + text.len > outputFlushBytes:
    flushOutput()
  outputBuffer.add(text)

proc isVowel(letter: char): bool =
  return letter == 'a' or letter == 'e' or letter == 'i' or
         letter == 'o' or letter == 'u' or letter == 'y'

proc solve() =
  let rowCount = nextInt()
  let colCount = nextInt()
  if rowCount == 0 or colCount == 0:
    appendText("0\n")
    flushOutput()
    return

  let gridRows = (rowCount + 1) div 2
  let gridCols = (colCount + 1) div 2
  let nodeCount = gridRows * gridCols
  var needsVisit = newSeq[bool](nodeCount)
  var vowelCount = 0
  var impossible = false

  for row in 0 ..< rowCount:
    for col in 0 ..< colCount:
      let letter = nextChar()
      if isVowel(letter):
        if (row and 1) != 0 or (col and 1) != 0:
          impossible = true
        else:
          let nodeId = (row div 2) * gridCols + (col div 2)
          needsVisit[nodeId] = true
          inc vowelCount

  let cellCount = rowCount * colCount
  var dominoGrid = newString(cellCount)
  for idx in 0 ..< cellCount:
    dominoGrid[idx] = nextChar()

  if impossible:
    appendText("NIE\n")
    flushOutput()
    return

  if vowelCount == 0 or (vowelCount == 1 and needsVisit[0]):
    appendText("0\n")
    flushOutput()
    return

  var childHead = newSeq[int](nodeCount)
  for idx in 0 ..< nodeCount:
    childHead[idx] = -1
  var childTo = newSeq[int](nodeCount)
  var childNext = newSeq[int](nodeCount)
  var edgeUsed = 0

  for row in 0 ..< rowCount:
    let rowBase = row * colCount
    var col = 0
    while col < colCount:
      if dominoGrid[rowBase + col] == '-':
        if (row and 1) == 0 and col + 1 < colCount:
          var childCol = col + 1
          var parentCol = col - 1
          if (col and 1) == 0:
            childCol = col
            parentCol = col + 2
          if parentCol >= 0 and parentCol < colCount:
            let nodeRow = row div 2
            let parentId = nodeRow * gridCols + (parentCol div 2)
            let childId = nodeRow * gridCols + (childCol div 2)
            childTo[edgeUsed] = childId
            childNext[edgeUsed] = childHead[parentId]
            childHead[parentId] = edgeUsed
            inc edgeUsed
        inc col, 2
      else:
        inc col

  for col in 0 ..< colCount:
    var row = 0
    while row < rowCount:
      if dominoGrid[row * colCount + col] == '|':
        if (col and 1) == 0 and row + 1 < rowCount:
          var childRow = row + 1
          var parentRow = row - 1
          if (row and 1) == 0:
            childRow = row
            parentRow = row + 2
          if parentRow >= 0 and parentRow < rowCount:
            let nodeCol = col div 2
            let parentId = (parentRow div 2) * gridCols + nodeCol
            let childId = (childRow div 2) * gridCols + nodeCol
            childTo[edgeUsed] = childId
            childNext[edgeUsed] = childHead[parentId]
            childHead[parentId] = edgeUsed
            inc edgeUsed
        inc row, 2
      else:
        inc row

  var visitedNode = newSeq[bool](nodeCount)
  var nodeDepth = newSeq[int](nodeCount)
  var treeParent = newSeq[int](nodeCount)
  var queueNodes = newSeq[int](nodeCount)
  var queueHead = 0
  var queueTail = 0

  visitedNode[0] = true
  nodeDepth[0] = 0
  treeParent[0] = -1
  queueNodes[queueTail] = 0
  inc queueTail

  while queueHead < queueTail:
    let current = queueNodes[queueHead]
    inc queueHead
    let nextDepth = nodeDepth[current] + 1
    var edgeIdx = childHead[current]
    while edgeIdx != -1:
      let neighbor = childTo[edgeIdx]
      if not visitedNode[neighbor]:
        visitedNode[neighbor] = true
        nodeDepth[neighbor] = nextDepth
        treeParent[neighbor] = current
        queueNodes[queueTail] = neighbor
        inc queueTail
      edgeIdx = childNext[edgeIdx]

  var maxVowelDepth = 0
  for nodeId in 0 ..< nodeCount:
    if needsVisit[nodeId]:
      if not visitedNode[nodeId]:
        appendText("NIE\n")
        flushOutput()
        return
      if nodeDepth[nodeId] > maxVowelDepth:
        maxVowelDepth = nodeDepth[nodeId]

  var inSubtree = needsVisit
  var subtreeEdges = 0
  for pos in countdown(queueTail - 1, 1):
    let nodeId = queueNodes[pos]
    if inSubtree[nodeId]:
      inc subtreeEdges
      inSubtree[treeParent[nodeId]] = true

  let moveCount = 2 * subtreeEdges - maxVowelDepth
  appendText($moveCount)
  appendText("\n")
  flushOutput()

solve()
