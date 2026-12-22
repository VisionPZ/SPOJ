{.push checks: off.}
{.passC: "-O3".}

const
  maxValue = 10000
  valueRange = maxValue + 1
  maxQueryLen = 5
  maxMasks = 1 shl maxQueryLen
  flushBlockBytes = 1 shl 18
  initialReadBytes = 1 shl 18
  firstDigitValue = 48

proc readAllStdin(): string =
  result = newString(initialReadBytes)
  var totalRead = 0
  while true:
    if totalRead == result.len:
      result.setLen(result.len * 2)
    let gotBytes = readBuffer(stdin, addr result[totalRead], result.len - totalRead)
    if gotBytes <= 0:
      break
    totalRead += gotBytes
  result.setLen(totalRead)

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLen = inputData.len
  while scanPos < inputLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  parsedValue

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc findNextPos(positions: seq[int32], loIdx: int, hiIdx: int, afterPos: int32, mainLen: int32): int32 =
  if loIdx >= hiIdx or positions[hiIdx - 1] <= afterPos:
    return mainLen
  var leftIdx = loIdx
  var rightIdx = hiIdx - 1
  while leftIdx < rightIdx:
    let midIdx = (leftIdx + rightIdx) shr 1
    if positions[midIdx] > afterPos:
      rightIdx = midIdx
    else:
      leftIdx = midIdx + 1
  positions[leftIdx]

proc solve() =
  let inputData = readAllStdin()
  var scanPos = 0
  let mainLen = nextInt(inputData, scanPos)
  let mainLen32 = int32(mainLen)

  var mainValues = newSeq[int32](mainLen)
  var countPerValue: array[valueRange, int32]
  for idx in 0 ..< mainLen:
    let elemVal = int32(nextInt(inputData, scanPos))
    mainValues[idx] = elemVal
    inc countPerValue[elemVal]

  var startOffset: array[valueRange + 1, int32]
  var writeCursor: array[valueRange, int32]
  var runningOffset: int32 = 0
  for valueIdx in 0 .. maxValue:
    startOffset[valueIdx] = runningOffset
    writeCursor[valueIdx] = runningOffset
    runningOffset += countPerValue[valueIdx]
  startOffset[valueRange] = runningOffset

  var positions = newSeq[int32](mainLen)
  for idx in 0 ..< mainLen:
    let elemVal = mainValues[idx]
    let slotIdx = writeCursor[elemVal]
    positions[slotIdx] = int32(idx)
    writeCursor[elemVal] = slotIdx + 1

  var highBitIndex: array[maxMasks, int8]
  var bitCount: array[maxMasks, int8]
  for mask in 1 ..< maxMasks:
    let prevMask = mask shr 1
    if prevMask == 0:
      highBitIndex[mask] = 0
    else:
      highBitIndex[mask] = highBitIndex[prevMask] + 1
    bitCount[mask] = bitCount[mask and (mask - 1)] + 1

  let queryCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  var queryValues: array[maxQueryLen, int32]
  var endPos: array[maxMasks, int32]
  var bestSeq: array[maxQueryLen, int32]
  var candSeq: array[maxQueryLen, int32]

  for queryIdx in 0 ..< queryCount:
    let queryLen = nextInt(inputData, scanPos)
    for elemIdx in 0 ..< queryLen:
      queryValues[elemIdx] = int32(nextInt(inputData, scanPos))

    let maskLimit = 1 shl queryLen
    endPos[0] = -1'i32
    var bestLen = 0

    for mask in 1 ..< maskLimit:
      let lastIdx = int(highBitIndex[mask])
      let prevMask = mask xor (1 shl lastIdx)
      let prevPos = endPos[prevMask]
      var nextPos = mainLen32
      if prevPos < mainLen32:
        let targetVal = int(queryValues[lastIdx])
        nextPos = findNextPos(
          positions,
          int(startOffset[targetVal]),
          int(startOffset[targetVal + 1]),
          prevPos,
          mainLen32
        )
      endPos[mask] = nextPos
      if nextPos < mainLen32:
        let subLen = int(bitCount[mask])
        if subLen >= bestLen:
          var candLen = 0
          for bitIdx in 0 ..< queryLen:
            if (mask and (1 shl bitIdx)) != 0:
              candSeq[candLen] = queryValues[bitIdx]
              inc candLen
          var isBetter = subLen > bestLen
          if not isBetter:
            for posIdx in 0 ..< subLen:
              if candSeq[posIdx] != bestSeq[posIdx]:
                isBetter = candSeq[posIdx] < bestSeq[posIdx]
                break
          if isBetter:
            bestLen = subLen
            for posIdx in 0 ..< subLen:
              bestSeq[posIdx] = candSeq[posIdx]

    outputBuffer.add $bestLen
    for posIdx in 0 ..< bestLen:
      outputBuffer.add ' '
      outputBuffer.add $bestSeq[posIdx]
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      flushOutput(outputBuffer)

  flushOutput(outputBuffer)

solve()
