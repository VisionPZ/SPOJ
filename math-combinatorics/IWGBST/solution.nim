{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57

proc readAllStdin(): string =
  var inputBuffer = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = stdin.readBuffer(addr inputBuffer[totalBytes], readChunkBytes)
    if bytesRead == 0:
      break
    totalBytes += bytesRead
  inputBuffer.setLen(totalBytes)
  return inputBuffer

proc readNextInt64(inputData: string, scanPos: var int, totalBytes: int): int64 =
  while scanPos < totalBytes:
    let byteVal = int(inputData[scanPos])
    if byteVal >= firstDigitValue and byteVal <= lastDigitValue:
      break
    inc scanPos
  var parsedValue: int64 = 0'i64
  while scanPos < totalBytes:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsedValue = parsedValue * 10'i64 + int64(byteVal - firstDigitValue)
    inc scanPos
  return parsedValue

proc computeGcd(leftValue, rightValue: int64): int64 =
  var firstVal = leftValue
  var secondVal = rightValue
  while secondVal != 0'i64:
    let remainderVal = firstVal mod secondVal
    firstVal = secondVal
    secondVal = remainderVal
  return firstVal

proc solve() =
  let inputData = readAllStdin()
  let totalBytes = inputData.len
  var scanPos = 0

  let cardCount = int(readNextInt64(inputData, scanPos, totalBytes))
  let firstRow = readNextInt64(inputData, scanPos, totalBytes)
  let lastRow = readNextInt64(inputData, scanPos, totalBytes)
  let cutLeftCount = int(readNextInt64(inputData, scanPos, totalBytes))
  let cutRightCount = int(readNextInt64(inputData, scanPos, totalBytes))

  var shuffleMap = newSeq[int32](cardCount + 1)
  for positionIdx in 1..cardCount:
    shuffleMap[positionIdx] = int32(readNextInt64(inputData, scanPos, totalBytes))

  let leftVisible = cutLeftCount + 1
  let rightVisible = cardCount - cutRightCount
  let minShuffles = firstRow - 1'i64
  let maxShuffles = lastRow - 1'i64

  var visitedPosition = newSeq[bool](cardCount + 1)
  var overallLcm: int64 = 1'i64
  var exceedsRange = false

  for startPosition in leftVisible..rightVisible:
    if not visitedPosition[startPosition]:
      var currentPosition = startPosition
      var cycleLength: int64 = 0'i64
      while not visitedPosition[currentPosition]:
        visitedPosition[currentPosition] = true
        currentPosition = int(shuffleMap[currentPosition])
        inc cycleLength
      let commonDivisor = computeGcd(overallLcm, cycleLength)
      let growthFactor = cycleLength div commonDivisor
      if growthFactor > maxShuffles div overallLcm:
        exceedsRange = true
        break
      overallLcm = overallLcm * growthFactor

  let matchingRows: int64 =
    if exceedsRange:
      if minShuffles == 0'i64: 1'i64 else: 0'i64
    elif minShuffles == 0'i64:
      maxShuffles div overallLcm + 1'i64
    else:
      maxShuffles div overallLcm - (minShuffles - 1'i64) div overallLcm

  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add($matchingRows)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

solve()
