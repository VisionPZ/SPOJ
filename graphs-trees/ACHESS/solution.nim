{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  MaxItems = 64
  BoardCells = 64
  PieceKindCount = 6
  UnreachableCost = 10000'i32
  InfCost = 1000000000'i32
  KindKing = 0
  KindQueen = 1
  KindRook = 2
  KindBishop = 3
  KindKnight = 4
  KindPawn = 5
  KnightDx: array[8, int] = [2, 2, -2, -2, 1, 1, -1, -1]
  KnightDy: array[8, int] = [1, -1, 1, -1, 2, -2, 2, -2]

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 128)
  moveDist: array[PieceKindCount, array[BoardCells, array[BoardCells, int32]]]
  costMatrix: array[MaxItems + 1, array[MaxItems + 1, int32]]
  rowPot: array[MaxItems + 1, int32]
  colPot: array[MaxItems + 1, int32]
  minSlack: array[MaxItems + 1, int32]
  colMatch: array[MaxItems + 1, int]
  rowMatch: array[MaxItems + 1, int]
  prevCol: array[MaxItems + 1, int]
  usedCol: array[MaxItems + 1, bool]
  piecePos: array[MaxItems, int]
  pieceKind: array[MaxItems, int]
  targetPos: array[MaxItems, int]
  digitScratch: array[24, char]

proc initMoveTables() =
  var bfsQueue: array[BoardCells, int]
  var bfsDist: array[BoardCells, int32]
  for srcSq in 0 ..< BoardCells:
    let srcRow = srcSq shr 3
    let srcCol = srcSq and 7
    let srcParity = (srcRow + srcCol) and 1
    for dstSq in 0 ..< BoardCells:
      let dstRow = dstSq shr 3
      let dstCol = dstSq and 7
      let diffRow = abs(srcRow - dstRow)
      let diffCol = abs(srcCol - dstCol)
      if diffRow > diffCol:
        moveDist[KindKing][srcSq][dstSq] = int32(diffRow)
      else:
        moveDist[KindKing][srcSq][dstSq] = int32(diffCol)
      if diffRow == 0 and diffCol == 0:
        moveDist[KindQueen][srcSq][dstSq] = 0'i32
        moveDist[KindRook][srcSq][dstSq] = 0'i32
        moveDist[KindBishop][srcSq][dstSq] = 0'i32
      else:
        if diffRow == 0 or diffCol == 0:
          moveDist[KindRook][srcSq][dstSq] = 1'i32
          moveDist[KindQueen][srcSq][dstSq] = 1'i32
        elif diffRow == diffCol:
          moveDist[KindRook][srcSq][dstSq] = 2'i32
          moveDist[KindQueen][srcSq][dstSq] = 1'i32
        else:
          moveDist[KindRook][srcSq][dstSq] = 2'i32
          moveDist[KindQueen][srcSq][dstSq] = 2'i32
        if ((dstRow + dstCol) and 1) != srcParity:
          moveDist[KindBishop][srcSq][dstSq] = UnreachableCost
        elif diffRow == diffCol:
          moveDist[KindBishop][srcSq][dstSq] = 1'i32
        else:
          moveDist[KindBishop][srcSq][dstSq] = 2'i32
      if srcCol != dstCol:
        moveDist[KindPawn][srcSq][dstSq] = UnreachableCost
      else:
        moveDist[KindPawn][srcSq][dstSq] = int32(diffRow)
      bfsDist[dstSq] = UnreachableCost
    var head = 0
    var tail = 0
    bfsDist[srcSq] = 0'i32
    bfsQueue[tail] = srcSq
    inc tail
    while head < tail:
      let curSq = bfsQueue[head]
      inc head
      let curRow = curSq shr 3
      let curCol = curSq and 7
      let nextStep = bfsDist[curSq] + 1'i32
      for dir in 0 ..< 8:
        let nxtRow = curRow + KnightDx[dir]
        let nxtCol = curCol + KnightDy[dir]
        if nxtRow >= 0 and nxtRow < 8 and nxtCol >= 0 and nxtCol < 8:
          let nxtSq = (nxtRow shl 3) or nxtCol
          if bfsDist[nxtSq] > nextStep:
            bfsDist[nxtSq] = nextStep
            bfsQueue[tail] = nxtSq
            inc tail
    for dstSq in 0 ..< BoardCells:
      moveDist[KindKnight][srcSq][dstSq] = bfsDist[dstSq]

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  value = acc
  return true

proc readPieceKind(): int =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if (ch >= 'a' and ch <= 'z') or (ch >= 'A' and ch <= 'Z'):
      break
    inc scanPos
  let startPos = scanPos
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if not ((ch >= 'a' and ch <= 'z') or (ch >= 'A' and ch <= 'Z')):
      break
    inc scanPos
  if startPos >= dataLen:
    return KindPawn
  var firstCh = inputData[startPos]
  if firstCh >= 'A' and firstCh <= 'Z':
    firstCh = char(ord(firstCh) + 32)
  if firstCh == 'q':
    return KindQueen
  if firstCh == 'r':
    return KindRook
  if firstCh == 'b':
    return KindBishop
  if firstCh == 'p':
    return KindPawn
  if startPos + 1 < scanPos:
    var secondCh = inputData[startPos + 1]
    if secondCh >= 'A' and secondCh <= 'Z':
      secondCh = char(ord(secondCh) + 32)
    if secondCh == 'i':
      return KindKing
  return KindKnight

proc appendInt(value: int) =
  var remaining = value
  if remaining == 0:
    outputBuffer.add('0')
    return
  var count = 0
  while remaining > 0:
    let nextRem = remaining div 10
    digitScratch[count] = char(ord('0') + (remaining - nextRem * 10))
    inc count
    remaining = nextRem
  for idx in countdown(count - 1, 0):
    outputBuffer.add(digitScratch[idx])

proc appendCaseLine(caseIndex, movedCount, totalMoves: int) =
  outputBuffer.add("Case ")
  appendInt(caseIndex)
  outputBuffer.add(": Secret reveals after moving ")
  appendInt(movedCount)
  outputBuffer.add(" pieces with minimum number of moves ")
  appendInt(totalMoves)
  outputBuffer.add(".\n")
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc solveMinCostMatching(rowCount, colCount: int; movedCount: var int; totalMoves: var int) =
  for r in 1 .. rowCount:
    var best = InfCost
    for c in 1 .. colCount:
      let val = costMatrix[r][c]
      if val < best:
        best = val
    rowPot[r] = best
  for c in 1 .. colCount:
    colPot[c] = 0'i32
    colMatch[c] = 0
  colMatch[0] = 0
  for r in 1 .. rowCount:
    rowMatch[r] = 0
    for c in 1 .. colCount:
      if colMatch[c] == 0 and costMatrix[r][c] - rowPot[r] - colPot[c] == 0'i32:
        rowMatch[r] = c
        colMatch[c] = r
        break
  for startRow in 1 .. rowCount:
    if rowMatch[startRow] != 0:
      continue
    colMatch[0] = startRow
    var zeroCol = 0
    for c in 1 .. colCount:
      minSlack[c] = InfCost
      usedCol[c] = false
    usedCol[0] = false
    while true:
      usedCol[zeroCol] = true
      let curRow = colMatch[zeroCol]
      var delta = InfCost
      var nextCol = 0
      for c in 1 .. colCount:
        if not usedCol[c]:
          let curSlack = costMatrix[curRow][c] - rowPot[curRow] - colPot[c]
          if curSlack < minSlack[c]:
            minSlack[c] = curSlack
            prevCol[c] = zeroCol
          if minSlack[c] < delta:
            delta = minSlack[c]
            nextCol = c
      for c in 0 .. colCount:
        if usedCol[c]:
          rowPot[colMatch[c]] += delta
          colPot[c] -= delta
        else:
          minSlack[c] -= delta
      zeroCol = nextCol
      if colMatch[zeroCol] == 0:
        break
    while true:
      let parentCol = prevCol[zeroCol]
      colMatch[zeroCol] = colMatch[parentCol]
      zeroCol = parentCol
      if zeroCol == 0:
        break
  movedCount = 0
  totalMoves = 0
  for c in 1 .. colCount:
    let r = colMatch[c]
    if r != 0:
      let edgeCost = costMatrix[r][c]
      if edgeCost < UnreachableCost:
        inc movedCount
        totalMoves += int(edgeCost)

proc main() =
  initMoveTables()
  inputData = readAllStdin()
  var testCount = 0
  if not readNextInt(testCount):
    return
  for caseIndex in 1 .. testCount:
    var pieceCount = 0
    var targetCount = 0
    if not readNextInt(pieceCount):
      break
    if not readNextInt(targetCount):
      break
    for i in 0 ..< pieceCount:
      var px = 0
      var py = 0
      discard readNextInt(px)
      discard readNextInt(py)
      let kind = readPieceKind()
      piecePos[i] = ((px - 1) shl 3) or (py - 1)
      pieceKind[i] = kind
    for j in 0 ..< targetCount:
      var tx = 0
      var ty = 0
      discard readNextInt(tx)
      discard readNextInt(ty)
      targetPos[j] = ((tx - 1) shl 3) or (ty - 1)
    var movedCount = 0
    var totalMoves = 0
    if pieceCount > 0 and targetCount > 0:
      if pieceCount <= targetCount:
        for i in 0 ..< pieceCount:
          let kind = pieceKind[i]
          let srcSq = piecePos[i]
          for j in 0 ..< targetCount:
            costMatrix[i + 1][j + 1] = moveDist[kind][srcSq][targetPos[j]]
        solveMinCostMatching(pieceCount, targetCount, movedCount, totalMoves)
      else:
        for i in 0 ..< targetCount:
          let dstSq = targetPos[i]
          for j in 0 ..< pieceCount:
            costMatrix[i + 1][j + 1] = moveDist[pieceKind[j]][piecePos[j]][dstSq]
        solveMinCostMatching(targetCount, pieceCount, movedCount, totalMoves)
    appendCaseLine(caseIndex, movedCount, totalMoves)
  flushOutput()

main()
