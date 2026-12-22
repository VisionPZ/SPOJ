{.push checks: off.}
{.passC: "-O3".}

const
  boardWidth = 10
  boardHeight = 20
  boardRowsCap = 24
  fullRowMask = 1023'u16
  nonWellMask = 1022'u16
  wellColBit = 1'u16
  firstDigitCode = 48
  flushBlockBytes = 1 shl 18
  lookaheadBudget = 150000
  fallbackLookBudget = 200000
  impossibleScore = -2000000000'i32
  rowScoreTable: array[5, int64] = [0'i64, 1'i64, 5'i64, 15'i64, 30'i64]

type
  RotationShape = object
    angle: int8
    width: int8
    height: int8
    bottomOffset: array[4, int8]
    topOffset: array[4, int8]
    rowBits: array[4, uint16]
    rowPop: array[4, int8]

  PieceShape = object
    rotationCount: int8
    rotations: array[4, RotationShape]

  CandidateMove = object
    score: int32
    rotIndex: int8
    leftCol: int8
    baseRow: int8

var
  pieceShapes: array[7, PieceShape]
  popCountTable: array[1024, int32]
  rowTransTable: array[1024, int32]
  wellCellTable: array[1024, uint16]
  boardRows: array[boardRowsCap, uint16]
  columnHeights: array[boardWidth, int]
  inputData: string
  scanPos: int
  outputBuffer: string
  casePieces: seq[int8]
  bestMoveRot: seq[int8]
  bestMoveCol: seq[int8]
  trialMoveRot: seq[int8]
  trialMoveCol: seq[int8]
  fallbackUsed: int

proc buildLookupTables() =
  for mask in 0 .. 1023:
    var ones: int32 = 0
    var tempMask = mask
    while tempMask != 0:
      ones += (tempMask and 1).int32
      tempMask = tempMask shr 1
    popCountTable[mask] = ones
    var transitions: int32 = 0
    var prevCell = 1
    for col in 0 ..< boardWidth:
      let curCell = (mask shr col) and 1
      if curCell != prevCell:
        inc transitions
      prevCell = curCell
    if prevCell != 1:
      inc transitions
    rowTransTable[mask] = transitions
    let maskVal = mask.uint16
    let leftFilled = (maskVal shl 1) or 1'u16
    let rightFilled = (maskVal shr 1) or 512'u16
    wellCellTable[mask] = (not maskVal) and leftFilled and rightFilled and fullRowMask

  pieceShapes[1].rotationCount = 2
  pieceShapes[1].rotations[0] = RotationShape(
    angle: 0, width: 4, height: 1,
    bottomOffset: [0'i8, 0, 0, 0], topOffset: [1'i8, 1, 1, 1],
    rowBits: [15'u16, 0, 0, 0], rowPop: [4'i8, 0, 0, 0]
  )
  pieceShapes[1].rotations[1] = RotationShape(
    angle: 1, width: 1, height: 4,
    bottomOffset: [0'i8, 0, 0, 0], topOffset: [4'i8, 0, 0, 0],
    rowBits: [1'u16, 1, 1, 1], rowPop: [1'i8, 1, 1, 1]
  )

  pieceShapes[2].rotationCount = 4
  pieceShapes[2].rotations[0] = RotationShape(
    angle: 0, width: 3, height: 2,
    bottomOffset: [0'i8, 0, 0, 0], topOffset: [1'i8, 1, 2, 0],
    rowBits: [7'u16, 4, 0, 0], rowPop: [3'i8, 1, 0, 0]
  )
  pieceShapes[2].rotations[1] = RotationShape(
    angle: 1, width: 2, height: 3,
    bottomOffset: [0'i8, 0, 0, 0], topOffset: [3'i8, 1, 0, 0],
    rowBits: [3'u16, 1, 1, 0], rowPop: [2'i8, 1, 1, 0]
  )
  pieceShapes[2].rotations[2] = RotationShape(
    angle: 2, width: 3, height: 2,
    bottomOffset: [0'i8, 1, 1, 0], topOffset: [2'i8, 2, 2, 0],
    rowBits: [1'u16, 7, 0, 0], rowPop: [1'i8, 3, 0, 0]
  )
  pieceShapes[2].rotations[3] = RotationShape(
    angle: 3, width: 2, height: 3,
    bottomOffset: [2'i8, 0, 0, 0], topOffset: [3'i8, 3, 0, 0],
    rowBits: [2'u16, 2, 3, 0], rowPop: [1'i8, 1, 2, 0]
  )

  pieceShapes[3].rotationCount = 4
  pieceShapes[3].rotations[0] = RotationShape(
    angle: 0, width: 3, height: 2,
    bottomOffset: [0'i8, 0, 0, 0], topOffset: [2'i8, 1, 1, 0],
    rowBits: [7'u16, 1, 0, 0], rowPop: [3'i8, 1, 0, 0]
  )
  pieceShapes[3].rotations[1] = RotationShape(
    angle: 1, width: 2, height: 3,
    bottomOffset: [0'i8, 2, 0, 0], topOffset: [3'i8, 3, 0, 0],
    rowBits: [1'u16, 1, 3, 0], rowPop: [1'i8, 1, 2, 0]
  )
  pieceShapes[3].rotations[2] = RotationShape(
    angle: 2, width: 3, height: 2,
    bottomOffset: [1'i8, 1, 0, 0], topOffset: [2'i8, 2, 2, 0],
    rowBits: [4'u16, 7, 0, 0], rowPop: [1'i8, 3, 0, 0]
  )
  pieceShapes[3].rotations[3] = RotationShape(
    angle: 3, width: 2, height: 3,
    bottomOffset: [0'i8, 0, 0, 0], topOffset: [1'i8, 3, 0, 0],
    rowBits: [3'u16, 2, 2, 0], rowPop: [2'i8, 1, 1, 0]
  )

  pieceShapes[4].rotationCount = 2
  pieceShapes[4].rotations[0] = RotationShape(
    angle: 0, width: 3, height: 2,
    bottomOffset: [1'i8, 0, 0, 0], topOffset: [2'i8, 2, 1, 0],
    rowBits: [6'u16, 3, 0, 0], rowPop: [2'i8, 2, 0, 0]
  )
  pieceShapes[4].rotations[1] = RotationShape(
    angle: 1, width: 2, height: 3,
    bottomOffset: [0'i8, 1, 0, 0], topOffset: [2'i8, 3, 0, 0],
    rowBits: [1'u16, 3, 2, 0], rowPop: [1'i8, 2, 1, 0]
  )

  pieceShapes[5].rotationCount = 2
  pieceShapes[5].rotations[0] = RotationShape(
    angle: 0, width: 3, height: 2,
    bottomOffset: [0'i8, 0, 1, 0], topOffset: [1'i8, 2, 2, 0],
    rowBits: [3'u16, 6, 0, 0], rowPop: [2'i8, 2, 0, 0]
  )
  pieceShapes[5].rotations[1] = RotationShape(
    angle: 1, width: 2, height: 3,
    bottomOffset: [1'i8, 0, 0, 0], topOffset: [3'i8, 2, 0, 0],
    rowBits: [2'u16, 3, 1, 0], rowPop: [1'i8, 2, 1, 0]
  )

  pieceShapes[6].rotationCount = 1
  pieceShapes[6].rotations[0] = RotationShape(
    angle: 0, width: 2, height: 2,
    bottomOffset: [0'i8, 0, 0, 0], topOffset: [2'i8, 2, 0, 0],
    rowBits: [3'u16, 3, 0, 0], rowPop: [2'i8, 2, 0, 0]
  )

proc readAllInput() =
  var lineBuffer = newStringOfCap(4096)
  inputData = newStringOfCap(1 shl 20)
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')

proc nextInt(): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digitCode = int(inputData[scanPos]) - firstDigitCode
    if digitCode < 0 or digitCode > 9:
      break
    value = value * 10 + digitCode
    inc scanPos
  result = value

proc flushOutput(forceFlush: bool) =
  if forceFlush or outputBuffer.len >= flushBlockBytes:
    if outputBuffer.len > 0:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

proc appendMoveLine(rotAngle: int8, colOneBased: int8) {.inline.} =
  outputBuffer.add(char(firstDigitCode + rotAngle.int))
  outputBuffer.add(' ')
  if colOneBased == 10:
    outputBuffer.add("10\n")
  else:
    outputBuffer.add(char(firstDigitCode + colOneBased.int))
    outputBuffer.add('\n')

proc clearBoardState() =
  for row in 0 ..< boardRowsCap:
    boardRows[row] = 0'u16
  for col in 0 ..< boardWidth:
    columnHeights[col] = 0

proc evaluateSurvival(rows: var array[boardRowsCap, uint16], topRow: int, cleared: int, erodedCells: int, landingTwice: int): int32 {.inline.} =
  var rowTrans: int32 = 0
  var colTrans: int32 = 0
  var holeCount: int32 = 0
  var wellSum: int32 = 0
  var seenFilled: uint16 = 0
  var prevMask: uint16 = 0
  var hasPrev = false
  var openDepthOne: uint16 = 0
  var openDepthTwo: uint16 = 0
  var row = topRow
  while row >= 0:
    let mask = rows[row]
    if mask == fullRowMask:
      dec row
      continue
    rowTrans += rowTransTable[mask]
    if hasPrev:
      colTrans += popCountTable[prevMask xor mask]
    else:
      colTrans += popCountTable[mask]
    holeCount += popCountTable[seenFilled and (not mask) and fullRowMask]
    let wellMask = wellCellTable[mask]
    wellSum += popCountTable[wellMask]
    let depthTwo = wellMask and openDepthOne
    wellSum += popCountTable[depthTwo]
    let depthThree = depthTwo and openDepthTwo
    wellSum += popCountTable[depthThree]
    openDepthTwo = depthTwo
    openDepthOne = wellMask
    seenFilled = seenFilled or mask
    prevMask = mask
    hasPrev = true
    dec row
  if hasPrev:
    colTrans += popCountTable[prevMask xor fullRowMask]
  let erodedMetric = (cleared * erodedCells).int32
  result = -225'i32 * landingTwice.int32 + 342'i32 * erodedMetric - 322'i32 * rowTrans - 935'i32 * colTrans - 790'i32 * holeCount - 339'i32 * wellSum

proc evaluateScoring(rows: var array[boardRowsCap, uint16], topRow: int, cleared: int, erodedCells: int, landingTwice: int, maxHeight: int, useWell: bool): int32 {.inline.} =
  var rowTrans: int32 = 0
  var colTrans: int32 = 0
  var holeCount: int32 = 0
  var wellSum: int32 = 0
  var innerWellSum: int32 = 0
  var seenFilled: uint16 = 0
  var prevMask: uint16 = 0
  var hasPrev = false
  var openDepthOne: uint16 = 0
  var openDepthTwo: uint16 = 0
  var wellFilledCells: int32 = 0
  var readyRows: int32 = 0
  var wellBlocked = false
  var row = topRow
  while row >= 0:
    let mask = rows[row]
    if mask == fullRowMask:
      dec row
      continue
    rowTrans += rowTransTable[mask]
    if hasPrev:
      colTrans += popCountTable[prevMask xor mask]
    else:
      colTrans += popCountTable[mask]
    holeCount += popCountTable[seenFilled and (not mask) and fullRowMask]
    if useWell:
      if (mask and wellColBit) != 0:
        inc wellFilledCells
        wellBlocked = true
      elif (not wellBlocked) and (mask and nonWellMask) == nonWellMask:
        inc readyRows
    let wellMask = wellCellTable[mask]
    wellSum += popCountTable[wellMask]
    let depthTwo = wellMask and openDepthOne
    wellSum += popCountTable[depthTwo]
    let depthThree = depthTwo and openDepthTwo
    wellSum += popCountTable[depthThree]
    if useWell:
      innerWellSum += popCountTable[wellMask and nonWellMask] + popCountTable[depthTwo and nonWellMask] + popCountTable[depthThree and nonWellMask]
    openDepthTwo = depthTwo
    openDepthOne = wellMask
    seenFilled = seenFilled or mask
    prevMask = mask
    hasPrev = true
    dec row
  if hasPrev:
    colTrans += popCountTable[prevMask xor fullRowMask]
  if maxHeight >= 14:
    let erodedMetric = (cleared * erodedCells).int32
    var highBonus: int32 = 0
    if cleared == 4:
      highBonus = 80000'i32
    elif cleared == 3:
      highBonus = 15000'i32
    return -225'i32 * landingTwice.int32 + 342'i32 * erodedMetric + highBonus - 322'i32 * rowTrans - 935'i32 * colTrans - 790'i32 * holeCount - 339'i32 * wellSum
  var clearBonus: int32 = 0
  if cleared == 4:
    clearBonus = 100000'i32
  elif cleared == 3:
    clearBonus = 18000'i32
  elif cleared == 1:
    clearBonus = -2500'i32
  if not useWell:
    let erodedMetric = (cleared * erodedCells).int32
    return clearBonus + 342'i32 * erodedMetric - 140'i32 * landingTwice.int32 - 322'i32 * rowTrans - 935'i32 * colTrans - 1400'i32 * holeCount - 339'i32 * wellSum
  var wellPenalty = innerWellSum * 339'i32
  if holeCount > 0 or wellFilledCells > 0:
    wellPenalty += wellFilledCells * 1100'i32
  var readyBonus: int32 = 0
  if wellFilledCells == 0:
    readyBonus = readyRows * 1400'i32
  result = clearBonus + readyBonus - 100'i32 * landingTwice.int32 - 322'i32 * rowTrans - 935'i32 * colTrans - 2200'i32 * holeCount - wellPenalty

proc applyMove(rows: var array[boardRowsCap, uint16], colH: var array[boardWidth, int], curTop: var int, shape: RotationShape, leftCol: int, baseRow: int): int {.inline.} =
  let width = shape.width.int
  let height = shape.height.int
  for offset in 0 ..< height:
    let targetRow = baseRow + offset
    rows[targetRow] = rows[targetRow] or (shape.rowBits[offset] shl leftCol)
  let topLimit = if baseRow + height > curTop: baseRow + height else: curTop
  var writeRow = 0
  var cleared = 0
  for readRow in 0 ..< topLimit:
    if rows[readRow] == fullRowMask:
      inc cleared
    else:
      rows[writeRow] = rows[readRow]
      inc writeRow
  for clearRow in writeRow ..< topLimit:
    rows[clearRow] = 0'u16
  curTop = writeRow
  if cleared > 0:
    for col in 0 ..< boardWidth:
      var colTop = 0
      let colBit = 1'u16 shl col
      var scanRow = curTop - 1
      while scanRow >= 0:
        if (rows[scanRow] and colBit) != 0:
          colTop = scanRow + 1
          break
        dec scanRow
      colH[col] = colTop
  else:
    for colOffset in 0 ..< width:
      let candidateTop = baseRow + shape.topOffset[colOffset].int
      if candidateTop > colH[leftCol + colOffset]:
        colH[leftCol + colOffset] = candidateTop
  result = cleared

proc solveUniformSequence(pieceCount: int, kind: int): int64 =
  if kind == 1:
    for idx in 0 ..< pieceCount:
      bestMoveRot[idx] = 1'i8
      bestMoveCol[idx] = (1 + (idx mod boardWidth)).int8
    return (pieceCount div 10).int64 * 30'i64
  if kind == 6:
    for idx in 0 ..< pieceCount:
      bestMoveRot[idx] = 0'i8
      bestMoveCol[idx] = (1 + (idx mod 5) * 2).int8
    return (pieceCount div 5).int64 * 5'i64
  if kind == 2:
    for idx in 0 ..< pieceCount:
      let pairIdx = (idx shr 1) mod 5
      let isSecond = (idx and 1) == 1
      bestMoveRot[idx] = if isSecond: 3'i8 else: 1'i8
      bestMoveCol[idx] = (1 + pairIdx * 2).int8
    return (pieceCount div 10).int64 * 16'i64
  if kind == 3:
    for idx in 0 ..< pieceCount:
      let pairIdx = (idx shr 1) mod 5
      let isSecond = (idx and 1) == 1
      bestMoveRot[idx] = if isSecond: 1'i8 else: 3'i8
      bestMoveCol[idx] = (1 + pairIdx * 2).int8
    return (pieceCount div 10).int64 * 16'i64
  result = -1'i64

proc evaluateSingleMove(rows: var array[boardRowsCap, uint16], colH: var array[boardWidth, int], curTop: int, shape: RotationShape, leftCol: int, baseRow: int, strategyMode: int): int32 {.inline.} =
  let height = shape.height.int
  var savedRows: array[4, uint16]
  var cleared = 0
  var erodedCells = 0
  for offset in 0 ..< height:
    let targetRow = baseRow + offset
    savedRows[offset] = rows[targetRow]
    let merged = rows[targetRow] or (shape.rowBits[offset] shl leftCol)
    rows[targetRow] = merged
    if merged == fullRowMask:
      inc cleared
      erodedCells += shape.rowPop[offset].int
  let candTop = if baseRow + height > curTop: baseRow + height else: curTop
  let landingTwice = baseRow * 2 + height
  result =
    if strategyMode == 0:
      evaluateSurvival(rows, candTop - 1, cleared, erodedCells, landingTwice)
    elif strategyMode == 1:
      evaluateScoring(rows, candTop - 1, cleared, erodedCells, landingTwice, candTop - cleared, false)
    else:
      evaluateScoring(rows, candTop - 1, cleared, erodedCells, landingTwice, candTop - cleared, true)
  for offset in 0 ..< height:
    rows[baseRow + offset] = savedRows[offset]

proc runStrategy(pieceCount: int, strategyMode: int, lookaheadK: int, outRot: var seq[int8], outCol: var seq[int8]): int64 =
  clearBoardState()
  var curTop = 0
  var totalScore: int64 = 0
  var candidates: array[34, CandidateMove]
  var nextRows: array[boardRowsCap, uint16]
  var nextColH: array[boardWidth, int]
  for idx in 0 ..< pieceCount:
    let pieceKind = casePieces[idx].int
    let rotCount = pieceShapes[pieceKind].rotationCount.int
    var bestScore = impossibleScore
    var chosenRot = -1
    var chosenCol = -1
    var chosenBaseRow = 0
    if lookaheadK <= 1 or idx + 1 >= pieceCount:
      for rotIdx in 0 ..< rotCount:
        let shape = pieceShapes[pieceKind].rotations[rotIdx]
        let width = shape.width.int
        let height = shape.height.int
        for leftCol in 0 .. (boardWidth - width):
          var baseRow = 0
          for colOffset in 0 ..< width:
            let candRow = columnHeights[leftCol + colOffset] - shape.bottomOffset[colOffset].int
            if candRow > baseRow:
              baseRow = candRow
          if baseRow + height > boardHeight:
            continue
          let moveScore = evaluateSingleMove(boardRows, columnHeights, curTop, shape, leftCol, baseRow, strategyMode)
          if moveScore > bestScore:
            bestScore = moveScore
            chosenRot = rotIdx
            chosenCol = leftCol
            chosenBaseRow = baseRow
    else:
      var candCount = 0
      for rotIdx in 0 ..< rotCount:
        let shape = pieceShapes[pieceKind].rotations[rotIdx]
        let width = shape.width.int
        let height = shape.height.int
        for leftCol in 0 .. (boardWidth - width):
          var baseRow = 0
          for colOffset in 0 ..< width:
            let candRow = columnHeights[leftCol + colOffset] - shape.bottomOffset[colOffset].int
            if candRow > baseRow:
              baseRow = candRow
          if baseRow + height > boardHeight:
            continue
          let moveScore = evaluateSingleMove(boardRows, columnHeights, curTop, shape, leftCol, baseRow, strategyMode)
          candidates[candCount] = CandidateMove(
            score: moveScore,
            rotIndex: rotIdx.int8,
            leftCol: leftCol.int8,
            baseRow: baseRow.int8
          )
          inc candCount
      if candCount == 0:
        return -1'i64
      let keepCount = if candCount < lookaheadK: candCount else: lookaheadK
      for firstIdx in 0 ..< keepCount:
        var maxIdx = firstIdx
        for scanIdx in (firstIdx + 1) ..< candCount:
          if candidates[scanIdx].score > candidates[maxIdx].score:
            maxIdx = scanIdx
        if maxIdx != firstIdx:
          swap(candidates[firstIdx], candidates[maxIdx])
      let nextKind = casePieces[idx + 1].int
      let nextRotCount = pieceShapes[nextKind].rotationCount.int
      for candIdx in 0 ..< keepCount:
        let cand = candidates[candIdx]
        nextRows = boardRows
        nextColH = columnHeights
        var nextTop = curTop
        let firstShape = pieceShapes[pieceKind].rotations[cand.rotIndex.int]
        let clearedOne = applyMove(nextRows, nextColH, nextTop, firstShape, cand.leftCol.int, cand.baseRow.int)
        var bestFollow = impossibleScore
        for nextRotIdx in 0 ..< nextRotCount:
          let nextShape = pieceShapes[nextKind].rotations[nextRotIdx]
          let nextWidth = nextShape.width.int
          let nextHeight = nextShape.height.int
          for nextCol in 0 .. (boardWidth - nextWidth):
            var nextBaseRow = 0
            for colOffset in 0 ..< nextWidth:
              let candRow = nextColH[nextCol + colOffset] - nextShape.bottomOffset[colOffset].int
              if candRow > nextBaseRow:
                nextBaseRow = candRow
            if nextBaseRow + nextHeight > boardHeight:
              continue
            let followScore = evaluateSingleMove(nextRows, nextColH, nextTop, nextShape, nextCol, nextBaseRow, strategyMode)
            if followScore > bestFollow:
              bestFollow = followScore
        var firstClearBonus: int32 = 0
        if strategyMode > 0:
          if clearedOne == 4:
            firstClearBonus = 80000'i32
          elif clearedOne == 3:
            firstClearBonus = 25000'i32
          elif clearedOne == 2:
            firstClearBonus = 5000'i32
          elif clearedOne == 1:
            firstClearBonus = -1000'i32
        else:
          firstClearBonus = clearedOne.int32 * 400'i32
        let combined =
          if bestFollow == impossibleScore:
            impossibleScore + 1'i32
          else:
            bestFollow + firstClearBonus
        if combined > bestScore:
          bestScore = combined
          chosenRot = cand.rotIndex.int
          chosenCol = cand.leftCol.int
          chosenBaseRow = cand.baseRow.int
    if chosenRot < 0:
      return -1'i64
    let finalShape = pieceShapes[pieceKind].rotations[chosenRot]
    let clearedNow = applyMove(boardRows, columnHeights, curTop, finalShape, chosenCol, chosenBaseRow)
    totalScore += rowScoreTable[clearedNow]
    outRot[idx] = finalShape.angle
    outCol[idx] = (chosenCol + 1).int8
  result = totalScore

proc solveTestCase(pieceCount: int, useDeepSearch: bool): bool =
  if pieceCount <= 0:
    return true
  if bestMoveRot.len < pieceCount:
    bestMoveRot.setLen(pieceCount)
    bestMoveCol.setLen(pieceCount)
    trialMoveRot.setLen(pieceCount)
    trialMoveCol.setLen(pieceCount)
  var allSame = true
  let firstKind = casePieces[0].int
  for idx in 1 ..< pieceCount:
    if casePieces[idx].int != firstKind:
      allSame = false
      break
  if allSame:
    let closedScore = solveUniformSequence(pieceCount, firstKind)
    if closedScore >= 0'i64:
      return true
  var bestScore: int64 = -1'i64
  if useDeepSearch:
    let wellScore = runStrategy(pieceCount, 2, 6, trialMoveRot, trialMoveCol)
    if wellScore > bestScore:
      bestScore = wellScore
      for idx in 0 ..< pieceCount:
        bestMoveRot[idx] = trialMoveRot[idx]
        bestMoveCol[idx] = trialMoveCol[idx]
    let balancedScore = runStrategy(pieceCount, 1, 6, trialMoveRot, trialMoveCol)
    if balancedScore > bestScore:
      bestScore = balancedScore
      for idx in 0 ..< pieceCount:
        bestMoveRot[idx] = trialMoveRot[idx]
        bestMoveCol[idx] = trialMoveCol[idx]
    if bestScore < 0'i64:
      let survLookScore = runStrategy(pieceCount, 0, 6, trialMoveRot, trialMoveCol)
      if survLookScore > bestScore:
        bestScore = survLookScore
        for idx in 0 ..< pieceCount:
          bestMoveRot[idx] = trialMoveRot[idx]
          bestMoveCol[idx] = trialMoveCol[idx]
    if bestScore < 0'i64:
      let survFastScore = runStrategy(pieceCount, 0, 1, trialMoveRot, trialMoveCol)
      if survFastScore > bestScore:
        bestScore = survFastScore
        for idx in 0 ..< pieceCount:
          bestMoveRot[idx] = trialMoveRot[idx]
          bestMoveCol[idx] = trialMoveCol[idx]
    return bestScore >= 0'i64
  let survFastScore = runStrategy(pieceCount, 0, 1, bestMoveRot, bestMoveCol)
  if survFastScore >= 0'i64:
    return true
  if fallbackUsed + pieceCount <= fallbackLookBudget:
    fallbackUsed += pieceCount
    let survLookScore = runStrategy(pieceCount, 0, 4, bestMoveRot, bestMoveCol)
    if survLookScore >= 0'i64:
      return true
  let balFastScore = runStrategy(pieceCount, 1, 1, bestMoveRot, bestMoveCol)
  result = balFastScore >= 0'i64

proc solveAllCases() =
  let caseCount = nextInt()
  var allLengths: seq[int]
  var allOffsets: seq[int]
  var allPieces = newSeqOfCap[int8](inputData.len div 2 + 16)
  allLengths.setLen(caseCount)
  allOffsets.setLen(caseCount)
  var totalPieces: int64 = 0
  for caseIdx in 0 ..< caseCount:
    let pieceCount = nextInt()
    allLengths[caseIdx] = pieceCount
    allOffsets[caseIdx] = totalPieces.int
    for idx in 0 ..< pieceCount:
      allPieces.add(nextInt().int8)
    totalPieces += pieceCount.int64
  let useDeepSearch = totalPieces <= lookaheadBudget.int64
  for caseIdx in 0 ..< caseCount:
    let pieceCount = allLengths[caseIdx]
    let startOffset = allOffsets[caseIdx]
    if casePieces.len < pieceCount:
      casePieces.setLen(pieceCount)
    for idx in 0 ..< pieceCount:
      casePieces[idx] = allPieces[startOffset + idx]
    let solved = solveTestCase(pieceCount, useDeepSearch)
    outputBuffer.add("case ")
    outputBuffer.add($(caseIdx + 1))
    if solved:
      outputBuffer.add(" Y\n")
      for idx in 0 ..< pieceCount:
        appendMoveLine(bestMoveRot[idx], bestMoveCol[idx])
        if outputBuffer.len >= flushBlockBytes:
          flushOutput(false)
    else:
      outputBuffer.add(" N\n")
    flushOutput(false)
  flushOutput(true)

proc main() =
  buildLookupTables()
  readAllInput()
  outputBuffer = newStringOfCap(flushBlockBytes + 4096)
  solveAllCases()

main()
