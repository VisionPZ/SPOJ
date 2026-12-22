{.push checks: off.}
{.passC: "-O3".}

type
  BigInt = object
    high: int64
    low: uint64

const
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  maxFields = 1005
  firstDigitCode = 48
  lowMask = 0xFFFF_FFFF'u64
  zeroBig = BigInt(high: 0'i64, low: 0'u64)

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  dequeIdx: array[maxFields, int]
  dequeVal: array[maxFields, BigInt]

proc addBig(left, right: BigInt): BigInt =
  let lowSum = left.low + right.low
  let carry = if lowSum < left.low: 1'i64 else: 0'i64
  BigInt(high: left.high + right.high + carry, low: lowSum)

proc subBig(left, right: BigInt): BigInt =
  let lowDiff = left.low - right.low
  let borrow = if left.low < right.low: 1'i64 else: 0'i64
  BigInt(high: left.high - right.high - borrow, low: lowDiff)

proc lessBig(left, right: BigInt): bool =
  left.high < right.high or (left.high == right.high and left.low < right.low)

proc mulTenAdd(target: var BigInt, digit: uint64) =
  let loLow = target.low and lowMask
  let loHigh = target.low shr 32
  let lowProd = loLow * 10'u64 + digit
  let midProd = loHigh * 10'u64 + (lowProd shr 32)
  let newLow = (midProd shl 32) or (lowProd and lowMask)
  let carry = midProd shr 32
  target.low = newLow
  target.high = target.high * 10'i64 + int64(carry)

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

proc readNextBig(parsed: var BigInt): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var isNeg = false
  if ch == '-':
    isNeg = true
    if not nextByte(ch):
      return false
  elif ch == '+':
    if not nextByte(ch):
      return false
  var acc = zeroBig
  while ch >= '0' and ch <= '9':
    mulTenAdd(acc, uint64(ord(ch) - firstDigitCode))
    if not nextByte(ch):
      break
  if isNeg:
    parsed = subBig(zeroBig, acc)
  else:
    parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeBig(value: BigInt) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  var mag = value
  if value.high < 0'i64:
    outputBuf[outputPos] = '-'
    inc outputPos
    mag = subBig(zeroBig, value)
  if mag.high == 0'i64 and mag.low == 0'u64:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
  var limbs: array[4, uint64]
  let highBits = uint64(mag.high)
  limbs[3] = highBits shr 32
  limbs[2] = highBits and lowMask
  limbs[1] = mag.low shr 32
  limbs[0] = mag.low and lowMask
  var revDigits: array[44, char]
  var digitCount = 0
  while limbs[3] != 0'u64 or limbs[2] != 0'u64 or limbs[1] != 0'u64 or limbs[0] != 0'u64:
    var rem = 0'u64
    for idx in countdown(3, 0):
      let cur = (rem shl 32) or limbs[idx]
      let quot = cur div 10'u64
      limbs[idx] = quot
      rem = cur - quot * 10'u64
    revDigits[digitCount] = char(firstDigitCode + int(rem))
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solveCase(fieldCount, maxStep: int) =
  var head = 0
  var tail = 1
  dequeIdx[0] = 0
  dequeVal[0] = zeroBig
  var totalSum = zeroBig
  var fieldValue = zeroBig
  for fieldIdx in 1 .. fieldCount:
    let minPrev = fieldIdx - maxStep
    while head < tail and dequeIdx[head] < minPrev:
      inc head
    if fieldIdx < fieldCount:
      if not readNextBig(fieldValue):
        fieldValue = zeroBig
      totalSum = addBig(totalSum, fieldValue)
    else:
      fieldValue = zeroBig
    let bestCost = addBig(dequeVal[head], fieldValue)
    if fieldIdx == fieldCount:
      writeBig(subBig(totalSum, bestCost))
    else:
      while head < tail and not lessBig(dequeVal[tail - 1], bestCost):
        dec tail
      dequeIdx[tail] = fieldIdx
      dequeVal[tail] = bestCost
      inc tail

proc main() =
  var countBig = zeroBig
  var stepBig = zeroBig
  while readNextBig(countBig):
    if not readNextBig(stepBig):
      break
    solveCase(int(countBig.low), int(stepBig.low))
  flushOutput()

main()
