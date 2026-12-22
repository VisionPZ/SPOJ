{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  maxBoardDim = 19
  maxBoardCells = maxBoardDim * maxBoardDim
  digitZeroCode = 48
  digitNineCode = 57
  whitespaceLimit = 32
  emptyCell = 0'u8
  blackStone = 1'u8
  whiteStone = 2'u8
  touchBlackMask = 1
  touchWhiteMask = 2
  stampResetLimit = 1000000000'i32

type
  FastReader = object
    buffer: array[readChunkBytes, char]
    pos: int
    length: int
    eofReached: bool

var
  reader: FastReader
  board: array[maxBoardCells, uint8]
  visited: array[maxBoardCells, int32]
  stonePositions: array[maxBoardCells, int]
  bfsQueue: array[maxBoardCells, int]
  visitStamp: int32 = 0

proc nextByte(): int {.inline.} =
  if reader.pos >= reader.length:
    if reader.eofReached:
      return -1
    reader.length = readBuffer(stdin, addr reader.buffer[0], readChunkBytes)
    reader.pos = 0
    if reader.length <= 0:
      reader.eofReached = true
      return -1
  result = ord(reader.buffer[reader.pos])
  inc reader.pos

proc readNextInt(parsedValue: var int): bool {.inline.} =
  var byteValue = nextByte()
  while byteValue >= 0 and byteValue <= whitespaceLimit:
    byteValue = nextByte()
  if byteValue < 0:
    return false
  var accumulator = 0
  while byteValue >= digitZeroCode and byteValue <= digitNineCode:
    accumulator = accumulator * 10 + (byteValue - digitZeroCode)
    byteValue = nextByte()
  parsedValue = accumulator
  return true

proc appendInt(outputBuffer: var string; value: int) {.inline.} =
  if value == 0:
    outputBuffer.add('0')
    return
  var digits: array[20, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    digits[digitCount] = char(digitZeroCode + (remaining mod 10))
    remaining = remaining div 10
    inc digitCount
  for index in countdown(digitCount - 1, 0):
    outputBuffer.add(digits[index])

proc solveCase(boardDim, blackCount, whiteCount: int; outputBuffer: var string) =
  var placedCount = 0
  var stoneRow = 0
  var stoneCol = 0
  for blackIndex in 0 ..< blackCount:
    discard readNextInt(stoneRow)
    discard readNextInt(stoneCol)
    let flatIndex = (stoneRow - 1) * boardDim + (stoneCol - 1)
    board[flatIndex] = blackStone
    stonePositions[placedCount] = flatIndex
    inc placedCount
  for whiteIndex in 0 ..< whiteCount:
    discard readNextInt(stoneRow)
    discard readNextInt(stoneCol)
    let flatIndex = (stoneRow - 1) * boardDim + (stoneCol - 1)
    board[flatIndex] = whiteStone
    stonePositions[placedCount] = flatIndex
    inc placedCount
  let cellCount = boardDim * boardDim
  inc visitStamp
  if visitStamp >= stampResetLimit:
    for clearIndex in 0 ..< maxBoardCells:
      visited[clearIndex] = 0'i32
    visitStamp = 1'i32
  var blackScore = 0
  var whiteScore = 0
  for startIndex in 0 ..< cellCount:
    if board[startIndex] != emptyCell or visited[startIndex] == visitStamp:
      continue
    var head = 0
    var tail = 1
    bfsQueue[0] = startIndex
    visited[startIndex] = visitStamp
    var regionSize = 0
    var touchMask = 0
    while head < tail:
      let currentIndex = bfsQueue[head]
      inc head
      inc regionSize
      let currentRow = currentIndex div boardDim
      let currentCol = currentIndex mod boardDim
      if currentRow > 0:
        let neighborIndex = currentIndex - boardDim
        let neighborState = board[neighborIndex]
        if neighborState == emptyCell:
          if visited[neighborIndex] != visitStamp:
            visited[neighborIndex] = visitStamp
            bfsQueue[tail] = neighborIndex
            inc tail
        else:
          touchMask = touchMask or int(neighborState)
      if currentRow + 1 < boardDim:
        let neighborIndex = currentIndex + boardDim
        let neighborState = board[neighborIndex]
        if neighborState == emptyCell:
          if visited[neighborIndex] != visitStamp:
            visited[neighborIndex] = visitStamp
            bfsQueue[tail] = neighborIndex
            inc tail
        else:
          touchMask = touchMask or int(neighborState)
      if currentCol > 0:
        let neighborIndex = currentIndex - 1
        let neighborState = board[neighborIndex]
        if neighborState == emptyCell:
          if visited[neighborIndex] != visitStamp:
            visited[neighborIndex] = visitStamp
            bfsQueue[tail] = neighborIndex
            inc tail
        else:
          touchMask = touchMask or int(neighborState)
      if currentCol + 1 < boardDim:
        let neighborIndex = currentIndex + 1
        let neighborState = board[neighborIndex]
        if neighborState == emptyCell:
          if visited[neighborIndex] != visitStamp:
            visited[neighborIndex] = visitStamp
            bfsQueue[tail] = neighborIndex
            inc tail
        else:
          touchMask = touchMask or int(neighborState)
    if touchMask == touchBlackMask:
      blackScore += regionSize
    elif touchMask == touchWhiteMask:
      whiteScore += regionSize
  for stoneIndex in 0 ..< placedCount:
    board[stonePositions[stoneIndex]] = emptyCell
  if whiteScore > blackScore:
    outputBuffer.add("White wins by ")
    appendInt(outputBuffer, whiteScore - blackScore)
    outputBuffer.add('\n')
  elif blackScore > whiteScore:
    outputBuffer.add("Black wins by ")
    appendInt(outputBuffer, blackScore - whiteScore)
    outputBuffer.add('\n')
  else:
    outputBuffer.add("Draw\n")

proc main() =
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var boardDim = 0
  var blackCount = 0
  var whiteCount = 0
  while readNextInt(boardDim):
    if boardDim == 0:
      break
    discard readNextInt(blackCount)
    discard readNextInt(whiteCount)
    solveCase(boardDim, blackCount, whiteCount, outputBuffer)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
