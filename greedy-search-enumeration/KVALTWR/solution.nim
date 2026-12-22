{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  zeroChar = '0'
  nineChar = '9'
  blockSize = 32

proc readAllStdin(): string =
  var readChunk = newString(flushBlockBytes)
  var writePos = 0
  result = newStringOfCap(1 shl 24)
  while true:
    let bytesRead = stdin.readBuffer(addr readChunk[0], flushBlockBytes)
    if bytesRead <= 0:
      break
    result.setLen(writePos + bytesRead)
    copyMem(addr result[writePos], addr readChunk[0], bytesRead)
    writePos += bytesRead

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < zeroChar or inputData[scanPos] > nineChar):
    inc scanPos
  var value = 0
  while scanPos < dataLen and inputData[scanPos] >= zeroChar and inputData[scanPos] <= nineChar:
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value

let inputData = readAllStdin()
var scanPos = 0
let pileCount = nextInt(inputData, scanPos)
let queryCount = nextInt(inputData, scanPos)

var prefixSums = newSeq[int64](pileCount + 1)
var maxHeight = 0
var minHeight = high(int)
var runningSum: int64 = 0
for pileIndex in 1 .. pileCount:
  let pileHeight = nextInt(inputData, scanPos)
  runningSum += int64(pileHeight)
  prefixSums[pileIndex] = runningSum
  if pileHeight > maxHeight:
    maxHeight = pileHeight
  if pileHeight < minHeight:
    minHeight = pileHeight

var queryValues = newSeq[int64](queryCount)
var queryOrder = newSeq[int32](queryCount)
var queryAnswers = newSeq[int32](queryCount)
var needsHull = false
for queryIndex in 0 ..< queryCount:
  let threshold = int64(nextInt(inputData, scanPos))
  queryValues[queryIndex] = threshold
  queryOrder[queryIndex] = int32(queryIndex)
  if threshold > int64(minHeight) and threshold <= int64(maxHeight) and
     runningSum < threshold * int64(pileCount):
    needsHull = true

if needsHull:
  let totalPoints = pileCount + 1
  let blockCount = (totalPoints + blockSize - 1) div blockSize

  var lowerHull = newSeq[int32](totalPoints)
  var upperHull = newSeq[int32](totalPoints)
  var lowerEnd = newSeq[int32](blockCount)
  var lowerCursor = newSeq[int32](blockCount)
  var upperStart = newSeq[int32](blockCount)
  var upperCursor = newSeq[int32](blockCount)

  var lowerLen = 0
  var upperLen = 0
  for blockIndex in 0 ..< blockCount:
    let startIndex = blockIndex * blockSize
    var endIndex = startIndex + blockSize - 1
    if endIndex > pileCount:
      endIndex = pileCount

    let lowerBase = lowerLen
    for pointIndex in startIndex .. endIndex:
      while lowerLen - lowerBase >= 2:
        let prevPoint = int(lowerHull[lowerLen - 2])
        let lastPoint = int(lowerHull[lowerLen - 1])
        if (prefixSums[lastPoint] - prefixSums[prevPoint]) * int64(pointIndex - lastPoint) >=
           (prefixSums[pointIndex] - prefixSums[lastPoint]) * int64(lastPoint - prevPoint):
          dec lowerLen
        else:
          break
      lowerHull[lowerLen] = int32(pointIndex)
      inc lowerLen
    lowerEnd[blockIndex] = int32(lowerLen - 1)
    lowerCursor[blockIndex] = int32(lowerBase)

    upperStart[blockIndex] = int32(upperLen)
    let upperBase = upperLen
    for pointIndex in startIndex .. endIndex:
      while upperLen - upperBase >= 2:
        let prevPoint = int(upperHull[upperLen - 2])
        let lastPoint = int(upperHull[upperLen - 1])
        if (prefixSums[lastPoint] - prefixSums[prevPoint]) * int64(pointIndex - lastPoint) <=
           (prefixSums[pointIndex] - prefixSums[lastPoint]) * int64(lastPoint - prevPoint):
          dec upperLen
        else:
          break
      upperHull[upperLen] = int32(pointIndex)
      inc upperLen
    upperCursor[blockIndex] = int32(upperLen - 1)

  for sortPos in 1 ..< queryCount:
    let keyIndex = queryOrder[sortPos]
    let keyValue = queryValues[keyIndex]
    var shiftPos = sortPos - 1
    while shiftPos >= 0 and queryValues[queryOrder[shiftPos]] > keyValue:
      queryOrder[shiftPos + 1] = queryOrder[shiftPos]
      dec shiftPos
    queryOrder[shiftPos + 1] = keyIndex

  var blockMinValue = newSeq[int64](blockCount)
  var blockMinPos = newSeq[int32](blockCount)
  var blockMaxValue = newSeq[int64](blockCount)
  var blockMaxPos = newSeq[int32](blockCount)

  var leftBlockList = newSeq[int32](blockCount)
  var leftValueList = newSeq[int64](blockCount)
  var rightBlockList = newSeq[int32](blockCount)
  var rightValueList = newSeq[int64](blockCount)
  var leftStackIdx = newSeq[int32](blockSize)
  var leftStackVal = newSeq[int64](blockSize)

  var lastQuery: int64 = -1
  var lastAnswer: int32 = 0

  for orderPos in 0 ..< queryCount:
    let queryIndex = int(queryOrder[orderPos])
    let threshold = queryValues[queryIndex]
    if threshold == lastQuery:
      queryAnswers[queryIndex] = lastAnswer
      continue
    var bestLength = 0
    if threshold <= int64(minHeight) or runningSum >= threshold * int64(pileCount):
      bestLength = pileCount
    elif threshold > int64(maxHeight):
      bestLength = 0
    else:
      for blockIndex in 0 ..< blockCount:
        var lowPtr = int(lowerCursor[blockIndex])
        let lowLimit = int(lowerEnd[blockIndex])
        while lowPtr < lowLimit:
          let currPoint = int(lowerHull[lowPtr])
          let nextPoint = int(lowerHull[lowPtr + 1])
          if prefixSums[nextPoint] - prefixSums[currPoint] < threshold * int64(nextPoint - currPoint):
            inc lowPtr
          else:
            break
        lowerCursor[blockIndex] = int32(lowPtr)
        let minIndex = int(lowerHull[lowPtr])
        blockMinPos[blockIndex] = int32(minIndex)
        blockMinValue[blockIndex] = prefixSums[minIndex] - threshold * int64(minIndex)

        var highPtr = int(upperCursor[blockIndex])
        let highLimit = int(upperStart[blockIndex])
        while highPtr > highLimit:
          let currPoint = int(upperHull[highPtr])
          let prevPoint = int(upperHull[highPtr - 1])
          if prefixSums[currPoint] - prefixSums[prevPoint] < threshold * int64(currPoint - prevPoint):
            dec highPtr
          else:
            break
        upperCursor[blockIndex] = int32(highPtr)
        let maxIndex = int(upperHull[highPtr])
        blockMaxPos[blockIndex] = int32(maxIndex)
        blockMaxValue[blockIndex] = prefixSums[maxIndex] - threshold * int64(maxIndex)

      var leftCount = 0
      for blockIndex in 0 ..< blockCount:
        if leftCount == 0 or blockMinValue[blockIndex] < leftValueList[leftCount - 1]:
          leftBlockList[leftCount] = int32(blockIndex)
          leftValueList[leftCount] = blockMinValue[blockIndex]
          inc leftCount

      var rightCount = 0
      for blockIndex in countdown(blockCount - 1, 0):
        if rightCount == 0 or blockMaxValue[blockIndex] > rightValueList[rightCount - 1]:
          rightBlockList[rightCount] = int32(blockIndex)
          rightValueList[rightCount] = blockMaxValue[blockIndex]
          inc rightCount

      var leftCursor = 0
      var rightCursor = rightCount - 1
      while leftCursor < leftCount and rightCursor >= 0:
        let nextMax = if rightCursor == 0: low(int64) else: rightValueList[rightCursor - 1]
        let prevMin = if leftCursor == 0: high(int64) else: leftValueList[leftCursor - 1]
        if leftValueList[leftCursor] > rightValueList[rightCursor]:
          inc leftCursor
        elif nextMax >= prevMin:
          dec rightCursor
        else:
          let leftBlock = int(leftBlockList[leftCursor])
          let rightBlock = int(rightBlockList[rightCursor])
          if leftBlock <= rightBlock:
            let candidateLength = int(blockMaxPos[rightBlock]) - int(blockMinPos[leftBlock])
            if candidateLength > bestLength:
              bestLength = candidateLength
          if leftValueList[leftCursor] > nextMax:
            inc leftCursor
          else:
            dec rightCursor

      leftCursor = 0
      rightCursor = rightCount - 1
      while leftCursor < leftCount and rightCursor >= 0:
        let nextMax = if rightCursor == 0: low(int64) else: rightValueList[rightCursor - 1]
        let prevMin = if leftCursor == 0: high(int64) else: leftValueList[leftCursor - 1]
        if leftValueList[leftCursor] > rightValueList[rightCursor]:
          inc leftCursor
        elif nextMax >= prevMin:
          dec rightCursor
        else:
          let leftBlock = int(leftBlockList[leftCursor])
          let rightBlock = int(rightBlockList[rightCursor])
          let rightStart = rightBlock * blockSize
          var rightEnd = rightStart + blockSize - 1
          if rightEnd > pileCount:
            rightEnd = pileCount
          let leftStart = leftBlock * blockSize
          if leftBlock <= rightBlock and rightEnd - leftStart > bestLength:
            var leftEnd = leftStart + blockSize - 1
            if leftEnd > pileCount:
              leftEnd = pileCount
            var maxLeftIndex = rightEnd - bestLength - 1
            if maxLeftIndex > leftEnd:
              maxLeftIndex = leftEnd
            let minBlockIdx = int(blockMinPos[leftBlock])
            if maxLeftIndex > minBlockIdx:
              maxLeftIndex = minBlockIdx
            let rightMaxLimit = rightValueList[rightCursor]
            var currentMin = prevMin
            var leftStackLen = 0
            for leftIndex in leftStart .. maxLeftIndex:
              let leftValue = prefixSums[leftIndex] - threshold * int64(leftIndex)
              if leftValue < currentMin:
                currentMin = leftValue
                if leftValue <= rightMaxLimit:
                  leftStackIdx[leftStackLen] = int32(leftIndex)
                  leftStackVal[leftStackLen] = leftValue
                  inc leftStackLen
            if leftStackLen > 0:
              var stackPtr = leftStackLen - 1
              var rightIndex = rightEnd
              var minRightIndex = int(leftStackIdx[0]) + bestLength + 1
              if minRightIndex < rightStart:
                minRightIndex = rightStart
              while rightIndex >= minRightIndex and stackPtr >= 0:
                let rightValue = prefixSums[rightIndex] - threshold * int64(rightIndex)
                if rightValue >= leftStackVal[stackPtr]:
                  while stackPtr >= 0 and rightValue >= leftStackVal[stackPtr]:
                    let candidateLength = rightIndex - int(leftStackIdx[stackPtr])
                    if candidateLength > bestLength:
                      bestLength = candidateLength
                    dec stackPtr
                  if stackPtr >= 0:
                    minRightIndex = int(leftStackIdx[0]) + bestLength + 1
                    if minRightIndex < rightStart:
                      minRightIndex = rightStart
                dec rightIndex
          if leftValueList[leftCursor] > nextMax:
            inc leftCursor
          else:
            dec rightCursor

    lastQuery = threshold
    lastAnswer = int32(bestLength)
    queryAnswers[queryIndex] = int32(bestLength)
else:
  for queryIndex in 0 ..< queryCount:
    let threshold = queryValues[queryIndex]
    if threshold <= int64(minHeight) or runningSum >= threshold * int64(pileCount):
      queryAnswers[queryIndex] = int32(pileCount)
    else:
      queryAnswers[queryIndex] = 0

var outputBuffer = newStringOfCap(flushBlockBytes)
for queryIndex in 0 ..< queryCount:
  if queryIndex > 0:
    outputBuffer.add ' '
  outputBuffer.add $queryAnswers[queryIndex]
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
outputBuffer.add '\n'
if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
