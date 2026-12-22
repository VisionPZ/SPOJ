{.push checks: off.}
{.passC: "-O3".}

const
  inputChunkBytes = 1 shl 18
  outputFlushBytes = 1 shl 18
  zeroDigitCode = 48

var
  inputChunk: array[inputChunkBytes, char]
  inputPos = 0
  inputLen = 0
  outputBuffer = newStringOfCap(outputFlushBytes + 64)

proc readNextByte(): int =
  if inputPos >= inputLen:
    inputLen = stdin.readBuffer(addr inputChunk[0], inputChunkBytes)
    inputPos = 0
    if inputLen == 0:
      return -1
  result = int(inputChunk[inputPos])
  inc inputPos

proc nextInt64(): int64 =
  var byteVal = readNextByte()
  while byteVal >= 0 and (byteVal < zeroDigitCode or byteVal > zeroDigitCode + 9):
    byteVal = readNextByte()
  var value: int64 = 0
  while byteVal >= zeroDigitCode and byteVal <= zeroDigitCode + 9:
    value = value * 10 + int64(byteVal - zeroDigitCode)
    byteVal = readNextByte()
  return value

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc solve() =
  let caseCount = int(nextInt64())
  for caseIndex in 0 ..< caseCount:
    let rowCount = nextInt64()
    let windowSize = nextInt64()
    let queryCount = int(nextInt64())
    var maxTop = rowCount - windowSize + 1
    if maxTop < 1:
      maxTop = 1
    var scrollCount: int64 = 0
    var scrollLength: int64 = 0
    var currentTop: int64 = 1
    var groupLeft: int64 = 1
    var groupRight: int64 = 1
    for queryIndex in 0 ..< queryCount:
      let targetRow = nextInt64()
      var rangeLeft = targetRow - windowSize + 1
      if rangeLeft < 1:
        rangeLeft = 1
      var rangeRight = targetRow
      if rangeRight > maxTop:
        rangeRight = maxTop
      let nextLeft = if groupLeft > rangeLeft: groupLeft else: rangeLeft
      let nextRight = if groupRight < rangeRight: groupRight else: rangeRight
      if nextLeft <= nextRight:
        groupLeft = nextLeft
        groupRight = nextRight
      else:
        if currentTop < groupLeft:
          scrollLength += groupLeft - currentTop
          currentTop = groupLeft
        elif currentTop > groupRight:
          scrollLength += currentTop - groupRight
          currentTop = groupRight
        inc scrollCount
        groupLeft = rangeLeft
        groupRight = rangeRight
    if scrollCount > 0:
      if currentTop < groupLeft:
        scrollLength += groupLeft - currentTop
      elif currentTop > groupRight:
        scrollLength += currentTop - groupRight
    outputBuffer.add($scrollCount)
    outputBuffer.add(' ')
    outputBuffer.add($scrollLength)
    outputBuffer.add('\n')
    if outputBuffer.len >= outputFlushBytes:
      flushOutput()
  flushOutput()

solve()
