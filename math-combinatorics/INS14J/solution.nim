{.push checks: off.}
{.passC: "-O3".}

const
  maxCheckers = 10005
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 8
  firstDigitCode = 48
  diagonalOffset = 1000000000'i64
  moveShiftBits = 30
  moveMask = (1'i64 shl moveShiftBits) - 1'i64

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  packedCheckers: array[maxCheckers, int64]
  scratchCheckers: array[maxCheckers, int64]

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

proc readNextInt64(parsed: var int64): bool =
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

proc writeAnswer(firstWins: bool) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if firstWins:
    outputBuf[outputPos] = 'Y'
    outputBuf[outputPos + 1] = 'e'
    outputBuf[outputPos + 2] = 's'
    outputBuf[outputPos + 3] = '\n'
    outputPos += 4
  else:
    outputBuf[outputPos] = 'N'
    outputBuf[outputPos + 1] = 'o'
    outputBuf[outputPos + 2] = '\n'
    outputPos += 3

proc mergeSortCheckers(count: int) =
  var runWidth = 1
  while runWidth < count:
    var leftStart = 0
    while leftStart < count:
      let mid = leftStart + runWidth
      let rightEnd = if mid + runWidth < count: mid + runWidth else: count
      if mid < rightEnd:
        var leftIdx = leftStart
        var rightIdx = mid
        var destIdx = leftStart
        while leftIdx < mid and rightIdx < rightEnd:
          if packedCheckers[leftIdx] <= packedCheckers[rightIdx]:
            scratchCheckers[destIdx] = packedCheckers[leftIdx]
            inc leftIdx
          else:
            scratchCheckers[destIdx] = packedCheckers[rightIdx]
            inc rightIdx
          inc destIdx
        while leftIdx < mid:
          scratchCheckers[destIdx] = packedCheckers[leftIdx]
          inc leftIdx
          inc destIdx
        while rightIdx < rightEnd:
          scratchCheckers[destIdx] = packedCheckers[rightIdx]
          inc rightIdx
          inc destIdx
        for copyIdx in leftStart ..< rightEnd:
          packedCheckers[copyIdx] = scratchCheckers[copyIdx]
      leftStart = rightEnd
    runWidth = runWidth shl 1

proc solveCase(checkerCount: int): bool =
  mergeSortCheckers(checkerCount)
  var nimSum = 0'i64
  var pos = checkerCount - 1
  while pos >= 0:
    nimSum = nimSum xor (packedCheckers[pos] and moveMask)
    pos -= 2
  result = nimSum != 0'i64

proc main() =
  var caseCountRaw = 0'i64
  if not readNextInt64(caseCountRaw):
    return
  let caseCount = int(caseCountRaw)
  for caseIdx in 0 ..< caseCount:
    var checkerCountRaw = 0'i64
    if not readNextInt64(checkerCountRaw):
      break
    let checkerCount = int(checkerCountRaw)
    for itemIdx in 0 ..< checkerCount:
      var coordX = 0'i64
      var coordY = 0'i64
      discard readNextInt64(coordX)
      discard readNextInt64(coordY)
      let diagonalKey = coordY - coordX + diagonalOffset
      let moveLimit = if coordX < coordY: coordX else: coordY
      packedCheckers[itemIdx] = (diagonalKey shl moveShiftBits) or moveLimit
    writeAnswer(solveCase(checkerCount))
  flushOutput()

main()
