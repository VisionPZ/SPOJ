{.push checks: off.}
{.passC: "-O3".}

const
  maxSide = 20
  maxCells = maxSide * maxSide
  tunnelCount = 22
  friendCount = 3
  dirCount = 8
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  firstTunnelCode = 69
  firstFriendCode = 65
  rowDelta: array[dirCount, int] = [-1, -1, -1, 0, 0, 1, 1, 1]
  colDelta: array[dirCount, int] = [-1, 0, 1, -1, 1, -1, 0, 1]

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  grid: array[maxCells, char]
  dist: array[maxCells, int32]
  bfsQueue: array[maxCells, int32]
  tunnelHead: array[tunnelCount, int32]
  tunnelNext: array[maxCells, int32]
  tunnelUsed: array[tunnelCount, bool]
  friendCell: array[friendCount, int32]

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
    acc = acc * 10 + (int(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc readNextCell(cell: var char): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      cell = ch
      return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc ensureSpace(needed: int) {.inline.} =
  if outputPos + needed >= outputBufSize:
    flushOutput()

proc writeText(text: string) {.inline.} =
  ensureSpace(text.len + flushMargin)
  for idx in 0 ..< text.len:
    outputBuf[outputPos] = text[idx]
    inc outputPos

proc writeNonNegInt(value: int) {.inline.} =
  ensureSpace(flushMargin)
  if value == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var digits: array[16, char]
  var digitLen = 0
  var rem = value
  while rem > 0:
    let nextRem = rem div 10
    digits[digitLen] = char(firstDigitCode + (rem - nextRem * 10))
    inc digitLen
    rem = nextRem
  while digitLen > 0:
    dec digitLen
    outputBuf[outputPos] = digits[digitLen]
    inc outputPos

proc writeCaseLine(caseIndex: int, answer: int) =
  writeText("Case ")
  writeNonNegInt(caseIndex)
  writeText(": ")
  if answer < 0:
    writeText("impossible\n")
  else:
    writeNonNegInt(answer)
    writeText("\n")

proc solveCase(height: int, width: int): int =
  let totalCells = height * width
  for idx in 0 ..< tunnelCount:
    tunnelHead[idx] = -1
    tunnelUsed[idx] = false
  for idx in 0 ..< friendCount:
    friendCell[idx] = -1
  var queueHead = 0
  var queueTail = 0
  for cellIdx in 0 ..< totalCells:
    var cellChar = '.'
    if not readNextCell(cellChar):
      return -1
    grid[cellIdx] = cellChar
    dist[cellIdx] = -1
    tunnelNext[cellIdx] = -1
    if cellChar == '#':
      dist[cellIdx] = 0
      bfsQueue[queueTail] = int32(cellIdx)
      inc queueTail
    elif cellChar >= 'A' and cellChar <= 'C':
      let friendIdx = int(cellChar) - firstFriendCode
      friendCell[friendIdx] = int32(cellIdx)
    elif cellChar >= 'E' and cellChar <= 'Z':
      let tunnelIdx = int(cellChar) - firstTunnelCode
      tunnelNext[cellIdx] = tunnelHead[tunnelIdx]
      tunnelHead[tunnelIdx] = int32(cellIdx)
  while queueHead < queueTail:
    let curIdx = int(bfsQueue[queueHead])
    inc queueHead
    let nextDist = dist[curIdx] + 1
    let curRow = curIdx div width
    let curCol = curIdx - curRow * width
    for dirIdx in 0 ..< dirCount:
      let nextRow = curRow + rowDelta[dirIdx]
      let nextCol = curCol + colDelta[dirIdx]
      if nextRow >= 0 and nextRow < height and nextCol >= 0 and nextCol < width:
        let neighborIdx = nextRow * width + nextCol
        if grid[neighborIdx] != 'D' and dist[neighborIdx] < 0:
          dist[neighborIdx] = nextDist
          bfsQueue[queueTail] = int32(neighborIdx)
          inc queueTail
    let curChar = grid[curIdx]
    if curChar >= 'E' and curChar <= 'Z':
      let tunnelIdx = int(curChar) - firstTunnelCode
      if not tunnelUsed[tunnelIdx]:
        tunnelUsed[tunnelIdx] = true
        var peerIdx = int(tunnelHead[tunnelIdx])
        while peerIdx >= 0:
          if dist[peerIdx] < 0:
            dist[peerIdx] = nextDist
            bfsQueue[queueTail] = int32(peerIdx)
            inc queueTail
          peerIdx = int(tunnelNext[peerIdx])
  var maxDist = 0
  for friendIdx in 0 ..< friendCount:
    let startIdx = int(friendCell[friendIdx])
    if startIdx < 0:
      return -1
    let reachDist = int(dist[startIdx])
    if reachDist < 0:
      return -1
    if reachDist > maxDist:
      maxDist = reachDist
  return maxDist

proc runAll() =
  var testCount = 0
  if not readNextInt(testCount):
    return
  for caseIndex in 1 .. testCount:
    var height = 0
    var width = 0
    if not readNextInt(height):
      break
    if not readNextInt(width):
      break
    let answer = solveCase(height, width)
    writeCaseLine(caseIndex, answer)
  flushOutput()

runAll()
