{.push checks: off.}
{.passC: "-O3".}

const
  OutBufCap = 1 shl 18
  DigitPairs = "00010203040506070809101112131415161718192021222324252627282930313233343536373839404142434445464748495051525354555657585960616263646566676869707172737475767778798081828384858687888990919293949596979899"

type
  Node = object
    left: int32
    right: int32
    sz: int32
    cA: int32
    cG: int32
    cT: int32
    cC: int32
    val: uint8
    h: uint8

var
  inputData = newString(1 shl 20)
  inputLen = 0
  scanPos = 0
  outBuf: array[OutBufCap, char]
  outLen = 0
  nodes = newSeq[Node](1 shl 16)
  nodeCount: int32 = 1
  roots = newSeq[int32](10005)
  dnaCount = 0
  resA: int32 = 0
  resG: int32 = 0
  resT: int32 = 0
  resC: int32 = 0

proc loadInput() =
  while true:
    if inputLen == inputData.len:
      inputData.setLen(inputData.len * 2)
    let got = stdin.readBuffer(addr inputData[inputLen], inputData.len - inputLen)
    if got <= 0:
      break
    inputLen += got

proc skipSpaces() =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    inc scanPos

proc readInt(): int32 =
  skipSpaces()
  var value: int32 = 0
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10'i32 + int32(ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  result = value

proc readBaseCode(): uint8 =
  skipSpaces()
  let ch = inputData[scanPos]
  inc scanPos
  case ch
  of 'A': result = 0'u8
  of 'G': result = 1'u8
  of 'T': result = 2'u8
  else: result = 3'u8

proc baseToCode(ch: char): uint8 {.inline.} =
  case ch
  of 'A': result = 0'u8
  of 'G': result = 1'u8
  of 'T': result = 2'u8
  else: result = 3'u8

proc flushOutput() =
  if outLen > 0:
    discard stdout.writeBuffer(addr outBuf[0], outLen)
    outLen = 0

proc appendInt(rawValue: int32) =
  var value = int(rawValue)
  if value == 0:
    outBuf[outLen] = '0'
    inc outLen
    return
  var digits: array[16, char]
  var digitCount = 0
  while value >= 100:
    let pairIdx = (value mod 100) * 2
    value = value div 100
    digits[digitCount] = DigitPairs[pairIdx + 1]
    inc digitCount
    digits[digitCount] = DigitPairs[pairIdx]
    inc digitCount
  if value >= 10:
    let pairIdx = value * 2
    digits[digitCount] = DigitPairs[pairIdx + 1]
    inc digitCount
    digits[digitCount] = DigitPairs[pairIdx]
    inc digitCount
  else:
    digits[digitCount] = char(48 + value)
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outBuf[outLen] = digits[digitCount]
    inc outLen

proc writeCounts() =
  if outLen + 64 > OutBufCap:
    flushOutput()
  appendInt(resA)
  outBuf[outLen] = ' '
  inc outLen
  appendInt(resG)
  outBuf[outLen] = ' '
  inc outLen
  appendInt(resT)
  outBuf[outLen] = ' '
  inc outLen
  appendInt(resC)
  outBuf[outLen] = '\n'
  inc outLen

proc makeNode(leftChild, rightChild: int32, baseCode: uint8): int32 {.inline.} =
  if int(nodeCount) == nodes.len:
    nodes.setLen(nodes.len * 2)
  let idx = nodeCount
  inc nodeCount
  nodes[idx].left = leftChild
  nodes[idx].right = rightChild
  nodes[idx].val = baseCode
  let leftHeight = int(nodes[leftChild].h)
  let rightHeight = int(nodes[rightChild].h)
  nodes[idx].h = uint8((if leftHeight > rightHeight: leftHeight else: rightHeight) + 1)
  nodes[idx].sz = nodes[leftChild].sz + nodes[rightChild].sz + 1'i32
  var totalA = nodes[leftChild].cA + nodes[rightChild].cA
  var totalG = nodes[leftChild].cG + nodes[rightChild].cG
  var totalT = nodes[leftChild].cT + nodes[rightChild].cT
  var totalC = nodes[leftChild].cC + nodes[rightChild].cC
  case baseCode
  of 0'u8: inc totalA
  of 1'u8: inc totalG
  of 2'u8: inc totalT
  else: inc totalC
  nodes[idx].cA = totalA
  nodes[idx].cG = totalG
  nodes[idx].cT = totalT
  nodes[idx].cC = totalC
  result = idx

proc makeBalanced(leftChild: int32, baseCode: uint8, rightChild: int32): int32 =
  let leftHeight = int(nodes[leftChild].h)
  let rightHeight = int(nodes[rightChild].h)
  if leftHeight > rightHeight + 1:
    let ll = nodes[leftChild].left
    let lr = nodes[leftChild].right
    let lv = nodes[leftChild].val
    if nodes[ll].h >= nodes[lr].h:
      let newRight = makeNode(lr, rightChild, baseCode)
      return makeNode(ll, newRight, lv)
    else:
      let lrl = nodes[lr].left
      let lrr = nodes[lr].right
      let lrv = nodes[lr].val
      let newLeft = makeNode(ll, lrl, lv)
      let newRight = makeNode(lrr, rightChild, baseCode)
      return makeNode(newLeft, newRight, lrv)
  elif rightHeight > leftHeight + 1:
    let rl = nodes[rightChild].left
    let rr = nodes[rightChild].right
    let rv = nodes[rightChild].val
    if nodes[rr].h >= nodes[rl].h:
      let newLeft = makeNode(leftChild, rl, baseCode)
      return makeNode(newLeft, rr, rv)
    else:
      let rll = nodes[rl].left
      let rlr = nodes[rl].right
      let rlv = nodes[rl].val
      let newLeft = makeNode(leftChild, rll, baseCode)
      let newRight = makeNode(rlr, rr, rv)
      return makeNode(newLeft, newRight, rlv)
  else:
    return makeNode(leftChild, rightChild, baseCode)

proc joinRight(leftChild: int32, baseCode: uint8, rightChild: int32): int32 =
  if int(nodes[leftChild].h) <= int(nodes[rightChild].h) + 1:
    return makeNode(leftChild, rightChild, baseCode)
  let ll = nodes[leftChild].left
  let lr = nodes[leftChild].right
  let lv = nodes[leftChild].val
  let merged = joinRight(lr, baseCode, rightChild)
  result = makeBalanced(ll, lv, merged)

proc joinLeft(leftChild: int32, baseCode: uint8, rightChild: int32): int32 =
  if int(nodes[rightChild].h) <= int(nodes[leftChild].h) + 1:
    return makeNode(leftChild, rightChild, baseCode)
  let rl = nodes[rightChild].left
  let rr = nodes[rightChild].right
  let rv = nodes[rightChild].val
  let merged = joinLeft(leftChild, baseCode, rl)
  result = makeBalanced(merged, rv, rr)

proc joinTrees(leftChild: int32, baseCode: uint8, rightChild: int32): int32 =
  let leftHeight = int(nodes[leftChild].h)
  let rightHeight = int(nodes[rightChild].h)
  if leftHeight > rightHeight + 1:
    return joinRight(leftChild, baseCode, rightChild)
  elif rightHeight > leftHeight + 1:
    return joinLeft(leftChild, baseCode, rightChild)
  else:
    return makeNode(leftChild, rightChild, baseCode)

proc popLast(nodeIdx: int32): tuple[tree: int32, baseCode: uint8] =
  let leftChild = nodes[nodeIdx].left
  let rightChild = nodes[nodeIdx].right
  let nodeVal = nodes[nodeIdx].val
  if rightChild == 0'i32:
    return (leftChild, nodeVal)
  let popped = popLast(rightChild)
  result = (makeBalanced(leftChild, nodeVal, popped.tree), popped.baseCode)

proc popFirst(nodeIdx: int32): tuple[tree: int32, baseCode: uint8] =
  let leftChild = nodes[nodeIdx].left
  let rightChild = nodes[nodeIdx].right
  let nodeVal = nodes[nodeIdx].val
  if leftChild == 0'i32:
    return (rightChild, nodeVal)
  let popped = popFirst(leftChild)
  result = (makeBalanced(popped.tree, nodeVal, rightChild), popped.baseCode)

proc mergeTrees(leftChild, rightChild: int32): int32 =
  if leftChild == 0'i32:
    return rightChild
  if rightChild == 0'i32:
    return leftChild
  if nodes[leftChild].h <= nodes[rightChild].h:
    let popped = popLast(leftChild)
    return joinTrees(popped.tree, popped.baseCode, rightChild)
  else:
    let popped = popFirst(rightChild)
    return joinTrees(leftChild, popped.baseCode, popped.tree)

proc splitTree(nodeIdx, prefixLen: int32): tuple[leftTree, rightTree: int32] =
  if nodeIdx == 0'i32:
    return (0'i32, 0'i32)
  if prefixLen <= 0'i32:
    return (0'i32, nodeIdx)
  if prefixLen >= nodes[nodeIdx].sz:
    return (nodeIdx, 0'i32)
  let leftChild = nodes[nodeIdx].left
  let rightChild = nodes[nodeIdx].right
  let nodeVal = nodes[nodeIdx].val
  let leftSize = nodes[leftChild].sz
  if prefixLen <= leftSize:
    let parts = splitTree(leftChild, prefixLen)
    return (parts.leftTree, joinTrees(parts.rightTree, nodeVal, rightChild))
  else:
    let parts = splitTree(rightChild, prefixLen - leftSize - 1'i32)
    return (joinTrees(leftChild, nodeVal, parts.leftTree), parts.rightTree)

proc mutateBase(nodeIdx, position: int32, baseCode: uint8): int32 =
  let leftChild = nodes[nodeIdx].left
  let rightChild = nodes[nodeIdx].right
  let nodeVal = nodes[nodeIdx].val
  let leftSize = nodes[leftChild].sz
  let midPos = leftSize + 1'i32
  if position < midPos:
    let newLeft = mutateBase(leftChild, position, baseCode)
    if newLeft == leftChild:
      return nodeIdx
    return makeNode(newLeft, rightChild, nodeVal)
  elif position > midPos:
    let newRight = mutateBase(rightChild, position - midPos, baseCode)
    if newRight == rightChild:
      return nodeIdx
    return makeNode(leftChild, newRight, nodeVal)
  else:
    if nodeVal == baseCode:
      return nodeIdx
    return makeNode(leftChild, rightChild, baseCode)

proc countRange(nodeIdx, rawLeft, rawRight: int32) =
  if nodeIdx == 0'i32 or rawLeft > rawRight:
    return
  let nodeSize = nodes[nodeIdx].sz
  if rawRight < 1'i32 or rawLeft > nodeSize:
    return
  let ql = if rawLeft < 1'i32: 1'i32 else: rawLeft
  let qr = if rawRight > nodeSize: nodeSize else: rawRight
  if ql == 1'i32 and qr == nodeSize:
    resA += nodes[nodeIdx].cA
    resG += nodes[nodeIdx].cG
    resT += nodes[nodeIdx].cT
    resC += nodes[nodeIdx].cC
    return
  let leftChild = nodes[nodeIdx].left
  let rightChild = nodes[nodeIdx].right
  let leftSize = nodes[leftChild].sz
  let midPos = leftSize + 1'i32
  if ql <= leftSize:
    countRange(leftChild, ql, qr)
  if ql <= midPos and midPos <= qr:
    case nodes[nodeIdx].val
    of 0'u8: inc resA
    of 1'u8: inc resG
    of 2'u8: inc resT
    else: inc resC
  if qr > midPos:
    countRange(rightChild, ql - midPos, qr - midPos)

proc buildTree(startPos, endPos: int): int32 =
  if startPos >= endPos:
    return 0'i32
  let midPos = startPos + ((endPos - startPos) shr 1)
  let leftChild = buildTree(startPos, midPos)
  let rightChild = buildTree(midPos + 1, endPos)
  result = makeNode(leftChild, rightChild, baseToCode(inputData[midPos]))

proc appendRoot(treeRoot: int32) =
  inc dnaCount
  if dnaCount >= roots.len:
    roots.setLen(roots.len * 2)
  roots[dnaCount] = treeRoot

loadInput()
let initialCount = int(readInt())
for i in 1..initialCount:
  skipSpaces()
  let startPos = scanPos
  while scanPos < inputLen and inputData[scanPos] > ' ':
    inc scanPos
  let treeRoot = buildTree(startPos, scanPos)
  appendRoot(treeRoot)

let opCount = int(readInt())
for i in 1..opCount:
  skipSpaces()
  let opStart = scanPos
  while scanPos < inputLen and inputData[scanPos] > ' ':
    inc scanPos
  let firstChar = inputData[opStart]
  let secondChar = inputData[opStart + 1]
  if firstChar == 'M':
    let dnaId = int(readInt())
    let pos = readInt()
    let baseCode = readBaseCode()
    roots[dnaId] = mutateBase(roots[dnaId], pos, baseCode)
  elif secondChar == 'R':
    let id1 = int(readInt())
    let id2 = int(readInt())
    let k1 = readInt()
    let k2 = readInt()
    let part1 = splitTree(roots[id1], k1)
    let part2 = splitTree(roots[id2], k2)
    appendRoot(mergeTrees(part1.leftTree, part2.rightTree))
    appendRoot(mergeTrees(part2.leftTree, part1.rightTree))
  else:
    let dnaId = int(readInt())
    let leftPos = readInt()
    let rightPos = readInt()
    resA = 0'i32
    resG = 0'i32
    resT = 0'i32
    resC = 0'i32
    countRange(roots[dnaId], leftPos, rightPos)
    writeCounts()

flushOutput()
