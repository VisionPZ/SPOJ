{.push checks: off.}
{.passC: "-O3".}

const
  maxQuotients = 50
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 32
  firstDigitCode = 48
  maxLimitN = 10000000000000000'i64
  safeQuotientLimit = 900'i64
  safeMulValue = 9000000000000000'i64
  maxSafeQuotient = 1000'i64

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  quotients: array[maxQuotients, int]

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

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc: int64 = 0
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

proc writeInt64Line(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    outputBuf[outputPos + 1] = '\n'
    outputPos += 2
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
  outputBuf[outputPos] = '\n'
  inc outputPos

proc countMatchingPairs(limitN: int64, quotientCount: int): int64 =
  if quotientCount <= 0 or quotients[quotientCount - 1] <= 1:
    return 0'i64
  var currentVal: int64 = 1
  var prevVal: int64 = 0
  for step in countdown(quotientCount - 1, 0):
    let quotientVal = int64(quotients[step])
    if (limitN <= maxLimitN and quotientVal <= safeQuotientLimit) or
       (currentVal <= safeMulValue and quotientVal <= maxSafeQuotient):
      let nextVal = currentVal * quotientVal + prevVal
      if nextVal > limitN:
        return 0'i64
      prevVal = currentVal
      currentVal = nextVal
    else:
      if currentVal > (limitN - prevVal) div quotientVal:
        return 0'i64
      let nextVal = currentVal * quotientVal + prevVal
      prevVal = currentVal
      currentVal = nextVal
  result = limitN div currentVal

proc main() =
  var caseCount: int64 = 0
  if not readNextInt64(caseCount):
    return
  var caseIdx: int64 = 0
  while caseIdx < caseCount:
    var limitN: int64 = 0
    var rawCount: int64 = 0
    if not readNextInt64(limitN):
      break
    if not readNextInt64(rawCount):
      break
    let quotientCount = int(rawCount)
    for pos in 0 ..< quotientCount:
      var val: int64 = 0
      if not readNextInt64(val):
        break
      quotients[pos] = int(val)
    writeInt64Line(countMatchingPairs(limitN, quotientCount))
    inc caseIdx
  flushOutput()

main()
