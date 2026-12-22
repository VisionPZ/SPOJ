{.push checks: off.}
{.passC: "-O3".}

const
  maxBooks = 100000
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  coordBits = 30
  coordMask = (1'i64 shl coordBits) - 1'i64
  radixBits = 15
  radixSize = 1 shl radixBits
  radixMask = int64(radixSize - 1)
  firstDigitCode = 48
  touchTopRight = 1'u8
  touchBottomLeft = 2'u8
  touchBoth = 3'u8

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  packedKeys: array[maxBooks, int64]
  scratchKeys: array[maxBooks, int64]
  bucketCounts: array[radixSize, int32]
  parentIdx: array[maxBooks, int32]
  compSize: array[maxBooks, int32]
  edgeMask: array[maxBooks, uint8]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeText(text: string) =
  let textLen = text.len
  if outputPos + textLen > outputBufSize:
    flushOutput()
  for idx in 0 ..< textLen:
    outputBuf[outputPos] = text[idx]
    inc outputPos

proc radixPass(src: var array[maxBooks, int64],
               dst: var array[maxBooks, int64],
               count: int, shift: int) =
  for bucket in 0 ..< radixSize:
    bucketCounts[bucket] = 0'i32
  for idx in 0 ..< count:
    let bucket = int((src[idx] shr shift) and radixMask)
    inc bucketCounts[bucket]
  var runningSum = 0'i32
  for bucket in 0 ..< radixSize:
    let freq = bucketCounts[bucket]
    bucketCounts[bucket] = runningSum
    runningSum += freq
  for idx in 0 ..< count:
    let keyVal = src[idx]
    let bucket = int((keyVal shr shift) and radixMask)
    let destIdx = int(bucketCounts[bucket])
    dst[destIdx] = keyVal
    bucketCounts[bucket] = int32(destIdx + 1)

proc sortKeys(count: int) =
  if count <= 1:
    return
  radixPass(packedKeys, scratchKeys, count, 0)
  radixPass(scratchKeys, packedKeys, count, radixBits)
  radixPass(packedKeys, scratchKeys, count, radixBits * 2)
  radixPass(scratchKeys, packedKeys, count, radixBits * 3)

proc findRoot(nodeIdx: int): int =
  var curr = nodeIdx
  while parentIdx[curr] != int32(curr):
    let nextParent = int(parentIdx[curr])
    parentIdx[curr] = parentIdx[nextParent]
    curr = nextParent
  result = curr

proc unionNodes(firstIdx, secondIdx: int): bool =
  var rootA = findRoot(firstIdx)
  var rootB = findRoot(secondIdx)
  if rootA == rootB:
    return false
  if compSize[rootA] < compSize[rootB]:
    let swapRoot = rootA
    rootA = rootB
    rootB = swapRoot
  parentIdx[rootB] = int32(rootA)
  compSize[rootA] += compSize[rootB]
  let mergedMask = edgeMask[rootA] or edgeMask[rootB]
  edgeMask[rootA] = mergedMask
  result = mergedMask == touchBoth

proc canReachTarget(): bool =
  var gridSize = 0'i64
  var bookCount = 0'i64
  var startX = 0'i64
  var startY = 0'i64
  var endX = 0'i64
  var endY = 0'i64
  if not readNextInt(gridSize):
    return true
  discard readNextInt(bookCount)
  discard readNextInt(startX)
  discard readNextInt(startY)
  discard readNextInt(endX)
  discard readNextInt(endY)

  var minX = startX
  var maxX = endX
  var flipX = false
  if startX > endX:
    minX = endX
    maxX = startX
    flipX = true

  var minY = startY
  var maxY = endY
  var flipY = false
  if startY > endY:
    minY = endY
    maxY = startY
    flipY = true

  let heightSpan = maxX - minX
  let widthSpan = maxY - minY
  var keptCount = 0

  for bookIdx in 0 ..< int(bookCount):
    var bookX = 0'i64
    var bookY = 0'i64
    if not readNextInt(bookX) or not readNextInt(bookY):
      break
    if bookX < minX or bookX > maxX or bookY < minY or bookY > maxY:
      continue
    let normX = if flipX: maxX - bookX else: bookX - minX
    let normY = if flipY: maxY - bookY else: bookY - minY
    if (normX == 0'i64 and normY == 0'i64) or
       (normX == heightSpan and normY == widthSpan):
      return false
    if heightSpan == 0'i64 or widthSpan == 0'i64:
      return false
    packedKeys[keptCount] = (normX shl coordBits) or normY
    inc keptCount

  if keptCount == 0:
    return true

  sortKeys(keptCount)

  var uniqueCount = 0
  for idx in 0 ..< keptCount:
    let currKey = packedKeys[idx]
    if uniqueCount == 0 or currKey != packedKeys[uniqueCount - 1]:
      packedKeys[uniqueCount] = currKey
      inc uniqueCount

  var prevRowPtr = 0
  for idx in 0 ..< uniqueCount:
    let currKey = packedKeys[idx]
    let currX = currKey shr coordBits
    let currY = currKey and coordMask
    var mask = 0'u8
    if currX == 0'i64 or currY == widthSpan:
      mask = mask or touchTopRight
    if currY == 0'i64 or currX == heightSpan:
      mask = mask or touchBottomLeft
    parentIdx[idx] = int32(idx)
    compSize[idx] = 1'i32
    edgeMask[idx] = mask
    if mask == touchBoth:
      return false

    if idx > 0:
      let leftKey = packedKeys[idx - 1]
      if (leftKey shr coordBits) == currX and (leftKey and coordMask) == currY - 1'i64:
        if unionNodes(idx, idx - 1):
          return false

    if currX > 0'i64:
      let targetRow = currX - 1'i64
      let minCol = currY - 1'i64
      let maxCol = currY + 1'i64
      while prevRowPtr < idx:
        let prevKey = packedKeys[prevRowPtr]
        let prevX = prevKey shr coordBits
        if prevX > targetRow:
          break
        if prevX == targetRow and (prevKey and coordMask) >= minCol:
          break
        inc prevRowPtr
      var scanPtr = prevRowPtr
      while scanPtr < idx:
        let prevKey = packedKeys[scanPtr]
        let prevX = prevKey shr coordBits
        if prevX > targetRow:
          break
        let prevY = prevKey and coordMask
        if prevY > maxCol:
          break
        if unionNodes(idx, scanPtr):
          return false
        inc scanPtr

  return true

proc main() =
  if canReachTarget():
    writeText("YAY MACHAU\n")
  else:
    writeText("MAGGU FOREVER\n")
  flushOutput()

main()
