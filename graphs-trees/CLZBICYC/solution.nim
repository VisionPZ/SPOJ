{.push checks: off.}
{.passC: "-O3".}

import algorithm

const firstDigitValue = 48
const inputChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18

proc readAllInput(): string =
  result = ""
  var totalBytes = 0
  while true:
    result.setLen(totalBytes + inputChunkBytes)
    let bytesRead = stdin.readBuffer(addr result[totalBytes], inputChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  result.setLen(totalBytes)

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var parsedValue = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc(scanPos)
  return parsedValue

proc nextGridChar(inputData: string, scanPos: var int): char =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc(scanPos)
  result = inputData[scanPos]
  inc(scanPos)

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let gridSize = nextInt(inputData, scanPos)
  let stride = gridSize + 2
  let paddedTotal = stride * stride
  var startCell = 0
  var friendCount = 0
  var isFriend = newSeq[bool](paddedTotal)
  var friendCells = newSeq[int](gridSize * gridSize)
  for row in 0 ..< gridSize:
    let rowBase = (row + 1) * stride + 1
    for col in 0 ..< gridSize:
      let cell = rowBase + col
      let tile = nextGridChar(inputData, scanPos)
      if tile == 'S':
        startCell = cell
      elif tile == 'F':
        isFriend[cell] = true
        friendCells[friendCount] = cell
        inc(friendCount)
  var paddedAlt = newSeq[int](paddedTotal)
  for cell in 0 ..< paddedTotal:
    paddedAlt[cell] = -1
  let cellCount = gridSize * gridSize
  var allAlts = newSeq[int](cellCount)
  var fillIndex = 0
  for row in 0 ..< gridSize:
    let rowBase = (row + 1) * stride + 1
    for col in 0 ..< gridSize:
      let altValue = nextInt(inputData, scanPos)
      paddedAlt[rowBase + col] = altValue
      allAlts[fillIndex] = altValue
      inc(fillIndex)
  allAlts.sort(cmp[int])
  var uniqueAlts = newSeq[int](cellCount)
  var uniqueCount = 0
  for idx in 0 ..< cellCount:
    let altValue = allAlts[idx]
    if uniqueCount == 0 or uniqueAlts[uniqueCount - 1] != altValue:
      uniqueAlts[uniqueCount] = altValue
      inc(uniqueCount)
  var minRequiredAlt = paddedAlt[startCell]
  var maxRequiredAlt = minRequiredAlt
  for idx in 0 ..< friendCount:
    let altValue = paddedAlt[friendCells[idx]]
    if altValue < minRequiredAlt:
      minRequiredAlt = altValue
    if altValue > maxRequiredAlt:
      maxRequiredAlt = altValue
  var maxLowIdx = 0
  while maxLowIdx < uniqueCount and uniqueAlts[maxLowIdx] < minRequiredAlt:
    inc(maxLowIdx)
  var minHighIdx = maxLowIdx
  while minHighIdx < uniqueCount and uniqueAlts[minHighIdx] < maxRequiredAlt:
    inc(minHighIdx)
  let offsets = [-stride - 1, -stride, -stride + 1, -1, 1, stride - 1, stride, stride + 1]
  var seenStamp = newSeq[int32](paddedTotal)
  var visitQueue = newSeq[int32](paddedTotal)
  var currentStamp: int32 = 0
  var bestDiff = uniqueAlts[uniqueCount - 1] - uniqueAlts[0]
  let minPossibleDiff = maxRequiredAlt - minRequiredAlt
  if friendCount == 0:
    bestDiff = 0
  var lowIdx = 0
  var highIdx = minHighIdx
  while friendCount > 0 and lowIdx <= maxLowIdx and highIdx < uniqueCount:
    let lowAlt = uniqueAlts[lowIdx]
    let highAlt = uniqueAlts[highIdx]
    let spanDiff = highAlt - lowAlt
    if spanDiff >= bestDiff:
      inc(lowIdx)
      continue
    inc(currentStamp)
    var headIndex = 0
    var tailIndex = 1
    var foundFriends = 0
    visitQueue[0] = int32(startCell)
    seenStamp[startCell] = currentStamp
    while headIndex < tailIndex and foundFriends < friendCount:
      let curCell = int(visitQueue[headIndex])
      inc(headIndex)
      for dirIndex in 0 ..< 8:
        let nextCell = curCell + offsets[dirIndex]
        if seenStamp[nextCell] != currentStamp:
          let nextAlt = paddedAlt[nextCell]
          if nextAlt >= lowAlt and nextAlt <= highAlt:
            seenStamp[nextCell] = currentStamp
            if isFriend[nextCell]:
              inc(foundFriends)
              if foundFriends == friendCount:
                break
            visitQueue[tailIndex] = int32(nextCell)
            inc(tailIndex)
    if foundFriends == friendCount:
      bestDiff = spanDiff
      if bestDiff == minPossibleDiff:
        break
      inc(lowIdx)
    else:
      inc(highIdx)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add($bestDiff)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
