{.push checks: off.}
{.passC: "-O3".}

const
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48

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

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int64): bool =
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

proc writeInt64(value: int64) =
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var revDigits: array[24, char]
  var digitCount = 0
  var rem = value
  while rem > 0'i64:
    let quot = rem div 10'i64
    revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeScenarioLine(scenarioNum: int64, meals: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  outputBuf[outputPos] = 'S'
  outputBuf[outputPos + 1] = 'c'
  outputBuf[outputPos + 2] = 'e'
  outputBuf[outputPos + 3] = 'n'
  outputBuf[outputPos + 4] = 'a'
  outputBuf[outputPos + 5] = 'r'
  outputBuf[outputPos + 6] = 'i'
  outputBuf[outputPos + 7] = 'o'
  outputBuf[outputPos + 8] = ' '
  outputBuf[outputPos + 9] = '#'
  outputPos += 10
  writeInt64(scenarioNum)
  outputBuf[outputPos] = ':'
  outputBuf[outputPos + 1] = ' '
  outputPos += 2
  writeInt64(meals)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc maxMeals(cleanBoth, cleanOne, dirtyBoth: int64): int64 {.inline.} =
  if cleanBoth == 0'i64 and cleanOne == 0'i64:
    return 0'i64
  if cleanOne == 0'i64 and dirtyBoth > 0'i64:
    return cleanBoth
  result = cleanBoth + (cleanOne div 2'i64) + 1'i64

proc main() =
  var scenarioCount = 0'i64
  if not readNextInt(scenarioCount):
    return
  var cleanBoth = 0'i64
  var cleanOne = 0'i64
  var dirtyBoth = 0'i64
  var scenarioNum = 1'i64
  while scenarioNum <= scenarioCount:
    if not readNextInt(cleanBoth):
      break
    if not readNextInt(cleanOne):
      break
    if not readNextInt(dirtyBoth):
      break
    writeScenarioLine(scenarioNum, maxMeals(cleanBoth, cleanOne, dirtyBoth))
    inc scenarioNum
  flushOutput()

main()
