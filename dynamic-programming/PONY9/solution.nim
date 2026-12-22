{.push checks: off, stackTrace: off, lineTrace: off.}
{.passC: "-O3".}

const
  maxReactivity = 100
  tableStride = maxReactivity + 4
  tableCells = tableStride * tableStride
  maxColors = 10
  maxGemsPerColor = 10
  maxColorLimit = 3
  slotCount = 10
  minInt16 = -32768
  maxInt16 = 32767
  negInf32 = -1_000_000_000'i32
  inputBufferBytes = 1 shl 18
  outputBufferBytes = 1 shl 18
  flushSafetyMargin = 32
  firstDigitCode = 48
  slotTable: array[maxColorLimit + 1, array[maxColorLimit + 1, int]] = [
    [0, 1, 2, 3],
    [0, 4, 5, 6],
    [0, 0, 7, 8],
    [0, 0, 0, 9]
  ]

type
  Crystal = object
    reactivity: int
    fashion: int32

  ColorGroup = object
    bagLimit: int
    gemCount: int
    maxBagReact: int
    gems: array[maxGemsPerColor, Crystal]

  BoundTable = array[maxGemsPerColor + 1, array[maxColorLimit + 1, int]]

var
  inputBuffer: array[inputBufferBytes, char]
  inputPos: int
  inputLength: int
  outputBuffer: array[outputBufferBytes, char]
  outputLength: int
  colorGroups: array[maxColors, ColorGroup]
  zeroGrid16: array[slotCount, array[tableCells, int16]]
  oneGrid16: array[slotCount, array[tableCells, int16]]
  zeroGrid32: array[slotCount, array[tableCells, int32]]
  oneGrid32: array[slotCount, array[tableCells, int32]]
  singleBag: array[maxReactivity + 1, int32]
  singleBagNext: array[maxColorLimit + 1, array[maxReactivity + 1, int32]]

proc refillInput(): bool =
  inputPos = 0
  inputLength = readBuffer(stdin, addr inputBuffer[0], inputBufferBytes)
  result = inputLength > 0

proc nextInputByte(ch: var char): bool =
  if inputPos >= inputLength:
    if not refillInput():
      return false
  ch = inputBuffer[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextInputByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextInputByte(ch):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputLength > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputLength)
    outputLength = 0

proc writeAnswerLine(answer: int32) =
  if outputLength + flushSafetyMargin > outputBufferBytes:
    flushOutput()
  if answer == 0'i32:
    outputBuffer[outputLength] = '0'
    inc outputLength
    outputBuffer[outputLength] = '\n'
    inc outputLength
    return
  var reverseDigits: array[16, char]
  var digitCount = 0
  var remaining = answer
  while remaining > 0'i32:
    let quotient = remaining div 10'i32
    reverseDigits[digitCount] = char(firstDigitCode + int(remaining - quotient * 10'i32))
    inc digitCount
    remaining = quotient
  while digitCount > 0:
    dec digitCount
    outputBuffer[outputLength] = reverseDigits[digitCount]
    inc outputLength
  outputBuffer[outputLength] = '\n'
  inc outputLength

proc computeGcd(firstVal, secondVal: int): int =
  var leftVal = firstVal
  var rightVal = secondVal
  while rightVal != 0:
    let remainder = leftVal mod rightVal
    leftVal = rightVal
    rightVal = remainder
  result = leftVal

proc computeSingleBagBound(bagCap, activeColors: int): int32 =
  for react in 0 .. bagCap:
    singleBag[react] = 0'i32
  for colorIdx in 0 ..< activeColors:
    let group = addr colorGroups[colorIdx]
    let bagLimit = group.bagLimit
    let gemCount = group.gemCount
    for used in 0 .. bagLimit:
      for react in 0 .. bagCap:
        singleBagNext[used][react] = if used == 0: singleBag[react] else: negInf32
    for gemIdx in 0 ..< gemCount:
      let weight = group.gems[gemIdx].reactivity
      let gain = group.gems[gemIdx].fashion
      for used in countdown(bagLimit, 1):
        for react in weight .. bagCap:
          singleBagNext[used][react] = max(singleBagNext[used][react], singleBagNext[used - 1][react - weight] + gain)
    for used in 1 .. bagLimit:
      for react in 0 .. bagCap:
        singleBag[react] = max(singleBag[react], singleBagNext[used][react])
  result = singleBag[bagCap]

proc clearRect[T](grid: var array[tableCells, T]; maxFirst, maxSecond, stride: int; emptyVal: T) {.inline.} =
  var rowOffset = 0
  for firstReact in 0 .. maxFirst:
    for secondReact in 0 .. maxSecond:
      grid[rowOffset + secondReact] = emptyVal
    rowOffset += stride

proc applyShift[T](dst, src: var array[tableCells, T]; srcDelta: int; gain: T;
                   minFirst, maxFirst, minSecond, maxSecond, stride: int) {.inline.} =
  var dstRow = minFirst * stride
  var srcRow = dstRow - srcDelta
  for firstReact in minFirst .. maxFirst:
    for secondReact in minSecond .. maxSecond:
      dst[dstRow + secondReact] = max(dst[dstRow + secondReact], src[srcRow + secondReact] + gain)
    dstRow += stride
    srcRow += stride

proc symmetrizeDiag[T](grid: var array[tableCells, T]; maxReact, stride: int) {.inline.} =
  for firstReact in 0 .. maxReact:
    let rowBase = firstReact * stride
    for secondReact in (firstReact + 1) .. maxReact:
      let mirrorPos = secondReact * stride + firstReact
      let best = max(grid[rowBase + secondReact], grid[mirrorPos])
      grid[rowBase + secondReact] = best
      grid[mirrorPos] = best

proc mirrorUpper[T](grid: var array[tableCells, T]; maxReact, stride: int) {.inline.} =
  for firstReact in 0 .. maxReact:
    let rowBase = firstReact * stride
    for secondReact in (firstReact + 1) .. maxReact:
      grid[secondReact * stride + firstReact] = grid[rowBase + secondReact]

proc updateRegularLayer[T](grid: var array[slotCount, array[tableCells, T]];
                           firstCnt, secondCnt, gemIdx, weight, weightStride, bagCap, stride: int;
                           gain: T; minSumAt, maxReactAt: var BoundTable) {.inline.} =
  if minSumAt[gemIdx + 1][firstCnt] > bagCap or minSumAt[gemIdx + 1][secondCnt] > bagCap:
    return
  let slot = slotTable[firstCnt][secondCnt]
  if firstCnt == secondCnt:
    if minSumAt[gemIdx][firstCnt - 1] <= bagCap and minSumAt[gemIdx][firstCnt] <= bagCap:
      let srcSlot = slotTable[firstCnt - 1][firstCnt]
      let startFirst = minSumAt[gemIdx][firstCnt - 1] + weight
      let endFirst = maxReactAt[gemIdx + 1][firstCnt]
      let startSecond = minSumAt[gemIdx][firstCnt]
      let endSecond = maxReactAt[gemIdx][firstCnt]
      if startFirst <= endFirst and startSecond <= endSecond:
        applyShift(grid[slot], grid[srcSlot], weightStride, gain, startFirst, endFirst, startSecond, endSecond, stride)
      symmetrizeDiag(grid[slot], endFirst, stride)
    return
  if firstCnt > 0 and firstCnt - 1 + secondCnt <= gemIdx:
    let srcSlot = slotTable[firstCnt - 1][secondCnt]
    let startFirst = minSumAt[gemIdx][firstCnt - 1] + weight
    let endFirst = maxReactAt[gemIdx + 1][firstCnt]
    let startSecond = minSumAt[gemIdx][secondCnt]
    let endSecond = maxReactAt[gemIdx][secondCnt]
    if startFirst <= endFirst and startSecond <= endSecond:
      applyShift(grid[slot], grid[srcSlot], weightStride, gain, startFirst, endFirst, startSecond, endSecond, stride)
  if secondCnt > 0 and firstCnt + secondCnt - 1 <= gemIdx:
    let srcSlot = slotTable[firstCnt][secondCnt - 1]
    let startFirst = minSumAt[gemIdx][firstCnt]
    let endFirst = maxReactAt[gemIdx][firstCnt]
    let startSecond = minSumAt[gemIdx][secondCnt - 1] + weight
    let endSecond = maxReactAt[gemIdx + 1][secondCnt]
    if startFirst <= endFirst and startSecond <= endSecond:
      applyShift(grid[slot], grid[srcSlot], weight, gain, startFirst, endFirst, startSecond, endSecond, stride)

proc mergeColorGrid[T](grid: var array[slotCount, array[tableCells, T]];
                       bagLimit, gemCount, prevCap, newCap, stride: int;
                       baseVal, emptyVal: T; maxReactAt: var BoundTable) {.inline.} =
  for firstReact in 0 .. newCap:
    let rowBase = firstReact * stride
    for secondReact in firstReact .. newCap:
      var best = if firstReact > prevCap or secondReact > prevCap: emptyVal else: grid[0][rowBase + secondReact]
      for firstCnt in 0 .. bagLimit:
        for secondCnt in firstCnt .. bagLimit:
          if firstCnt == 0 and secondCnt == 0:
            continue
          let slot = slotTable[firstCnt][secondCnt]
          let maxFirst = maxReactAt[gemCount][firstCnt]
          let maxSecond = maxReactAt[gemCount][secondCnt]
          if firstReact <= maxFirst and secondReact <= maxSecond:
            best = max(best, grid[slot][rowBase + secondReact])
          if firstCnt < secondCnt and secondReact <= maxFirst and firstReact <= maxSecond:
            best = max(best, grid[slot][secondReact * stride + firstReact])
      grid[0][rowBase + secondReact] = if best < baseVal: emptyVal else: best
  mirrorUpper(grid[0], newCap, stride)

proc solveWithType[T](zeroGrid, oneGrid: var array[slotCount, array[tableCells, T]];
                      bagCap, activeColors: int; alwaysSpecial: int32;
                      baseVal, emptyVal: T): int32 =
  let stride = bagCap + 1
  var prevCap = 0
  var specialActive = false
  zeroGrid[0][0] = baseVal

  for colorIdx in 0 ..< activeColors:
    let group = addr colorGroups[colorIdx]
    let bagLimit = group.bagLimit
    let gemCount = group.gemCount
    var maxSumAt: BoundTable
    var minSumAt: BoundTable
    var maxReactAt: BoundTable
    for taken in 0 .. gemCount:
      for countLimit in 0 .. bagLimit:
        maxSumAt[taken][countLimit] = 0
        minSumAt[taken][countLimit] = 0
    for taken in 1 .. gemCount:
      for countLimit in 1 .. bagLimit:
        if countLimit <= taken:
          var highSum = 0
          var lowSum = 0
          for offset in 0 ..< countLimit:
            highSum += group.gems[taken - 1 - offset].reactivity
            lowSum += group.gems[offset].reactivity
          maxSumAt[taken][countLimit] = min(highSum, bagCap)
          minSumAt[taken][countLimit] = if lowSum <= bagCap: lowSum else: bagCap + 1
        else:
          maxSumAt[taken][countLimit] = maxSumAt[taken][taken]
          minSumAt[taken][countLimit] = bagCap + 1

    let newCap = min(prevCap + group.maxBagReact, bagCap)
    for taken in 0 .. gemCount:
      for countLimit in 0 .. bagLimit:
        maxReactAt[taken][countLimit] = min(prevCap + maxSumAt[taken][countLimit], bagCap)

    for firstCnt in 0 .. bagLimit:
      for secondCnt in firstCnt .. bagLimit:
        if firstCnt == 0 and secondCnt == 0:
          continue
        let slot = slotTable[firstCnt][secondCnt]
        clearRect(zeroGrid[slot], maxReactAt[gemCount][firstCnt], maxReactAt[gemCount][secondCnt], stride, emptyVal)
        if specialActive:
          clearRect(oneGrid[slot], maxReactAt[gemCount][firstCnt], maxReactAt[gemCount][secondCnt], stride, emptyVal)

    for gemIdx in 0 ..< gemCount:
      let weight = group.gems[gemIdx].reactivity
      let weightStride = weight * stride
      let gain = T(group.gems[gemIdx].fashion)
      let canUseSpecial = group.gems[gemIdx].fashion > alwaysSpecial

      if not specialActive and canUseSpecial:
        specialActive = true
        for firstCnt in 0 .. bagLimit:
          for secondCnt in firstCnt .. bagLimit:
            let slot = slotTable[firstCnt][secondCnt]
            clearRect(oneGrid[slot], maxReactAt[gemCount][firstCnt], maxReactAt[gemCount][secondCnt], stride, emptyVal)
            if firstCnt + secondCnt <= gemIdx:
              let minFirst = minSumAt[gemIdx][firstCnt]
              let minSecond = minSumAt[gemIdx][secondCnt]
              let maxFirst = maxReactAt[gemIdx][firstCnt]
              let maxSecond = maxReactAt[gemIdx][secondCnt]
              if minFirst <= maxFirst and minSecond <= maxSecond:
                applyShift(oneGrid[slot], zeroGrid[slot], 0, gain, minFirst, maxFirst, minSecond, maxSecond, stride)
      elif specialActive:
        for firstCnt in countdown(bagLimit, 0):
          for secondCnt in countdown(bagLimit, firstCnt):
            if firstCnt + secondCnt > gemIdx + 1:
              continue
            if firstCnt > 0 or secondCnt > 0:
              updateRegularLayer(oneGrid, firstCnt, secondCnt, gemIdx, weight, weightStride, bagCap, stride, gain, minSumAt, maxReactAt)
            if canUseSpecial and firstCnt + secondCnt <= gemIdx:
              let slot = slotTable[firstCnt][secondCnt]
              let minFirst = minSumAt[gemIdx][firstCnt]
              let minSecond = minSumAt[gemIdx][secondCnt]
              let maxFirst = maxReactAt[gemIdx][firstCnt]
              let maxSecond = maxReactAt[gemIdx][secondCnt]
              if minFirst <= maxFirst and minSecond <= maxSecond:
                applyShift(oneGrid[slot], zeroGrid[slot], 0, gain, minFirst, maxFirst, minSecond, maxSecond, stride)

      for firstCnt in countdown(bagLimit, 0):
        for secondCnt in countdown(bagLimit, firstCnt):
          if firstCnt + secondCnt > gemIdx + 1 or (firstCnt == 0 and secondCnt == 0):
            continue
          updateRegularLayer(zeroGrid, firstCnt, secondCnt, gemIdx, weight, weightStride, bagCap, stride, gain, minSumAt, maxReactAt)

    mergeColorGrid(zeroGrid, bagLimit, gemCount, prevCap, newCap, stride, baseVal, emptyVal, maxReactAt)
    if specialActive:
      mergeColorGrid(oneGrid, bagLimit, gemCount, prevCap, newCap, stride, baseVal, emptyVal, maxReactAt)
    prevCap = newCap

  var answer = alwaysSpecial
  for firstReact in 0 .. prevCap:
    let rowBase = firstReact * stride
    for secondReact in firstReact .. prevCap:
      let zeroVal = zeroGrid[0][rowBase + secondReact]
      if zeroVal >= baseVal:
        answer = max(answer, (int32(zeroVal) - int32(baseVal)) + alwaysSpecial)
      if specialActive:
        let oneVal = oneGrid[0][rowBase + secondReact]
        if oneVal >= baseVal:
          answer = max(answer, int32(oneVal) - int32(baseVal))
  result = answer

proc solveCase(): int32 =
  var bagCap = 0
  var colorCount = 0
  discard readNextInt(bagCap)
  discard readNextInt(colorCount)

  var alwaysSpecial = 0'i32
  var activeColors = 0
  var reactGcd = 0
  var maxEligibleFashion = 0'i32
  var maxColorAdd = 0

  for colorIdx in 0 ..< colorCount:
    var bagLimit = 0
    var gemCount = 0
    discard readNextInt(bagLimit)
    discard readNextInt(gemCount)
    var keptCount = 0
    for gemIdx in 0 ..< gemCount:
      var reactivity = 0
      var fashion = 0
      discard readNextInt(reactivity)
      discard readNextInt(fashion)
      let fashion32 = int32(fashion)
      if bagLimit == 0 or reactivity > bagCap:
        alwaysSpecial = max(alwaysSpecial, fashion32)
      else:
        colorGroups[activeColors].gems[keptCount] = Crystal(reactivity: reactivity, fashion: fashion32)
        inc keptCount
    if keptCount > 0:
      var group = addr colorGroups[activeColors]
      for idx in 1 ..< keptCount:
        let key = group.gems[idx]
        var pos = idx - 1
        while pos >= 0 and (group.gems[pos].reactivity > key.reactivity or
            (group.gems[pos].reactivity == key.reactivity and group.gems[pos].fashion < key.fashion)):
          group.gems[pos + 1] = group.gems[pos]
          dec pos
        group.gems[pos + 1] = key
      let maxKeepSpecial = bagLimit * 2 + 1
      var prunedCount = 0
      for idx in 0 ..< keptCount:
        var domCount = 0
        let curReact = group.gems[idx].reactivity
        let curFashion = group.gems[idx].fashion
        for prior in 0 ..< idx:
          if group.gems[prior].fashion >= curFashion:
            inc domCount
        let domCap = if curFashion > alwaysSpecial: maxKeepSpecial else: bagLimit * 2
        if domCount < domCap:
          group.gems[prunedCount] = group.gems[idx]
          maxEligibleFashion = max(maxEligibleFashion, curFashion)
          reactGcd = if reactGcd == 0: curReact else: computeGcd(reactGcd, curReact)
          inc prunedCount
      group.bagLimit = bagLimit
      group.gemCount = prunedCount
      var topValues: array[maxGemsPerColor, int32]
      for idx in 0 ..< prunedCount:
        let val = group.gems[idx].fashion
        var pos = idx
        while pos > 0 and topValues[pos - 1] < val:
          topValues[pos] = topValues[pos - 1]
          dec pos
        topValues[pos] = val
      let addTake = min(maxKeepSpecial, prunedCount)
      var colorAdd = 0
      for idx in 0 ..< addTake:
        colorAdd += int(topValues[idx])
      maxColorAdd = max(maxColorAdd, colorAdd)
      inc activeColors

  if activeColors == 0:
    return alwaysSpecial

  if reactGcd > 1:
    bagCap = bagCap div reactGcd
    for colorIdx in 0 ..< activeColors:
      var group = addr colorGroups[colorIdx]
      for gemIdx in 0 ..< group.gemCount:
        group.gems[gemIdx].reactivity = group.gems[gemIdx].reactivity div reactGcd

  for colorIdx in 0 ..< activeColors:
    var group = addr colorGroups[colorIdx]
    let takeMax = min(group.bagLimit, group.gemCount)
    var maxSum = 0
    for idx in 0 ..< takeMax:
      maxSum += group.gems[group.gemCount - 1 - idx].reactivity
    group.maxBagReact = min(maxSum, bagCap)

  for idx in 1 ..< activeColors:
    let key = colorGroups[idx]
    var pos = idx - 1
    while pos >= 0 and colorGroups[pos].maxBagReact > key.maxBagReact:
      colorGroups[pos + 1] = colorGroups[pos]
      dec pos
    colorGroups[pos + 1] = key

  let oneBagBound = computeSingleBagBound(bagCap, activeColors)
  let upperBound = int(oneBagBound) * 2 + int(maxEligibleFashion)
  let biasInt = minInt16 + maxColorAdd + 1
  if biasInt < maxInt16 and upperBound <= maxInt16 - biasInt:
    return solveWithType(zeroGrid16, oneGrid16, bagCap, activeColors, alwaysSpecial, int16(biasInt), int16(minInt16))
  return solveWithType(zeroGrid32, oneGrid32, bagCap, activeColors, alwaysSpecial, 0'i32, negInf32)

proc main() =
  var caseCount = 0
  if not readNextInt(caseCount):
    return
  for caseIdx in 1 .. caseCount:
    writeAnswerLine(solveCase())
  flushOutput()

main()
