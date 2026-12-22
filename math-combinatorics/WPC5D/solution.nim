{.push checks: off.}
{.passC: "-O3".}

const
  modVal = 1000000007'u64
  inputBufSize = 1 shl 20
  outputBufSize = 1 shl 18
  maxLineBytes = 16
  firstDigitCode = 48

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int

proc refillInput(): bool {.inline.} =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc flushOutput() {.inline.} =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc readNextUint(): uint64 {.inline.} =
  var currentChar = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return 0'u64
    currentChar = inputBuf[inputPos]
    inc inputPos
    if currentChar > ' ':
      break
  var value = 0'u64
  while currentChar >= '0' and currentChar <= '9':
    value = value * 10'u64 + uint64(ord(currentChar) - firstDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    currentChar = inputBuf[inputPos]
    inc inputPos
  result = value

proc writeAnswer(answer: uint64) {.inline.} =
  if outputPos + maxLineBytes > outputBufSize:
    flushOutput()
  var remaining = answer
  if remaining == 0'u64:
    outputBuf[outputPos] = '0'
    inc outputPos
  else:
    var digits: array[16, char]
    var digitCount = 0
    while remaining > 0'u64:
      let nextVal = remaining div 10'u64
      digits[digitCount] = char(firstDigitCode + int(remaining - nextVal * 10'u64))
      remaining = nextVal
      inc digitCount
    while digitCount > 0:
      dec digitCount
      outputBuf[outputPos] = digits[digitCount]
      inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc countVictorySequences(yearCount: uint64; galaxyCount: uint64): uint64 {.inline.} =
  if galaxyCount <= 1'u64:
    return 0'u64
  if yearCount <= 1'u64:
    return galaxyCount - 1'u64
  var exponent = yearCount - 1'u64
  var highBase = galaxyCount
  var lowBase = galaxyCount - 2'u64
  var highPower = 1'u64
  var lowPower = 1'u64
  while true:
    if (exponent and 1'u64) != 0'u64:
      highPower = (highPower * highBase) mod modVal
      lowPower = (lowPower * lowBase) mod modVal
    exponent = exponent shr 1
    if exponent == 0'u64:
      break
    highBase = (highBase * highBase) mod modVal
    lowBase = (lowBase * lowBase) mod modVal
  var powerSum = highPower + lowPower
  if powerSum >= modVal:
    powerSum -= modVal
  let halfSum =
    if (powerSum and 1'u64) == 0'u64:
      powerSum shr 1
    else:
      (powerSum + modVal) shr 1
  result = ((galaxyCount - 1'u64) * halfSum) mod modVal

proc main() =
  let caseCount = int(readNextUint())
  for caseIdx in 0 ..< caseCount:
    let yearCount = readNextUint()
    let galaxyCount = readNextUint()
    writeAnswer(countVictorySequences(yearCount, galaxyCount))
  flushOutput()

main()
