{.push checks: off.}
{.passC: "-O3".}

const
  maxParticipants = 700
  modValue = 1000000009
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  isDescent: array[maxParticipants + 1, bool]
  prevWays: array[maxParticipants + 1, int]
  currWays: array[maxParticipants + 1, int]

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
    if ch >= '0' and ch <= '9':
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

proc writeIntLine(value: int) =
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  if rem == 0:
    revDigits[0] = '0'
    digitCount = 1
  else:
    while rem > 0:
      let quot = rem div 10
      revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
      inc digitCount
      rem = quot
  if outputPos + digitCount + 1 > outputBufSize:
    flushOutput()
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solve() =
  var participantCount = 0
  var descentCount = 0
  if not readNextInt(participantCount):
    return
  if not readNextInt(descentCount):
    return
  for idx in 0 .. participantCount:
    isDescent[idx] = false
  var descentIndex = 0
  for idx in 1 .. descentCount:
    if not readNextInt(descentIndex):
      break
    if descentIndex >= 2 and descentIndex <= participantCount:
      isDescent[descentIndex] = true
  prevWays[1] = 1
  for length in 2 .. participantCount:
    if isDescent[length]:
      var runningSum = 0
      currWays[length] = 0
      var rank = length - 1
      while rank >= 1:
        runningSum += prevWays[rank]
        if runningSum >= modValue:
          runningSum -= modValue
        currWays[rank] = runningSum
        dec rank
    else:
      var runningSum = 0
      currWays[1] = 0
      for rank in 2 .. length:
        runningSum += prevWays[rank - 1]
        if runningSum >= modValue:
          runningSum -= modValue
        currWays[rank] = runningSum
    for rank in 1 .. length:
      prevWays[rank] = currWays[rank]
  var totalWays = 0
  for rank in 1 .. participantCount:
    totalWays += prevWays[rank]
    if totalWays >= modValue:
      totalWays -= modValue
  writeIntLine(totalWays)
  flushOutput()

solve()
