{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  maxItems = 15
  maxMasks = 1 shl maxItems
  rowStride = 16
  rowShift = 4
  impossibleCost = high(int64) div 4
  digitZeroCode = 48
  digitNineCode = 57
  minusCode = 45
  plusCode = 43
  newlineChar = '\n'
  deBruijnMult = 0x077CB531'u32
  deBruijnShift = 27
  deBruijnTable: array[32, int] = [
    0, 1, 28, 2, 29, 14, 24, 3,
    30, 22, 20, 15, 25, 17, 4, 8,
    31, 27, 13, 23, 21, 19, 16, 7,
    26, 12, 18, 6, 11, 5, 10, 9
  ]

proc lowBitIndex(singleBit: int): int {.inline.} =
  result = deBruijnTable[int((uint32(singleBit) * deBruijnMult) shr deBruijnShift)]

proc readInputBytes(): string =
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

proc nextSignedInt(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if (code >= digitZeroCode and code <= digitNineCode) or code == minusCode or code == plusCode:
      break
    inc scanPos
  var negative = false
  if scanPos < totalLen:
    let signCode = ord(inputData[scanPos])
    if signCode == minusCode:
      negative = true
      inc scanPos
    elif signCode == plusCode:
      inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < digitZeroCode or code > digitNineCode:
      break
    value = value * 10 + int64(code - digitZeroCode)
    inc scanPos
  if negative:
    result = -value
  else:
    result = value

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendIntLine(outputBuffer: var string, value: int64) =
  var digits: array[24, char]
  var remaining = value
  var digitCount = 0
  if remaining < 0:
    outputBuffer.add('-')
    remaining = -remaining
  if remaining == 0:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0:
      digits[digitCount] = chr(digitZeroCode + int(remaining mod 10))
      remaining = remaining div 10
      inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuffer.add(digits[digitCount])
  outputBuffer.add(newlineChar)
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer(outputBuffer)

proc solveCase(itemCount: int, values: var array[maxItems, int64],
               costs: var array[maxItems, int64],
               diffTable: var array[maxItems * rowStride, int64],
               dpTable: var seq[int64], popcounts: seq[int]): int64 =
  if itemCount <= 1:
    return 0
  for firstIdx in 0 ..< itemCount:
    let firstVal = values[firstIdx]
    let diffOffset = firstIdx shl rowShift
    for secondIdx in 0 ..< itemCount:
      let gap = firstVal - values[secondIdx]
      if gap < 0:
        diffTable[diffOffset + secondIdx] = -gap
      else:
        diffTable[diffOffset + secondIdx] = gap
  let totalMasks = 1 shl itemCount
  for itemIdx in 0 ..< itemCount:
    dpTable[((1 shl itemIdx) shl rowShift) or itemIdx] = 0
  for currentMask in 1 ..< totalMasks:
    if (currentMask and (currentMask - 1)) == 0:
      continue
    let placedCount = popcounts[currentMask]
    let positionCost = costs[placedCount - 1]
    let currentRowOffset = currentMask shl rowShift
    var remainingNext = currentMask
    while remainingNext != 0:
      let nextBit = remainingNext and -remainingNext
      remainingNext = remainingNext xor nextBit
      let nextIdx = lowBitIndex(nextBit)
      let prevMask = currentMask xor nextBit
      let prevRowOffset = prevMask shl rowShift
      let diffRowOffset = nextIdx shl rowShift
      var bestCost = impossibleCost
      var remainingPrev = prevMask
      while remainingPrev != 0:
        let prevBit = remainingPrev and -remainingPrev
        remainingPrev = remainingPrev xor prevBit
        let prevIdx = lowBitIndex(prevBit)
        let candidate = dpTable[prevRowOffset + prevIdx] +
            diffTable[diffRowOffset + prevIdx] * positionCost
        if candidate < bestCost:
          bestCost = candidate
      dpTable[currentRowOffset + nextIdx] = bestCost
  let fullMask = totalMasks - 1
  let finalRowOffset = fullMask shl rowShift
  var answer = impossibleCost
  for lastIdx in 0 ..< itemCount:
    let candidate = dpTable[finalRowOffset + lastIdx]
    if candidate < answer:
      answer = candidate
  result = answer

proc main() =
  let inputData = readInputBytes()
  var scanPos = 0
  let caseCount = int(nextSignedInt(inputData, scanPos))
  var popcounts = newSeq[int](maxMasks)
  for mask in 1 ..< maxMasks:
    popcounts[mask] = popcounts[mask and (mask - 1)] + 1
  var dpTable = newSeq[int64](maxMasks * rowStride)
  var values: array[maxItems, int64]
  var costs: array[maxItems, int64]
  var diffTable: array[maxItems * rowStride, int64]
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for caseIdx in 0 ..< caseCount:
    let itemCount = int(nextSignedInt(inputData, scanPos))
    for itemIdx in 0 ..< itemCount:
      values[itemIdx] = nextSignedInt(inputData, scanPos)
    for itemIdx in 0 ..< itemCount:
      costs[itemIdx] = nextSignedInt(inputData, scanPos)
    let answer = solveCase(itemCount, values, costs, diffTable, dpTable, popcounts)
    appendIntLine(outputBuffer, answer)
  flushBuffer(outputBuffer)

main()
