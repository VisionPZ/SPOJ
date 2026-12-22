{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  negSentinel: int32 = -1000000
  initialFruitCap = 1005
  initialSegCap = 4096

var
  inputData: string
  scanPos: int
  outputBuffer: string
  startTimes: seq[int32]
  endTimes: seq[int32]
  sortedStarts: seq[int32]
  scratchStarts: seq[int32]
  endOrder: seq[int32]
  scratchOrder: seq[int32]
  startIdxOfFruit: seq[int32]
  uniqueTimes: seq[int32]
  startCount: seq[int32]
  activeBit: seq[int32]
  dp: seq[int32]
  segMax: seq[int32]
  segLazy: seq[int32]

proc readAllInput(): string =
  var buffer = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = buffer.len
    buffer.setLen(previousLen + bytesRead)
    copyMem(addr buffer[previousLen], addr chunkBuffer[0], bytesRead)
  result = buffer

proc nextInt(): int32 =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value: int32 = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + int32(ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendCaseAnswer(caseNumber: int, answer: int32) =
  outputBuffer.add "Case #"
  outputBuffer.add $caseNumber
  outputBuffer.add ": "
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc ensureCapacity(fruitCount: int) =
  let needed = fruitCount + 3
  if startTimes.len < needed:
    startTimes.setLen(needed)
    endTimes.setLen(needed)
    sortedStarts.setLen(needed)
    scratchStarts.setLen(needed)
    endOrder.setLen(needed)
    scratchOrder.setLen(needed)
    startIdxOfFruit.setLen(needed)
    uniqueTimes.setLen(needed)
    startCount.setLen(needed)
    activeBit.setLen(needed)
    dp.setLen(needed)
  var segNeeded = 1
  while segNeeded < needed * 4:
    segNeeded = segNeeded shl 1
  if segMax.len < segNeeded:
    segMax.setLen(segNeeded)
    segLazy.setLen(segNeeded)

proc sortStartTimes(count: int) =
  var width = 1
  while width < count:
    var leftBegin = 0
    while leftBegin < count:
      let midIndex = if leftBegin + width < count: leftBegin + width else: count
      let rightEnd = if leftBegin + width * 2 < count: leftBegin + width * 2 else: count
      var leftPos = leftBegin
      var rightPos = midIndex
      var writePos = leftBegin
      while leftPos < midIndex and rightPos < rightEnd:
        if sortedStarts[leftPos] <= sortedStarts[rightPos]:
          scratchStarts[writePos] = sortedStarts[leftPos]
          inc leftPos
        else:
          scratchStarts[writePos] = sortedStarts[rightPos]
          inc rightPos
        inc writePos
      while leftPos < midIndex:
        scratchStarts[writePos] = sortedStarts[leftPos]
        inc leftPos
        inc writePos
      while rightPos < rightEnd:
        scratchStarts[writePos] = sortedStarts[rightPos]
        inc rightPos
        inc writePos
      leftBegin = rightEnd
    for idx in 0 ..< count:
      sortedStarts[idx] = scratchStarts[idx]
    width = width shl 1

proc sortFruitsByEnd(count: int) =
  var width = 1
  while width < count:
    var leftBegin = 0
    while leftBegin < count:
      let midIndex = if leftBegin + width < count: leftBegin + width else: count
      let rightEnd = if leftBegin + width * 2 < count: leftBegin + width * 2 else: count
      var leftPos = leftBegin
      var rightPos = midIndex
      var writePos = leftBegin
      while leftPos < midIndex and rightPos < rightEnd:
        if endTimes[endOrder[leftPos]] <= endTimes[endOrder[rightPos]]:
          scratchOrder[writePos] = endOrder[leftPos]
          inc leftPos
        else:
          scratchOrder[writePos] = endOrder[rightPos]
          inc rightPos
        inc writePos
      while leftPos < midIndex:
        scratchOrder[writePos] = endOrder[leftPos]
        inc leftPos
        inc writePos
      while rightPos < rightEnd:
        scratchOrder[writePos] = endOrder[rightPos]
        inc rightPos
        inc writePos
      leftBegin = rightEnd
    for idx in 0 ..< count:
      endOrder[idx] = scratchOrder[idx]
    width = width shl 1

proc findTimeIndex(targetTime: int32, uniqueCount: int): int32 =
  var lowIdx = 1
  var highIdx = uniqueCount
  while lowIdx < highIdx:
    let midIdx = (lowIdx + highIdx) shr 1
    if uniqueTimes[midIdx] < targetTime:
      lowIdx = midIdx + 1
    else:
      highIdx = midIdx
  result = int32(lowIdx)

proc bitAdd(index: int, delta: int32, maxIndex: int) =
  var cursor = index
  while cursor <= maxIndex:
    activeBit[cursor] = activeBit[cursor] + delta
    cursor = cursor + (cursor and -cursor)

proc findSplitIndex(targetPrefix: int32, maxIndex: int, highestPower: int): int =
  var currentIdx = 0
  var runningSum: int32 = 0
  var step = highestPower
  while step > 0:
    let nextIdx = currentIdx + step
    if nextIdx <= maxIndex and runningSum + activeBit[nextIdx] <= targetPrefix:
      currentIdx = nextIdx
      runningSum = runningSum + activeBit[nextIdx]
    step = step shr 1
  result = currentIdx

proc buildSegTree(nodeIndex, leftBound, rightBound: int) =
  segMax[nodeIndex] = 0
  segLazy[nodeIndex] = 0
  if leftBound == rightBound:
    return
  let midBound = (leftBound + rightBound) shr 1
  let leftChild = nodeIndex shl 1
  buildSegTree(leftChild, leftBound, midBound)
  buildSegTree(leftChild or 1, midBound + 1, rightBound)

proc pushNode(nodeIndex: int) =
  let pending = segLazy[nodeIndex]
  if pending != 0:
    let leftChild = nodeIndex shl 1
    let rightChild = leftChild or 1
    segMax[leftChild] = segMax[leftChild] + pending
    segLazy[leftChild] = segLazy[leftChild] + pending
    segMax[rightChild] = segMax[rightChild] + pending
    segLazy[rightChild] = segLazy[rightChild] + pending
    segLazy[nodeIndex] = 0

proc rangeAdd(nodeIndex, leftBound, rightBound, queryLeft, queryRight: int, delta: int32) =
  if queryLeft <= leftBound and rightBound <= queryRight:
    segMax[nodeIndex] = segMax[nodeIndex] + delta
    segLazy[nodeIndex] = segLazy[nodeIndex] + delta
    return
  pushNode(nodeIndex)
  let midBound = (leftBound + rightBound) shr 1
  let leftChild = nodeIndex shl 1
  let rightChild = leftChild or 1
  if queryLeft <= midBound:
    rangeAdd(leftChild, leftBound, midBound, queryLeft, queryRight, delta)
  if queryRight > midBound:
    rangeAdd(rightChild, midBound + 1, rightBound, queryLeft, queryRight, delta)
  let leftVal = segMax[leftChild]
  let rightVal = segMax[rightChild]
  segMax[nodeIndex] = if leftVal >= rightVal: leftVal else: rightVal

proc rangeMax(nodeIndex, leftBound, rightBound, queryLeft, queryRight: int): int32 =
  if queryLeft <= leftBound and rightBound <= queryRight:
    return segMax[nodeIndex]
  pushNode(nodeIndex)
  let midBound = (leftBound + rightBound) shr 1
  let leftChild = nodeIndex shl 1
  let rightChild = leftChild or 1
  var bestVal = negSentinel
  if queryLeft <= midBound:
    bestVal = rangeMax(leftChild, leftBound, midBound, queryLeft, queryRight)
  if queryRight > midBound:
    let rightBest = rangeMax(rightChild, midBound + 1, rightBound, queryLeft, queryRight)
    if rightBest > bestVal:
      bestVal = rightBest
  result = bestVal

proc pointSet(nodeIndex, leftBound, rightBound, targetIndex: int, newValue: int32) =
  if leftBound == rightBound:
    segMax[nodeIndex] = newValue
    segLazy[nodeIndex] = 0
    return
  pushNode(nodeIndex)
  let midBound = (leftBound + rightBound) shr 1
  let leftChild = nodeIndex shl 1
  let rightChild = leftChild or 1
  if targetIndex <= midBound:
    pointSet(leftChild, leftBound, midBound, targetIndex, newValue)
  else:
    pointSet(rightChild, midBound + 1, rightBound, targetIndex, newValue)
  let leftVal = segMax[leftChild]
  let rightVal = segMax[rightChild]
  segMax[nodeIndex] = if leftVal >= rightVal: leftVal else: rightVal

proc solveCase(fruitCount: int): int32 =
  if fruitCount <= 0:
    return 0
  ensureCapacity(fruitCount)
  for fruitIdx in 0 ..< fruitCount:
    let appearTime = nextInt()
    let disappearTime = nextInt()
    startTimes[fruitIdx] = appearTime
    endTimes[fruitIdx] = disappearTime
    sortedStarts[fruitIdx] = appearTime
    endOrder[fruitIdx] = int32(fruitIdx)

  sortStartTimes(fruitCount)
  sortFruitsByEnd(fruitCount)

  var uniqueCount = 0
  for idx in 0 ..< fruitCount:
    let currentTime = sortedStarts[idx]
    if uniqueCount == 0 or currentTime != uniqueTimes[uniqueCount]:
      inc uniqueCount
      uniqueTimes[uniqueCount] = currentTime
      startCount[uniqueCount] = 0
      activeBit[uniqueCount] = 0

  for fruitIdx in 0 ..< fruitCount:
    let startIdx = findTimeIndex(startTimes[fruitIdx], uniqueCount)
    startIdxOfFruit[fruitIdx] = startIdx
    inc startCount[int(startIdx)]

  var highestPower = 1
  while highestPower <= uniqueCount:
    highestPower = highestPower shl 1
  highestPower = highestPower shr 1

  buildSegTree(1, 0, uniqueCount)
  dp[0] = 0

  var endCursor = 0
  var totalActive: int32 = 0
  for sliceIdx in 1 .. uniqueCount:
    let sliceTime = uniqueTimes[sliceIdx]
    while endCursor < fruitCount:
      let expiringFruit = int(endOrder[endCursor])
      if endTimes[expiringFruit] >= sliceTime:
        break
      let startIdx = int(startIdxOfFruit[expiringFruit])
      bitAdd(startIdx, -1, uniqueCount)
      dec totalActive
      rangeAdd(1, 0, uniqueCount, startIdx, sliceIdx - 1, 1)
      inc endCursor

    let addedHere = startCount[sliceIdx]
    bitAdd(sliceIdx, addedHere, uniqueCount)
    totalActive = totalActive + addedHere

    var bestScore = dp[sliceIdx - 1]
    if totalActive >= 3:
      let splitIdx = findSplitIndex(totalActive - 3, sliceIdx - 1, highestPower)
      let candidateScore = totalActive + rangeMax(1, 0, uniqueCount, 0, splitIdx)
      if candidateScore > bestScore:
        bestScore = candidateScore

    dp[sliceIdx] = bestScore
    pointSet(1, 0, uniqueCount, sliceIdx, bestScore - totalActive)

  result = dp[uniqueCount]

proc main() =
  inputData = readAllInput()
  if inputData.len == 0:
    return
  scanPos = 0
  outputBuffer = newString(0)
  ensureCapacity(initialFruitCap)
  if segMax.len < initialSegCap:
    segMax.setLen(initialSegCap)
    segLazy.setLen(initialSegCap)

  let caseCount = int(nextInt())
  for caseNumber in 1 .. caseCount:
    let fruitCount = int(nextInt())
    let answer = solveCase(fruitCount)
    appendCaseAnswer(caseNumber, answer)

  flushOutput()

main()
