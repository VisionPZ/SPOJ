{.push checks: off.}
{.passC: "-O3".}

import bitops

const
  maxCells = 225
  wordCount = 4
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  minusByte = 45
  allBitsMask = not 0'u64

var
  heights: array[maxCells, int]
  order: array[maxCells, int]
  directDown: array[maxCells, array[wordCount, uint64]]
  directUp: array[maxCells, array[wordCount, uint64]]
  reach: array[maxCells, array[wordCount, uint64]]
  revReach: array[maxCells, array[wordCount, uint64]]
  unvisited: array[wordCount, uint64]
  matchRight: array[maxCells, int]
  matchLeft: array[maxCells, int]
  inputData = ""
  scanPos = 0
  outputBuffer = ""

proc nextInt(hasValue: var bool): int =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteVal = int(inputData[scanPos])
    if byteVal == minusByte or (byteVal >= firstDigitValue and byteVal <= firstDigitValue + 9):
      break
    scanPos += 1
  if scanPos >= inputLength:
    hasValue = false
    return 0
  var sign = 1
  if int(inputData[scanPos]) == minusByte:
    sign = -1
    scanPos += 1
  var value = 0
  while scanPos < inputLength:
    let digitVal = int(inputData[scanPos]) - firstDigitValue
    if digitVal < 0 or digitVal > 9:
      break
    value = value * 10 + digitVal
    scanPos += 1
  hasValue = true
  return sign * value

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc linkPair(firstCell: int, secondCell: int) =
  var higherCell = firstCell
  var lowerCell = secondCell
  if heights[secondCell] > heights[firstCell]:
    higherCell = secondCell
    lowerCell = firstCell
  elif heights[firstCell] == heights[secondCell]:
    return
  directDown[higherCell][lowerCell shr 6] = directDown[higherCell][lowerCell shr 6] or (1'u64 shl (lowerCell and 63))
  directUp[lowerCell][higherCell shr 6] = directUp[lowerCell][higherCell shr 6] or (1'u64 shl (higherCell and 63))

proc augmentLeft(leftCell: int): bool =
  for wordIdx in 0 ..< wordCount:
    while true:
      let candMask = reach[leftCell][wordIdx] and unvisited[wordIdx]
      if candMask == 0'u64:
        break
      let bitIdx = countTrailingZeroBits(candMask)
      unvisited[wordIdx] = unvisited[wordIdx] xor (1'u64 shl bitIdx)
      let rightCell = (wordIdx shl 6) + bitIdx
      let ownerLeft = matchRight[rightCell]
      if ownerLeft == -1 or augmentLeft(ownerLeft):
        matchRight[rightCell] = leftCell
        return true
  return false

proc augmentRight(rightCell: int): bool =
  for wordIdx in 0 ..< wordCount:
    while true:
      let candMask = revReach[rightCell][wordIdx] and unvisited[wordIdx]
      if candMask == 0'u64:
        break
      let bitIdx = countTrailingZeroBits(candMask)
      unvisited[wordIdx] = unvisited[wordIdx] xor (1'u64 shl bitIdx)
      let leftCell = (wordIdx shl 6) + bitIdx
      let ownerRight = matchLeft[leftCell]
      if ownerRight == -1 or augmentRight(ownerRight):
        matchLeft[leftCell] = rightCell
        return true
  return false

proc main() =
  var line = ""
  while readLine(stdin, line):
    inputData.add line
    inputData.add ' '
  var hasValue = false
  while true:
    let rowCount = nextInt(hasValue)
    if not hasValue:
      break
    let columnCount = nextInt(hasValue)
    let ticketCost = nextInt(hasValue)
    if rowCount == 0 and columnCount == 0 and ticketCost == 0:
      break
    let cellCount = rowCount * columnCount
    for cellIdx in 0 ..< cellCount:
      heights[cellIdx] = nextInt(hasValue)
      order[cellIdx] = cellIdx
      matchRight[cellIdx] = -1
      matchLeft[cellIdx] = -1
      for wordIdx in 0 ..< wordCount:
        directDown[cellIdx][wordIdx] = 0'u64
        directUp[cellIdx][wordIdx] = 0'u64
        reach[cellIdx][wordIdx] = 0'u64
        revReach[cellIdx][wordIdx] = 0'u64
    for posIdx in 1 ..< cellCount:
      let keyCell = order[posIdx]
      let keyHeight = heights[keyCell]
      var insertIdx = posIdx - 1
      while insertIdx >= 0 and heights[order[insertIdx]] < keyHeight:
        order[insertIdx + 1] = order[insertIdx]
        insertIdx -= 1
      order[insertIdx + 1] = keyCell
    for rowIdx in 0 ..< rowCount:
      for colIdx in 0 ..< columnCount:
        let cellIdx = rowIdx * columnCount + colIdx
        if rowIdx + 1 < rowCount:
          linkPair(cellIdx, cellIdx + columnCount)
        if colIdx + 1 < columnCount:
          linkPair(cellIdx, cellIdx + 1)
    for posIdx in countdown(cellCount - 1, 0):
      let higherCell = order[posIdx]
      for wordIdx in 0 ..< wordCount:
        reach[higherCell][wordIdx] = directDown[higherCell][wordIdx]
      for wordIdx in 0 ..< wordCount:
        var mask = directDown[higherCell][wordIdx]
        while mask != 0'u64:
          let bitIdx = countTrailingZeroBits(mask)
          mask = mask and (mask - 1'u64)
          let lowerCell = (wordIdx shl 6) + bitIdx
          for innerIdx in 0 ..< wordCount:
            reach[higherCell][innerIdx] = reach[higherCell][innerIdx] or reach[lowerCell][innerIdx]
    for posIdx in 0 ..< cellCount:
      let lowerCell = order[posIdx]
      for wordIdx in 0 ..< wordCount:
        revReach[lowerCell][wordIdx] = directUp[lowerCell][wordIdx]
      for wordIdx in 0 ..< wordCount:
        var mask = directUp[lowerCell][wordIdx]
        while mask != 0'u64:
          let bitIdx = countTrailingZeroBits(mask)
          mask = mask and (mask - 1'u64)
          let higherCell = (wordIdx shl 6) + bitIdx
          for innerIdx in 0 ..< wordCount:
            revReach[lowerCell][innerIdx] = revReach[lowerCell][innerIdx] or revReach[higherCell][innerIdx]
    var leftMatchedCount = 0
    var leftHeightSum: int64 = 0
    for posIdx in countdown(cellCount - 1, 0):
      let leftCell = order[posIdx]
      for wordIdx in 0 ..< wordCount:
        unvisited[wordIdx] = allBitsMask
      if augmentLeft(leftCell):
        leftMatchedCount += 1
        leftHeightSum += int64(heights[leftCell])
    var rightHeightSum: int64 = 0
    for posIdx in 0 ..< cellCount:
      let rightCell = order[posIdx]
      for wordIdx in 0 ..< wordCount:
        unvisited[wordIdx] = allBitsMask
      if augmentRight(rightCell):
        rightHeightSum += int64(heights[rightCell])
    let walkCount = int64(cellCount - leftMatchedCount)
    let rideCount = walkCount - 1
    let visitCost = rideCount * int64(ticketCost)
    let effort = leftHeightSum - rightHeightSum
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
    outputBuffer.add $visitCost
    outputBuffer.add ' '
    outputBuffer.add $effort
    outputBuffer.add '\n'
  flushOutput()

main()
