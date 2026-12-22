{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const
  maxValue = 1000000
  maxLength = 800000
  inputChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  outputGuardBytes = 32
  maxDigits = 24
  firstDigitValue = 48
  nullChar = '\0'

var
  inputBuffer: array[inputChunkBytes, char]
  scanPos = 0
  scanLimit = 0
  outputBuffer: array[flushBlockBytes + outputGuardBytes, char]
  outputPos = 0
  digitBuffer: array[maxDigits, char]
  lastSeen: array[maxValue + 1, int32]
  lengthCounts: array[maxLength + 1, int32]
  prefixTotals: array[maxLength + 1, int64]

proc nextChar(): char {.inline.} =
  if scanPos >= scanLimit:
    scanLimit = readBuffer(stdin, addr inputBuffer[0], inputChunkBytes)
    scanPos = 0
    if scanLimit == 0:
      return nullChar
  let currentChar = inputBuffer[scanPos]
  inc scanPos
  return currentChar

proc nextInt(): int32 {.inline.} =
  var currentChar = nextChar()
  while currentChar != nullChar and (currentChar < '0' or currentChar > '9'):
    currentChar = nextChar()
  var parsedValue: int32 = 0
  while currentChar >= '0' and currentChar <= '9':
    parsedValue = parsedValue * 10 + int32(int(currentChar) - firstDigitValue)
    currentChar = nextChar()
  return parsedValue

proc flushOutput() {.inline.} =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeAnswer(answerValue: int64) {.inline.} =
  var remaining = answerValue
  if remaining == 0:
    outputBuffer[outputPos] = '0'
    inc outputPos
  else:
    var digitCount = 0
    while remaining > 0:
      digitBuffer[digitCount] = char(firstDigitValue + int(remaining mod 10))
      remaining = remaining div 10
      inc digitCount
    while digitCount > 0:
      dec digitCount
      outputBuffer[outputPos] = digitBuffer[digitCount]
      inc outputPos
  outputBuffer[outputPos] = '\n'
  inc outputPos
  if outputPos >= flushBlockBytes:
    flushOutput()

proc solveProblem() =
  let itemCount = int(nextInt())
  var windowStart: int32 = 0
  var bestLength = 0
  for rightIndex in 1 .. itemCount:
    let elementValue = int(nextInt())
    let previousPos = lastSeen[elementValue]
    if previousPos > windowStart:
      windowStart = previousPos
    lastSeen[elementValue] = int32(rightIndex)
    let spanLength = rightIndex - int(windowStart)
    if spanLength > bestLength:
      bestLength = spanLength
    inc lengthCounts[spanLength]

  var activeCount: int32 = 0
  for spanLength in countdown(bestLength, 1):
    activeCount = activeCount + lengthCounts[spanLength]
    lengthCounts[spanLength] = activeCount

  var runningTotal: int64 = 0
  for spanLength in 1 .. bestLength:
    runningTotal = runningTotal + int64(lengthCounts[spanLength])
    prefixTotals[spanLength] = runningTotal

  for spanLength in bestLength + 1 .. itemCount:
    prefixTotals[spanLength] = runningTotal

  let queryCount = int(nextInt())
  for queryIndex in 1 .. queryCount:
    let minLen = int(nextInt())
    let maxLen = int(nextInt())
    writeAnswer(prefixTotals[maxLen] - prefixTotals[minLen - 1])
  flushOutput()

solveProblem()
