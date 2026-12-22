{.push checks: off.}
{.passC: "-O3".}

const
  maxStrength = 100
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  casePrefix = "Case #"

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  strengthCounts: array[maxStrength + 1, int]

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

proc appendInt(value: int) =
  if value == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  while rem > 0:
    let quot = rem div 10
    revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeCaseLine(caseIndex, minStacks, maxHeight: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  for idx in 0 ..< casePrefix.len:
    outputBuf[outputPos] = casePrefix[idx]
    inc outputPos
  appendInt(caseIndex)
  outputBuf[outputPos] = ':'
  inc outputPos
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt(minStacks)
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt(maxHeight)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solveCase(cloneCount: int, minStacks, maxHeight: var int) =
  for strength in 0 .. maxStrength:
    strengthCounts[strength] = 0
  for idx in 0 ..< cloneCount:
    var strengthVal = 0
    discard readNextInt(strengthVal)
    inc strengthCounts[strengthVal]
  var placedCount = 0
  var bestStacks = 0
  var bestHeight = 0
  for strength in 0 .. maxStrength:
    let freq = strengthCounts[strength]
    if freq == 0:
      continue
    placedCount += freq
    let capacity = strength + 1
    let stacksNeeded = (placedCount - 1) div capacity + 1
    if stacksNeeded > bestStacks:
      bestStacks = stacksNeeded
    let heightRoom = capacity - bestHeight
    if heightRoom > 0:
      let addCount = if freq < heightRoom: freq else: heightRoom
      bestHeight += addCount
  minStacks = bestStacks
  maxHeight = bestHeight

proc main() =
  var testCaseCount = 0
  if not readNextInt(testCaseCount):
    return
  for caseIndex in 1 .. testCaseCount:
    var cloneCount = 0
    if not readNextInt(cloneCount):
      break
    var minStacks = 0
    var maxHeight = 0
    solveCase(cloneCount, minStacks, maxHeight)
    writeCaseLine(caseIndex, minStacks, maxHeight)
  flushOutput()

main()
