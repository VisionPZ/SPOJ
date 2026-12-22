{.push checks: off.}
{.passC: "-O3".}

const
  maxBlockSize = 200
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxFastDigits = 18

var
  inputData = newString(readChunkBytes)
  inputLength = 0
  scanPos = 0
  outputBuffer = newString(0)
  permTarget: array[maxBlockSize, int]
  visitedNode: array[maxBlockSize, bool]
  cycleNodes: array[maxBlockSize, int]
  cycleStart: array[maxBlockSize, int]
  cycleLength: array[maxBlockSize, int]
  cycleCount = 0
  messageLine: array[maxBlockSize, char]
  encodedLine: array[maxBlockSize, char]
  remStamp: array[maxBlockSize + 1, int]
  remValue: array[maxBlockSize + 1, int]
  currentStamp = 0

proc loadAllInput() =
  while true:
    if inputLength + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = readBuffer(stdin, addr inputData[inputLength], readChunkBytes)
    if bytesRead == 0:
      break
    inputLength += bytesRead

proc isWhitespaceByte(ch: char): bool {.inline.} =
  ch == ' ' or ch == '\t' or ch == '\r' or ch == '\n'

proc isDigitByte(ch: char): bool {.inline.} =
  ch >= '0' and ch <= '9'

proc skipWhitespace() {.inline.} =
  while scanPos < inputLength and isWhitespaceByte(inputData[scanPos]):
    inc scanPos

proc skipHorizontalSpace() {.inline.} =
  while scanPos < inputLength and (inputData[scanPos] == ' ' or inputData[scanPos] == '\t'):
    inc scanPos

proc skipSingleLineEnd() {.inline.} =
  if scanPos < inputLength and inputData[scanPos] == '\r':
    inc scanPos
    if scanPos < inputLength and inputData[scanPos] == '\n':
      inc scanPos
  elif scanPos < inputLength and inputData[scanPos] == '\n':
    inc scanPos

proc skipToLineEnd() {.inline.} =
  while scanPos < inputLength and inputData[scanPos] != '\r' and inputData[scanPos] != '\n':
    inc scanPos
  skipSingleLineEnd()

proc readSmallInt(): int {.inline.} =
  skipWhitespace()
  var resultValue = 0
  while scanPos < inputLength and isDigitByte(inputData[scanPos]):
    resultValue = resultValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  resultValue

proc buildCycles(blockSize: int) =
  for nodeIdx in 0 ..< blockSize:
    visitedNode[nodeIdx] = false
  cycleCount = 0
  var writeOffset = 0
  for startNode in 0 ..< blockSize:
    if visitedNode[startNode]:
      continue
    cycleStart[cycleCount] = writeOffset
    var cursor = startNode
    var lengthValue = 0
    while not visitedNode[cursor]:
      visitedNode[cursor] = true
      cycleNodes[writeOffset] = cursor
      inc writeOffset
      inc lengthValue
      cursor = permTarget[cursor]
    cycleLength[cycleCount] = lengthValue
    inc cycleCount

proc computeLargeMod(kStart: int; kEnd: int; modulus: int): int {.inline.} =
  if remStamp[modulus] == currentStamp:
    return remValue[modulus]
  var remainder = 0
  for digitPos in kStart ..< kEnd:
    remainder = (remainder * 10 + (int(inputData[digitPos]) - firstDigitValue)) mod modulus
  remStamp[modulus] = currentStamp
  remValue[modulus] = remainder
  remainder

proc flushOutput(force: bool) {.inline.} =
  if outputBuffer.len > 0 and (force or outputBuffer.len >= flushBlockBytes):
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendEncodedLine(blockSize: int) {.inline.} =
  let baseLen = outputBuffer.len
  outputBuffer.setLen(baseLen + blockSize + 1)
  for pos in 0 ..< blockSize:
    outputBuffer[baseLen + pos] = encodedLine[pos]
  outputBuffer[baseLen + blockSize] = '\n'
  flushOutput(false)

proc solveAll() =
  loadAllInput()
  while true:
    skipWhitespace()
    if scanPos >= inputLength:
      break
    let blockSize = readSmallInt()
    if blockSize == 0:
      break
    for permIdx in 0 ..< blockSize:
      permTarget[permIdx] = readSmallInt() - 1
    skipHorizontalSpace()
    skipSingleLineEnd()
    buildCycles(blockSize)
    while true:
      skipWhitespace()
      if scanPos >= inputLength:
        break
      var kStart = scanPos
      while scanPos < inputLength and isDigitByte(inputData[scanPos]):
        inc scanPos
      let kEnd = scanPos
      if kStart == kEnd:
        skipToLineEnd()
        break
      while kStart < kEnd and inputData[kStart] == '0':
        inc kStart
      if kStart == kEnd:
        skipToLineEnd()
        break
      let digitCount = kEnd - kStart
      var kIsSmall = false
      var kValue = 0'u64
      if digitCount <= maxFastDigits:
        kIsSmall = true
        for digitPos in kStart ..< kEnd:
          kValue = kValue * 10'u64 + uint64(int(inputData[digitPos]) - firstDigitValue)
      else:
        inc currentStamp
      if scanPos < inputLength and inputData[scanPos] == ' ':
        inc scanPos
      var msgLen = 0
      while scanPos < inputLength and inputData[scanPos] != '\r' and inputData[scanPos] != '\n':
        if msgLen < blockSize:
          messageLine[msgLen] = inputData[scanPos]
          inc msgLen
        inc scanPos
      while msgLen < blockSize:
        messageLine[msgLen] = ' '
        inc msgLen
      skipSingleLineEnd()
      for cycleIdx in 0 ..< cycleCount:
        let lengthValue = cycleLength[cycleIdx]
        let startOffset = cycleStart[cycleIdx]
        var shift = 0
        if lengthValue > 1:
          if kIsSmall:
            shift = int(kValue mod uint64(lengthValue))
          else:
            shift = computeLargeMod(kStart, kEnd, lengthValue)
        var destOffset = shift
        for offset in 0 ..< lengthValue:
          encodedLine[cycleNodes[startOffset + destOffset]] = messageLine[cycleNodes[startOffset + offset]]
          inc destOffset
          if destOffset == lengthValue:
            destOffset = 0
      appendEncodedLine(blockSize)
    outputBuffer.add '\n'
    flushOutput(false)
  flushOutput(true)

solveAll()
