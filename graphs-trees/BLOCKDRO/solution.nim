{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  emptyKey = 0xFFFFFFFF'u32
  infiniteDist = 1000000
  initialBucketCap = 64
  maxHalfSteps = 19
  hashMulFirst = 0x9e3779b1'u32
  hashMulSecond = 0x85ebca6b'u32
  lowWordMask = 0xFFFFFFFF'u64
  rowDeltas = [-2, -1, 1, 2, 0, 0, 0, 0]
  colDeltas = [0, 0, 0, 0, -2, -1, 1, 2]

type
  CountPair = object
    highPart: uint64
    lowPart: uint64

  StateEntry = object
    packedKey: uint32
    pathCount: uint64

  BucketMap = object
    slots: seq[StateEntry]
    activeSlots: seq[int32]
    slotMask: uint32
    entryCount: int

proc initBucketMap(capacity: int): BucketMap =
  result.slots = newSeq[StateEntry](capacity)
  for slotIndex in 0 ..< capacity:
    result.slots[slotIndex].packedKey = emptyKey
  result.activeSlots = newSeqOfCap[int32](capacity)
  result.slotMask = uint32(capacity - 1)
  result.entryCount = 0

proc mixStateKey(stateKey: uint32): uint32 {.inline.} =
  var mixed = stateKey * hashMulFirst
  mixed = mixed xor (mixed shr 15)
  mixed * hashMulSecond

proc clearBucketMap(bucket: var BucketMap) {.inline.} =
  for slotIndex in bucket.activeSlots:
    bucket.slots[int(slotIndex)].packedKey = emptyKey
  bucket.activeSlots.setLen(0)
  bucket.entryCount = 0

proc expandBucketMap(bucket: var BucketMap) =
  let nextCap = bucket.slots.len * 2
  var nextSlots = newSeq[StateEntry](nextCap)
  for slotIndex in 0 ..< nextCap:
    nextSlots[slotIndex].packedKey = emptyKey
  var nextActive = newSeqOfCap[int32](bucket.entryCount * 2 + 16)
  let nextMask = uint32(nextCap - 1)
  for slotIndex in bucket.activeSlots:
    let entry = bucket.slots[int(slotIndex)]
    var probe = mixStateKey(entry.packedKey) and nextMask
    while nextSlots[int(probe)].packedKey != emptyKey:
      probe = (probe + 1'u32) and nextMask
    nextSlots[int(probe)] = entry
    nextActive.add(int32(probe))
  bucket.slots = move(nextSlots)
  bucket.activeSlots = move(nextActive)
  bucket.slotMask = nextMask

proc addStateCount(bucket: var BucketMap; stateKey: uint32; deltaCount: uint64) {.inline.} =
  if bucket.entryCount * 10 >= bucket.slots.len * 7:
    expandBucketMap(bucket)
  var probe = mixStateKey(stateKey) and bucket.slotMask
  while true:
    let existingKey = bucket.slots[int(probe)].packedKey
    if existingKey == stateKey:
      bucket.slots[int(probe)].pathCount += deltaCount
      return
    if existingKey == emptyKey:
      bucket.slots[int(probe)].packedKey = stateKey
      bucket.slots[int(probe)].pathCount = deltaCount
      bucket.activeSlots.add(int32(probe))
      inc bucket.entryCount
      return
    probe = (probe + 1'u32) and bucket.slotMask

proc findStateCount(bucket: BucketMap; stateKey: uint32): uint64 {.inline.} =
  var probe = mixStateKey(stateKey) and bucket.slotMask
  while true:
    let existingKey = bucket.slots[int(probe)].packedKey
    if existingKey == stateKey:
      return bucket.slots[int(probe)].pathCount
    if existingKey == emptyKey:
      return 0'u64
    probe = (probe + 1'u32) and bucket.slotMask

proc addProductCount(total: var CountPair; leftCount, rightCount: uint64) {.inline.} =
  let leftLow = leftCount and lowWordMask
  let leftHigh = leftCount shr 32
  let rightLow = rightCount and lowWordMask
  let rightHigh = rightCount shr 32
  let partZero = leftLow * rightLow
  let partOne = leftLow * rightHigh
  let partTwo = leftHigh * rightLow
  let partThree = leftHigh * rightHigh
  let middleSum = (partZero shr 32) + (partOne and lowWordMask) + (partTwo and lowWordMask)
  let prodLow = (partZero and lowWordMask) or (middleSum shl 32)
  let prodHigh = partThree + (partOne shr 32) + (partTwo shr 32) + (middleSum shr 32)
  let updatedLow = total.lowPart + prodLow
  let carry = if updatedLow < prodLow: 1'u64 else: 0'u64
  total.lowPart = updatedLow
  total.highPart = total.highPart + prodHigh + carry

proc countBitsNeeded(limitValue: int): int =
  result = 0
  var remaining = limitValue
  while remaining > 0:
    inc result
    remaining = remaining shr 1

proc computeDistances(startCell, cellCount: int; adjacency: seq[seq[int]]): seq[int] =
  result = newSeq[int](cellCount)
  for cellIndex in 0 ..< cellCount:
    result[cellIndex] = infiniteDist
  var bfsQueue = newSeq[int](cellCount)
  var headIndex = 0
  var tailIndex = 0
  result[startCell] = 0
  bfsQueue[tailIndex] = startCell
  inc tailIndex
  while headIndex < tailIndex:
    let currentCell = bfsQueue[headIndex]
    inc headIndex
    let nextDistance = result[currentCell] + 1
    for neighborCell in adjacency[currentCell]:
      if result[neighborCell] > nextDistance:
        result[neighborCell] = nextDistance
        bfsQueue[tailIndex] = neighborCell
        inc tailIndex

proc appendCountPair(buffer: var string; value: CountPair) =
  if value.highPart == 0'u64 and value.lowPart == 0'u64:
    buffer.add('0')
    return
  var reversedDigits = newSeqOfCap[char](40)
  var currentHigh = value.highPart
  var currentLow = value.lowPart
  if currentHigh == 0'u64:
    while currentLow > 0'u64:
      let digit = int(currentLow mod 10'u64)
      reversedDigits.add(char(firstDigitValue + digit))
      currentLow = currentLow div 10'u64
  else:
    while currentHigh != 0'u64 or currentLow != 0'u64:
      var remainder = 0'u64
      var quotHigh = 0'u64
      var quotLow = 0'u64
      for bitIndex in countdown(127, 0):
        let bitValue =
          if bitIndex >= 64:
            (currentHigh shr (bitIndex - 64)) and 1'u64
          else:
            (currentLow shr bitIndex) and 1'u64
        remainder = (remainder shl 1) or bitValue
        if remainder >= 10'u64:
          remainder -= 10'u64
          if bitIndex >= 64:
            quotHigh = quotHigh or (1'u64 shl (bitIndex - 64))
          else:
            quotLow = quotLow or (1'u64 shl bitIndex)
      reversedDigits.add(char(firstDigitValue + int(remainder)))
      currentHigh = quotHigh
      currentLow = quotLow
  for posIndex in countdown(reversedDigits.len - 1, 0):
    buffer.add(reversedDigits[posIndex])

proc solveCase(
    rowCount, colCount, startRow, startCol, finishRow, finishCol: int;
    heights: seq[int]
): CountPair =
  result = CountPair(highPart: 0'u64, lowPart: 0'u64)
  if startRow < 1 or startRow > rowCount or startCol < 1 or startCol > colCount:
    return
  if finishRow < 1 or finishRow > rowCount or finishCol < 1 or finishCol > colCount:
    return
  let gridArea = rowCount * colCount
  var cellIndexMap = newSeq[int](gridArea)
  for flatIndex in 0 ..< gridArea:
    cellIndexMap[flatIndex] = -1
  var cellRows = newSeqOfCap[int](gridArea)
  var cellCols = newSeqOfCap[int](gridArea)
  var requiredDepartures = newSeqOfCap[int](gridArea)
  var activeCellCount = 0
  for rowIndex in 0 ..< rowCount:
    for colIndex in 0 ..< colCount:
      let cellHeight = heights[rowIndex * colCount + colIndex]
      if cellHeight > 0:
        cellIndexMap[rowIndex * colCount + colIndex] = activeCellCount
        cellRows.add(rowIndex)
        cellCols.add(colIndex)
        requiredDepartures.add(cellHeight)
        inc activeCellCount
  let startIndex = cellIndexMap[(startRow - 1) * colCount + (startCol - 1)]
  let finishIndex = cellIndexMap[(finishRow - 1) * colCount + (finishCol - 1)]
  if startIndex < 0 or finishIndex < 0:
    return
  dec requiredDepartures[finishIndex]
  var totalJumps = 0
  for cellIndex in 0 ..< activeCellCount:
    if requiredDepartures[cellIndex] < 0:
      return
    totalJumps += requiredDepartures[cellIndex]
  if totalJumps == 0:
    if startIndex == finishIndex:
      result.lowPart = 1'u64
    return

  var adjacency = newSeq[seq[int]](activeCellCount)
  for cellIndex in 0 ..< activeCellCount:
    for dirIndex in 0 .. 7:
      let nextRow = cellRows[cellIndex] + rowDeltas[dirIndex]
      let nextCol = cellCols[cellIndex] + colDeltas[dirIndex]
      if nextRow >= 0 and nextRow < rowCount and nextCol >= 0 and nextCol < colCount:
        let neighborIndex = cellIndexMap[nextRow * colCount + nextCol]
        if neighborIndex >= 0:
          adjacency[cellIndex].add(neighborIndex)

  let distToFinish = computeDistances(finishIndex, activeCellCount, adjacency)
  let distFromStart = computeDistances(startIndex, activeCellCount, adjacency)
  if distToFinish[startIndex] > totalJumps:
    return
  for cellIndex in 0 ..< activeCellCount:
    if requiredDepartures[cellIndex] > 0:
      if distFromStart[cellIndex] >= infiniteDist or distToFinish[cellIndex] >= infiniteDist:
        return

  var capMasks = newSeq[uint32](activeCellCount)
  var stepValues = newSeq[uint32](activeCellCount)
  var fieldMasks = newSeq[uint32](activeCellCount)
  var bitShift = 0
  var fullMask = 0'u32
  for cellIndex in 0 ..< activeCellCount:
    let width = countBitsNeeded(requiredDepartures[cellIndex])
    capMasks[cellIndex] = uint32(requiredDepartures[cellIndex]) shl bitShift
    if width > 0:
      stepValues[cellIndex] = 1'u32 shl bitShift
      fieldMasks[cellIndex] = ((1'u32 shl width) - 1'u32) shl bitShift
      fullMask = fullMask or capMasks[cellIndex]
    bitShift += width

  var forwardMaps = newSeq[BucketMap](activeCellCount)
  var backwardMaps = newSeq[BucketMap](activeCellCount)
  var nextMaps = newSeq[BucketMap](activeCellCount)
  for cellIndex in 0 ..< activeCellCount:
    forwardMaps[cellIndex] = initBucketMap(initialBucketCap)
    backwardMaps[cellIndex] = initBucketMap(initialBucketCap)
    nextMaps[cellIndex] = initBucketMap(initialBucketCap)
  addStateCount(forwardMaps[startIndex], 0'u32, 1'u64)
  addStateCount(backwardMaps[finishIndex], 0'u32, 1'u64)

  var forwardTotal = 1
  var backwardTotal = 1
  var forwardSteps = 0
  var backwardSteps = 0
  while forwardSteps + backwardSteps < totalJumps - 1:
    if forwardTotal == 0 or backwardTotal == 0:
      return
    let expandForward =
      (forwardTotal <= backwardTotal and forwardSteps < maxHalfSteps) or
      (backwardSteps >= maxHalfSteps)
    if expandForward:
      for cellIndex in 0 ..< activeCellCount:
        clearBucketMap(nextMaps[cellIndex])
      let remainingAfterStep = totalJumps - forwardSteps - 1
      for cellIndex in 0 ..< activeCellCount:
        let cellField = fieldMasks[cellIndex]
        let cellCap = capMasks[cellIndex]
        let cellStep = stepValues[cellIndex]
        for slotIndex in forwardMaps[cellIndex].activeSlots:
          let entry = forwardMaps[cellIndex].slots[int(slotIndex)]
          if (entry.packedKey and cellField) < cellCap:
            let nextMask = entry.packedKey + cellStep
            for neighborIndex in adjacency[cellIndex]:
              if distToFinish[neighborIndex] <= remainingAfterStep:
                if (nextMask and fieldMasks[neighborIndex]) < capMasks[neighborIndex] or
                    neighborIndex == finishIndex:
                  addStateCount(nextMaps[neighborIndex], nextMask, entry.pathCount)
      swap(forwardMaps, nextMaps)
      forwardTotal = 0
      for cellIndex in 0 ..< activeCellCount:
        forwardTotal += forwardMaps[cellIndex].entryCount
      inc forwardSteps
    else:
      for cellIndex in 0 ..< activeCellCount:
        clearBucketMap(nextMaps[cellIndex])
      let remainingAfterStep = totalJumps - backwardSteps - 1
      for cellIndex in 0 ..< activeCellCount:
        for slotIndex in backwardMaps[cellIndex].activeSlots:
          let entry = backwardMaps[cellIndex].slots[int(slotIndex)]
          for neighborIndex in adjacency[cellIndex]:
            if distFromStart[neighborIndex] <= remainingAfterStep:
              if (entry.packedKey and fieldMasks[neighborIndex]) < capMasks[neighborIndex]:
                let nextMask = entry.packedKey + stepValues[neighborIndex]
                addStateCount(nextMaps[neighborIndex], nextMask, entry.pathCount)
      swap(backwardMaps, nextMaps)
      backwardTotal = 0
      for cellIndex in 0 ..< activeCellCount:
        backwardTotal += backwardMaps[cellIndex].entryCount
      inc backwardSteps

  if forwardTotal == 0 or backwardTotal == 0:
    return
  if forwardTotal <= backwardTotal:
    for cellIndex in 0 ..< activeCellCount:
      let cellField = fieldMasks[cellIndex]
      let cellCap = capMasks[cellIndex]
      let cellStep = stepValues[cellIndex]
      for slotIndex in forwardMaps[cellIndex].activeSlots:
        let entry = forwardMaps[cellIndex].slots[int(slotIndex)]
        if (entry.packedKey and cellField) < cellCap:
          let complementMask = fullMask - (entry.packedKey + cellStep)
          for neighborIndex in adjacency[cellIndex]:
            let matchCount = findStateCount(backwardMaps[neighborIndex], complementMask)
            if matchCount != 0'u64:
              addProductCount(result, entry.pathCount, matchCount)
  else:
    for cellIndex in 0 ..< activeCellCount:
      for slotIndex in backwardMaps[cellIndex].activeSlots:
        let entry = backwardMaps[cellIndex].slots[int(slotIndex)]
        for neighborIndex in adjacency[cellIndex]:
          if (entry.packedKey and fieldMasks[neighborIndex]) < capMasks[neighborIndex]:
            let complementMask = fullMask - (entry.packedKey + stepValues[neighborIndex])
            let matchCount = findStateCount(forwardMaps[neighborIndex], complementMask)
            if matchCount != 0'u64:
              addProductCount(result, matchCount, entry.pathCount)

proc readNextInt(inputData: string; scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var isNegative = false
  if scanPos < dataLength and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var value = 0
  while scanPos < dataLength:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  if isNegative:
    result = -value
  else:
    result = value

proc main() =
  var inputData = newStringOfCap(1024)
  var lineText = ""
  while readLine(stdin, lineText):
    inputData.add(lineText)
    inputData.add('\n')
  var scanPos = 0
  let caseCount = readNextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< caseCount:
    let rowCount = readNextInt(inputData, scanPos)
    let colCount = readNextInt(inputData, scanPos)
    let startRow = readNextInt(inputData, scanPos)
    let startCol = readNextInt(inputData, scanPos)
    let finishRow = readNextInt(inputData, scanPos)
    let finishCol = readNextInt(inputData, scanPos)
    let gridArea = rowCount * colCount
    var heights = newSeq[int](gridArea)
    for flatIndex in 0 ..< gridArea:
      heights[flatIndex] = readNextInt(inputData, scanPos)
    let answer = solveCase(rowCount, colCount, startRow, startCol, finishRow, finishCol, heights)
    appendCountPair(outputBuffer, answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
