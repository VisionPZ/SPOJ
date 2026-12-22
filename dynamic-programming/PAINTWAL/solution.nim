{.push checks: off.}
{.passC: "-O3".}

const
  maxCols = 8
  maxCells = maxCols * 2
  maxStates = 1 shl maxCells
  maxRowStates = 1 shl maxCols
  maxBuckets = maxCells + 4
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  firstLetterValue = 65

var
  lsbTable: array[maxRowStates, int8]
  msbTable: array[maxRowStates, int8]
  popTable: array[maxRowStates, int8]
  distTable: array[maxStates, uint8]
  seenStamp: array[maxStates, uint32]
  currentStamp: uint32 = 0
  bucketHead: array[maxBuckets, int32]
  bucketPrev: array[maxStates, int32]
  bucketNext: array[maxStates, int32]
  bucketIdx: array[maxStates, int8]
  d1Row0: array[maxRowStates, uint8]
  d1Row1: array[maxRowStates, uint8]
  colorsRow0: array[maxRowStates, uint16]
  colorsRow1: array[maxRowStates, uint16]
  row0MoveCnt: array[maxRowStates, uint8]
  row0Moves: array[maxRowStates, array[maxCols, uint8]]
  row1MoveCnt: array[maxRowStates, uint8]
  row1Moves: array[maxRowStates, array[maxCols, uint8]]
  colorMask0: array[maxCells, uint8]
  colorMask1: array[maxCells, uint8]
  colColor0: array[maxCols, int]
  colColor1: array[maxCols, int]
  gridCols: int

proc initBitTables() =
  for mask in 1..<maxRowStates:
    var lowest = 0
    while ((mask shr lowest) and 1) == 0:
      inc lowest
    lsbTable[mask] = int8(lowest)
    var highest = maxCols - 1
    while ((mask shr highest) and 1) == 0:
      dec highest
    msbTable[mask] = int8(highest)
    popTable[mask] = popTable[mask and (mask - 1)] + 1

proc buildRowTables(
  colors: var array[maxCols, int];
  outDist: var array[maxRowStates, uint8];
  outColors: var array[maxRowStates, uint16];
  outMoveCnt: var array[maxRowStates, uint8];
  outMoves: var array[maxRowStates, array[maxCols, uint8]]
) =
  let totalMasks = 1 shl gridCols
  outDist[0] = 0
  outColors[0] = 0
  outMoveCnt[0] = 0
  var runs: array[maxCols, int]
  var dp: array[maxCols, array[maxCols, uint8]]
  for mask in 1..<totalMasks:
    var runCount = 0
    var colorBits: uint16 = 0
    var remaining = mask
    var activeColor = -1
    var activeRun = 0
    while remaining != 0:
      let col = int(lsbTable[remaining])
      let bit = 1 shl col
      remaining = remaining and (remaining - 1)
      let colorVal = colors[col]
      colorBits = colorBits or uint16(1 shl colorVal)
      if colorVal == activeColor:
        activeRun = activeRun or bit
      else:
        if activeRun != 0:
          outMoves[mask][runCount - 1] = uint8(activeRun)
        runs[runCount] = colorVal
        inc runCount
        activeColor = colorVal
        activeRun = bit
    outMoves[mask][runCount - 1] = uint8(activeRun)
    outMoveCnt[mask] = uint8(runCount)
    outColors[mask] = colorBits
    if runCount == 1:
      outDist[mask] = 1
      continue
    for idx in 0..<runCount:
      dp[idx][idx] = 1
    for length in 2..runCount:
      for leftIdx in 0..(runCount - length):
        let rightIdx = leftIdx + length - 1
        var bestVal = dp[leftIdx][rightIdx - 1] + 1
        let rightColor = runs[rightIdx]
        for midIdx in leftIdx..<rightIdx:
          if runs[midIdx] == rightColor:
            var cand = dp[leftIdx][midIdx]
            if midIdx + 1 <= rightIdx - 1:
              cand = cand + dp[midIdx + 1][rightIdx - 1]
            if cand < bestVal:
              bestVal = cand
        dp[leftIdx][rightIdx] = bestVal
    outDist[mask] = dp[0][runCount - 1]

proc tryPeelColor(colorIdx: int; mask0: var int; mask1: var int): bool {.inline.} =
  let c0 = int(colorMask0[colorIdx]) and mask0
  let c1 = int(colorMask1[colorIdx]) and mask1
  let unionMask = c0 or c1
  let leftCol = int(lsbTable[unionMask])
  let rightCol = int(msbTable[unionMask])
  let spanMask = ((1 shl (rightCol - leftCol + 1)) - 1) shl leftCol
  if (c0 != 0 and (spanMask and mask0) != c0) or
     (c1 != 0 and (spanMask and mask1) != c1):
    return false
  mask0 = mask0 xor c0
  mask1 = mask1 xor c1
  result = true

proc reduceState(mask0: var int; mask1: var int): int {.inline.} =
  var peeled = 0
  while true:
    var changed = false
    let present = int(colorsRow0[mask0] or colorsRow1[mask1])
    var lowBits = present and 255
    while lowBits != 0:
      let colorIdx = int(lsbTable[lowBits])
      lowBits = lowBits and (lowBits - 1)
      if tryPeelColor(colorIdx, mask0, mask1):
        inc peeled
        changed = true
    var highBits = present shr 8
    while highBits != 0:
      let colorIdx = int(lsbTable[highBits]) + 8
      highBits = highBits and (highBits - 1)
      if tryPeelColor(colorIdx, mask0, mask1):
        inc peeled
        changed = true
    if not changed:
      break
  result = peeled

proc popcount16(bits: int): int {.inline.} =
  result = int(popTable[bits and 255]) + int(popTable[bits shr 8])

proc computeHeuristic(mask0: int; mask1: int): int {.inline.} =
  let rowColors0 = int(colorsRow0[mask0])
  let rowColors1 = int(colorsRow1[mask1])
  if (rowColors0 and rowColors1) == 0:
    return int(d1Row0[mask0]) + int(d1Row1[mask1])
  let onlyRow0 = popcount16(rowColors0 and (not rowColors1))
  let onlyRow1 = popcount16(rowColors1 and (not rowColors0))
  let bound0 = int(d1Row0[mask0]) + onlyRow1
  let bound1 = int(d1Row1[mask1]) + onlyRow0
  if bound0 >= bound1:
    result = bound0
  else:
    result = bound1

proc unlinkBucket(stateKey: int) {.inline.} =
  let bIdx = int(bucketIdx[stateKey])
  if bIdx < 0:
    return
  let prevKey = int(bucketPrev[stateKey])
  let nextKey = int(bucketNext[stateKey])
  if prevKey != -1:
    bucketNext[prevKey] = int32(nextKey)
  else:
    bucketHead[bIdx] = int32(nextKey)
  if nextKey != -1:
    bucketPrev[nextKey] = int32(prevKey)
  bucketIdx[stateKey] = -1

proc pushBucket(stateKey: int; bIdx: int) {.inline.} =
  let headKey = bucketHead[bIdx]
  bucketPrev[stateKey] = -1
  bucketNext[stateKey] = headKey
  if headKey != -1:
    bucketPrev[headKey] = int32(stateKey)
  bucketHead[bIdx] = int32(stateKey)
  bucketIdx[stateKey] = int8(bIdx)

proc solveCase(rawRow0: string; rawRow1: string): int =
  let rawLen = rawRow0.len
  var keptCols = 0
  var mapChar: array[26, int]
  for i in 0..25:
    mapChar[i] = -1
  var colorCount = 0
  for col in 0..<rawLen:
    let topCode = int(rawRow0[col]) - firstLetterValue
    let botCode = int(rawRow1[col]) - firstLetterValue
    if keptCols > 0 and
       colColor0[keptCols - 1] == mapChar[topCode] and
       colColor1[keptCols - 1] == mapChar[botCode]:
      continue
    if mapChar[topCode] == -1:
      mapChar[topCode] = colorCount
      colorMask0[colorCount] = 0
      colorMask1[colorCount] = 0
      inc colorCount
    if mapChar[botCode] == -1:
      mapChar[botCode] = colorCount
      colorMask0[colorCount] = 0
      colorMask1[colorCount] = 0
      inc colorCount
    let topId = mapChar[topCode]
    let botId = mapChar[botCode]
    let bit = 1 shl keptCols
    colColor0[keptCols] = topId
    colColor1[keptCols] = botId
    colorMask0[topId] = uint8(int(colorMask0[topId]) or bit)
    colorMask1[botId] = uint8(int(colorMask1[botId]) or bit)
    inc keptCols
  if colorCount == 1:
    return 1
  gridCols = keptCols
  let rowFull = (1 shl gridCols) - 1
  buildRowTables(colColor0, d1Row0, colorsRow0, row0MoveCnt, row0Moves)
  buildRowTables(colColor1, d1Row1, colorsRow1, row1MoveCnt, row1Moves)
  var start0 = rowFull
  var start1 = rowFull
  let startCost = reduceState(start0, start1)
  if (colorsRow0[start0] and colorsRow1[start1]) == 0:
    return startCost + int(d1Row0[start0]) + int(d1Row1[start1])
  var bestAnswer = startCost + int(d1Row0[start0]) + int(d1Row1[start1])
  let startF = startCost + computeHeuristic(start0, start1)
  if startF >= bestAnswer:
    return bestAnswer
  inc currentStamp
  if currentStamp == 0:
    currentStamp = 1
    for idx in 0..<maxStates:
      seenStamp[idx] = 0
  for idx in 0..<maxBuckets:
    bucketHead[idx] = -1
  let startKey = start0 or (start1 shl gridCols)
  seenStamp[startKey] = currentStamp
  distTable[startKey] = uint8(startCost)
  bucketIdx[startKey] = -1
  pushBucket(startKey, startF)
  var curF = startF
  var bothM0: array[maxCols, int]
  var bothM1: array[maxCols, int]
  while curF < bestAnswer:
    let stateKey = int(bucketHead[curF])
    if stateKey == -1:
      inc curF
      continue
    let nextHead = bucketNext[stateKey]
    bucketHead[curF] = nextHead
    if nextHead != -1:
      bucketPrev[nextHead] = -1
    bucketIdx[stateKey] = -1
    let gVal = int(distTable[stateKey])
    let mask0 = stateKey and rowFull
    let mask1 = stateKey shr gridCols
    if (colorsRow0[mask0] and colorsRow1[mask1]) == 0:
      let cand = gVal + int(d1Row0[mask0]) + int(d1Row1[mask1])
      if cand < bestAnswer:
        bestAnswer = cand
      continue
    var bothCount = 0
    var bothUnion0 = 0
    var bothUnion1 = 0
    var active = mask0 or mask1
    var runColor = -1
    var runMask = 0
    while active != 0:
      let col = int(lsbTable[active])
      let bit = 1 shl col
      active = active and (active - 1)
      let hasTop = (mask0 and bit) != 0
      let hasBot = (mask1 and bit) != 0
      var nextColor = 0
      if hasTop and hasBot:
        if colColor0[col] != colColor1[col]:
          if runMask != 0:
            let bm0 = runMask and mask0
            let bm1 = runMask and mask1
            if bm0 != 0 and bm1 != 0:
              bothM0[bothCount] = bm0
              bothM1[bothCount] = bm1
              bothUnion0 = bothUnion0 or bm0
              bothUnion1 = bothUnion1 or bm1
              inc bothCount
            runColor = -1
            runMask = 0
          continue
        nextColor = colColor0[col]
      elif hasTop:
        nextColor = colColor0[col]
      else:
        nextColor = colColor1[col]
      if nextColor == runColor:
        runMask = runMask or bit
      else:
        if runMask != 0:
          let bm0 = runMask and mask0
          let bm1 = runMask and mask1
          if bm0 != 0 and bm1 != 0:
            bothM0[bothCount] = bm0
            bothM1[bothCount] = bm1
            bothUnion0 = bothUnion0 or bm0
            bothUnion1 = bothUnion1 or bm1
            inc bothCount
        runColor = nextColor
        runMask = bit
    if runMask != 0:
      let bm0 = runMask and mask0
      let bm1 = runMask and mask1
      if bm0 != 0 and bm1 != 0:
        bothM0[bothCount] = bm0
        bothM1[bothCount] = bm1
        bothUnion0 = bothUnion0 or bm0
        bothUnion1 = bothUnion1 or bm1
        inc bothCount
    template trySuccessor(rawNext0: int; rawNext1: int) =
      block:
        var next0 = rawNext0
        var next1 = rawNext1
        let peeled = reduceState(next0, next1)
        let nextG = gVal + 1 + peeled
        if (colorsRow0[next0] and colorsRow1[next1]) == 0:
          let cand = nextG + int(d1Row0[next0]) + int(d1Row1[next1])
          if cand < bestAnswer:
            bestAnswer = cand
        elif nextG < bestAnswer:
          let nextKey = next0 or (next1 shl gridCols)
          if seenStamp[nextKey] != currentStamp:
            let nextF = nextG + computeHeuristic(next0, next1)
            if nextF < bestAnswer:
              seenStamp[nextKey] = currentStamp
              distTable[nextKey] = uint8(nextG)
              bucketIdx[nextKey] = -1
              pushBucket(nextKey, nextF)
          elif nextG < int(distTable[nextKey]):
            let nextF = nextG + computeHeuristic(next0, next1)
            if nextF < bestAnswer:
              distTable[nextKey] = uint8(nextG)
              unlinkBucket(nextKey)
              pushBucket(nextKey, nextF)
    for idx in 0..<bothCount:
      trySuccessor(mask0 xor bothM0[idx], mask1 xor bothM1[idx])
    let topMoveCount = int(row0MoveCnt[mask0])
    for idx in 0..<topMoveCount:
      let strokeMask = int(row0Moves[mask0][idx])
      var covered = false
      if (strokeMask and bothUnion0) == strokeMask:
        for checkIdx in 0..<bothCount:
          if (strokeMask and bothM0[checkIdx]) == strokeMask:
            covered = true
            break
      if not covered:
        trySuccessor(mask0 xor strokeMask, mask1)
    let botMoveCount = int(row1MoveCnt[mask1])
    for idx in 0..<botMoveCount:
      let strokeMask = int(row1Moves[mask1][idx])
      var covered = false
      if (strokeMask and bothUnion1) == strokeMask:
        for checkIdx in 0..<bothCount:
          if (strokeMask and bothM1[checkIdx]) == strokeMask:
            covered = true
            break
      if not covered:
        trySuccessor(mask0, mask1 xor strokeMask)
  result = bestAnswer

proc readAllInput(): string =
  var line = ""
  result = ""
  while readLine(stdin, line):
    result.add(line)
    result.add('\n')

proc nextInt(inputData: string; scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc readRowLetters(inputData: string; scanPos: var int; length: int; dest: var string) =
  dest.setLen(length)
  let totalLen = inputData.len
  for idx in 0..<length:
    while scanPos < totalLen and inputData[scanPos] <= ' ':
      inc scanPos
    dest[idx] = inputData[scanPos]
    inc scanPos

proc main() =
  initBitTables()
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var outputBuffer = ""
  var row0 = ""
  var row1 = ""
  for caseIdx in 1..testCount:
    let width = nextInt(inputData, scanPos)
    readRowLetters(inputData, scanPos, width, row0)
    readRowLetters(inputData, scanPos, width, row1)
    let answer = solveCase(row0, row1)
    outputBuffer.add("Case #")
    outputBuffer.add($caseIdx)
    outputBuffer.add(": ")
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

main()
