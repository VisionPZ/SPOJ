{.push checks: off.}
{.passC: "-O3".}

const maxOrdinary = 16
const maxCells = 25
const maxStates = 1 shl maxOrdinary
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const cacheSize = 16384
const cacheMask = cacheSize - 1

var dpTable: array[maxStates * maxOrdinary, int64]
var directAdj: array[maxOrdinary, int32]
var allAdj: array[maxOrdinary, int32]
var condTargetBit: array[maxOrdinary, array[maxOrdinary, int32]]
var condReqMask: array[maxOrdinary, array[maxOrdinary, int32]]
var condCount: array[maxOrdinary, int]
var cellOrdinal: array[maxCells, int]
var ordRow: array[maxOrdinary, int]
var ordCol: array[maxOrdinary, int]
var gridCells: array[maxCells, int]
var cacheKeys: array[cacheSize, uint64]
var cacheValues: array[cacheSize, int64]
var cacheUsed: array[cacheSize, bool]

proc countTrailingZeros(maskValue: uint32): int {.importc: "__builtin_ctz", nodecl.}

proc readAllInput(): string =
  var inputData = newStringOfCap(65536)
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add '\n'
  result = inputData

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= dataLen:
    return false
  var accumulator = 0
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    accumulator = accumulator * 10 + (int(ch) - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true

proc computeGcd(firstValue, secondValue: int): int =
  var leftValue = if firstValue < 0: -firstValue else: firstValue
  var rightValue = if secondValue < 0: -secondValue else: secondValue
  while rightValue != 0:
    let remainder = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainder
  result = leftValue

proc canonicalGridKey(rowCount, colCount: int): uint64 =
  var bestKey = not 0'u64
  for transformIdx in 0 ..< 8:
    let useTranspose = (transformIdx and 4) != 0
    let flipRow = (transformIdx and 2) != 0
    let flipCol = (transformIdx and 1) != 0
    let outRows = if useTranspose: colCount else: rowCount
    let outCols = if useTranspose: rowCount else: colCount
    var keyValue = (uint64(outRows) shl 53) or (uint64(outCols) shl 50)
    var bitShift = 0
    for rowIdx in 0 ..< outRows:
      let mappedRow = if flipRow: outRows - 1 - rowIdx else: rowIdx
      for colIdx in 0 ..< outCols:
        let mappedCol = if flipCol: outCols - 1 - colIdx else: colIdx
        let srcRow = if useTranspose: mappedCol else: mappedRow
        let srcCol = if useTranspose: mappedRow else: mappedCol
        let cellVal = gridCells[srcRow * colCount + srcCol]
        keyValue = keyValue or (uint64(cellVal) shl bitShift)
        bitShift += 2
    if keyValue < bestKey:
      bestKey = keyValue
  result = bestKey

proc cacheSlot(keyValue: uint64): int =
  var mixed = keyValue xor (keyValue shr 30)
  mixed = mixed * 0xbf58476d1ce4e5b9'u64
  mixed = mixed xor (mixed shr 27)
  mixed = mixed * 0x94d049bb133111eb'u64
  mixed = mixed xor (mixed shr 31)
  result = int(mixed) and cacheMask

proc countPatterns(rowCount, colCount: int): int64 =
  let keyValue = canonicalGridKey(rowCount, colCount)
  let slotIdx = cacheSlot(keyValue)
  if cacheUsed[slotIdx] and cacheKeys[slotIdx] == keyValue:
    return cacheValues[slotIdx]

  var ordCount = 0
  for rowIdx in 0 ..< rowCount:
    for colIdx in 0 ..< colCount:
      let cellPos = rowIdx * colCount + colIdx
      if gridCells[cellPos] == 0:
        cellOrdinal[cellPos] = ordCount
        ordRow[ordCount] = rowIdx
        ordCol[ordCount] = colIdx
        inc ordCount
      else:
        cellOrdinal[cellPos] = -1

  if ordCount == 0:
    cacheUsed[slotIdx] = true
    cacheKeys[slotIdx] = keyValue
    cacheValues[slotIdx] = 0
    return 0

  if ordCount == 1:
    cacheUsed[slotIdx] = true
    cacheKeys[slotIdx] = keyValue
    cacheValues[slotIdx] = 1
    return 1

  for fromIdx in 0 ..< ordCount:
    directAdj[fromIdx] = 0
    allAdj[fromIdx] = 0
    condCount[fromIdx] = 0
    for toIdx in 0 ..< ordCount:
      if fromIdx == toIdx:
        continue
      let rowDelta = ordRow[toIdx] - ordRow[fromIdx]
      let colDelta = ordCol[toIdx] - ordCol[fromIdx]
      let stepTotal = computeGcd(rowDelta, colDelta)
      let rowStep = rowDelta div stepTotal
      let colStep = colDelta div stepTotal
      var isBlocked = false
      var reqMask = 0'i32
      for stepIdx in 1 ..< stepTotal:
        let midRow = ordRow[fromIdx] + rowStep * stepIdx
        let midCol = ordCol[fromIdx] + colStep * stepIdx
        let midPos = midRow * colCount + midCol
        let midType = gridCells[midPos]
        if midType == 1:
          isBlocked = true
          break
        elif midType == 0:
          reqMask = reqMask or (1'i32 shl cellOrdinal[midPos])
      if not isBlocked:
        let toBit = 1'i32 shl toIdx
        allAdj[fromIdx] = allAdj[fromIdx] or toBit
        if reqMask == 0:
          directAdj[fromIdx] = directAdj[fromIdx] or toBit
        else:
          let entryIdx = condCount[fromIdx]
          condTargetBit[fromIdx][entryIdx] = toBit
          condReqMask[fromIdx][entryIdx] = reqMask
          condCount[fromIdx] = entryIdx + 1

  let stateCount = 1 shl ordCount
  let fullMask = int32(stateCount - 1)
  var reachMask = 1'i32
  var frontierMask = 1'i32
  while frontierMask != 0:
    let lowBit = frontierMask and -frontierMask
    frontierMask = frontierMask xor lowBit
    let curIdx = countTrailingZeros(uint32(lowBit))
    let nextReach = allAdj[curIdx] and (fullMask xor reachMask)
    reachMask = reachMask or nextReach
    frontierMask = frontierMask or nextReach

  if reachMask != fullMask:
    cacheUsed[slotIdx] = true
    cacheKeys[slotIdx] = keyValue
    cacheValues[slotIdx] = 0
    return 0

  zeroMem(addr dpTable[0], stateCount * maxOrdinary * 8)
  for startIdx in 0 ..< ordCount:
    dpTable[((1 shl startIdx) shl 4) + startIdx] = 1

  for visitedMask in 1'i32 ..< fullMask:
    let baseOffset = int(visitedMask) shl 4
    let unvisitedMask = fullMask xor visitedMask
    var activeMask = visitedMask
    while activeMask != 0:
      let fromBit = activeMask and -activeMask
      activeMask = activeMask xor fromBit
      let fromIdx = countTrailingZeros(uint32(fromBit))
      let waysCount = dpTable[baseOffset + fromIdx]
      if waysCount == 0:
        continue
      var candidateMask = unvisitedMask and directAdj[fromIdx]
      let entryTotal = condCount[fromIdx]
      for entryIdx in 0 ..< entryTotal:
        let targetBit = condTargetBit[fromIdx][entryIdx]
        if (unvisitedMask and targetBit) != 0:
          let requiredMask = condReqMask[fromIdx][entryIdx]
          if (visitedMask and requiredMask) == requiredMask:
            candidateMask = candidateMask or targetBit
      while candidateMask != 0:
        let nextBit = candidateMask and -candidateMask
        candidateMask = candidateMask xor nextBit
        let toIdx = countTrailingZeros(uint32(nextBit))
        dpTable[(int(visitedMask or nextBit) shl 4) + toIdx] += waysCount

  var totalWays = 0'i64
  let finalOffset = int(fullMask) shl 4
  for endIdx in 0 ..< ordCount:
    totalWays += dpTable[finalOffset + endIdx]

  cacheUsed[slotIdx] = true
  cacheKeys[slotIdx] = keyValue
  cacheValues[slotIdx] = totalWays
  result = totalWays

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var rowCount = 0
  var colCount = 0
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  while readNextInt(inputData, scanPos, rowCount) and readNextInt(inputData, scanPos, colCount):
    let cellTotal = rowCount * colCount
    for cellIdx in 0 ..< cellTotal:
      var cellVal = 0
      if not readNextInt(inputData, scanPos, cellVal):
        break
      gridCells[cellIdx] = cellVal
    let answer = countPatterns(rowCount, colCount)
    outputBuffer.add $answer
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
