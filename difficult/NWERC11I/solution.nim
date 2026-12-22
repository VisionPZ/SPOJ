{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 20
  firstDigitValue = 48
  tableSize = 1 shl 20
  tableMask = tableSize - 1
  initialMaxSensors = 250000
  initialMaxWalls = 16

proc readAllInput(): string =
  var inputBuffer = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = stdin.readBuffer(addr inputBuffer[totalRead], readChunkBytes)
    if bytesRead <= 0:
      break
    totalRead += bytesRead
  inputBuffer.setLen(totalRead)
  result = inputBuffer

proc readNextInt(inputData: string, scanPos: var int, inputLen: int,
                 parsedValue: var int64): bool =
  while scanPos < inputLen:
    let ch = inputData[scanPos]
    if ch >= '0' and ch <= '9':
      break
    if (ch == '-' or ch == '+') and scanPos + 1 < inputLen and
       inputData[scanPos + 1] >= '0' and inputData[scanPos + 1] <= '9':
      break
    inc scanPos
  if scanPos >= inputLen:
    return false
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var currentValue = 0'i64
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    currentValue = currentValue * 10'i64 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  if isNegative:
    currentValue = -currentValue
  parsedValue = currentValue
  result = true

proc floorDiv(value, divisor: int64): int64 {.inline.} =
  let quotient = value div divisor
  if value < 0'i64 and (value mod divisor) != 0'i64:
    result = quotient - 1'i64
  else:
    result = quotient

proc packCell(cellX, cellY: int64): int64 {.inline.} =
  cast[int64]((cast[uint64](cellX) shl 32) or (cast[uint64](cellY) and 0xffffffff'u64))

proc hashCell(cellKey: int64, mixSeed: uint32): int {.inline.} =
  let rawKey = cast[uint64](cellKey)
  let lowPart = uint32(rawKey and 0xffffffff'u64)
  let highPart = uint32((rawKey shr 32) and 0xffffffff'u64)
  var hashValue = (lowPart * 0x9e3779b1'u32) xor (highPart * 0x85ebca6b'u32) xor mixSeed
  hashValue = hashValue xor (hashValue shr 16)
  hashValue = hashValue * 0x85ebca6b'u32
  hashValue = hashValue xor (hashValue shr 13)
  hashValue = hashValue * 0xc2b2ae35'u32
  hashValue = hashValue xor (hashValue shr 16)
  result = int(hashValue and uint32(tableMask))

proc crossProduct(originX, originY, firstX, firstY,
                  secondX, secondY: int64): int64 {.inline.} =
  (firstX - originX) * (secondY - originY) - (firstY - originY) * (secondX - originX)

proc segmentsIntersect(segStartX, segStartY, segEndX, segEndY,
                       wallStartX, wallStartY, wallEndX, wallEndY: int64): bool {.inline.} =
  let firstOrient = crossProduct(segStartX, segStartY, segEndX, segEndY, wallStartX, wallStartY)
  let secondOrient = crossProduct(segStartX, segStartY, segEndX, segEndY, wallEndX, wallEndY)
  if (firstOrient > 0'i64 and secondOrient > 0'i64) or
     (firstOrient < 0'i64 and secondOrient < 0'i64):
    return false
  let thirdOrient = crossProduct(wallStartX, wallStartY, wallEndX, wallEndY, segStartX, segStartY)
  let fourthOrient = crossProduct(wallStartX, wallStartY, wallEndX, wallEndY, segEndX, segEndY)
  if (thirdOrient > 0'i64 and fourthOrient > 0'i64) or
     (thirdOrient < 0'i64 and fourthOrient < 0'i64):
    return false
  result = true

proc solve() =
  let inputData = readAllInput()
  let inputLen = inputData.len
  var scanPos = 0
  var caseCountRaw = 0'i64
  if not readNextInt(inputData, scanPos, inputLen, caseCountRaw):
    return
  let caseCount = int(caseCountRaw)

  var slotHead = newSeq[int32](tableSize)
  var slotStamp = newSeq[int32](tableSize)
  var sensorX = newSeq[int64](initialMaxSensors)
  var sensorY = newSeq[int64](initialMaxSensors)
  var sensorCell = newSeq[int64](initialMaxSensors)
  var sensorNext = newSeq[int32](initialMaxSensors)
  var wallStartX = newSeq[int64](initialMaxWalls)
  var wallStartY = newSeq[int64](initialMaxWalls)
  var wallEndX = newSeq[int64](initialMaxWalls)
  var wallEndY = newSeq[int64](initialMaxWalls)
  var wallMinX = newSeq[int64](initialMaxWalls)
  var wallMaxX = newSeq[int64](initialMaxWalls)
  var wallMinY = newSeq[int64](initialMaxWalls)
  var wallMaxY = newSeq[int64](initialMaxWalls)
  var matchedSensors = newSeqOfCap[int32](16)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var currentStamp = 0'i32

  for caseIndex in 0 ..< caseCount:
    var sensorCountRaw = 0'i64
    var rangeLimit = 0'i64
    var wallCountRaw = 0'i64
    var productCountRaw = 0'i64
    if not readNextInt(inputData, scanPos, inputLen, sensorCountRaw):
      break
    discard readNextInt(inputData, scanPos, inputLen, rangeLimit)
    discard readNextInt(inputData, scanPos, inputLen, wallCountRaw)
    discard readNextInt(inputData, scanPos, inputLen, productCountRaw)
    let sensorCount = int(sensorCountRaw)
    let wallCount = int(wallCountRaw)
    let productCount = int(productCountRaw)

    if sensorCount > sensorX.len:
      sensorX.setLen(sensorCount)
      sensorY.setLen(sensorCount)
      sensorCell.setLen(sensorCount)
      sensorNext.setLen(sensorCount)

    if wallCount > wallStartX.len:
      wallStartX.setLen(wallCount)
      wallStartY.setLen(wallCount)
      wallEndX.setLen(wallCount)
      wallEndY.setLen(wallCount)
      wallMinX.setLen(wallCount)
      wallMaxX.setLen(wallCount)
      wallMinY.setLen(wallCount)
      wallMaxY.setLen(wallCount)

    inc currentStamp
    let maxRangeSq = rangeLimit * rangeLimit
    let mixSeed = (uint32(sensorCount) * 1664525'u32) xor
                  (uint32(rangeLimit) * 1013904223'u32) xor
                  (uint32(wallCount) * 22695477'u32) xor
                  uint32(productCount)

    var coordX = 0'i64
    var coordY = 0'i64
    for sensorIdx in 0 ..< sensorCount:
      discard readNextInt(inputData, scanPos, inputLen, coordX)
      discard readNextInt(inputData, scanPos, inputLen, coordY)
      sensorX[sensorIdx] = coordX
      sensorY[sensorIdx] = coordY
      let cellX = floorDiv(coordX, rangeLimit)
      let cellY = floorDiv(coordY, rangeLimit)
      let cellKey = packCell(cellX, cellY)
      let slot = hashCell(cellKey, mixSeed)
      if slotStamp[slot] != currentStamp:
        slotStamp[slot] = currentStamp
        slotHead[slot] = -1'i32
      sensorCell[sensorIdx] = cellKey
      sensorNext[sensorIdx] = slotHead[slot]
      slotHead[slot] = int32(sensorIdx)

    var endX = 0'i64
    var endY = 0'i64
    for wallIdx in 0 ..< wallCount:
      discard readNextInt(inputData, scanPos, inputLen, coordX)
      discard readNextInt(inputData, scanPos, inputLen, coordY)
      discard readNextInt(inputData, scanPos, inputLen, endX)
      discard readNextInt(inputData, scanPos, inputLen, endY)
      wallStartX[wallIdx] = coordX
      wallStartY[wallIdx] = coordY
      wallEndX[wallIdx] = endX
      wallEndY[wallIdx] = endY
      wallMinX[wallIdx] = if coordX < endX: coordX else: endX
      wallMaxX[wallIdx] = if coordX > endX: coordX else: endX
      wallMinY[wallIdx] = if coordY < endY: coordY else: endY
      wallMaxY[wallIdx] = if coordY > endY: coordY else: endY

    for productIdx in 0 ..< productCount:
      discard readNextInt(inputData, scanPos, inputLen, coordX)
      discard readNextInt(inputData, scanPos, inputLen, coordY)
      let baseCellX = floorDiv(coordX, rangeLimit)
      let baseCellY = floorDiv(coordY, rangeLimit)
      matchedSensors.setLen(0)

      for offsetX in -1 .. 1:
        let targetCellX = baseCellX + int64(offsetX)
        for offsetY in -1 .. 1:
          let targetCellY = baseCellY + int64(offsetY)
          let targetKey = packCell(targetCellX, targetCellY)
          let slot = hashCell(targetKey, mixSeed)
          if slotStamp[slot] != currentStamp:
            continue
          var sensorIdx = int(slotHead[slot])
          while sensorIdx >= 0:
            if sensorCell[sensorIdx] == targetKey:
              let sX = sensorX[sensorIdx]
              let sY = sensorY[sensorIdx]
              let deltaX = sX - coordX
              let deltaY = sY - coordY
              let distSq = deltaX * deltaX + deltaY * deltaY
              if distSq <= maxRangeSq:
                var blocked = false
                if wallCount > 0:
                  let segMinX = if sX < coordX: sX else: coordX
                  let segMaxX = if sX > coordX: sX else: coordX
                  let segMinY = if sY < coordY: sY else: coordY
                  let segMaxY = if sY > coordY: sY else: coordY
                  var wallHits = 0'i64
                  for wallIdx in 0 ..< wallCount:
                    if segMaxX < wallMinX[wallIdx] or segMinX > wallMaxX[wallIdx] or
                       segMaxY < wallMinY[wallIdx] or segMinY > wallMaxY[wallIdx]:
                      continue
                    if segmentsIntersect(sX, sY, coordX, coordY,
                                         wallStartX[wallIdx], wallStartY[wallIdx],
                                         wallEndX[wallIdx], wallEndY[wallIdx]):
                      inc wallHits
                      let remainingRange = rangeLimit - wallHits
                      if remainingRange < 0'i64 or distSq > remainingRange * remainingRange:
                        blocked = true
                        break
                if not blocked:
                  let insertStart = matchedSensors.len
                  matchedSensors.add(int32(sensorIdx))
                  var insertPos = insertStart
                  while insertPos > 0:
                    let prevIdx = matchedSensors[insertPos - 1]
                    let prevX = sensorX[prevIdx]
                    if prevX > sX or (prevX == sX and sensorY[prevIdx] > sY):
                      matchedSensors[insertPos] = prevIdx
                      dec insertPos
                    else:
                      break
                  matchedSensors[insertPos] = int32(sensorIdx)
            sensorIdx = int(sensorNext[sensorIdx])

      outputBuffer.add($matchedSensors.len)
      for matchPos in 0 ..< matchedSensors.len:
        let foundIdx = int(matchedSensors[matchPos])
        outputBuffer.add(" (")
        outputBuffer.add($sensorX[foundIdx])
        outputBuffer.add(", ")
        outputBuffer.add($sensorY[foundIdx])
        outputBuffer.add(')')
      outputBuffer.add('\n')
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
