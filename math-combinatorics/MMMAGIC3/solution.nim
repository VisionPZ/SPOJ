{.push checks: off.}
{.passC: "-O3".}

const
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 16
  firstDigitCode = 48
  mulByAlpha: array[8, int] = [0, 2, 4, 6, 3, 1, 7, 5]

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int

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

proc ensureSpace() =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()

proc hiddenZeroBased(firstCard, secondCard: int): int =
  firstCard xor mulByAlpha[firstCard xor secondCard]

proc writePair(firstCard, secondCard: int) =
  ensureSpace()
  outputBuf[outputPos] = char(firstDigitCode + firstCard)
  outputBuf[outputPos + 1] = ' '
  outputBuf[outputPos + 2] = char(firstDigitCode + secondCard)
  outputBuf[outputPos + 3] = '\n'
  inc outputPos, 4

proc writeSingle(cardValue: int) =
  ensureSpace()
  outputBuf[outputPos] = char(firstDigitCode + cardValue)
  outputBuf[outputPos + 1] = '\n'
  inc outputPos, 2

proc solveMickey(firstCard, secondCard, thirdCard: int) =
  let zeroFirst = firstCard - 1
  let zeroSecond = secondCard - 1
  let zeroThird = thirdCard - 1
  if hiddenZeroBased(zeroFirst, zeroSecond) == zeroThird:
    writePair(firstCard, secondCard)
  elif hiddenZeroBased(zeroSecond, zeroFirst) == zeroThird:
    writePair(secondCard, firstCard)
  elif hiddenZeroBased(zeroFirst, zeroThird) == zeroSecond:
    writePair(firstCard, thirdCard)
  elif hiddenZeroBased(zeroThird, zeroFirst) == zeroSecond:
    writePair(thirdCard, firstCard)
  elif hiddenZeroBased(zeroSecond, zeroThird) == zeroFirst:
    writePair(secondCard, thirdCard)
  else:
    writePair(thirdCard, secondCard)

proc solveDonald(firstCard, secondCard: int) =
  writeSingle(hiddenZeroBased(firstCard - 1, secondCard - 1) + 1)

proc main() =
  var mickeyCount = 0
  var donaldCount = 0
  if not readNextInt(mickeyCount):
    return
  if not readNextInt(donaldCount):
    return
  var firstCard = 0
  var secondCard = 0
  var thirdCard = 0
  for queryIndex in 0 .. mickeyCount - 1:
    if not readNextInt(firstCard):
      break
    if not readNextInt(secondCard):
      break
    if not readNextInt(thirdCard):
      break
    solveMickey(firstCard, secondCard, thirdCard)
  for queryIndex in 0 .. donaldCount - 1:
    if not readNextInt(firstCard):
      break
    if not readNextInt(secondCard):
      break
    solveDonald(firstCard, secondCard)
  flushOutput()

main()
