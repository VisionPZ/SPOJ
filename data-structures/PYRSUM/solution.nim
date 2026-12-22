{.push checks: off.}
{.passC: "-O3".}

const
  bufferCap = 1 shl 18
  maxOperations = 1024
  asciiZero = 48

var
  inputBuffer: array[bufferCap, char]
  inputPos = 0
  inputLen = 0
  outputBuffer: array[bufferCap, char]
  outputPos = 0
  digitBuffer: array[24, char]
  leftEdges: array[maxOperations, int64]
  centerPositions: array[maxOperations, int64]
  rightEdges: array[maxOperations, int64]
  totalBlocksList: array[maxOperations, int64]

proc refillInput(): bool =
  inputPos = 0
  inputLen = stdin.readBuffer(addr inputBuffer[0], bufferCap)
  return inputLen > 0

proc nextByte(currentChar: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  currentChar = inputBuffer[inputPos]
  inc inputPos
  return true

proc readInt64(parsedValue: var int64): bool =
  var currentChar: char
  while true:
    if not nextByte(currentChar):
      return false
    if currentChar >= '0' and currentChar <= '9':
      break
  var acc = int64(int(currentChar) - asciiZero)
  while true:
    if not nextByte(currentChar):
      break
    if currentChar < '0' or currentChar > '9':
      break
    acc = acc * 10 + int64(int(currentChar) - asciiZero)
  parsedValue = acc
  return true

proc readCommand(commandChar: var char): bool =
  var currentChar: char
  while true:
    if not nextByte(currentChar):
      return false
    if currentChar > ' ':
      break
  commandChar = currentChar
  while true:
    if not nextByte(currentChar):
      break
    if currentChar <= ' ':
      break
  return true

proc flushOutput() =
  if outputPos > 0:
    var writtenBytes = 0
    while writtenBytes < outputPos:
      let sentBytes = stdout.writeBuffer(addr outputBuffer[writtenBytes], outputPos - writtenBytes)
      if sentBytes <= 0:
        break
      writtenBytes += sentBytes
    outputPos = 0

proc appendChar(outputChar: char) =
  if outputPos >= bufferCap:
    flushOutput()
  outputBuffer[outputPos] = outputChar
  inc outputPos

proc appendInt64(numberValue: int64) =
  if outputPos > bufferCap - 24:
    flushOutput()
  var remaining = numberValue
  var digitCount = 0
  if remaining == 0:
    digitBuffer[0] = '0'
    digitCount = 1
  else:
    while remaining > 0:
      digitBuffer[digitCount] = char(asciiZero + int(remaining mod 10))
      remaining = remaining div 10
      inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuffer[outputPos] = digitBuffer[digitCount]
    inc outputPos
  outputBuffer[outputPos] = '\n'
  inc outputPos

proc pyramidPrefix(leftEdge, centerPos, rightEdge, totalBlocks, limitCol: int64): int64 =
  if limitCol < leftEdge:
    return 0
  if limitCol >= rightEdge:
    return totalBlocks
  if limitCol <= centerPos:
    let spanLen = limitCol - leftEdge + 1
    return (spanLen * (spanLen + 1)) shr 1
  let tailLen = rightEdge - limitCol
  return totalBlocks - ((tailLen * (tailLen + 1)) shr 1)

proc solveAll() =
  var testCaseCount: int64
  if not readInt64(testCaseCount):
    return
  var caseIndex: int64 = 0
  while caseIndex < testCaseCount:
    if caseIndex > 0:
      appendChar('\n')
    var opCount: int64
    if not readInt64(opCount):
      break
    var pyramidCount = 0
    var opIndex: int64 = 0
    while opIndex < opCount:
      var commandChar: char
      if not readCommand(commandChar):
        break
      var firstArg: int64
      var secondArg: int64
      if not readInt64(firstArg) or not readInt64(secondArg):
        break
      if commandChar == 'b' or commandChar == 'B':
        let heightVal = (secondArg + 1) shr 1
        leftEdges[pyramidCount] = firstArg - heightVal + 1
        centerPositions[pyramidCount] = firstArg
        rightEdges[pyramidCount] = firstArg + heightVal - 1
        totalBlocksList[pyramidCount] = heightVal * heightVal
        inc pyramidCount
      else:
        let queryLeft = firstArg
        let queryRight = secondArg
        var blockTotal: int64 = 0
        if queryLeft <= queryRight:
          let prevCol = queryLeft - 1
          for i in 0 ..< pyramidCount:
            let leftEdge = leftEdges[i]
            let rightEdge = rightEdges[i]
            if rightEdge < queryLeft or leftEdge > queryRight:
              continue
            let centerPos = centerPositions[i]
            let totalBlocks = totalBlocksList[i]
            if leftEdge >= queryLeft and rightEdge <= queryRight:
              blockTotal += totalBlocks
            else:
              blockTotal += pyramidPrefix(leftEdge, centerPos, rightEdge, totalBlocks, queryRight) -
                            pyramidPrefix(leftEdge, centerPos, rightEdge, totalBlocks, prevCol)
        appendInt64(blockTotal)
      inc opIndex
    inc caseIndex
  flushOutput()

solveAll()
