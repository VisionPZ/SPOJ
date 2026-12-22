{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  outputBufferBytes = 1 shl 18
  maxFeatures = 11
  maxObjects = 128
  maxStates = 177147
  digitZeroCode = 48
  digitNineCode = 57
  charZero = '0'
  charOne = '1'
  charNewline = '\n'

var
  pow3: array[maxFeatures + 1, int]
  ceilLog2Table: array[maxObjects + 1, int]
  memo: array[maxStates, uint8]
  seenStamp: array[maxStates, int32]
  currentStamp: int32 = 0
  featLo: array[maxFeatures, uint64]
  featHi: array[maxFeatures, uint64]
  outputBuffer: string
  outputPos: int = 0

proc initTables() =
  pow3[0] = 1
  for index in 1 .. maxFeatures:
    pow3[index] = pow3[index - 1] * 3
  ceilLog2Table[0] = 0
  ceilLog2Table[1] = 0
  var powerValue = 1
  var logValue = 0
  for count in 2 .. maxObjects:
    if powerValue < count:
      powerValue = powerValue shl 1
      inc logValue
    ceilLog2Table[count] = logValue
  outputBuffer = newString(outputBufferBytes)
  outputPos = 0

proc popcount64(value: uint64): int =
  var bits = value
  bits = bits - ((bits shr 1) and 0x5555555555555555'u64)
  bits = (bits and 0x3333333333333333'u64) + ((bits shr 2) and 0x3333333333333333'u64)
  bits = (bits + (bits shr 4)) and 0x0F0F0F0F0F0F0F0F'u64
  result = int((bits * 0x0101010101010101'u64) shr 56)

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

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code >= digitZeroCode and code <= digitNineCode:
      break
    inc scanPos
  if scanPos >= totalLen:
    return -1
  var value = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < digitZeroCode or code > digitNineCode:
      break
    value = value * 10 + (code - digitZeroCode)
    inc scanPos
  result = value

proc nextBitChar(inputData: string, scanPos: var int): char =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    inc scanPos
    if ch == charZero or ch == charOne:
      return ch
  result = charZero

proc flushOutput() =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int) =
  if outputPos + 16 > outputBufferBytes:
    flushOutput()
  if value < 10:
    outputBuffer[outputPos] = chr(digitZeroCode + value)
    inc outputPos
  else:
    var digitBuf: array[12, char]
    var digitCount = 0
    var remaining = value
    while remaining > 0:
      digitBuf[digitCount] = chr(digitZeroCode + (remaining - (remaining div 10) * 10))
      remaining = remaining div 10
      inc digitCount
    for idx in countdown(digitCount - 1, 0):
      outputBuffer[outputPos] = digitBuf[idx]
      inc outputPos
  outputBuffer[outputPos] = charNewline
  inc outputPos

proc solveState(state: int, availMask: int, objLo, objHi: uint64,
                objCount: int, featureCount: int): int =
  if objCount <= 1:
    return 0
  if objCount == 2:
    return 1
  if seenStamp[state] == currentStamp:
    return int(memo[state])

  let lowerBound = ceilLog2Table[objCount]
  var candFeat: array[maxFeatures, int]
  var candMaxCnt: array[maxFeatures, int]
  var candZeroLo: array[maxFeatures, uint64]
  var candZeroHi: array[maxFeatures, uint64]
  var candZeroCnt: array[maxFeatures, int]
  var candOneLo: array[maxFeatures, uint64]
  var candOneHi: array[maxFeatures, uint64]
  var candOneCnt: array[maxFeatures, int]
  var candCount = 0
  var activeMask = 0

  var scanMask = availMask
  while scanMask != 0:
    let lowestBit = scanMask and (-scanMask)
    scanMask = scanMask xor lowestBit
    var featIdx = 0
    var tempBit = lowestBit
    while tempBit > 1:
      tempBit = tempBit shr 1
      inc featIdx
    let oneLo = objLo and featLo[featIdx]
    let oneHi = objHi and featHi[featIdx]
    if (oneLo == 0'u64 and oneHi == 0'u64) or (oneLo == objLo and oneHi == objHi):
      continue
    let zeroLo = objLo xor oneLo
    let zeroHi = objHi xor oneHi
    var duplicateFound = false
    for prevIdx in 0 ..< candCount:
      if (oneLo == candOneLo[prevIdx] and oneHi == candOneHi[prevIdx]) or
         (oneLo == candZeroLo[prevIdx] and oneHi == candZeroHi[prevIdx]):
        duplicateFound = true
        break
    if duplicateFound:
      continue
    let oneCnt = popcount64(oneLo) + popcount64(oneHi)
    let zeroCnt = objCount - oneCnt
    let maxCnt = if oneCnt >= zeroCnt: oneCnt else: zeroCnt
    var insertPos = candCount
    while insertPos > 0 and candMaxCnt[insertPos - 1] > maxCnt:
      candFeat[insertPos] = candFeat[insertPos - 1]
      candMaxCnt[insertPos] = candMaxCnt[insertPos - 1]
      candZeroLo[insertPos] = candZeroLo[insertPos - 1]
      candZeroHi[insertPos] = candZeroHi[insertPos - 1]
      candZeroCnt[insertPos] = candZeroCnt[insertPos - 1]
      candOneLo[insertPos] = candOneLo[insertPos - 1]
      candOneHi[insertPos] = candOneHi[insertPos - 1]
      candOneCnt[insertPos] = candOneCnt[insertPos - 1]
      dec insertPos
    candFeat[insertPos] = featIdx
    candMaxCnt[insertPos] = maxCnt
    candZeroLo[insertPos] = zeroLo
    candZeroHi[insertPos] = zeroHi
    candZeroCnt[insertPos] = zeroCnt
    candOneLo[insertPos] = oneLo
    candOneHi[insertPos] = oneHi
    candOneCnt[insertPos] = oneCnt
    activeMask = activeMask or lowestBit
    inc candCount

  var bestDepth = featureCount + 1
  for idx in 0 ..< candCount:
    if ceilLog2Table[candMaxCnt[idx]] + 1 >= bestDepth:
      break
    let featIdx = candFeat[idx]
    let nextMask = activeMask xor (1 shl featIdx)
    let zeroState = state + pow3[featIdx]
    let oneState = zeroState + pow3[featIdx]
    var worstChild: int
    if candZeroCnt[idx] >= candOneCnt[idx]:
      let firstDepth = solveState(zeroState, nextMask, candZeroLo[idx], candZeroHi[idx],
                                  candZeroCnt[idx], featureCount)
      if firstDepth + 1 >= bestDepth:
        continue
      let secondDepth = solveState(oneState, nextMask, candOneLo[idx], candOneHi[idx],
                                   candOneCnt[idx], featureCount)
      worstChild = if firstDepth >= secondDepth: firstDepth else: secondDepth
    else:
      let firstDepth = solveState(oneState, nextMask, candOneLo[idx], candOneHi[idx],
                                  candOneCnt[idx], featureCount)
      if firstDepth + 1 >= bestDepth:
        continue
      let secondDepth = solveState(zeroState, nextMask, candZeroLo[idx], candZeroHi[idx],
                                   candZeroCnt[idx], featureCount)
      worstChild = if firstDepth >= secondDepth: firstDepth else: secondDepth
    let candidateDepth = 1 + worstChild
    if candidateDepth < bestDepth:
      bestDepth = candidateDepth
      if bestDepth == lowerBound:
        break

  seenStamp[state] = currentStamp
  memo[state] = uint8(bestDepth)
  result = bestDepth

proc solveDataset(rawFeatureCount, objectCount: int,
                  inputData: string, scanPos: var int): int =
  var rawLo: array[maxFeatures, uint64]
  var rawHi: array[maxFeatures, uint64]
  for featIdx in 0 ..< rawFeatureCount:
    rawLo[featIdx] = 0'u64
    rawHi[featIdx] = 0'u64

  for objIdx in 0 ..< objectCount:
    var objBit = 0'u64
    let isHigh = objIdx >= 64
    if isHigh:
      objBit = 1'u64 shl (objIdx - 64)
    else:
      objBit = 1'u64 shl objIdx
    for featIdx in 0 ..< rawFeatureCount:
      let bitChar = nextBitChar(inputData, scanPos)
      if bitChar == charOne:
        if isHigh:
          rawHi[featIdx] = rawHi[featIdx] or objBit
        else:
          rawLo[featIdx] = rawLo[featIdx] or objBit

  if objectCount <= 1:
    return 0
  if objectCount == 2:
    return 1

  var allLo = 0'u64
  var allHi = 0'u64
  if objectCount >= 64:
    allLo = 0xFFFFFFFFFFFFFFFF'u64
    let highCount = objectCount - 64
    if highCount == 64:
      allHi = 0xFFFFFFFFFFFFFFFF'u64
    elif highCount > 0:
      allHi = (1'u64 shl highCount) - 1'u64
  else:
    allLo = (1'u64 shl objectCount) - 1'u64

  var keptCount = 0
  for featIdx in 0 ..< rawFeatureCount:
    let loMask = rawLo[featIdx]
    let hiMask = rawHi[featIdx]
    if (loMask == 0'u64 and hiMask == 0'u64) or (loMask == allLo and hiMask == allHi):
      continue
    let compLo = allLo xor loMask
    let compHi = allHi xor hiMask
    var duplicateFound = false
    for prevIdx in 0 ..< keptCount:
      if (loMask == featLo[prevIdx] and hiMask == featHi[prevIdx]) or
         (compLo == featLo[prevIdx] and compHi == featHi[prevIdx]):
        duplicateFound = true
        break
    if duplicateFound:
      continue
    featLo[keptCount] = loMask
    featHi[keptCount] = hiMask
    inc keptCount

  inc currentStamp
  if currentStamp == 0:
    for idx in 0 ..< maxStates:
      seenStamp[idx] = 0
    currentStamp = 1

  let fullMask = (1 shl keptCount) - 1
  result = solveState(0, fullMask, allLo, allHi, objectCount, keptCount)

proc solveAll() =
  initTables()
  let inputData = readAllInput()
  var scanPos = 0
  while true:
    let featureCount = nextInt(inputData, scanPos)
    if featureCount < 0:
      break
    let objectCount = nextInt(inputData, scanPos)
    if objectCount < 0:
      break
    if featureCount == 0 and objectCount == 0:
      break
    let answer = solveDataset(featureCount, objectCount, inputData, scanPos)
    writeIntLine(answer)
  flushOutput()

solveAll()
