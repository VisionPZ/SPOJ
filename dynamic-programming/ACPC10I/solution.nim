{.push checks: off.}
{.passC: "-O3".}

const
  MaxCities = 8
  MaxEdges = 28
  FlushThreshold = 1 shl 18

var
  inputData = ""
  inputPos = 0
  outputBuffer = newStringOfCap(FlushThreshold + 1024)
  cityCount = 0
  bridgeCost: int64 = 0
  coordX: array[MaxCities, int64]
  coordY: array[MaxCities, int64]
  roadCost: array[MaxCities, array[MaxCities, int64]]
  minEdgeCost: array[MaxCities, int64]
  edgeId: array[MaxCities, array[MaxCities, int]]
  edgeStart: array[MaxEdges, int]
  edgeFinish: array[MaxEdges, int]
  edgePrice: array[MaxEdges, int64]
  crossMask: array[MaxEdges, uint32]
  bestTotalCost: int64 = 0

proc loadAllInput() =
  inputData = newStringOfCap(1 shl 20)
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')
  inputPos = 0

proc readNextInt64(hasValue: var bool): int64 =
  let totalLength = inputData.len
  while inputPos < totalLength and inputData[inputPos] <= ' ':
    inc inputPos
  if inputPos >= totalLength:
    hasValue = false
    return 0
  hasValue = true
  var isNegative = false
  if inputData[inputPos] == '-':
    isNegative = true
    inc inputPos
  elif inputData[inputPos] == '+':
    inc inputPos
  var parsedValue: int64 = 0
  while inputPos < totalLength and inputData[inputPos] >= '0' and inputData[inputPos] <= '9':
    parsedValue = parsedValue * 10 + int64(ord(inputData[inputPos]) - ord('0'))
    inc inputPos
  if isNegative:
    -parsedValue
  else:
    parsedValue

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendInt64(value: int64) =
  var digits: array[24, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0:
    outputBuffer.add('0')
    return
  if remaining < 0:
    outputBuffer.add('-')
    remaining = -remaining
  while remaining > 0:
    digits[digitCount] = char(ord('0') + int(remaining mod 10))
    remaining = remaining div 10
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuffer.add(digits[digitCount])

proc popCount32(bitMask: uint32): int {.inline.} =
  var folded = bitMask
  folded = folded - ((folded shr 1) and 0x55555555'u32)
  folded = (folded and 0x33333333'u32) + ((folded shr 2) and 0x33333333'u32)
  folded = (folded + (folded shr 4)) and 0x0F0F0F0F'u32
  folded = folded + (folded shr 8)
  folded = folded + (folded shr 16)
  int(folded and 0x3F'u32)

proc orientation(originCity, firstCity, secondCity: int): int64 {.inline.} =
  (coordX[firstCity] - coordX[originCity]) * (coordY[secondCity] - coordY[originCity]) -
    (coordY[firstCity] - coordY[originCity]) * (coordX[secondCity] - coordX[originCity])

proc segmentsCross(firstStart, firstFinish, secondStart, secondFinish: int): bool {.inline.} =
  let firstSideA = orientation(firstStart, firstFinish, secondStart)
  let firstSideB = orientation(firstStart, firstFinish, secondFinish)
  if not ((firstSideA > 0 and firstSideB < 0) or (firstSideA < 0 and firstSideB > 0)):
    return false
  let secondSideA = orientation(secondStart, secondFinish, firstStart)
  let secondSideB = orientation(secondStart, secondFinish, firstFinish)
  (secondSideA > 0 and secondSideB < 0) or (secondSideA < 0 and secondSideB > 0)

proc searchTours(visitedCount, currentCity, firstCity: int,
                 visitedMask, usedEdgesMask: uint32,
                 currentCost, remainingMinSum: int64) =
  if visitedCount == cityCount:
    if currentCity > firstCity:
      let closingEdge = edgeId[currentCity][0]
      let addedCrossings = popCount32(usedEdgesMask and crossMask[closingEdge])
      let totalCost = currentCost + edgePrice[closingEdge] + int64(addedCrossings) * bridgeCost
      if totalCost < bestTotalCost:
        bestTotalCost = totalCost
    return
  for nextCity in 1 ..< cityCount:
    let nextBit = 1'u32 shl nextCity
    if (visitedMask and nextBit) != 0'u32:
      continue
    if visitedCount == cityCount - 1 and nextCity < firstCity:
      continue
    let stepEdge = edgeId[currentCity][nextCity]
    let addedCrossings = popCount32(usedEdgesMask and crossMask[stepEdge])
    let nextCost = currentCost + edgePrice[stepEdge] + int64(addedCrossings) * bridgeCost
    let nextRemainingSum = remainingMinSum - minEdgeCost[currentCity] - minEdgeCost[nextCity]
    if nextCost + ((nextRemainingSum + 1) shr 1) >= bestTotalCost:
      continue
    searchTours(visitedCount + 1, nextCity, firstCity,
                visitedMask or nextBit,
                usedEdgesMask or (1'u32 shl stepEdge),
                nextCost, nextRemainingSum)

proc solveCase(): int64 =
  var edgeCount = 0
  for cityIdx in 0 ..< cityCount:
    minEdgeCost[cityIdx] = high(int64) div 4
  for rowIdx in 0 ..< cityCount:
    for colIdx in (rowIdx + 1) ..< cityCount:
      let price = roadCost[rowIdx][colIdx]
      edgeId[rowIdx][colIdx] = edgeCount
      edgeId[colIdx][rowIdx] = edgeCount
      edgeStart[edgeCount] = rowIdx
      edgeFinish[edgeCount] = colIdx
      edgePrice[edgeCount] = price
      crossMask[edgeCount] = 0'u32
      if price < minEdgeCost[rowIdx]:
        minEdgeCost[rowIdx] = price
      if price < minEdgeCost[colIdx]:
        minEdgeCost[colIdx] = price
      inc edgeCount

  for firstEdge in 0 ..< edgeCount:
    let firstStart = edgeStart[firstEdge]
    let firstFinish = edgeFinish[firstEdge]
    for secondEdge in (firstEdge + 1) ..< edgeCount:
      let secondStart = edgeStart[secondEdge]
      let secondFinish = edgeFinish[secondEdge]
      if firstStart == secondStart or firstStart == secondFinish or
         firstFinish == secondStart or firstFinish == secondFinish:
        continue
      if segmentsCross(firstStart, firstFinish, secondStart, secondFinish):
        crossMask[firstEdge] = crossMask[firstEdge] or (1'u32 shl secondEdge)
        crossMask[secondEdge] = crossMask[secondEdge] or (1'u32 shl firstEdge)

  var canonicalMask = 0'u32
  var canonicalCost: int64 = 0
  for cityIdx in 0 ..< cityCount:
    let nextIdx = if cityIdx + 1 == cityCount: 0 else: cityIdx + 1
    let stepEdge = edgeId[cityIdx][nextIdx]
    canonicalCost += edgePrice[stepEdge] + int64(popCount32(canonicalMask and crossMask[stepEdge])) * bridgeCost
    canonicalMask = canonicalMask or (1'u32 shl stepEdge)
  bestTotalCost = canonicalCost

  var initialMinSum: int64 = 0
  for cityIdx in 0 ..< cityCount:
    initialMinSum += minEdgeCost[cityIdx] * 2

  for firstCity in 1 ..< (cityCount - 1):
    let startEdge = edgeId[0][firstCity]
    let startCost = edgePrice[startEdge]
    let nextRemainingSum = initialMinSum - minEdgeCost[0] - minEdgeCost[firstCity]
    if startCost + ((nextRemainingSum + 1) shr 1) >= bestTotalCost:
      continue
    searchTours(2, firstCity, firstCity,
                1'u32 or (1'u32 shl firstCity),
                1'u32 shl startEdge,
                startCost, nextRemainingSum)

  bestTotalCost

proc main() =
  loadAllInput()
  var caseNumber: int64 = 0
  while true:
    var hasCityCount = false
    let parsedCityCount = int(readNextInt64(hasCityCount))
    if not hasCityCount:
      break
    var hasBridgeCost = false
    let parsedBridgeCost = readNextInt64(hasBridgeCost)
    if not hasBridgeCost:
      break
    if parsedCityCount == 0 and parsedBridgeCost == 0:
      break
    cityCount = parsedCityCount
    bridgeCost = parsedBridgeCost
    for cityIdx in 0 ..< cityCount:
      var hasCoord = false
      coordX[cityIdx] = readNextInt64(hasCoord)
      coordY[cityIdx] = readNextInt64(hasCoord)
    for rowIdx in 0 ..< cityCount:
      for colIdx in 0 ..< cityCount:
        var hasCost = false
        roadCost[rowIdx][colIdx] = readNextInt64(hasCost)
    inc caseNumber
    let answer = solveCase()
    appendInt64(caseNumber)
    outputBuffer.add('.')
    outputBuffer.add(' ')
    appendInt64(answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= FlushThreshold:
      flushOutput()
  flushOutput()

main()
