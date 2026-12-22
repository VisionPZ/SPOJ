{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 20
  firstDigitValue = 48

proc readAllInput(): string =
  var inputBuffer = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = stdin.readBuffer(addr inputBuffer[totalRead], readChunkBytes)
    if bytesRead <= 0:
      break
    totalRead += bytesRead
  inputBuffer.setLen(totalRead)
  result = inputBuffer

proc readNextInt(inputData: string, scanPos: var int, inputLen: int,
                 parsedValue: var int64): bool =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= inputLen:
    return false
  var currentValue = 0'i64
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    currentValue = currentValue * 10'i64 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  parsedValue = currentValue
  result = true

proc computeGreatestCommonDivisor(firstSpan, secondSpan: int64): int64 =
  var largerValue = firstSpan
  var smallerValue = secondSpan
  while smallerValue != 0'i64:
    let remainderValue = largerValue mod smallerValue
    largerValue = smallerValue
    smallerValue = remainderValue
  result = largerValue

proc solve() =
  let inputData = readAllInput()
  let inputLen = inputData.len
  var scanPos = 0
  var rowCount = 0'i64
  var colCount = 0'i64
  var outputBuffer = newStringOfCap(flushBlockBytes)
  while readNextInt(inputData, scanPos, inputLen, rowCount) and
        readNextInt(inputData, scanPos, inputLen, colCount):
    let maxBalls = computeGreatestCommonDivisor(rowCount - 1'i64, colCount - 1'i64) + 1'i64
    outputBuffer.add($maxBalls)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
