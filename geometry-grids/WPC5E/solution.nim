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
  digitBuf: array[32, char]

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
  var negative = false
  if ch == '-':
    negative = true
    if not nextByte(ch):
      return false
  elif ch == '+':
    if not nextByte(ch):
      return false
  var acc: int64 = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  if negative:
    acc = -acc
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeInt64(value: int64) =
  if outputPos + flushMargin >= outputBufSize:
    flushOutput()
  var current = value
  if current == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var digitCount = 0
  while current > 0:
    let remainder = current mod 10
    digitBuf[digitCount] = char(firstDigitCode + int(remainder))
    inc digitCount
    current = current div 10
  var writeIdx = digitCount - 1
  while writeIdx >= 0:
    outputBuf[outputPos] = digitBuf[writeIdx]
    inc outputPos
    dec writeIdx

proc writeNewline() {.inline.} =
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solve() =
  var testCountRaw: int64 = 0
  if not readNextInt64(testCountRaw):
    return
  let testCount = int(testCountRaw)
  var testIdx = 0
  while testIdx < testCount:
    var galaxyCountRaw: int64 = 0
    if not readNextInt64(galaxyCountRaw):
      break
    let galaxyCount = int(galaxyCountRaw)
    var minSum: int64 = 0
    var maxSum: int64 = 0
    var minDiff: int64 = 0
    var maxDiff: int64 = 0
    var galaxyIdx = 1
    while galaxyIdx <= galaxyCount:
      var position: int64 = 0
      if not readNextInt64(position):
        break
      let indexVal = int64(galaxyIdx)
      let indexSq = indexVal * indexVal
      let posSq = position * position
      let sumVal = indexSq + posSq
      let diffVal = indexSq - posSq
      if galaxyIdx == 1:
        minSum = sumVal
        maxSum = sumVal
        minDiff = diffVal
        maxDiff = diffVal
      else:
        if sumVal < minSum:
          minSum = sumVal
        if sumVal > maxSum:
          maxSum = sumVal
        if diffVal < minDiff:
          minDiff = diffVal
        if diffVal > maxDiff:
          maxDiff = diffVal
      inc galaxyIdx
    let sumSpan = maxSum - minSum
    let diffSpan = maxDiff - minDiff
    let bestDist = if sumSpan >= diffSpan: sumSpan else: diffSpan
    writeInt64(bestDist)
    writeNewline()
    inc testIdx
  flushOutput()

solve()
