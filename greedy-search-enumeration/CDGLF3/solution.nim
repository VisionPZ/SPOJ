{.push checks: off.}
{.passC: "-O3".}

const
  inputBlockBytes = 1 shl 18
  outputBlockBytes = 1 shl 18
  bitWordCount = 1 shl 14
  maxDistinctOrs = 24
  digitZeroCode = 48
  digitNineCode = 57

var
  inputBuffer = newString(inputBlockBytes)
  inputLength = 0
  inputPos = 0
  outputBuffer = newStringOfCap(outputBlockBytes)
  seenBits: array[bitWordCount, uint64]
  orBuffers: array[2, array[maxDistinctOrs, int32]]

proc refillInput(): bool =
  inputLength = readBuffer(stdin, addr inputBuffer[0], inputBlockBytes)
  inputPos = 0
  result = inputLength > 0

proc nextInt(): int32 =
  while true:
    if inputPos >= inputLength:
      if not refillInput():
        return 0
    let byteValue = int(inputBuffer[inputPos])
    if byteValue >= digitZeroCode and byteValue <= digitNineCode:
      break
    inputPos += 1
  var parsedValue: int32 = 0
  while true:
    let byteValue = int(inputBuffer[inputPos])
    if byteValue < digitZeroCode or byteValue > digitNineCode:
      break
    parsedValue = parsedValue * 10 + int32(byteValue - digitZeroCode)
    inputPos += 1
    if inputPos >= inputLength:
      if not refillInput():
        break
  result = parsedValue

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendLine(value: int32) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= outputBlockBytes:
    flushOutput()

proc markSeen(value: int32, distinctCount: var int32) =
  let wordIdx = int(value shr 6)
  let bitMask = 1'u64 shl (value and 63)
  let oldWord = seenBits[wordIdx]
  if (oldWord and bitMask) == 0'u64:
    seenBits[wordIdx] = oldWord or bitMask
    distinctCount += 1

proc countDistinctSubarrayOrs(elementCount: int): int32 =
  for wordIdx in 0 ..< bitWordCount:
    seenBits[wordIdx] = 0'u64
  var distinctCount: int32 = 0
  var activeBuf = 0
  var prevCount = 0
  var prevValue: int32 = -1
  var sawZero = false
  for elemIdx in 0 ..< elementCount:
    let currentValue = nextInt()
    if currentValue == 0:
      if not sawZero:
        sawZero = true
        distinctCount += 1
      continue
    if currentValue == prevValue:
      continue
    prevValue = currentValue
    let nextBuf = activeBuf xor 1
    var nextCount = 1
    orBuffers[nextBuf][0] = currentValue
    var lastOr = currentValue
    markSeen(currentValue, distinctCount)
    var prevIdx = 0
    while prevIdx < prevCount:
      let prevOr = orBuffers[activeBuf][prevIdx]
      let mergedOr = prevOr or currentValue
      if mergedOr == prevOr:
        while prevIdx < prevCount:
          let keptOr = orBuffers[activeBuf][prevIdx]
          if keptOr != lastOr:
            lastOr = keptOr
            orBuffers[nextBuf][nextCount] = keptOr
            nextCount += 1
          prevIdx += 1
        break
      if mergedOr != lastOr:
        lastOr = mergedOr
        orBuffers[nextBuf][nextCount] = mergedOr
        nextCount += 1
        markSeen(mergedOr, distinctCount)
      prevIdx += 1
    activeBuf = nextBuf
    prevCount = nextCount
  result = distinctCount

proc solve() =
  let caseCount = int(nextInt())
  for caseIdx in 0 ..< caseCount:
    let elementCount = int(nextInt())
    appendLine(countDistinctSubarrayOrs(elementCount))
  flushOutput()

solve()
