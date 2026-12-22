{.push checks: off.}
{.passC: "-O3".}

const
  maxGridSize = 1000
  rowStride = 1024
  rowShift = 10
  colMask = 1023
  maxPaddedCells = (maxGridSize + 2) * rowStride
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 16
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  cellState: array[maxPaddedCells, uint8]
  bfsQueue: array[maxPaddedCells, int32]
  endMaxColLo: array[maxGridSize + 2, int32]
  endMinColHi: array[maxGridSize + 2, int32]
  startMaxColLo: array[maxGridSize + 2, int32]
  startMinColHi: array[maxGridSize + 2, int32]
  prefMaxColLo: array[maxGridSize + 2, int32]
  prefMinColHi: array[maxGridSize + 2, int32]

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

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeAnswer(possible: bool) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if possible:
    outputBuf[outputPos] = 'Y'
    outputBuf[outputPos + 1] = 'E'
    outputBuf[outputPos + 2] = 'S'
    outputBuf[outputPos + 3] = '\n'
    outputPos += 4
  else:
    outputBuf[outputPos] = 'N'
    outputBuf[outputPos + 1] = 'O'
    outputBuf[outputPos + 2] = '\n'
    outputPos += 3

proc readGrid(rowCount: int, colCount: int) =
  let bottomBase = (rowCount + 1) shl rowShift
  for colIdx in 0 .. colCount + 1:
    cellState[colIdx] = 0'u8
    cellState[bottomBase + colIdx] = 0'u8
  var ch = '\0'
  for rowIdx in 1 .. rowCount:
    let rowBase = rowIdx shl rowShift
    cellState[rowBase] = 0'u8
    cellState[rowBase + colCount + 1] = 0'u8
    for colIdx in 1 .. colCount:
      while true:
        if not nextByte(ch):
          ch = 'B'
          break
        if ch > ' ':
          break
      if ch == 'W':
        cellState[rowBase + colIdx] = 1'u8
      else:
        cellState[rowBase + colIdx] = 0'u8

proc enqueueIfWhite(cellIdx: int, tailIdx: var int) {.inline.} =
  if cellState[cellIdx] == 1'u8:
    cellState[cellIdx] = 0'u8
    bfsQueue[tailIdx] = int32(cellIdx)
    inc tailIdx

proc canSaveMinions(rowCount: int, colCount: int): bool =
  if rowCount <= 2 or colCount <= 2:
    return true

  var headIdx = 0
  var tailIdx = 0
  let topBase = 1 shl rowShift
  let bottomBase = rowCount shl rowShift
  for colIdx in 1 .. colCount:
    enqueueIfWhite(topBase + colIdx, tailIdx)
    enqueueIfWhite(bottomBase + colIdx, tailIdx)
  for rowIdx in 2 .. rowCount - 1:
    let rowBase = rowIdx shl rowShift
    enqueueIfWhite(rowBase + 1, tailIdx)
    enqueueIfWhite(rowBase + colCount, tailIdx)

  while headIdx < tailIdx:
    let currCell = int(bfsQueue[headIdx])
    inc headIdx
    enqueueIfWhite(currCell - 1, tailIdx)
    enqueueIfWhite(currCell + 1, tailIdx)
    enqueueIfWhite(currCell - rowStride, tailIdx)
    enqueueIfWhite(currCell + rowStride, tailIdx)

  for rowIdx in 1 .. rowCount:
    endMaxColLo[rowIdx] = 1'i32
    endMinColHi[rowIdx] = int32(colCount)
    startMaxColLo[rowIdx] = 1'i32
    startMinColHi[rowIdx] = int32(colCount)

  var hasTrapped = false
  for rowIdx in 2 .. rowCount - 1:
    let rowBase = rowIdx shl rowShift
    for colIdx in 2 .. colCount - 1:
      let startCell = rowBase + colIdx
      if cellState[startCell] == 1'u8:
        hasTrapped = true
        cellState[startCell] = 0'u8
        var minRow = rowIdx
        var maxRow = rowIdx
        var minCol = colIdx
        var maxCol = colIdx
        bfsQueue[0] = int32(startCell)
        headIdx = 0
        tailIdx = 1
        while headIdx < tailIdx:
          let currCell = int(bfsQueue[headIdx])
          inc headIdx
          let currRow = currCell shr rowShift
          let currCol = currCell and colMask
          if currRow < minRow: minRow = currRow
          if currRow > maxRow: maxRow = currRow
          if currCol < minCol: minCol = currCol
          if currCol > maxCol: maxCol = currCol
          enqueueIfWhite(currCell - 1, tailIdx)
          enqueueIfWhite(currCell + 1, tailIdx)
          enqueueIfWhite(currCell - rowStride, tailIdx)
          enqueueIfWhite(currCell + rowStride, tailIdx)
        let coverRowLo = minRow - 1
        let coverRowHi = maxRow + 1
        let coverColLo = int32(minCol - 1)
        let coverColHi = int32(maxCol + 1)
        if coverColLo > endMaxColLo[coverRowHi]:
          endMaxColLo[coverRowHi] = coverColLo
        if coverColHi < endMinColHi[coverRowHi]:
          endMinColHi[coverRowHi] = coverColHi
        if coverColLo > startMaxColLo[coverRowLo]:
          startMaxColLo[coverRowLo] = coverColLo
        if coverColHi < startMinColHi[coverRowLo]:
          startMinColHi[coverRowLo] = coverColHi

  if not hasTrapped:
    return true

  var curPrefLo = 1'i32
  var curPrefHi = int32(colCount)
  for rowIdx in 1 .. rowCount:
    prefMaxColLo[rowIdx] = curPrefLo
    prefMinColHi[rowIdx] = curPrefHi
    if endMaxColLo[rowIdx] > curPrefLo:
      curPrefLo = endMaxColLo[rowIdx]
    if endMinColHi[rowIdx] < curPrefHi:
      curPrefHi = endMinColHi[rowIdx]

  var curSuffLo = 1'i32
  var curSuffHi = int32(colCount)
  for rowIdx in countdown(rowCount, 1):
    var needLo = prefMaxColLo[rowIdx]
    if curSuffLo > needLo:
      needLo = curSuffLo
    var needHi = prefMinColHi[rowIdx]
    if curSuffHi < needHi:
      needHi = curSuffHi
    if needLo <= needHi:
      return true
    if startMaxColLo[rowIdx] > curSuffLo:
      curSuffLo = startMaxColLo[rowIdx]
    if startMinColHi[rowIdx] < curSuffHi:
      curSuffHi = startMinColHi[rowIdx]

  return false

proc main() =
  var testCount = 0
  if not readNextInt(testCount):
    return
  for caseIdx in 1 .. testCount:
    var rowCount = 0
    var colCount = 0
    discard readNextInt(rowCount)
    discard readNextInt(colCount)
    readGrid(rowCount, colCount)
    writeAnswer(canSaveMinions(rowCount, colCount))
  flushOutput()

main()
