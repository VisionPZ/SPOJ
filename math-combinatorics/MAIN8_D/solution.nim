{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  firstDigitValue = 48'u64
  tenBase = 10'u64

proc readAllStdin(): string =
  var readChunk = newString(readChunkBytes)
  result = ""
  while true:
    let bytesRead = stdin.readBuffer(addr readChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let startPos = result.len
    result.setLen(startPos + bytesRead)
    copyMem(addr result[startPos], addr readChunk[0], bytesRead)

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLength = inputData.len
  while scanPos < totalLength and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - int(firstDigitValue))
    inc scanPos
  result = value

proc nextTokenRange(inputData: string, scanPos: var int): tuple[startIdx, stopIdx: int] =
  let totalLength = inputData.len
  while scanPos < totalLength and inputData[scanPos] <= ' ':
    inc scanPos
  let startIdx = scanPos
  while scanPos < totalLength and inputData[scanPos] > ' ':
    inc scanPos
  result = (startIdx, scanPos)

proc expectedTosses(inputData: string, startIdx, patternLength: int, prefixTable: var seq[int]): uint64 =
  if patternLength <= 0:
    return 0'u64
  if prefixTable.len < patternLength:
    prefixTable.setLen(patternLength)
  prefixTable[0] = 0
  var matchLength = 0
  for patternIndex in 1 ..< patternLength:
    while matchLength > 0 and inputData[startIdx + patternIndex] != inputData[startIdx + matchLength]:
      matchLength = prefixTable[matchLength - 1]
    if inputData[startIdx + patternIndex] == inputData[startIdx + matchLength]:
      inc matchLength
    prefixTable[patternIndex] = matchLength
  var totalTosses = 0'u64
  var borderLength = patternLength
  while borderLength > 0:
    totalTosses += 1'u64 shl borderLength
    borderLength = prefixTable[borderLength - 1]
  result = totalTosses

proc appendUint64(outputBuffer: var string, value: uint64) =
  if value == 0'u64:
    outputBuffer.add '0'
    return
  var digits: array[20, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0'u64:
    let nextRemaining = remaining div tenBase
    let digitValue = remaining - nextRemaining * tenBase
    digits[digitCount] = char(firstDigitValue + digitValue)
    inc digitCount
    remaining = nextRemaining
  for digitIndex in countdown(digitCount - 1, 0):
    outputBuffer.add digits[digitIndex]

proc main() =
  let inputData = readAllStdin()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var prefixTable = newSeq[int](40)
  var outputBuffer = ""
  for caseIndex in 0 ..< testCount:
    let tokenBounds = nextTokenRange(inputData, scanPos)
    let patternLength = tokenBounds.stopIdx - tokenBounds.startIdx
    if patternLength <= 0:
      break
    let answerValue = expectedTosses(inputData, tokenBounds.startIdx, patternLength, prefixTable)
    appendUint64(outputBuffer, answerValue)
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
