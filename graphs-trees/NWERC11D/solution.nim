{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  maxGridDim = 500
  maxStride = maxGridDim + 2
  maxPaddedCells = maxStride * maxStride
  queueCapacity = maxPaddedCells * 2
  cellEmpty = 0'u8
  cellBlack = 1'u8
  cellWhite = 2'u8
  bitVertUp = 1'u8
  bitVertDown = 2'u8
  bitHorizLeft = 4'u8
  bitHorizRight = 8'u8
  bitVertDone = 16'u8
  bitHorizDone = 32'u8
  vertMaskBits = bitVertUp or bitVertDown
  horizMaskBits = bitHorizLeft or bitHorizRight
  bitFromNorth = 1'u8
  bitFromSouth = 2'u8
  bitFromWest = 4'u8
  bitFromEast = 8'u8
  bitWhiteDone = 16'u8
  whiteMaskBits = bitFromNorth or bitFromSouth or bitFromWest or bitFromEast
  kindVert = 0
  kindHoriz = 1
  kindWhite = 2
  kindMask = 3

proc readAllInput(): string =
  result = newStringOfCap(1 shl 20)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)

proc nextInt(inputData: string; scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (int(inputData[scanPos]) < firstDigitValue or int(inputData[scanPos]) > lastDigitValue):
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  value

proc nextGridKind(inputData: string; scanPos: var int): uint8 =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    inc scanPos
    if ch == '.':
      return cellEmpty
    if ch == 'B':
      return cellBlack
    if ch == 'W':
      return cellWhite
  return cellEmpty

proc flushBuffer(outputBuffer: var string) {.inline.} =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendLine(outputBuffer: var string; text: string) {.inline.} =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer(outputBuffer)

proc removeFromWhite(
  whiteMask: var seq[uint8];
  workQueue: var seq[int32];
  queueTail: var int;
  whiteCell: int;
  clearBit: uint8
): bool {.inline.} =
  let curMask = whiteMask[whiteCell]
  if (curMask and bitWhiteDone) != 0'u8:
    return true
  let nextMask = curMask and (not clearBit)
  if nextMask == curMask:
    return true
  whiteMask[whiteCell] = nextMask
  if nextMask == 0'u8:
    return false
  if (nextMask and (nextMask - 1'u8)) == 0'u8:
    workQueue[queueTail] = int32((whiteCell shl 2) or kindWhite)
    inc queueTail
  return true

proc removeFromAxis(
  axisMask: var seq[uint8];
  workQueue: var seq[int32];
  queueTail: var int;
  blackCell: int;
  clearBit: uint8;
  axisKind: int
): bool {.inline.} =
  let curMask = axisMask[blackCell]
  let doneBit = if axisKind == kindVert: bitVertDone else: bitHorizDone
  if (curMask and doneBit) != 0'u8:
    return true
  let nextMask = curMask and (not clearBit)
  if nextMask == curMask:
    return true
  axisMask[blackCell] = nextMask
  let pairBits = if axisKind == kindVert: (nextMask and vertMaskBits) else: (nextMask and horizMaskBits)
  if pairBits == 0'u8:
    return false
  if (pairBits and (pairBits - 1'u8)) == 0'u8:
    workQueue[queueTail] = int32((blackCell shl 2) or axisKind)
    inc queueTail
  return true

proc matchPair(
  axisMask: var seq[uint8];
  whiteMask: var seq[uint8];
  workQueue: var seq[int32];
  queueTail: var int;
  blackCell: int;
  whiteCell: int;
  axisKind: int;
  stride: int
): bool {.inline.} =
  let doneBit = if axisKind == kindVert: bitVertDone else: bitHorizDone
  let oldAxis = axisMask[blackCell]
  let oldWhite = whiteMask[whiteCell]
  if (oldAxis and doneBit) != 0'u8 or (oldWhite and bitWhiteDone) != 0'u8:
    return false
  axisMask[blackCell] = oldAxis or doneBit
  whiteMask[whiteCell] = oldWhite or bitWhiteDone
  if axisKind == kindVert:
    if (oldAxis and bitVertUp) != 0'u8:
      if not removeFromWhite(whiteMask, workQueue, queueTail, blackCell - stride, bitFromSouth):
        return false
    if (oldAxis and bitVertDown) != 0'u8:
      if not removeFromWhite(whiteMask, workQueue, queueTail, blackCell + stride, bitFromNorth):
        return false
  else:
    if (oldAxis and bitHorizLeft) != 0'u8:
      if not removeFromWhite(whiteMask, workQueue, queueTail, blackCell - 1, bitFromEast):
        return false
    if (oldAxis and bitHorizRight) != 0'u8:
      if not removeFromWhite(whiteMask, workQueue, queueTail, blackCell + 1, bitFromWest):
        return false
  if (oldWhite and bitFromNorth) != 0'u8:
    if not removeFromAxis(axisMask, workQueue, queueTail, whiteCell - stride, bitVertDown, kindVert):
      return false
  if (oldWhite and bitFromSouth) != 0'u8:
    if not removeFromAxis(axisMask, workQueue, queueTail, whiteCell + stride, bitVertUp, kindVert):
      return false
  if (oldWhite and bitFromWest) != 0'u8:
    if not removeFromAxis(axisMask, workQueue, queueTail, whiteCell - 1, bitHorizRight, kindHoriz):
      return false
  if (oldWhite and bitFromEast) != 0'u8:
    if not removeFromAxis(axisMask, workQueue, queueTail, whiteCell + 1, bitHorizLeft, kindHoriz):
      return false
  return true

proc solveCase(
  inputData: string;
  scanPos: var int;
  gridKind: var seq[uint8];
  axisMask: var seq[uint8];
  whiteMask: var seq[uint8];
  workQueue: var seq[int32]
): bool =
  let height = nextInt(inputData, scanPos)
  let width = nextInt(inputData, scanPos)
  let stride = width + 2
  let lastRowOffset = (height + 1) * stride
  for col in 0 ..< stride:
    gridKind[col] = cellEmpty
    gridKind[lastRowOffset + col] = cellEmpty
  var blackCount = 0
  var whiteCount = 0
  for row in 1 .. height:
    let rowBase = row * stride
    gridKind[rowBase] = cellEmpty
    gridKind[rowBase + width + 1] = cellEmpty
    for col in 1 .. width:
      let kind = nextGridKind(inputData, scanPos)
      gridKind[rowBase + col] = kind
      if kind == cellBlack:
        inc blackCount
      elif kind == cellWhite:
        inc whiteCount
  if whiteCount != blackCount * 2:
    return false
  if blackCount == 0:
    return true
  var queueTail = 0
  for row in 1 .. height:
    let rowBase = row * stride
    for col in 1 .. width:
      let cell = rowBase + col
      let kind = gridKind[cell]
      if kind == cellBlack:
        var mask = 0'u8
        if gridKind[cell - stride] == cellWhite:
          mask = mask or bitVertUp
        if gridKind[cell + stride] == cellWhite:
          mask = mask or bitVertDown
        let vertBits = mask and vertMaskBits
        if vertBits == 0'u8:
          return false
        if gridKind[cell - 1] == cellWhite:
          mask = mask or bitHorizLeft
        if gridKind[cell + 1] == cellWhite:
          mask = mask or bitHorizRight
        let horizBits = mask and horizMaskBits
        if horizBits == 0'u8:
          return false
        axisMask[cell] = mask
        if (vertBits and (vertBits - 1'u8)) == 0'u8:
          workQueue[queueTail] = int32((cell shl 2) or kindVert)
          inc queueTail
        if (horizBits and (horizBits - 1'u8)) == 0'u8:
          workQueue[queueTail] = int32((cell shl 2) or kindHoriz)
          inc queueTail
      elif kind == cellWhite:
        var mask = 0'u8
        if gridKind[cell - stride] == cellBlack:
          mask = mask or bitFromNorth
        if gridKind[cell + stride] == cellBlack:
          mask = mask or bitFromSouth
        if gridKind[cell - 1] == cellBlack:
          mask = mask or bitFromWest
        if gridKind[cell + 1] == cellBlack:
          mask = mask or bitFromEast
        if mask == 0'u8:
          return false
        whiteMask[cell] = mask
        if (mask and (mask - 1'u8)) == 0'u8:
          workQueue[queueTail] = int32((cell shl 2) or kindWhite)
          inc queueTail
  var queueHead = 0
  while queueHead < queueTail:
    let item = int(workQueue[queueHead])
    inc queueHead
    let cell = item shr 2
    let itemKind = item and kindMask
    if itemKind == kindVert:
      let curMask = axisMask[cell]
      if (curMask and bitVertDone) != 0'u8:
        continue
      let bits = curMask and vertMaskBits
      if bits == bitVertUp:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell, cell - stride, kindVert, stride):
          return false
      elif bits == bitVertDown:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell, cell + stride, kindVert, stride):
          return false
      else:
        return false
    elif itemKind == kindHoriz:
      let curMask = axisMask[cell]
      if (curMask and bitHorizDone) != 0'u8:
        continue
      let bits = curMask and horizMaskBits
      if bits == bitHorizLeft:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell, cell - 1, kindHoriz, stride):
          return false
      elif bits == bitHorizRight:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell, cell + 1, kindHoriz, stride):
          return false
      else:
        return false
    else:
      let curMask = whiteMask[cell]
      if (curMask and bitWhiteDone) != 0'u8:
        continue
      let bits = curMask and whiteMaskBits
      if bits == bitFromNorth:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell - stride, cell, kindVert, stride):
          return false
      elif bits == bitFromSouth:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell + stride, cell, kindVert, stride):
          return false
      elif bits == bitFromWest:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell - 1, cell, kindHoriz, stride):
          return false
      elif bits == bitFromEast:
        if not matchPair(axisMask, whiteMask, workQueue, queueTail, cell + 1, cell, kindHoriz, stride):
          return false
      else:
        return false
  return true

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var gridKind = newSeq[uint8](maxPaddedCells)
  var axisMask = newSeq[uint8](maxPaddedCells)
  var whiteMask = newSeq[uint8](maxPaddedCells)
  var workQueue = newSeq[int32](queueCapacity)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< caseCount:
    if solveCase(inputData, scanPos, gridKind, axisMask, whiteMask, workQueue):
      appendLine(outputBuffer, "YES\n")
    else:
      appendLine(outputBuffer, "NO\n")
  flushBuffer(outputBuffer)

main()
