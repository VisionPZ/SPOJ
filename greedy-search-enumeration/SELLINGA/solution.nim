{.push checks: off.}
{.passC: "-O3".}

const
  maxTime = 399_999
  timeSlots = maxTime + 1
  noEndSentinel = timeSlots
  inputBufferSize = 1 shl 18
  outputBufferSize = 1 shl 18
  flushMargin = 32
  firstDigitCode = 48

var
  inputBuffer: array[inputBufferSize, char]
  inputPos: int
  inputLen: int
  outputBuffer: array[outputBufferSize, char]
  outputPos: int
  minEnd: array[timeSlots, int32]
  breaksReversed: array[timeSlots, int32]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuffer[0], inputBufferSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuffer[inputPos]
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
    discard writeBuffer(stdout, addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int) =
  if outputPos + flushMargin > outputBufferSize:
    flushOutput()
  if value == 0:
    outputBuffer[outputPos] = '0'
    inc outputPos
  else:
    var revDigits: array[12, char]
    var digitCount = 0
    var rem = value
    while rem > 0:
      let quot = rem div 10
      revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
      inc digitCount
      rem = quot
    while digitCount > 0:
      dec digitCount
      outputBuffer[outputPos] = revDigits[digitCount]
      inc outputPos
  outputBuffer[outputPos] = '\n'
  inc outputPos

proc main() =
  var intervalCount = 0
  if not readNextInt(intervalCount) or intervalCount <= 0:
    writeIntLine(0)
    flushOutput()
    return

  for slotIdx in 0 ..< timeSlots:
    minEnd[slotIdx] = int32(noEndSentinel)

  var minStart = timeSlots
  var maxStart = -1
  for _ in 0 ..< intervalCount:
    var startSec = 0
    var endSec = 0
    if not readNextInt(startSec):
      break
    if not readNextInt(endSec):
      break
    if endSec < int(minEnd[startSec]):
      minEnd[startSec] = int32(endSec)
    if startSec < minStart:
      minStart = startSec
    if startSec > maxStart:
      maxStart = startSec

  var lastBreak = noEndSentinel
  var breakCount = 0
  for startSec in countdown(maxStart, minStart):
    if int(minEnd[startSec]) < lastBreak:
      lastBreak = startSec
      breaksReversed[breakCount] = int32(startSec)
      inc breakCount

  writeIntLine(breakCount)
  for idx in countdown(breakCount - 1, 0):
    writeIntLine(int(breaksReversed[idx]))
  flushOutput()

main()
