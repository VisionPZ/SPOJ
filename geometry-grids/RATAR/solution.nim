{.push checks: off.}
{.passC: "-O3".}

const
  maxGridSize = 50
  maxSumMagnitude = 2_500_000
  bucketTableSize = maxSumMagnitude * 2 + 1
  countBits = 12
  countMask = (1'u32 shl countBits) - 1'u32
  stampMask = not countMask
  inputBufferBytes = 1 shl 16
  outputBufferBytes = 1 shl 18
  firstDigitCode = 48

var
  inputBuffer: array[inputBufferBytes, char]
  inputCursor: int
  inputLength: int
  outputBuffer: array[outputBufferBytes, char]
  outputLength: int
  prefixSum: array[maxGridSize + 1, array[maxGridSize + 1, int32]]
  mirrorPrefix: array[maxGridSize + 1, array[maxGridSize + 1, int32]]
  sumBuckets: array[bucketTableSize, uint32]
  currentStamp: uint32

proc refillInput(): bool =
  inputCursor = 0
  inputLength = readBuffer(stdin, addr inputBuffer[0], inputBufferBytes)
  result = inputLength > 0

proc readNextByte(ch: var char): bool =
  if inputCursor >= inputLength:
    if not refillInput():
      return false
  ch = inputBuffer[inputCursor]
  inc inputCursor
  return true

proc readNextInt(parsed: var int32): bool =
  var ch = '\0'
  while true:
    if not readNextByte(ch):
      return false
    if ch > ' ':
      break
  var isNegative = false
  if ch == '-':
    isNegative = true
    if not readNextByte(ch):
      return false
  var accumulator: int32 = 0
  while ch >= '0' and ch <= '9':
    accumulator = accumulator * 10'i32 + int32(ord(ch) - firstDigitCode)
    if not readNextByte(ch):
      break
  if isNegative:
    parsed = -accumulator
  else:
    parsed = accumulator
  return true

proc flushOutput() =
  if outputLength > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputLength)
    outputLength = 0

proc appendInt64(value: int64) =
  if outputLength + 32 > outputBufferBytes:
    flushOutput()
  if value == 0'i64:
    outputBuffer[outputLength] = '0'
    inc outputLength
    return
  var digits: array[24, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0'i64:
    let quotient = remaining div 10'i64
    digits[digitCount] = char(firstDigitCode + int(remaining - quotient * 10'i64))
    inc digitCount
    remaining = quotient
  while digitCount > 0:
    dec digitCount
    outputBuffer[outputLength] = digits[digitCount]
    inc outputLength

proc countDiagonalPairs(
  gridPrefix: var array[maxGridSize + 1, array[maxGridSize + 1, int32]];
  gridSize: int
): int64 =
  var totalPairs: int64 = 0
  for splitRow in 1 ..< gridSize:
    for splitCol in 1 ..< gridSize:
      let topLeftCount = splitRow * splitCol
      let bottomRightCount = (gridSize - splitRow) * (gridSize - splitCol)
      var insertRowStart, insertRowEnd, insertColStart, insertColEnd: int
      var queryRowStart, queryRowEnd, queryColStart, queryColEnd: int
      if topLeftCount <= bottomRightCount:
        insertRowStart = 0
        insertRowEnd = splitRow - 1
        insertColStart = 0
        insertColEnd = splitCol - 1
        queryRowStart = splitRow + 1
        queryRowEnd = gridSize
        queryColStart = splitCol + 1
        queryColEnd = gridSize
      else:
        insertRowStart = splitRow + 1
        insertRowEnd = gridSize
        insertColStart = splitCol + 1
        insertColEnd = gridSize
        queryRowStart = 0
        queryRowEnd = splitRow - 1
        queryColStart = 0
        queryColEnd = splitCol - 1
      let anchorSum = gridPrefix[splitRow][splitCol] + maxSumMagnitude
      inc currentStamp
      let stampTag = currentStamp shl countBits
      for row in insertRowStart .. insertRowEnd:
        let rowBase = anchorSum - gridPrefix[row][splitCol]
        for col in insertColStart .. insertColEnd:
          let bucketIndex = int(rowBase - gridPrefix[splitRow][col] + gridPrefix[row][col])
          let entry = sumBuckets[bucketIndex]
          if (entry and stampMask) == stampTag:
            sumBuckets[bucketIndex] = entry + 1'u32
          else:
            sumBuckets[bucketIndex] = stampTag or 1'u32
      for row in queryRowStart .. queryRowEnd:
        let rowBase = anchorSum - gridPrefix[row][splitCol]
        for col in queryColStart .. queryColEnd:
          let bucketIndex = int(rowBase - gridPrefix[splitRow][col] + gridPrefix[row][col])
          let entry = sumBuckets[bucketIndex]
          if (entry and stampMask) == stampTag:
            totalPairs += int64(entry and countMask)
  return totalPairs

proc main() =
  var rawSize: int32 = 0
  if not readNextInt(rawSize):
    return
  let gridSize = int(rawSize)
  for row in 1 .. gridSize:
    var runningRowSum: int32 = 0
    for col in 1 .. gridSize:
      var cellIncome: int32 = 0
      discard readNextInt(cellIncome)
      runningRowSum += cellIncome
      prefixSum[row][col] = prefixSum[row - 1][col] + runningRowSum
  for row in 1 .. gridSize:
    let fullRowSum = prefixSum[row][gridSize]
    for col in 1 .. gridSize:
      mirrorPrefix[row][col] = fullRowSum - prefixSum[row][gridSize - col]
  let totalPairs =
    countDiagonalPairs(prefixSum, gridSize) +
    countDiagonalPairs(mirrorPrefix, gridSize)
  appendInt64(totalPairs)
  outputBuffer[outputLength] = '\n'
  inc outputLength
  flushOutput()

main()
