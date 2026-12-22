{.push checks: off.}
{.passC: "-O3".}

const
  maxCubes = 50
  maxCoordSlots = 128
  maxWitnesses = 8
  flushThreshold = 1 shl 18

var
  pointX: array[maxCubes, int64]
  pointY: array[maxCubes, int64]
  pointZ: array[maxCubes, int64]
  cubeLx: array[maxCubes, int64]
  cubeRx: array[maxCubes, int64]
  cubeLy: array[maxCubes, int64]
  cubeRy: array[maxCubes, int64]
  cubeLz: array[maxCubes, int64]
  cubeRz: array[maxCubes, int64]
  xStart: array[maxCubes, int]
  xEnd: array[maxCubes, int]
  yStart: array[maxCubes, int]
  yEnd: array[maxCubes, int]
  zMaskLo: array[maxCubes, uint64]
  zMaskHi: array[maxCubes, uint64]
  xCoords: array[maxCoordSlots, int64]
  yCoords: array[maxCoordSlots, int64]
  zCoords: array[maxCoordSlots, int64]
  cubeLeftAtSlice: array[maxCoordSlots, bool]
  coverLo: array[maxCoordSlots, uint64]
  coverHi: array[maxCoordSlots, uint64]
  witnessX: array[maxWitnesses, int64]
  witnessY: array[maxWitnesses, int64]
  witnessZ: array[maxWitnesses, int64]
  witnessCount = 0
  witnessCursor = 0
  cubeCount = 0
  hallX = 0'i64
  hallY = 0'i64
  hallZ = 0'i64

proc prefixMask(bitCount: int): uint64 =
  if bitCount <= 0:
    return 0'u64
  if bitCount >= 64:
    return not 0'u64
  result = (1'u64 shl bitCount) - 1'u64

proc rangeMask(leftIdx: int; rightIdx: int): uint64 =
  result = prefixMask(rightIdx) xor prefixMask(leftIdx)

proc sortAndUnique(values: var array[maxCoordSlots, int64]; count: int): int =
  for i in 1 ..< count:
    let currentValue = values[i]
    var j = i - 1
    while j >= 0 and values[j] > currentValue:
      values[j + 1] = values[j]
      dec(j)
    values[j + 1] = currentValue
  var uniqueCount = 0
  for i in 0 ..< count:
    if uniqueCount == 0 or values[i] != values[uniqueCount - 1]:
      values[uniqueCount] = values[i]
      inc(uniqueCount)
  result = uniqueCount

proc findCoord(values: array[maxCoordSlots, int64]; count: int; target: int64): int =
  var leftIdx = 0
  var rightIdx = count - 1
  while leftIdx <= rightIdx:
    let middleIdx = (leftIdx + rightIdx) shr 1
    if values[middleIdx] < target:
      leftIdx = middleIdx + 1
    elif values[middleIdx] > target:
      rightIdx = middleIdx - 1
    else:
      return middleIdx
  result = leftIdx

proc recordWitness(posX: int64; posY: int64; posZ: int64) =
  witnessX[witnessCursor] = posX
  witnessY[witnessCursor] = posY
  witnessZ[witnessCursor] = posZ
  inc(witnessCursor)
  if witnessCursor == maxWitnesses:
    witnessCursor = 0
  if witnessCount < maxWitnesses:
    inc(witnessCount)

proc findUncoveredBit(missingLo: uint64; missingHi: uint64): int =
  if missingLo != 0'u64:
    var bitIdx = 0
    while (missingLo and (1'u64 shl bitIdx)) == 0'u64:
      inc(bitIdx)
    return bitIdx
  var bitIdx = 0
  while (missingHi and (1'u64 shl bitIdx)) == 0'u64:
    inc(bitIdx)
  result = 64 + bitIdx

proc isCovered(diameter: int64): bool =
  for i in 0 ..< cubeCount:
    var lowVal = pointX[i] - diameter
    if lowVal < 0'i64:
      lowVal = 0'i64
    var highVal = pointX[i] + diameter
    if highVal > hallX:
      highVal = hallX
    cubeLx[i] = lowVal
    cubeRx[i] = highVal

    lowVal = pointY[i] - diameter
    if lowVal < 0'i64:
      lowVal = 0'i64
    highVal = pointY[i] + diameter
    if highVal > hallY:
      highVal = hallY
    cubeLy[i] = lowVal
    cubeRy[i] = highVal

    lowVal = pointZ[i] - diameter
    if lowVal < 0'i64:
      lowVal = 0'i64
    highVal = pointZ[i] + diameter
    if highVal > hallZ:
      highVal = hallZ
    cubeLz[i] = lowVal
    cubeRz[i] = highVal

  for w in 0 ..< witnessCount:
    let wx = witnessX[w]
    let wy = witnessY[w]
    let wz = witnessZ[w]
    var hit = false
    for i in 0 ..< cubeCount:
      if (cubeLx[i] shl 1) <= wx and wx <= (cubeRx[i] shl 1) and
         (cubeLy[i] shl 1) <= wy and wy <= (cubeRy[i] shl 1) and
         (cubeLz[i] shl 1) <= wz and wz <= (cubeRz[i] shl 1):
        hit = true
        break
    if not hit:
      return false

  var xRawCount = 2
  var yRawCount = 2
  var zRawCount = 2
  xCoords[0] = 0'i64
  xCoords[1] = hallX
  yCoords[0] = 0'i64
  yCoords[1] = hallY
  zCoords[0] = 0'i64
  zCoords[1] = hallZ

  for i in 0 ..< cubeCount:
    xCoords[xRawCount] = cubeLx[i]
    xCoords[xRawCount + 1] = cubeRx[i]
    inc(xRawCount, 2)
    yCoords[yRawCount] = cubeLy[i]
    yCoords[yRawCount + 1] = cubeRy[i]
    inc(yRawCount, 2)
    zCoords[zRawCount] = cubeLz[i]
    zCoords[zRawCount + 1] = cubeRz[i]
    inc(zRawCount, 2)

  let xCoordCount = sortAndUnique(xCoords, xRawCount)
  let yCoordCount = sortAndUnique(yCoords, yRawCount)
  let zCoordCount = sortAndUnique(zCoords, zRawCount)
  let xIntervalCount = xCoordCount - 1
  let yIntervalCount = yCoordCount - 1
  let zIntervalCount = zCoordCount - 1

  for i in 0 .. xIntervalCount:
    cubeLeftAtSlice[i] = false

  for i in 0 ..< cubeCount:
    let lxIdx = findCoord(xCoords, xCoordCount, cubeLx[i])
    let rxIdx = findCoord(xCoords, xCoordCount, cubeRx[i])
    xStart[i] = lxIdx
    xEnd[i] = rxIdx
    cubeLeftAtSlice[rxIdx] = true
    yStart[i] = findCoord(yCoords, yCoordCount, cubeLy[i])
    yEnd[i] = findCoord(yCoords, yCoordCount, cubeRy[i])
    let lzIdx = findCoord(zCoords, zCoordCount, cubeLz[i])
    let rzIdx = findCoord(zCoords, zCoordCount, cubeRz[i])
    let loLeft = if lzIdx < 64: lzIdx else: 64
    let loRight = if rzIdx < 64: rzIdx else: 64
    let hiLeft = if lzIdx > 64: lzIdx - 64 else: 0
    let hiRight = if rzIdx > 64: rzIdx - 64 else: 0
    zMaskLo[i] = rangeMask(loLeft, loRight)
    zMaskHi[i] = rangeMask(hiLeft, hiRight)

  let fullZLo = prefixMask(if zIntervalCount < 64: zIntervalCount else: 64)
  let fullZHi = prefixMask(if zIntervalCount > 64: zIntervalCount - 64 else: 0)

  for sliceX in 0 ..< xIntervalCount:
    if sliceX > 0 and not cubeLeftAtSlice[sliceX]:
      continue
    for sliceY in 0 ..< yIntervalCount:
      coverLo[sliceY] = 0'u64
      coverHi[sliceY] = 0'u64
    for i in 0 ..< cubeCount:
      if xStart[i] <= sliceX and sliceX < xEnd[i]:
        let maskLo = zMaskLo[i]
        let maskHi = zMaskHi[i]
        for sliceY in yStart[i] ..< yEnd[i]:
          coverLo[sliceY] = coverLo[sliceY] or maskLo
          coverHi[sliceY] = coverHi[sliceY] or maskHi
    for sliceY in 0 ..< yIntervalCount:
      let missingLo = fullZLo and (not coverLo[sliceY])
      let missingHi = fullZHi and (not coverHi[sliceY])
      if missingLo != 0'u64 or missingHi != 0'u64:
        let sliceZ = findUncoveredBit(missingLo, missingHi)
        recordWitness(
          xCoords[sliceX] + xCoords[sliceX + 1],
          yCoords[sliceY] + yCoords[sliceY + 1],
          zCoords[sliceZ] + zCoords[sliceZ + 1]
        )
        return false
  result = true

proc maxGapBound(coords: var array[maxCoordSlots, int64]; count: int; limit: int64): int64 =
  let sortedCount = sortAndUnique(coords, count)
  var worstGap = coords[0]
  let rightGap = limit - coords[sortedCount - 1]
  if rightGap > worstGap:
    worstGap = rightGap
  for i in 0 ..< sortedCount - 1:
    let betweenGap = (coords[i + 1] - coords[i] + 1'i64) shr 1
    if betweenGap > worstGap:
      worstGap = betweenGap
  result = worstGap

proc solveCase(): int64 =
  witnessCount = 0
  witnessCursor = 0

  var highBound = high(int64)
  for i in 0 ..< cubeCount:
    var distX = pointX[i]
    if hallX - pointX[i] > distX:
      distX = hallX - pointX[i]
    var distY = pointY[i]
    if hallY - pointY[i] > distY:
      distY = hallY - pointY[i]
    var distZ = pointZ[i]
    if hallZ - pointZ[i] > distZ:
      distZ = hallZ - pointZ[i]
    var singleCube = distX
    if distY > singleCube:
      singleCube = distY
    if distZ > singleCube:
      singleCube = distZ
    if singleCube < highBound:
      highBound = singleCube

  var lowBound = 1'i64
  for i in 0 ..< cubeCount:
    xCoords[i] = pointX[i]
    yCoords[i] = pointY[i]
    zCoords[i] = pointZ[i]

  let gapX = maxGapBound(xCoords, cubeCount, hallX)
  if gapX > lowBound:
    lowBound = gapX
  let gapY = maxGapBound(yCoords, cubeCount, hallY)
  if gapY > lowBound:
    lowBound = gapY
  let gapZ = maxGapBound(zCoords, cubeCount, hallZ)
  if gapZ > lowBound:
    lowBound = gapZ

  for cornerMask in 0 .. 7:
    let cornerX = if (cornerMask and 1) != 0: hallX else: 0'i64
    let cornerY = if (cornerMask and 2) != 0: hallY else: 0'i64
    let cornerZ = if (cornerMask and 4) != 0: hallZ else: 0'i64
    var bestCorner = high(int64)
    for i in 0 ..< cubeCount:
      var diffX = pointX[i] - cornerX
      if diffX < 0'i64:
        diffX = -diffX
      var diffY = pointY[i] - cornerY
      if diffY < 0'i64:
        diffY = -diffY
      var diffZ = pointZ[i] - cornerZ
      if diffZ < 0'i64:
        diffZ = -diffZ
      var chebyshev = diffX
      if diffY > chebyshev:
        chebyshev = diffY
      if diffZ > chebyshev:
        chebyshev = diffZ
      if chebyshev < bestCorner:
        bestCorner = chebyshev
    if bestCorner > lowBound:
      lowBound = bestCorner

  if lowBound >= highBound:
    return highBound

  var leftVal = lowBound
  var rightVal = highBound
  while leftVal < rightVal:
    let middleVal = leftVal + ((rightVal - leftVal) shr 1)
    if isCovered(middleVal):
      rightVal = middleVal
    else:
      leftVal = middleVal + 1'i64
  result = leftVal

proc readNextInt(data: string; cursor: var int; dataLen: int): int64 =
  while cursor < dataLen and ord(data[cursor]) <= 32:
    inc(cursor)
  var isNegative = false
  if cursor < dataLen and data[cursor] == '-':
    isNegative = true
    inc(cursor)
  var value = 0'i64
  while cursor < dataLen and data[cursor] >= '0' and data[cursor] <= '9':
    value = value * 10'i64 + int64(ord(data[cursor]) - ord('0'))
    inc(cursor)
  if isNegative:
    result = -value
  else:
    result = value

proc appendInt(buffer: var string; value: int64) =
  if value == 0'i64:
    buffer.add('0')
    return
  var current = value
  var digits: array[24, char]
  var digitCount = 0
  while current > 0'i64:
    digits[digitCount] = char(ord('0') + int(current mod 10'i64))
    current = current div 10'i64
    inc(digitCount)
  while digitCount > 0:
    dec(digitCount)
    buffer.add(digits[digitCount])

proc main() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')

  let dataLen = inputData.len
  var cursor = 0
  var outputBuffer = newStringOfCap(flushThreshold + 64)
  var caseIndex = 0'i64

  while true:
    while cursor < dataLen and ord(inputData[cursor]) <= 32:
      inc(cursor)
    if cursor >= dataLen:
      break
    cubeCount = int(readNextInt(inputData, cursor, dataLen))
    let rawHallX = readNextInt(inputData, cursor, dataLen)
    let rawHallY = readNextInt(inputData, cursor, dataLen)
    let rawHallZ = readNextInt(inputData, cursor, dataLen)
    if cubeCount == 0 and rawHallX == 0'i64 and rawHallY == 0'i64 and rawHallZ == 0'i64:
      break
    hallX = rawHallX shl 1
    hallY = rawHallY shl 1
    hallZ = rawHallZ shl 1
    for i in 0 ..< cubeCount:
      pointX[i] = readNextInt(inputData, cursor, dataLen) shl 1
      pointY[i] = readNextInt(inputData, cursor, dataLen) shl 1
      pointZ[i] = readNextInt(inputData, cursor, dataLen) shl 1
    let answer = solveCase()
    inc(caseIndex)
    appendInt(outputBuffer, caseIndex)
    outputBuffer.add(". ")
    appendInt(outputBuffer, answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushThreshold:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
