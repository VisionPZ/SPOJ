{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 20
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48

proc readAllInput(): string =
  result = newStringOfCap(readChunkBytes)
  var totalRead = 0
  while true:
    result.setLen(totalRead + readChunkBytes)
    let gotBytes = stdin.readBuffer(addr result[totalRead], readChunkBytes)
    totalRead += gotBytes
    if gotBytes < readChunkBytes:
      result.setLen(totalRead)
      break

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < dataLen and inputData[scanPos] > ' ':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc nextOp(inputData: string, scanPos: var int): char =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  result = inputData[scanPos]
  inc scanPos

proc bitAdd(fenwick: var seq[int32], startPos: int, delta: int32, limitPos: int) {.inline.} =
  var idx = startPos
  while idx <= limitPos:
    fenwick[idx] += delta
    idx += idx and (-idx)

proc bitPrefix(fenwick: seq[int32], targetPos: int): int32 {.inline.} =
  var idx = targetPos
  var total: int32 = 0
  while idx > 0:
    total += fenwick[idx]
    idx -= idx and (-idx)
  result = total

proc findChildToward(
  upperNode: int32,
  lowerNode: int32,
  parentNode: seq[int32],
  chainHead: seq[int32],
  heavyChild: seq[int32]
): int32 {.inline.} =
  var currNode = lowerNode
  let targetHead = chainHead[upperNode]
  while chainHead[currNode] != targetHead:
    let topNode = chainHead[currNode]
    let parentOfTop = parentNode[topNode]
    if parentOfTop == upperNode:
      return topNode
    currNode = parentOfTop
  result = heavyChild[upperNode]

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let nodeCount = nextInt(inputData, scanPos)
  let edgeSlots = 2 * (nodeCount - 1)
  var headEdge = newSeq[int32](nodeCount + 1)
  var edgeDest = newSeq[int32](edgeSlots + 1)
  var nextEdge = newSeq[int32](edgeSlots + 1)
  var edgeIndex: int32 = 0

  for _ in 1 ..< nodeCount:
    let firstNode = int32(nextInt(inputData, scanPos))
    let secondNode = int32(nextInt(inputData, scanPos))
    inc edgeIndex
    edgeDest[edgeIndex] = secondNode
    nextEdge[edgeIndex] = headEdge[firstNode]
    headEdge[firstNode] = edgeIndex
    inc edgeIndex
    edgeDest[edgeIndex] = firstNode
    nextEdge[edgeIndex] = headEdge[secondNode]
    headEdge[secondNode] = edgeIndex

  var bfsOrder = newSeq[int32](nodeCount)
  var parentNode = newSeq[int32](nodeCount + 1)
  var subtreeSize = newSeq[int32](nodeCount + 1)
  var heavyChild = newSeq[int32](nodeCount + 1)
  var readIdx = 0
  var writeIdx = 1
  bfsOrder[0] = 1

  while readIdx < writeIdx:
    let currNode = bfsOrder[readIdx]
    inc readIdx
    var cursor = headEdge[currNode]
    while cursor != 0:
      let neighbor = edgeDest[cursor]
      if neighbor != parentNode[currNode]:
        parentNode[neighbor] = currNode
        bfsOrder[writeIdx] = neighbor
        inc writeIdx
      cursor = nextEdge[cursor]

  for idx in countdown(nodeCount - 1, 0):
    let currNode = bfsOrder[idx]
    var totalSize: int32 = 1
    var bestSize: int32 = 0
    var bestChild: int32 = 0
    var cursor = headEdge[currNode]
    while cursor != 0:
      let neighbor = edgeDest[cursor]
      if neighbor != parentNode[currNode]:
        let childSize = subtreeSize[neighbor]
        totalSize += childSize
        if childSize > bestSize:
          bestSize = childSize
          bestChild = neighbor
      cursor = nextEdge[cursor]
    subtreeSize[currNode] = totalSize
    heavyChild[currNode] = bestChild

  var chainHead = newSeq[int32](nodeCount + 1)
  var entryTime = newSeq[int32](nodeCount + 1)
  var pendingHeads = newSeq[int32](nodeCount)
  var stackTop = 1
  pendingHeads[0] = 1
  var timer: int32 = 0

  while stackTop > 0:
    dec stackTop
    let headNode = pendingHeads[stackTop]
    var walker = headNode
    while walker != 0:
      inc timer
      entryTime[walker] = timer
      chainHead[walker] = headNode
      let chosenHeavy = heavyChild[walker]
      var cursor = headEdge[walker]
      while cursor != 0:
        let neighbor = edgeDest[cursor]
        if neighbor != parentNode[walker] and neighbor != chosenHeavy:
          pendingHeads[stackTop] = neighbor
          inc stackTop
        cursor = nextEdge[cursor]
      walker = chosenHeavy

  var fenwick = newSeq[int32](nodeCount + 1)
  var globalBadCount: int32 = 0
  let queryCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes * 2)

  for _ in 0 ..< queryCount:
    let opCode = nextOp(inputData, scanPos)
    if opCode == 'Q':
      let rootNode = int32(nextInt(inputData, scanPos))
      let answer = globalBadCount + bitPrefix(fenwick, int(entryTime[rootNode]))
      outputBuffer.add($answer)
      outputBuffer.add('\n')
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)
    else:
      let delta: int32 = if opCode == 'M': 1'i32 else: -1'i32
      let firstNode = int32(nextInt(inputData, scanPos))
      let secondNode = int32(nextInt(inputData, scanPos))
      let firstEntry = int(entryTime[firstNode])
      let secondEntry = int(entryTime[secondNode])
      let firstEnd = firstEntry + int(subtreeSize[firstNode])
      let secondEnd = secondEntry + int(subtreeSize[secondNode])

      if secondEntry >= firstEntry and secondEntry < firstEnd:
        globalBadCount += delta
        let childToward = findChildToward(firstNode, secondNode, parentNode, chainHead, heavyChild)
        if childToward != secondNode:
          let childStart = int(entryTime[childToward])
          let childEnd = childStart + int(subtreeSize[childToward])
          bitAdd(fenwick, childStart, -delta, nodeCount)
          if childEnd <= nodeCount:
            bitAdd(fenwick, childEnd, delta, nodeCount)
          bitAdd(fenwick, secondEntry, delta, nodeCount)
          if secondEnd <= nodeCount:
            bitAdd(fenwick, secondEnd, -delta, nodeCount)
      elif firstEntry >= secondEntry and firstEntry < secondEnd:
        globalBadCount += delta
        let childToward = findChildToward(secondNode, firstNode, parentNode, chainHead, heavyChild)
        if childToward != firstNode:
          let childStart = int(entryTime[childToward])
          let childEnd = childStart + int(subtreeSize[childToward])
          bitAdd(fenwick, childStart, -delta, nodeCount)
          if childEnd <= nodeCount:
            bitAdd(fenwick, childEnd, delta, nodeCount)
          bitAdd(fenwick, firstEntry, delta, nodeCount)
          if firstEnd <= nodeCount:
            bitAdd(fenwick, firstEnd, -delta, nodeCount)
      else:
        bitAdd(fenwick, firstEntry, delta, nodeCount)
        if firstEnd <= nodeCount:
          bitAdd(fenwick, firstEnd, -delta, nodeCount)
        bitAdd(fenwick, secondEntry, delta, nodeCount)
        if secondEnd <= nodeCount:
          bitAdd(fenwick, secondEnd, -delta, nodeCount)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

solve()
