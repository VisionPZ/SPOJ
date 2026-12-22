{.push checks: off.}
{.passC: "-O3".}

const
  readChunkSize = 1 shl 16
  flushChunkSize = 1 shl 18
  maskNonDesc = 1'u8
  maskNonAsc = 2'u8
  maskBoth = 3'u8

var
  inputData = newString(readChunkSize)
  inputLen = 0
  scanPos = 0
  outputBuf = newString(flushChunkSize)
  outputLen = 0

while true:
  if inputLen + readChunkSize > inputData.len:
    inputData.setLen(inputData.len * 2)
  let bytesRead = stdin.readBuffer(addr inputData[inputLen], readChunkSize)
  if bytesRead <= 0:
    break
  inputLen += bytesRead

proc nextInt(): int64 =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    inc scanPos
  var sign = 1'i64
  if scanPos < inputLen:
    if inputData[scanPos] == '-':
      sign = -1'i64
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var value = 0'i64
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10'i64 + int64(ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  return value * sign

proc flushOutput() =
  if outputLen > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputLen)
    outputLen = 0

proc emitAnswer(answer: uint8) =
  if outputLen + 2 > outputBuf.len:
    flushOutput()
  outputBuf[outputLen] = char(ord('0') + int(answer))
  outputBuf[outputLen + 1] = '\n'
  outputLen += 2

let arrayLen = int(nextInt())
let queryCount = int(nextInt())

var treeCap = 1
var treeHeight = 0
while treeCap < arrayLen:
  treeCap = treeCap shl 1
  inc treeHeight

let treeSize = treeCap shl 1
var leftVal = newSeq[int64](treeSize)
var rightVal = newSeq[int64](treeSize)
var nodeMask = newSeq[uint8](treeSize)
var lazyFlip = newSeq[uint8](treeSize)
var lazyOffset = newSeq[int64](treeSize)

for idx in 0 ..< treeSize:
  nodeMask[idx] = maskBoth

for idx in 0 ..< arrayLen:
  let initialValue = nextInt()
  let leaf = treeCap + idx
  leftVal[leaf] = initialValue
  rightVal[leaf] = initialValue
  nodeMask[leaf] = maskBoth

proc swapOrderBits(mask: uint8): uint8 {.inline.} =
  return ((mask and maskNonDesc) shl 1) or ((mask and maskNonAsc) shr 1)

proc combineMask(leftMask: uint8, leftEnd: int64, rightMask: uint8, rightStart: int64): uint8 {.inline.} =
  var combined = leftMask and rightMask
  if leftEnd > rightStart:
    combined = combined and maskNonAsc
  elif leftEnd < rightStart:
    combined = combined and maskNonDesc
  return combined

proc applyTransform(node: int, flip: uint8, offset: int64) {.inline.} =
  if flip != 0'u8:
    leftVal[node] = -leftVal[node] + offset
    rightVal[node] = -rightVal[node] + offset
    nodeMask[node] = swapOrderBits(nodeMask[node])
    lazyFlip[node] = lazyFlip[node] xor 1'u8
    lazyOffset[node] = -lazyOffset[node] + offset
  elif offset != 0'i64:
    leftVal[node] += offset
    rightVal[node] += offset
    lazyOffset[node] += offset

proc pushNode(node: int) {.inline.} =
  let flip = lazyFlip[node]
  let offset = lazyOffset[node]
  if flip != 0'u8 or offset != 0'i64:
    let leftChild = node shl 1
    let rightChild = leftChild or 1
    applyTransform(leftChild, flip, offset)
    applyTransform(rightChild, flip, offset)
    lazyFlip[node] = 0'u8
    lazyOffset[node] = 0'i64

proc pushAncestors(leaf: int) =
  var shift = treeHeight
  while shift > 0:
    pushNode(leaf shr shift)
    dec shift

proc pullNode(node: int) {.inline.} =
  let leftChild = node shl 1
  let rightChild = leftChild or 1
  var combined = combineMask(nodeMask[leftChild], rightVal[leftChild], nodeMask[rightChild], leftVal[rightChild])
  var lv = leftVal[leftChild]
  var rv = rightVal[rightChild]
  if lazyFlip[node] != 0'u8:
    lv = -lv
    rv = -rv
    combined = swapOrderBits(combined)
  leftVal[node] = lv + lazyOffset[node]
  rightVal[node] = rv + lazyOffset[node]
  nodeMask[node] = combined

proc pullAncestors(leaf: int) =
  var parent = leaf shr 1
  while parent > 0:
    pullNode(parent)
    parent = parent shr 1

for node in countdown(treeCap - 1, 1):
  pullNode(node)

proc rangeUpdate(leftIdx: int, rightIdx: int, value: int64) =
  let leftLeaf = treeCap + leftIdx
  let rightLeaf = treeCap + rightIdx
  pushAncestors(leftLeaf)
  pushAncestors(rightLeaf)
  var lo = leftLeaf
  var hi = rightLeaf
  while lo <= hi:
    if (lo and 1) == 1:
      applyTransform(lo, 1'u8, value)
      inc lo
    if (hi and 1) == 0:
      applyTransform(hi, 1'u8, value)
      dec hi
    lo = lo shr 1
    hi = hi shr 1
  pullAncestors(leftLeaf)
  pullAncestors(rightLeaf)

proc rangeQuery(leftIdx: int, rightIdx: int): uint8 =
  if leftIdx == rightIdx:
    return maskBoth
  let leftLeaf = treeCap + leftIdx
  let rightLeaf = treeCap + rightIdx
  pushAncestors(leftLeaf)
  pushAncestors(rightLeaf)
  var hasLeft = false
  var leftMask = maskBoth
  var leftEnd = 0'i64
  var hasRight = false
  var rightMask = maskBoth
  var rightStart = 0'i64
  var lo = leftLeaf
  var hi = rightLeaf
  while lo <= hi:
    if (lo and 1) == 1:
      if not hasLeft:
        hasLeft = true
        leftMask = nodeMask[lo]
        leftEnd = rightVal[lo]
      else:
        leftMask = combineMask(leftMask, leftEnd, nodeMask[lo], leftVal[lo])
        leftEnd = rightVal[lo]
      if leftMask == 0'u8:
        return 0'u8
      inc lo
    if (hi and 1) == 0:
      if not hasRight:
        hasRight = true
        rightMask = nodeMask[hi]
        rightStart = leftVal[hi]
      else:
        rightMask = combineMask(nodeMask[hi], rightVal[hi], rightMask, rightStart)
        rightStart = leftVal[hi]
      if rightMask == 0'u8:
        return 0'u8
      dec hi
    lo = lo shr 1
    hi = hi shr 1
  if not hasLeft:
    return rightMask
  if not hasRight:
    return leftMask
  return combineMask(leftMask, leftEnd, rightMask, rightStart)

for step in 0 ..< queryCount:
  let param = nextInt()
  let leftIdx = int(nextInt())
  let rightIdx = int(nextInt())
  if param == 0'i64:
    emitAnswer(rangeQuery(leftIdx, rightIdx))
  else:
    rangeUpdate(leftIdx, rightIdx, param)

flushOutput()
