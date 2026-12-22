{.push checks: off.}
{.passC: "-O3".}

const
  InBufSize = 1 shl 18
  OutBufSize = 1 shl 18
  DigitZero = ord('0')
  DigitNine = ord('9')

var
  inBuf: string
  inPos: int
  inLen: int
  outBuf: string
  outPos: int

proc refillInput(): bool {.inline.} =
  inPos = 0
  inLen = stdin.readBuffer(addr inBuf[0], InBufSize)
  result = inLen > 0

proc readInt64(value: var int64): bool =
  var ch = 0
  while true:
    if inPos >= inLen:
      if not refillInput():
        return false
    ch = ord(inBuf[inPos])
    inc inPos
    if ch > 32:
      break
  var acc: int64 = 0
  if ch >= DigitZero and ch <= DigitNine:
    acc = int64(ch - DigitZero)
  while true:
    if inPos >= inLen:
      if not refillInput():
        break
    ch = ord(inBuf[inPos])
    if ch < DigitZero or ch > DigitNine:
      inc inPos
      break
    acc = acc * 10'i64 + int64(ch - DigitZero)
    inc inPos
  value = acc
  result = true

proc flushOutput() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeLineInt64(value: int64) =
  if outPos + 32 > OutBufSize:
    flushOutput()
  var digits: array[32, char]
  var count = 0
  var rem = value
  if rem == 0'i64:
    digits[0] = '0'
    count = 1
  else:
    while rem > 0'i64:
      let quot = rem div 10'i64
      digits[count] = chr(DigitZero + int(rem - quot * 10'i64))
      inc count
      rem = quot
  var idx = count - 1
  while idx >= 0:
    outBuf[outPos] = digits[idx]
    inc outPos
    dec idx
  outBuf[outPos] = '\n'
  inc outPos

proc countWinningFirstMoves(skyscraperCount: int64): int64 =
  var maxHeight: int64 = 0'i64
  var maxCount: int64 = 0'i64
  var secondHeight: int64 = 0'i64
  var secondCount: int64 = 0'i64
  var remaining = skyscraperCount
  while remaining > 0'i64:
    var height: int64 = 0'i64
    if not readInt64(height):
      break
    dec remaining
    if height == 0'i64:
      continue
    if height > maxHeight:
      secondHeight = maxHeight
      secondCount = maxCount
      maxHeight = height
      maxCount = 1'i64
    elif height == maxHeight:
      inc maxCount
    elif height > secondHeight:
      secondHeight = height
      secondCount = 1'i64
    elif height == secondHeight:
      inc secondCount
  if maxHeight == 0'i64 or (maxCount and 1'i64) == 0'i64:
    return 0'i64
  if maxCount >= 3'i64:
    return maxCount * maxHeight
  if secondHeight == 0'i64 or (secondCount and 1'i64) == 1'i64:
    return 1'i64
  result = secondHeight

proc main() =
  inBuf = newString(InBufSize)
  inPos = 0
  inLen = 0
  outBuf = newString(OutBufSize)
  outPos = 0
  var testCount: int64 = 0'i64
  if not readInt64(testCount):
    return
  var remainingTests = testCount
  while remainingTests > 0'i64:
    var skyscraperCount: int64 = 0'i64
    if not readInt64(skyscraperCount):
      break
    writeLineInt64(countWinningFirstMoves(skyscraperCount))
    dec remainingTests
  flushOutput()

main()
