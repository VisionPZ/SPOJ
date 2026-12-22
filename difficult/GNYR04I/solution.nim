{.push checks: off.}
{.passC: "-O3".}

const
  maxRows = 256
  maxCols = 256
  paddedRows = maxRows + 2
  paddedCols = maxCols + 2
  stride = paddedCols
  maxGridSlots = paddedRows * paddedCols
  maxComponents = (maxRows * maxCols) div 2 + 1
  maxMovesPerGrid = 1 shl 18
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  wrapWidth = 40
  cardinalOffsets: array[4, int] = [-stride, 1, stride, -1]
  compassOffsets: array[8, int] = [
    -stride,
    -stride + 1,
    1,
    stride + 1,
    stride,
    stride - 1,
    -1,
    -stride - 1
  ]
  directionCodes: array[8, char] = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  compGrid: array[maxGridSlots, int]
  bfsQueue: array[maxGridSlots, int]
  moveLog: array[maxMovesPerGrid, char]
  compStartRow: array[maxComponents, int]
  compStartCol: array[maxComponents, int]
  compMoveOffset: array[maxComponents, int]
  compMoveCount: array[maxComponents, int]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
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
    if ch >= '0' and ch <= '9':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc readNextPixel(): char =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return '.'
    if ch == '.' or ch == 'X' or ch == 'x':
      return ch

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendInt(value: int) =
  if value == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  while rem > 0:
    let quot = rem div 10
    revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeSingleIntLine(value: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  appendInt(value)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc writeComponent(startRow: int; startCol: int; moveOffset: int; moveCount: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  appendInt(startRow)
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt(startCol)
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt(moveCount)
  outputBuf[outputPos] = '\n'
  inc outputPos
  var idx = 0
  while idx < moveCount:
    if outputPos + flushMargin > outputBufSize:
      flushOutput()
    var chunkEnd = idx + wrapWidth
    if chunkEnd > moveCount:
      chunkEnd = moveCount
    while idx < chunkEnd:
      outputBuf[outputPos] = moveLog[moveOffset + idx]
      inc outputPos
      inc idx
    outputBuf[outputPos] = '\n'
    inc outputPos

proc traceBoundary(startCell: int; compId: int; writeOffset: int): int =
  var curCell = startCell
  var prevDir = 2
  var firstNext = -1
  var stepCount = 0
  while true:
    let scanStart = (prevDir + 6) and 7
    var chosenDir = 0
    var nextCell = 0
    for offset in 0 .. 7:
      let candidateDir = (scanStart + offset) and 7
      let neighborCell = curCell + compassOffsets[candidateDir]
      if compGrid[neighborCell] == compId:
        chosenDir = candidateDir
        nextCell = neighborCell
        break
    if stepCount == 0:
      firstNext = nextCell
    elif curCell == startCell and nextCell == firstNext:
      break
    moveLog[writeOffset + stepCount] = directionCodes[chosenDir]
    inc stepCount
    curCell = nextCell
    prevDir = chosenDir
  result = stepCount

proc solveInstance(rowCount: int; colCount: int; minPixels: int) =
  let bottomRowBase = (rowCount + 1) * stride
  for col in 0 .. colCount + 1:
    compGrid[col] = 0
    compGrid[bottomRowBase + col] = 0
  for row in 1 .. rowCount:
    let rowBase = row * stride
    compGrid[rowBase] = 0
    for col in 1 .. colCount:
      if readNextPixel() != '.':
        compGrid[rowBase + col] = -1
      else:
        compGrid[rowBase + col] = 0
    compGrid[rowBase + colCount + 1] = 0

  var nextCompId = 1
  var keptCount = 0
  var totalMoves = 0
  for row in 1 .. rowCount:
    let rowBase = row * stride
    for col in 1 .. colCount:
      let startCell = rowBase + col
      if compGrid[startCell] != -1:
        continue
      let compId = nextCompId
      inc nextCompId
      compGrid[startCell] = compId
      bfsQueue[0] = startCell
      var head = 0
      var tail = 1
      while head < tail:
        let curCell = bfsQueue[head]
        inc head
        for dirIdx in 0 .. 3:
          let neighborCell = curCell + cardinalOffsets[dirIdx]
          if compGrid[neighborCell] == -1:
            compGrid[neighborCell] = compId
            bfsQueue[tail] = neighborCell
            inc tail
      if tail >= minPixels:
        let stepCount = traceBoundary(startCell, compId, totalMoves)
        compStartRow[keptCount] = row
        compStartCol[keptCount] = col
        compMoveOffset[keptCount] = totalMoves
        compMoveCount[keptCount] = stepCount
        totalMoves = totalMoves + stepCount
        inc keptCount

  writeSingleIntLine(keptCount)
  for idx in 0 ..< keptCount:
    writeComponent(compStartRow[idx], compStartCol[idx], compMoveOffset[idx], compMoveCount[idx])

proc main() =
  var rowCount = 0
  var colCount = 0
  var minPixels = 0
  while readNextInt(rowCount):
    if rowCount == 0:
      break
    discard readNextInt(colCount)
    discard readNextInt(minPixels)
    solveInstance(rowCount, colCount, minPixels)
  flushOutput()

main()
