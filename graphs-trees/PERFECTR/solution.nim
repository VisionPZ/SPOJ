{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  minusCode = 45
  plusCode = 43

type
  TopTwo = object
    hasFirst: bool
    hasSecond: bool
    firstVal: int64
    firstX: int64
    secondVal: int64

proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if (code >= firstDigitCode and code <= lastDigitCode) or code == minusCode or code == plusCode:
      break
    inc scanPos
  var sign: int64 = 1
  if scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code == minusCode:
      sign = -1
      inc scanPos
    elif code == plusCode:
      inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < firstDigitCode or code > lastDigitCode:
      break
    value = value * 10 + int64(code - firstDigitCode)
    inc scanPos
  result = value * sign

proc appendInt64Line(buffer: var string, value: int64) =
  var digits: array[24, char]
  var count = 0
  var current = value
  if current == 0:
    digits[0] = '0'
    count = 1
  else:
    if current < 0:
      buffer.add '-'
      current = -current
    while current > 0:
      let nextVal = current div 10
      digits[count] = chr(firstDigitCode + int(current - nextVal * 10))
      current = nextVal
      inc count
  while count > 0:
    dec count
    buffer.add digits[count]
  buffer.add '\n'
  if buffer.len >= flushBlockBytes:
    stdout.write buffer
    buffer.setLen 0

proc updateTopTwo(tracker: var TopTwo, value, coordX: int64) =
  if not tracker.hasFirst or value > tracker.firstVal:
    if tracker.hasFirst and coordX != tracker.firstX:
      tracker.secondVal = tracker.firstVal
      tracker.hasSecond = true
    tracker.firstVal = value
    tracker.firstX = coordX
    tracker.hasFirst = true
  elif coordX != tracker.firstX and (not tracker.hasSecond or value > tracker.secondVal):
    tracker.secondVal = value
    tracker.hasSecond = true

proc bestCross(firstTop, secondTop: TopTwo): int64 =
  if firstTop.firstX != secondTop.firstX:
    return firstTop.firstVal + secondTop.firstVal
  let firstChoice = firstTop.firstVal + secondTop.secondVal
  let secondChoice = firstTop.secondVal + secondTop.firstVal
  result = if firstChoice > secondChoice: firstChoice else: secondChoice

proc maxOfThree(firstVal, secondVal, thirdVal: int64): int64 =
  var best = firstVal
  if secondVal > best:
    best = secondVal
  if thirdVal > best:
    best = thirdVal
  result = best

proc sortByX(coordXs, coordYs, scratchXs, scratchYs: var seq[int64], houseCount: int) =
  var width = 1
  while width < houseCount:
    var leftBegin = 0
    while leftBegin < houseCount:
      let midIndex = if leftBegin + width < houseCount: leftBegin + width else: houseCount
      let rightEnd = if leftBegin + width * 2 < houseCount: leftBegin + width * 2 else: houseCount
      var leftPos = leftBegin
      var rightPos = midIndex
      var writePos = leftBegin
      while leftPos < midIndex and rightPos < rightEnd:
        if coordXs[leftPos] <= coordXs[rightPos]:
          scratchXs[writePos] = coordXs[leftPos]
          scratchYs[writePos] = coordYs[leftPos]
          inc leftPos
        else:
          scratchXs[writePos] = coordXs[rightPos]
          scratchYs[writePos] = coordYs[rightPos]
          inc rightPos
        inc writePos
      while leftPos < midIndex:
        scratchXs[writePos] = coordXs[leftPos]
        scratchYs[writePos] = coordYs[leftPos]
        inc leftPos
        inc writePos
      while rightPos < rightEnd:
        scratchXs[writePos] = coordXs[rightPos]
        scratchYs[writePos] = coordYs[rightPos]
        inc rightPos
        inc writePos
      leftBegin = rightEnd
    for idx in 0 ..< houseCount:
      coordXs[idx] = scratchXs[idx]
      coordYs[idx] = scratchYs[idx]
    width = width * 2

proc sameStreetMax(coordXs, coordYs, scratchXs, scratchYs: var seq[int64], houseCount: int): int64 =
  var isSorted = true
  for idx in 1 ..< houseCount:
    if coordXs[idx] < coordXs[idx - 1]:
      isSorted = false
      break
  if not isSorted:
    sortByX(coordXs, coordYs, scratchXs, scratchYs, houseCount)
  var maxSpan: int64 = 0
  var idx = 0
  while idx < houseCount:
    let streetX = coordXs[idx]
    var minY = coordYs[idx]
    var maxY = coordYs[idx]
    inc idx
    while idx < houseCount and coordXs[idx] == streetX:
      let currentY = coordYs[idx]
      if currentY < minY:
        minY = currentY
      if currentY > maxY:
        maxY = currentY
      inc idx
    let span = maxY - minY
    if span > maxSpan:
      maxSpan = span
  result = maxSpan

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = int(nextInt64(inputData, scanPos))
  var outputBuffer = newString(0)
  var coordXs = newSeq[int64](0)
  var coordYs = newSeq[int64](0)
  var scratchXs = newSeq[int64](0)
  var scratchYs = newSeq[int64](0)

  for _ in 0 ..< caseCount:
    let houseCount = int(nextInt64(inputData, scanPos))
    coordXs.setLen(houseCount)
    coordYs.setLen(houseCount)
    scratchXs.setLen(houseCount)
    scratchYs.setLen(houseCount)

    var topPlusPlus: TopTwo
    var topMinusPlus: TopTwo
    var topPlusMinus: TopTwo
    var topMinusMinus: TopTwo

    for idx in 0 ..< houseCount:
      let px = nextInt64(inputData, scanPos)
      let py = nextInt64(inputData, scanPos)
      coordXs[idx] = px
      coordYs[idx] = py
      updateTopTwo(topPlusPlus, px + py, px)
      updateTopTwo(topMinusPlus, -px + py, px)
      updateTopTwo(topPlusMinus, px - py, px)
      updateTopTwo(topMinusMinus, -px - py, px)

    let sameMax = sameStreetMax(coordXs, coordYs, scratchXs, scratchYs, houseCount)
    var answer = sameMax
    if topPlusPlus.hasSecond:
      let boundA = bestCross(topPlusPlus, topMinusPlus)
      let boundB = bestCross(topPlusMinus, topMinusMinus)
      let crossOne = bestCross(topPlusPlus, topMinusMinus)
      let crossTwo = bestCross(topPlusMinus, topMinusPlus)
      let boundC = if crossOne > crossTwo: crossOne else: crossTwo
      let baseRoadY = (boundA - boundB) div 4
      var bestDiff = maxOfThree(boundA - 2 * baseRoadY, boundB + 2 * baseRoadY, boundC)
      for offset in -1 .. 1:
        if offset != 0:
          let roadY = baseRoadY + int64(offset)
          let candidate = maxOfThree(boundA - 2 * roadY, boundB + 2 * roadY, boundC)
          if candidate < bestDiff:
            bestDiff = candidate
      if bestDiff > answer:
        answer = bestDiff
    appendInt64Line(outputBuffer, answer)

  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

solve()
