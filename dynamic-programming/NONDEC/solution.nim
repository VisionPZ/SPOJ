{.push checks: off.}
{.passC: "-O3".}

const
  ModVal = 98765431'i64
  Mod32 = 98765431'i32
  ReadBufSize = 1 shl 18
  WriteBufSize = 1 shl 18
  Stride = 10

type
  DigitCounts = array[10, int64]

var
  inputBuf: array[ReadBufSize, char]
  inputPos = 0
  inputLen = 0
  outputBuf = newStringOfCap(WriteBufSize)
  binomFlat: seq[int32] = @[]
  binomRows = 0
  digitsBuf: seq[uint8] = @[]

proc ensureBinom(maxRow: int) =
  if maxRow < binomRows:
    return
  var targetRows = binomRows * 2
  if targetRows < maxRow + 1:
    targetRows = maxRow + 1
  if targetRows < 1032:
    targetRows = 1032
  let oldRows = binomRows
  binomFlat.setLen(targetRows * Stride)
  for row in oldRows ..< targetRows:
    let baseIdx = row * Stride
    binomFlat[baseIdx] = 1'i32
    var upperCol = Stride - 1
    if row < upperCol:
      upperCol = row
    for col in 1 .. upperCol:
      let prevIdx = baseIdx - Stride
      var total = binomFlat[prevIdx + col - 1] + binomFlat[prevIdx + col]
      if total >= Mod32:
        total -= Mod32
      binomFlat[baseIdx + col] = total
  binomRows = targetRows

proc getBinom(row, col: int): int64 {.inline.} =
  if col < 0 or col > row:
    return 0'i64
  int64(binomFlat[row * Stride + col])

proc addMod(target: var int64, delta: int64) {.inline.} =
  target += delta
  if target >= ModVal:
    target -= ModVal

proc nextChar(): char {.inline.} =
  if inputPos >= inputLen:
    inputLen = stdin.readBuffer(addr inputBuf[0], ReadBufSize)
    inputPos = 0
    if inputLen == 0:
      return '\0'
  result = inputBuf[inputPos]
  inc inputPos

proc readDecimalDigits(): int =
  digitsBuf.setLen(0)
  var ch = nextChar()
  while ch <= ' ':
    if ch == '\0':
      return -1
    ch = nextChar()
  while ch >= '0' and ch <= '9':
    if digitsBuf.len > 0 or ch != '0':
      digitsBuf.add(uint8(ord(ch) - ord('0')))
    ch = nextChar()
  if digitsBuf.len == 0:
    digitsBuf.add(0'u8)
  digitsBuf.len

proc readTestCount(): int =
  var ch = nextChar()
  while ch <= ' ':
    if ch == '\0':
      return 0
    ch = nextChar()
  var value = 0
  while ch >= '0' and ch <= '9':
    value = value * 10 + ord(ch) - ord('0')
    ch = nextChar()
  value

proc flushOutput() =
  if outputBuf.len > 0:
    stdout.write(outputBuf)
    outputBuf.setLen(0)

proc appendAnswer(value: int64) =
  var tmp: array[24, char]
  var tmpLen = 0
  var rem = value
  if rem == 0:
    tmp[0] = '0'
    tmpLen = 1
  else:
    while rem > 0:
      tmp[tmpLen] = char(ord('0') + int(rem mod 10))
      rem = rem div 10
      inc tmpLen
  if outputBuf.len + tmpLen + 1 > WriteBufSize:
    flushOutput()
  for i in countdown(tmpLen - 1, 0):
    outputBuf.add(tmp[i])
  outputBuf.add('\n')

proc countNonDecreasing(includeSelf: bool, firstCounts, lastCounts: var DigitCounts) =
  for digit in 1 .. 9:
    firstCounts[digit] = 0'i64
    lastCounts[digit] = 0'i64
  let length = digitsBuf.len
  if length == 1 and digitsBuf[0] == 0'u8:
    return
  ensureBinom(length + 8)
  for digit in 1 .. 9:
    lastCounts[digit] = getBinom(length + digit - 2, digit)
    firstCounts[digit] = getBinom(length + 8 - digit, 10 - digit)
  let firstDigit = int(digitsBuf[0])
  var prevDigit = 1
  var validSelf = true
  for i in 0 ..< length:
    let curDigit = int(digitsBuf[i])
    if curDigit < prevDigit:
      validSelf = false
      break
    let remaining = length - 1 - i
    for digit in prevDigit ..< curDigit:
      let waysFirst = getBinom(remaining + 9 - digit, 9 - digit)
      if i == 0:
        addMod(firstCounts[digit], waysFirst)
      else:
        addMod(firstCounts[firstDigit], waysFirst)
      if remaining == 0:
        addMod(lastCounts[digit], 1'i64)
      else:
        let baseRow = remaining - 1
        for endDigit in digit .. 9:
          let span = endDigit - digit
          addMod(lastCounts[endDigit], getBinom(baseRow + span, span))
    prevDigit = curDigit
  if includeSelf and validSelf:
    addMod(firstCounts[firstDigit], 1'i64)
    addMod(lastCounts[int(digitsBuf[length - 1])], 1'i64)

proc solve() =
  ensureBinom(1032)
  let testCount = readTestCount()
  var
    lowFirst, lowLast, highFirst, highLast: DigitCounts
    leftLast, rightFirst: DigitCounts
  for testIdx in 1 .. testCount:
    if readDecimalDigits() < 0:
      break
    countNonDecreasing(false, lowFirst, lowLast)
    if readDecimalDigits() < 0:
      break
    countNonDecreasing(true, highFirst, highLast)
    for digit in 1 .. 9:
      var diff = highLast[digit] - lowLast[digit]
      if diff < 0:
        diff += ModVal
      leftLast[digit] = diff
    if readDecimalDigits() < 0:
      break
    countNonDecreasing(false, lowFirst, lowLast)
    if readDecimalDigits() < 0:
      break
    countNonDecreasing(true, highFirst, highLast)
    for digit in 1 .. 9:
      var diff = highFirst[digit] - lowFirst[digit]
      if diff < 0:
        diff += ModVal
      rightFirst[digit] = diff
    var suffixRight = 0'i64
    var answer = 0'i64
    for digit in countdown(9, 1):
      addMod(suffixRight, rightFirst[digit])
      answer = (answer + leftLast[digit] * suffixRight) mod ModVal
    appendAnswer(answer)
  flushOutput()

solve()
