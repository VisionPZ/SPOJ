{.push checks: off, stackTrace: off, lineTrace: off, optimization: speed.}
{.passC: "-O3".}

const
  modulus = 10007'u32
  modulusSigned = 10007'i64
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  zeroDigitCode = 48'i64
  minusSign = '-'
  spaceLimit = ' '

type
  TreeNode = object
    leftChild: int32
    rightChild: int32
    treeParent: int32
    cycleTarget: int32
    nodeSlope: uint32
    nodeOffset: uint32
    pathSlope: uint32
    pathOffset: uint32

var
  nodes: seq[TreeNode]
  targetNode: seq[int32]
  inverseTable: array[0 .. 10006, uint32]

proc normalizeMod(value: int64): uint32 {.inline.} =
  var reduced = value mod modulusSigned
  if reduced < 0:
    reduced += modulusSigned
  uint32(reduced)

proc buildInverseTable() =
  inverseTable[0] = 0
  inverseTable[1] = 1
  for val in 2'u32 ..< modulus:
    let quot = modulus div val
    let rem = modulus - quot * val
    var inv = modulus - (quot * inverseTable[rem]) mod modulus
    if inv == modulus:
      inv = 0
    inverseTable[val] = inv

proc pullNode(node: int32) {.inline.} =
  let curPtr = addr nodes[node]
  var curSlope = curPtr.nodeSlope
  var curOffset = curPtr.nodeOffset
  let leftIdx = curPtr.leftChild
  if leftIdx != 0:
    let leftPtr = addr nodes[leftIdx]
    curOffset = (curSlope * leftPtr.pathOffset + curOffset) mod modulus
    curSlope = (curSlope * leftPtr.pathSlope) mod modulus
  let rightIdx = curPtr.rightChild
  if rightIdx != 0:
    let rightPtr = addr nodes[rightIdx]
    let rightSlope = rightPtr.pathSlope
    curOffset = (rightSlope * curOffset + rightPtr.pathOffset) mod modulus
    curSlope = (rightSlope * curSlope) mod modulus
  curPtr.pathSlope = curSlope
  curPtr.pathOffset = curOffset

proc rotateNode(node: int32) {.inline.} =
  let nodePtr = addr nodes[node]
  let parIdx = nodePtr.treeParent
  let parPtr = addr nodes[parIdx]
  let grandIdx = parPtr.treeParent
  let grandPtr = addr nodes[grandIdx]
  if grandPtr.leftChild == parIdx:
    grandPtr.leftChild = node
  elif grandPtr.rightChild == parIdx:
    grandPtr.rightChild = node
  nodePtr.treeParent = grandIdx
  if parPtr.leftChild == node:
    let moved = nodePtr.rightChild
    parPtr.leftChild = moved
    if moved != 0:
      nodes[moved].treeParent = parIdx
    nodePtr.rightChild = parIdx
  else:
    let moved = nodePtr.leftChild
    parPtr.rightChild = moved
    if moved != 0:
      nodes[moved].treeParent = parIdx
    nodePtr.leftChild = parIdx
  parPtr.treeParent = node
  pullNode(parIdx)

proc splayRaw(node: int32): bool {.inline.} =
  let nodePtr = addr nodes[node]
  var moved = false
  while true:
    let parIdx = nodePtr.treeParent
    let parPtr = addr nodes[parIdx]
    let parIsLeft = parPtr.leftChild == node
    if not parIsLeft and parPtr.rightChild != node:
      break
    moved = true
    let grandIdx = parPtr.treeParent
    let grandPtr = addr nodes[grandIdx]
    let grandIsLeft = grandPtr.leftChild == parIdx
    if grandIsLeft or grandPtr.rightChild == parIdx:
      if parIsLeft == grandIsLeft:
        rotateNode(parIdx)
      else:
        rotateNode(node)
    rotateNode(node)
  moved

proc splayNode(node: int32) {.inline.} =
  if splayRaw(node):
    pullNode(node)

proc accessNode(node: int32) =
  var child: int32 = 0
  var current = node
  while current != 0:
    discard splayRaw(current)
    let curPtr = addr nodes[current]
    curPtr.rightChild = child
    pullNode(current)
    child = current
    current = curPtr.treeParent

proc findTreeRoot(node: int32): int32 {.inline.} =
  accessNode(node)
  splayNode(node)
  var current = node
  while nodes[current].leftChild != 0:
    current = nodes[current].leftChild
  splayNode(current)
  current

proc queryNode(node: int32): int32 =
  accessNode(node)
  splayNode(node)
  let querySlope = nodes[node].pathSlope
  let queryOffset = nodes[node].pathOffset
  var rootNode = node
  while nodes[rootNode].leftChild != 0:
    rootNode = nodes[rootNode].leftChild
  let cycTarget = nodes[rootNode].cycleTarget
  var cycSlope = querySlope
  var cycOffset = queryOffset
  if cycTarget != node:
    accessNode(cycTarget)
    splayNode(cycTarget)
    cycSlope = nodes[cycTarget].pathSlope
    cycOffset = nodes[cycTarget].pathOffset
  if cycSlope == 1:
    if cycOffset == 0:
      return -2
    return -1
  var denom = modulus + 1 - cycSlope
  if denom >= modulus:
    denom -= modulus
  let targetValue = (cycOffset * inverseTable[denom]) mod modulus
  int32((querySlope * targetValue + queryOffset) mod modulus)

proc modifyEdge(node: int32, nextSlope: uint32, nextTarget: int32, nextOffset: uint32) =
  if targetNode[node] == nextTarget:
    accessNode(node)
    splayNode(node)
    nodes[node].nodeSlope = nextSlope
    nodes[node].nodeOffset = nextOffset
    pullNode(node)
    return
  accessNode(node)
  splayNode(node)
  var oldRoot = node
  while nodes[oldRoot].leftChild != 0:
    oldRoot = nodes[oldRoot].leftChild
  if oldRoot == node:
    nodes[node].cycleTarget = 0
    nodes[node].nodeSlope = nextSlope
    nodes[node].nodeOffset = nextOffset
    pullNode(node)
  else:
    let savedCycleTarget = nodes[oldRoot].cycleTarget
    let cutLeft = nodes[node].leftChild
    nodes[cutLeft].treeParent = 0
    nodes[node].leftChild = 0
    nodes[node].nodeSlope = nextSlope
    nodes[node].nodeOffset = nextOffset
    pullNode(node)
    if savedCycleTarget != 0 and findTreeRoot(savedCycleTarget) == node:
      splayNode(oldRoot)
      nodes[oldRoot].treeParent = savedCycleTarget
      nodes[oldRoot].cycleTarget = 0
  targetNode[node] = nextTarget
  if findTreeRoot(nextTarget) == node:
    nodes[node].cycleTarget = nextTarget
  else:
    splayNode(node)
    nodes[node].treeParent = nextTarget

proc readAllStdin(): string =
  var buffer = newString(readChunkBytes)
  var content = newStringOfCap(readChunkBytes)
  while true:
    let got = stdin.readBuffer(addr buffer[0], readChunkBytes)
    if got <= 0:
      break
    let prevLen = content.len
    content.setLen(prevLen + got)
    copyMem(addr content[prevLen], addr buffer[0], got)
  content

proc nextInt(data: string, scanPos: var int): int32 {.inline.} =
  let dataLen = data.len
  while scanPos < dataLen and data[scanPos] <= spaceLimit:
    inc scanPos
  var parsed: int32 = 0
  while scanPos < dataLen and data[scanPos] >= '0' and data[scanPos] <= '9':
    parsed = parsed * 10 + int32(data[scanPos]) - int32(zeroDigitCode)
    inc scanPos
  parsed

proc nextModInt(data: string, scanPos: var int): uint32 {.inline.} =
  let dataLen = data.len
  while scanPos < dataLen and data[scanPos] <= spaceLimit:
    inc scanPos
  var negative = false
  if scanPos < dataLen and data[scanPos] == minusSign:
    negative = true
    inc scanPos
  var parsed: int64 = 0
  while scanPos < dataLen and data[scanPos] >= '0' and data[scanPos] <= '9':
    parsed = parsed * 10 + int64(data[scanPos]) - zeroDigitCode
    inc scanPos
  if negative:
    parsed = -parsed
  normalizeMod(parsed)

proc nextQueryKind(data: string, scanPos: var int): char {.inline.} =
  let dataLen = data.len
  while scanPos < dataLen and data[scanPos] <= spaceLimit:
    inc scanPos
  if scanPos >= dataLen:
    return '\0'
  let kind = data[scanPos]
  inc scanPos
  kind

proc solve() =
  buildInverseTable()
  let inputData = readAllStdin()
  var scanPos = 0
  let nodeCount = nextInt(inputData, scanPos)
  let totalSize = int(nodeCount) + 1
  nodes = newSeq[TreeNode](totalSize)
  targetNode = newSeq[int32](totalSize)
  var visitMark = newSeq[int32](totalSize)
  for idx in 1 .. int(nodeCount):
    let slope = nextModInt(inputData, scanPos)
    let nextTarget = nextInt(inputData, scanPos)
    let offset = nextModInt(inputData, scanPos)
    nodes[idx].nodeSlope = slope
    nodes[idx].nodeOffset = offset
    nodes[idx].pathSlope = slope
    nodes[idx].pathOffset = offset
    targetNode[idx] = nextTarget
  for startIdx in 1 .. int(nodeCount):
    if visitMark[startIdx] != 0:
      continue
    let roundMark = int32(startIdx)
    var current = int32(startIdx)
    while true:
      visitMark[current] = roundMark
      let nextNode = targetNode[current]
      if visitMark[nextNode] == 0:
        nodes[current].treeParent = nextNode
        current = nextNode
      elif visitMark[nextNode] == roundMark:
        nodes[current].cycleTarget = nextNode
        break
      else:
        nodes[current].treeParent = nextNode
        break
  let queryCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for queryIdx in 0 ..< int(queryCount):
    let kind = nextQueryKind(inputData, scanPos)
    if kind == 'A':
      let targetIdx = nextInt(inputData, scanPos)
      outputBuffer.add($queryNode(targetIdx))
      outputBuffer.add('\n')
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)
    elif kind == 'C':
      let targetIdx = nextInt(inputData, scanPos)
      let nextSlope = nextModInt(inputData, scanPos)
      let nextTarget = nextInt(inputData, scanPos)
      let nextOffset = nextModInt(inputData, scanPos)
      modifyEdge(targetIdx, nextSlope, nextTarget, nextOffset)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
