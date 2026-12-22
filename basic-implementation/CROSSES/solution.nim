{.push checks: off.}
{.passC: "-O3".}

const
  MaxBoard = 250
  MaxStride = MaxBoard + 2
  MaxGrid = MaxStride * MaxStride
  MaxCells = MaxBoard * MaxBoard
  MaxHeap = MaxGrid * 4
  InfTurn = 1000000'i32
  ReadChunkBytes = 1 shl 18
  FlushBlockBytes = 1 shl 18
  TotalStepBudget = 7500000
  MaxCaseBudget = 300000
  MinCaseBudget = 8000

type
  RngState = object
    seed: uint64

proc nextRandU64(rng: var RngState): uint64 =
  var value = rng.seed
  value = value xor (value shl 13)
  value = value xor (value shr 7)
  value = value xor (value shl 17)
  rng.seed = value
  return value

proc nextRandInt(rng: var RngState, limit: int): int =
  return int(rng.nextRandU64() mod uint64(limit))

var
  inputData: string
  scanPos: int
  inputLen: int
  outputBuffer: string
  coordText: array[MaxBoard + 1, string]
  readChunk: array[ReadChunkBytes, char]

  boardSize: int
  stride: int
  redCount: int
  blackCount: int
  targetRed: int
  targetBlack: int

  redMoves: array[MaxCells, int32]
  origBlack: array[MaxCells, int32]
  blackMoves: array[MaxCells, int32]
  bestBlack: array[MaxCells, int32]
  workBlack: array[MaxCells, int32]

  cellMark: array[MaxGrid, int32]
  caseMark: int32
  cellTurn: array[MaxGrid, int32]
  remTurn: array[MaxGrid, int32]
  cellOwner: array[MaxGrid, uint8]
  blockTime: array[MaxGrid, int32]
  blockFires: array[MaxGrid, bool]
  validBlock: array[MaxGrid, bool]
  seenStamp: array[MaxGrid, int32]
  seenTime: array[MaxGrid, int32]
  curStamp: int32
  heapBlock: array[MaxHeap, int32]
  heapTime: array[MaxHeap, int32]
  heapLen: int
  heapOverflow: bool
  curAlive: array[3, int]
  simGrid: array[MaxGrid, uint8]

  smallUsed: array[16, bool]
  smallGrid: array[36, uint8]
  smallAlive: array[3, int]
  smallOrder: array[16, int32]
  smallFound: bool
  smallStride: int

  bucketHead: array[MaxCells + 4, int32]
  bucketNext: array[MaxCells, int32]
  neighborCount: array[10, int]
  neighborKey: array[MaxCells, int32]

proc initCoordText() =
  for val in 1 .. MaxBoard:
    coordText[val] = $val

proc readAllInput() =
  inputData = newStringOfCap(1 shl 20)
  while true:
    let bytesRead = stdin.readBuffer(addr readChunk[0], ReadChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = inputData.len
    inputData.setLen(prevLen + bytesRead)
    copyMem(addr inputData[prevLen], addr readChunk[0], bytesRead)
  inputLen = inputData.len
  scanPos = 0

proc nextInt(): int =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    scanPos += 1
  var sign = 1
  if scanPos < inputLen and inputData[scanPos] == '-':
    sign = -1
    scanPos += 1
  var value = 0
  while scanPos < inputLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (int(ch) - 48)
    scanPos += 1
  return value * sign

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendCaseHeader(caseIndex: int, solved: bool) =
  outputBuffer.add("case ")
  outputBuffer.add($caseIndex)
  if solved:
    outputBuffer.add(" Y\n")
  else:
    outputBuffer.add(" N\n")
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc appendBlackMoves() =
  for i in 0 ..< blackCount:
    let pos = int(blackMoves[i])
    let row = pos div stride
    let col = pos - row * stride
    outputBuffer.add(coordText[row])
    outputBuffer.add(' ')
    outputBuffer.add(coordText[col])
    outputBuffer.add('\n')
    if outputBuffer.len >= FlushBlockBytes:
      flushOutput()

proc resetStamp() =
  curStamp += 1
  if curStamp > 1000000000'i32:
    curStamp = 1'i32
    let totalGrid = stride * stride
    for i in 0 ..< totalGrid:
      seenStamp[i] = 0'i32

proc heapPush(blockPos: int, triggerTime: int32) =
  if not validBlock[blockPos]:
    return
  if seenStamp[blockPos] == curStamp and seenTime[blockPos] == triggerTime:
    return
  seenStamp[blockPos] = curStamp
  seenTime[blockPos] = triggerTime
  if heapLen >= MaxHeap:
    heapOverflow = true
    return
  var index = heapLen
  heapLen += 1
  while index > 0:
    let parent = (index - 1) shr 1
    if heapTime[parent] <= triggerTime:
      break
    heapBlock[index] = heapBlock[parent]
    heapTime[index] = heapTime[parent]
    index = parent
  heapBlock[index] = int32(blockPos)
  heapTime[index] = triggerTime

proc heapPop(outBlock: var int, outTime: var int32) =
  outBlock = int(heapBlock[0])
  outTime = heapTime[0]
  heapLen -= 1
  if heapLen > 0:
    let lastBlock = heapBlock[heapLen]
    let lastTime = heapTime[heapLen]
    var index = 0
    while true:
      var child = (index shl 1) + 1
      if child >= heapLen:
        break
      if child + 1 < heapLen and heapTime[child + 1] < heapTime[child]:
        child += 1
      if lastTime <= heapTime[child]:
        break
      heapBlock[index] = heapBlock[child]
      heapTime[index] = heapTime[child]
      index = child
    heapBlock[index] = lastBlock
    heapTime[index] = lastTime

proc calcBlockTime(topLeft: int): int32 =
  var maxTurn = cellTurn[topLeft]
  let rightTurn = cellTurn[topLeft + 1]
  if rightTurn > maxTurn:
    maxTurn = rightTurn
  let downTurn = cellTurn[topLeft + stride]
  if downTurn > maxTurn:
    maxTurn = downTurn
  let diagTurn = cellTurn[topLeft + stride + 1]
  if diagTurn > maxTurn:
    maxTurn = diagTurn
  return maxTurn

proc hasOtherFireAt(cellPos: int, targetTime: int32, skipBlock: int): bool =
  let step = stride
  let block0 = cellPos - step - 1
  if block0 != skipBlock and blockFires[block0] and blockTime[block0] == targetTime:
    return true
  let block1 = cellPos - step
  if block1 != skipBlock and blockFires[block1] and blockTime[block1] == targetTime:
    return true
  let block2 = cellPos - 1
  if block2 != skipBlock and blockFires[block2] and blockTime[block2] == targetTime:
    return true
  if cellPos != skipBlock and blockFires[cellPos] and blockTime[cellPos] == targetTime:
    return true
  return false

proc pushStrictLater(cellPos: int, afterTime: int32) =
  let step = stride
  let block0 = cellPos - step - 1
  if validBlock[block0] and blockTime[block0] > afterTime:
    heapPush(block0, blockTime[block0])
  let block1 = cellPos - step
  if validBlock[block1] and blockTime[block1] > afterTime:
    heapPush(block1, blockTime[block1])
  let block2 = cellPos - 1
  if validBlock[block2] and blockTime[block2] > afterTime:
    heapPush(block2, blockTime[block2])
  if validBlock[cellPos] and blockTime[cellPos] > afterTime:
    heapPush(cellPos, blockTime[cellPos])

proc pushSameTimeFiring(cellPos: int, matchTime: int32) =
  let step = stride
  let block0 = cellPos - step - 1
  if blockFires[block0] and blockTime[block0] == matchTime:
    heapPush(block0, matchTime)
  let block1 = cellPos - step
  if blockFires[block1] and blockTime[block1] == matchTime:
    heapPush(block1, matchTime)
  let block2 = cellPos - 1
  if blockFires[block2] and blockTime[block2] == matchTime:
    heapPush(block2, matchTime)
  if blockFires[cellPos] and blockTime[cellPos] == matchTime:
    heapPush(cellPos, matchTime)

proc buildInitial() =
  let totalGrid = stride * stride
  resetStamp()
  heapOverflow = false
  for i in 0 ..< totalGrid:
    cellTurn[i] = 0'i32
    remTurn[i] = InfTurn
    cellOwner[i] = 0'u8
    blockTime[i] = InfTurn
    blockFires[i] = false
    validBlock[i] = false
  for row in 1 ..< boardSize:
    let base = row * stride
    for col in 1 ..< boardSize:
      validBlock[base + col] = true
  for i in 0 ..< redCount:
    let pos = int(redMoves[i])
    cellTurn[pos] = int32(2 * i + 1)
    cellOwner[pos] = 1'u8
  for i in 0 ..< blackCount:
    let pos = int(blackMoves[i])
    cellTurn[pos] = int32(2 * i + 2)
    cellOwner[pos] = 2'u8
  curAlive[0] = 0
  curAlive[1] = redCount
  curAlive[2] = blackCount
  heapLen = 0
  for row in 1 ..< boardSize:
    let base = row * stride
    for col in 1 ..< boardSize:
      let blockPos = base + col
      let triggerTime = calcBlockTime(blockPos)
      blockTime[blockPos] = triggerTime
      heapPush(blockPos, triggerTime)
  while heapLen > 0:
    var blockPos = 0
    var triggerTime: int32 = 0
    heapPop(blockPos, triggerTime)
    if remTurn[blockPos] >= triggerTime and remTurn[blockPos + 1] >= triggerTime and
       remTurn[blockPos + stride] >= triggerTime and remTurn[blockPos + stride + 1] >= triggerTime:
      blockFires[blockPos] = true
      let corner0 = blockPos
      let corner1 = blockPos + 1
      let corner2 = blockPos + stride
      let corner3 = blockPos + stride + 1
      if remTurn[corner0] == InfTurn: curAlive[int(cellOwner[corner0])] -= 1
      if remTurn[corner0] > triggerTime: remTurn[corner0] = triggerTime
      if remTurn[corner1] == InfTurn: curAlive[int(cellOwner[corner1])] -= 1
      if remTurn[corner1] > triggerTime: remTurn[corner1] = triggerTime
      if remTurn[corner2] == InfTurn: curAlive[int(cellOwner[corner2])] -= 1
      if remTurn[corner2] > triggerTime: remTurn[corner2] = triggerTime
      if remTurn[corner3] == InfTurn: curAlive[int(cellOwner[corner3])] -= 1
      if remTurn[corner3] > triggerTime: remTurn[corner3] = triggerTime

proc killBlock(blockPos: int, triggerTime: int32) =
  blockFires[blockPos] = true
  let step = stride
  let corners = [blockPos, blockPos + 1, blockPos + step, blockPos + step + 1]
  for corner in corners:
    let prevRem = remTurn[corner]
    if prevRem > triggerTime:
      if prevRem == InfTurn:
        curAlive[int(cellOwner[corner])] -= 1
      else:
        pushSameTimeFiring(corner, prevRem)
      remTurn[corner] = triggerTime

proc unkillBlock(blockPos: int, oldTime: int32) =
  blockFires[blockPos] = false
  let step = stride
  let corners = [blockPos, blockPos + 1, blockPos + step, blockPos + step + 1]
  for corner in corners:
    if remTurn[corner] == oldTime:
      if not hasOtherFireAt(corner, oldTime, blockPos):
        remTurn[corner] = InfTurn
        curAlive[int(cellOwner[corner])] += 1
        pushStrictLater(corner, oldTime)

proc swapBlack(idxFirst: int, idxSecond: int) =
  let posFirst = int(blackMoves[idxFirst])
  let posSecond = int(blackMoves[idxSecond])
  blackMoves[idxFirst] = int32(posSecond)
  blackMoves[idxSecond] = int32(posFirst)
  let turnFirst = cellTurn[posFirst]
  let turnSecond = cellTurn[posSecond]
  cellTurn[posFirst] = turnSecond
  cellTurn[posSecond] = turnFirst
  let step = stride
  var touched: array[8, int]
  var touchLen = 0
  let candFirst = [posFirst - step - 1, posFirst - step, posFirst - 1, posFirst]
  for blockPos in candFirst:
    if validBlock[blockPos]:
      touched[touchLen] = blockPos
      touchLen += 1
  let candSecond = [posSecond - step - 1, posSecond - step, posSecond - 1, posSecond]
  for blockPos in candSecond:
    if validBlock[blockPos]:
      var duplicate = false
      for j in 0 ..< touchLen:
        if touched[j] == blockPos:
          duplicate = true
          break
      if not duplicate:
        touched[touchLen] = blockPos
        touchLen += 1
  resetStamp()
  heapLen = 0
  heapOverflow = false
  for i in 0 ..< touchLen:
    let blockPos = touched[i]
    let oldTime = blockTime[blockPos]
    let newTime = calcBlockTime(blockPos)
    if newTime != oldTime:
      if blockFires[blockPos]:
        unkillBlock(blockPos, oldTime)
      blockTime[blockPos] = newTime
      heapPush(blockPos, newTime)
  while heapLen > 0 and not heapOverflow:
    var blockPos = 0
    var triggerTime: int32 = 0
    heapPop(blockPos, triggerTime)
    if triggerTime != blockTime[blockPos]:
      continue
    let shouldFire = remTurn[blockPos] >= triggerTime and
                     remTurn[blockPos + 1] >= triggerTime and
                     remTurn[blockPos + step] >= triggerTime and
                     remTurn[blockPos + step + 1] >= triggerTime
    if shouldFire and not blockFires[blockPos]:
      killBlock(blockPos, triggerTime)
    elif not shouldFire and blockFires[blockPos]:
      unkillBlock(blockPos, triggerTime)
  if heapOverflow:
    buildInitial()

proc removeSimBlock(topLeft: int, counts: var array[3, int]) =
  let step = stride
  counts[int(simGrid[topLeft])] -= 1
  simGrid[topLeft] = 0'u8
  counts[int(simGrid[topLeft + 1])] -= 1
  simGrid[topLeft + 1] = 0'u8
  counts[int(simGrid[topLeft + step])] -= 1
  simGrid[topLeft + step] = 0'u8
  counts[int(simGrid[topLeft + step + 1])] -= 1
  simGrid[topLeft + step + 1] = 0'u8

proc applySimMove(cellPos: int, color: uint8, counts: var array[3, int]) =
  let step = stride
  simGrid[cellPos] = color
  counts[int(color)] += 1
  var mask = 0
  if simGrid[cellPos - step - 1] != 0'u8 and simGrid[cellPos - step] != 0'u8 and simGrid[cellPos - 1] != 0'u8:
    mask = mask or 1
  if simGrid[cellPos - step] != 0'u8 and simGrid[cellPos - step + 1] != 0'u8 and simGrid[cellPos + 1] != 0'u8:
    mask = mask or 2
  if simGrid[cellPos - 1] != 0'u8 and simGrid[cellPos + step - 1] != 0'u8 and simGrid[cellPos + step] != 0'u8:
    mask = mask or 4
  if simGrid[cellPos + 1] != 0'u8 and simGrid[cellPos + step] != 0'u8 and simGrid[cellPos + step + 1] != 0'u8:
    mask = mask or 8
  if mask != 0:
    if (mask and 1) != 0: removeSimBlock(cellPos - step - 1, counts)
    if (mask and 2) != 0: removeSimBlock(cellPos - step, counts)
    if (mask and 4) != 0: removeSimBlock(cellPos - 1, counts)
    if (mask and 8) != 0: removeSimBlock(cellPos, counts)

proc simulateFull(outRed: var int, outBlack: var int) =
  let totalGrid = stride * stride
  for i in 0 ..< totalGrid:
    simGrid[i] = 0'u8
  var counts: array[3, int]
  for turnIdx in 0 ..< redCount:
    applySimMove(int(redMoves[turnIdx]), 1'u8, counts)
    if turnIdx < blackCount:
      applySimMove(int(blackMoves[turnIdx]), 2'u8, counts)
  outRed = counts[1]
  outBlack = counts[2]

proc applySmallMove(cellPos: int, color: uint8, undoPos: var array[10, int], undoVal: var array[10, uint8], undoLen: var int) =
  let step = smallStride
  undoLen = 0
  undoPos[undoLen] = cellPos
  undoVal[undoLen] = smallGrid[cellPos]
  undoLen += 1
  smallGrid[cellPos] = color
  smallAlive[int(color)] += 1
  var mask = 0
  if smallGrid[cellPos - step - 1] != 0'u8 and smallGrid[cellPos - step] != 0'u8 and smallGrid[cellPos - 1] != 0'u8:
    mask = mask or 1
  if smallGrid[cellPos - step] != 0'u8 and smallGrid[cellPos - step + 1] != 0'u8 and smallGrid[cellPos + 1] != 0'u8:
    mask = mask or 2
  if smallGrid[cellPos - 1] != 0'u8 and smallGrid[cellPos + step - 1] != 0'u8 and smallGrid[cellPos + step] != 0'u8:
    mask = mask or 4
  if smallGrid[cellPos + 1] != 0'u8 and smallGrid[cellPos + step] != 0'u8 and smallGrid[cellPos + step + 1] != 0'u8:
    mask = mask or 8
  if mask != 0:
    let offsets = [-step - 1, -step, -1, 0]
    for bitIdx in 0 .. 3:
      if (mask and (1 shl bitIdx)) != 0:
        let topLeft = cellPos + offsets[bitIdx]
        let corners = [topLeft, topLeft + 1, topLeft + step, topLeft + step + 1]
        for corner in corners:
          let prevVal = smallGrid[corner]
          if prevVal != 0'u8:
            undoPos[undoLen] = corner
            undoVal[undoLen] = prevVal
            undoLen += 1
            smallAlive[int(prevVal)] -= 1
            smallGrid[corner] = 0'u8

proc undoSmallMove(undoPos: var array[10, int], undoVal: var array[10, uint8], undoLen: int) =
  for idx in countdown(undoLen - 1, 0):
    let pos = undoPos[idx]
    let curVal = smallGrid[pos]
    if curVal != 0'u8:
      smallAlive[int(curVal)] -= 1
    let prevVal = undoVal[idx]
    smallGrid[pos] = prevVal
    if prevVal != 0'u8:
      smallAlive[int(prevVal)] += 1

proc dfsSmall(depth: int) =
  if smallFound:
    return
  let remRed = redCount - depth
  let remBlack = blackCount - depth
  if smallAlive[1] + remRed < targetRed or smallAlive[2] + remBlack < targetBlack:
    return
  if depth == blackCount:
    var redUndoPos: array[10, int]
    var redUndoVal: array[10, uint8]
    var redUndoLen = 0
    if redCount > blackCount:
      applySmallMove(int(redMoves[depth]), 1'u8, redUndoPos, redUndoVal, redUndoLen)
    if smallAlive[1] == targetRed and smallAlive[2] == targetBlack:
      smallFound = true
      for i in 0 ..< blackCount:
        blackMoves[i] = smallOrder[i]
    if redCount > blackCount:
      undoSmallMove(redUndoPos, redUndoVal, redUndoLen)
    return
  var redUndoPos: array[10, int]
  var redUndoVal: array[10, uint8]
  var redUndoLen = 0
  applySmallMove(int(redMoves[depth]), 1'u8, redUndoPos, redUndoVal, redUndoLen)
  let afterRemRed = redCount - depth - 1
  if smallAlive[1] + afterRemRed >= targetRed and smallAlive[2] + remBlack >= targetBlack:
    for i in 0 ..< blackCount:
      if not smallUsed[i]:
        smallUsed[i] = true
        smallOrder[depth] = origBlack[i]
        var blackUndoPos: array[10, int]
        var blackUndoVal: array[10, uint8]
        var blackUndoLen = 0
        applySmallMove(int(origBlack[i]), 2'u8, blackUndoPos, blackUndoVal, blackUndoLen)
        dfsSmall(depth + 1)
        undoSmallMove(blackUndoPos, blackUndoVal, blackUndoLen)
        smallUsed[i] = false
        if smallFound:
          break
  undoSmallMove(redUndoPos, redUndoVal, redUndoLen)

proc solveSmallExact(): bool =
  smallStride = stride
  let totalGrid = stride * stride
  for i in 0 ..< totalGrid:
    smallGrid[i] = 0'u8
  smallAlive[0] = 0
  smallAlive[1] = 0
  smallAlive[2] = 0
  for i in 0 ..< blackCount:
    smallUsed[i] = false
  smallFound = false
  dfsSmall(0)
  return smallFound

proc shuffleBlack(rng: var RngState) =
  for i in countdown(blackCount - 1, 1):
    let swapIdx = rng.nextRandInt(i + 1)
    let saved = blackMoves[i]
    blackMoves[i] = blackMoves[swapIdx]
    blackMoves[swapIdx] = saved

proc copyBlack(src: var array[MaxCells, int32], dst: var array[MaxCells, int32]) =
  for i in 0 ..< blackCount:
    dst[i] = src[i]

proc reverseBlack(arr: var array[MaxCells, int32]) =
  let half = blackCount div 2
  for i in 0 ..< half:
    let saved = arr[i]
    arr[i] = arr[blackCount - 1 - i]
    arr[blackCount - 1 - i] = saved

proc buildCandidateOrder(mode: int) =
  let step = stride
  if mode == 0:
    copyBlack(origBlack, workBlack)
  elif mode == 1:
    copyBlack(origBlack, workBlack)
    reverseBlack(workBlack)
  elif mode == 2:
    var outIdx = 0
    for col in 1 .. boardSize:
      for row in 1 .. boardSize:
        let pos = row * step + col
        if cellOwner[pos] == 2'u8:
          workBlack[outIdx] = int32(pos)
          outIdx += 1
  elif mode == 3:
    var outIdx = 0
    for col in countdown(boardSize, 1):
      for row in countdown(boardSize, 1):
        let pos = row * step + col
        if cellOwner[pos] == 2'u8:
          workBlack[outIdx] = int32(pos)
          outIdx += 1
  elif mode == 4:
    var outIdx = 0
    for quad in 0 .. 3:
      let rowPar = quad shr 1
      let colPar = quad and 1
      for row in 1 .. boardSize:
        if (row and 1) != rowPar:
          continue
        for col in 1 .. boardSize:
          if (col and 1) != colPar:
            continue
          let pos = row * step + col
          if cellOwner[pos] == 2'u8:
            workBlack[outIdx] = int32(pos)
            outIdx += 1
  elif mode == 5 or mode == 6:
    for deg in 0 .. 8:
      neighborCount[deg] = 0
    for i in 0 ..< blackCount:
      let pos = int(origBlack[i])
      var blackNeighbors = 0
      if cellOwner[pos - step - 1] == 2'u8: blackNeighbors += 1
      if cellOwner[pos - step] == 2'u8: blackNeighbors += 1
      if cellOwner[pos - step + 1] == 2'u8: blackNeighbors += 1
      if cellOwner[pos - 1] == 2'u8: blackNeighbors += 1
      if cellOwner[pos + 1] == 2'u8: blackNeighbors += 1
      if cellOwner[pos + step - 1] == 2'u8: blackNeighbors += 1
      if cellOwner[pos + step] == 2'u8: blackNeighbors += 1
      if cellOwner[pos + step + 1] == 2'u8: blackNeighbors += 1
      neighborKey[i] = int32(blackNeighbors)
      neighborCount[blackNeighbors] += 1
    var prefix = 0
    if mode == 5:
      for deg in 0 .. 8:
        let cnt = neighborCount[deg]
        neighborCount[deg] = prefix
        prefix += cnt
    else:
      for deg in countdown(8, 0):
        let cnt = neighborCount[deg]
        neighborCount[deg] = prefix
        prefix += cnt
    for i in 0 ..< blackCount:
      let deg = int(neighborKey[i])
      workBlack[neighborCount[deg]] = origBlack[i]
      neighborCount[deg] += 1
  else:
    let maxTurnVal = 2 * redCount + 1
    for key in 0 .. maxTurnVal:
      bucketHead[key] = -1'i32
    for i in 0 ..< blackCount:
      let pos = int(origBlack[i])
      var bestBlockRed = maxTurnVal
      let blocks = [pos - step - 1, pos - step, pos - 1, pos]
      for blockPos in blocks:
        if validBlock[blockPos]:
          var maxRed = 0
          if cellOwner[blockPos] == 1'u8 and int(cellTurn[blockPos]) > maxRed: maxRed = int(cellTurn[blockPos])
          if cellOwner[blockPos + 1] == 1'u8 and int(cellTurn[blockPos + 1]) > maxRed: maxRed = int(cellTurn[blockPos + 1])
          if cellOwner[blockPos + step] == 1'u8 and int(cellTurn[blockPos + step]) > maxRed: maxRed = int(cellTurn[blockPos + step])
          if cellOwner[blockPos + step + 1] == 1'u8 and int(cellTurn[blockPos + step + 1]) > maxRed: maxRed = int(cellTurn[blockPos + step + 1])
          if maxRed < bestBlockRed:
            bestBlockRed = maxRed
      bucketNext[i] = bucketHead[bestBlockRed]
      bucketHead[bestBlockRed] = int32(i)
    var outIdx = 0
    if mode == 7:
      for key in 0 .. maxTurnVal:
        var node = int(bucketHead[key])
        while node != -1:
          workBlack[outIdx] = origBlack[node]
          outIdx += 1
          node = int(bucketNext[node])
    else:
      for key in countdown(maxTurnVal, 0):
        var node = int(bucketHead[key])
        while node != -1:
          workBlack[outIdx] = origBlack[node]
          outIdx += 1
          node = int(bucketNext[node])

proc absInt(value: int): int =
  if value < 0: -value else: value

proc currentError(): int =
  return absInt(curAlive[1] - targetRed) + absInt(curAlive[2] - targetBlack)

proc verifyCandidate(): bool =
  var checkRed = 0
  var checkBlack = 0
  simulateFull(checkRed, checkBlack)
  return checkRed == targetRed and checkBlack == targetBlack

proc solveCase(caseIndex: int, stepBudget: int, stepsUsed: var int): bool =
  stepsUsed = 0
  if targetRed < 0 or targetBlack < 0 or targetRed > redCount or targetBlack > blackCount:
    return false
  if boardSize >= 3 and targetRed + targetBlack > boardSize * boardSize - 4:
    return false
  if boardSize <= 4:
    if solveSmallExact():
      return verifyCandidate()
    return false

  var rng = RngState(seed: uint64(0x9E3779B97F4A7C15'u64) xor
    (uint64(caseIndex) * 0xBF58476D1CE4E5B9'u64) xor
    (uint64(boardSize * 1009 + targetRed * 37 + targetBlack) * 0x94D049BB133111EB'u64))
  if rng.seed == 0'u64:
    rng.seed = 1'u64

  copyBlack(origBlack, blackMoves)
  shuffleBlack(rng)
  buildInitial()
  var bestErr = currentError()
  copyBlack(blackMoves, bestBlack)
  if bestErr == 0 and verifyCandidate():
    return true

  if bestErr > 150 or boardSize <= 100:
    for mode in 0 .. 8:
      buildCandidateOrder(mode)
      copyBlack(workBlack, blackMoves)
      buildInitial()
      let candErr = currentError()
      if candErr < bestErr:
        bestErr = candErr
        copyBlack(blackMoves, bestBlack)
        if bestErr == 0 and verifyCandidate():
          return true

  copyBlack(bestBlack, blackMoves)
  buildInitial()
  var err = currentError()
  var stall = 0
  var stallLimit = 60000
  if boardSize <= 25:
    stallLimit = max(3000, blackCount * 20)
  elif boardSize <= 80:
    stallLimit = 25000

  while stepsUsed < stepBudget:
    if err == 0:
      if verifyCandidate():
        return true
      buildInitial()
      err = currentError()
      if err == 0:
        return verifyCandidate()
    let idxFirst = rng.nextRandInt(blackCount)
    let idxSecond = rng.nextRandInt(blackCount)
    if idxFirst == idxSecond:
      continue
    stepsUsed += 1
    swapBlack(idxFirst, idxSecond)
    let nextErr = currentError()
    if nextErr < err:
      err = nextErr
      stall = 0
    elif nextErr == err:
      stall += 1
    else:
      swapBlack(idxFirst, idxSecond)
      stall += 1
    if stall > stallLimit and stepsUsed + 2000 < stepBudget:
      stall = 0
      copyBlack(origBlack, blackMoves)
      shuffleBlack(rng)
      buildInitial()
      err = currentError()

  return err == 0 and verifyCandidate()

proc main() =
  initCoordText()
  readAllInput()
  if inputLen == 0:
    return
  let caseCount = nextInt()
  var remainingBudget = TotalStepBudget
  for caseIndex in 1 .. caseCount:
    boardSize = nextInt()
    targetRed = nextInt()
    targetBlack = nextInt()
    stride = boardSize + 2
    let totalCells = boardSize * boardSize
    redCount = (totalCells + 1) div 2
    blackCount = totalCells div 2
    caseMark += 1
    if caseMark > 1000000000'i32:
      caseMark = 1'i32
      let totalGrid = stride * stride
      for i in 0 ..< totalGrid:
        cellMark[i] = 0'i32
    for i in 0 ..< redCount:
      let row = nextInt()
      let col = nextInt()
      let pos = row * stride + col
      redMoves[i] = int32(pos)
      cellMark[pos] = caseMark
    var blackIdx = 0
    for row in 1 .. boardSize:
      let base = row * stride
      for col in 1 .. boardSize:
        let pos = base + col
        if cellMark[pos] != caseMark:
          origBlack[blackIdx] = int32(pos)
          blackIdx += 1
    let casesLeft = caseCount - caseIndex + 1
    var caseBudget = remainingBudget div casesLeft
    if caseBudget > MaxCaseBudget:
      caseBudget = MaxCaseBudget
    if caseBudget < MinCaseBudget:
      caseBudget = MinCaseBudget
    var stepsUsed = 0
    let solved = solveCase(caseIndex, caseBudget, stepsUsed)
    remainingBudget -= stepsUsed
    if remainingBudget < 0:
      remainingBudget = 0
    appendCaseHeader(caseIndex, solved)
    if solved:
      appendBlackMoves()
  flushOutput()

main()
