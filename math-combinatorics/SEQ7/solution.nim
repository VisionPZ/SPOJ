{.push checks: off.}
{.passC: "-O3".}

const
  maxQueryValue = 10000000000000'i64
  maxTableEntries = 124400
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  digitZeroCode = 48
  digitNineCode = 57

var
  cumulativeValues: array[maxTableEntries, int32]
  cumulativePositions: array[maxTableEntries, int64]
  tableCount: int32
  inputData: string
  outputBuffer: string

proc readAllInput() =
  var loadedBytes = 0
  while true:
    inputData.setLen(loadedBytes + readChunkBytes)
    let bytesRead = readBuffer(stdin, addr inputData[loadedBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    loadedBytes += bytesRead
  inputData.setLen(loadedBytes)

proc nextInt64(buffer: string, scanPos: var int, hasValue: var bool): int64 =
  let bufferLen = buffer.len
  while scanPos < bufferLen:
    let charCode = int(buffer[scanPos])
    if charCode >= digitZeroCode and charCode <= digitNineCode:
      break
    inc scanPos
  if scanPos >= bufferLen:
    hasValue = false
    return 0
  hasValue = true
  var parsedValue = 0'i64
  while scanPos < bufferLen:
    let charCode = int(buffer[scanPos])
    if charCode < digitZeroCode or charCode > digitNineCode:
      break
    parsedValue = parsedValue * 10'i64 + int64(charCode - digitZeroCode)
    inc scanPos
  return parsedValue

proc buildSequenceTables() =
  cumulativeValues[0] = 0'i32
  cumulativePositions[0] = 0'i64
  cumulativeValues[1] = 1'i32
  cumulativePositions[1] = 1'i64
  cumulativeValues[2] = 3'i32
  cumulativePositions[2] = 5'i64
  var groupLength = 2'i32
  var valueIndex = 2'i32
  while cumulativePositions[groupLength] < maxQueryValue:
    inc groupLength
    while cumulativeValues[valueIndex] < groupLength:
      inc valueIndex
    cumulativeValues[groupLength] = cumulativeValues[groupLength - 1] + valueIndex
    cumulativePositions[groupLength] = cumulativePositions[groupLength - 1] + int64(groupLength) * int64(valueIndex)
  tableCount = groupLength

proc solveQuery(queryPosition: int64): int32 =
  var lowIndex = 1'i32
  var highIndex = tableCount
  while lowIndex < highIndex:
    let midIndex = (lowIndex + highIndex) shr 1
    if cumulativePositions[midIndex] < queryPosition:
      lowIndex = midIndex + 1'i32
    else:
      highIndex = midIndex
  let offsetInGroup = queryPosition - cumulativePositions[lowIndex - 1] - 1'i64
  return cumulativeValues[lowIndex - 1] + 1'i32 + int32(offsetInGroup div int64(lowIndex))

proc main() =
  readAllInput()
  buildSequenceTables()
  var scanPos = 0
  var hasValue = false
  let testCount = nextInt64(inputData, scanPos, hasValue)
  if not hasValue:
    return
  var caseIndex = 0'i64
  while caseIndex < testCount:
    let queryPosition = nextInt64(inputData, scanPos, hasValue)
    if not hasValue:
      break
    let answerValue = solveQuery(queryPosition)
    outputBuffer.add $answerValue
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen(0)
    inc caseIndex
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

main()
