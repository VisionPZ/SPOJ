{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  customerCount = 4
  blockSize = 32
  quadCount = 4
  subBlockSize = 8
  peelThreshold = 47
  smallTableLimit = 5
  maxImpossibleArea = 128
  impossibleBuildLimit = 11
  maxBaseCount = 40

var
  smallReach: array[smallTableLimit + 1, uint64]
  impossibleArea: array[maxImpossibleArea + 1, bool]
  prefixArea: array[maxBaseCount + 1, int]
  remainingArea: array[customerCount, int]
  groups: array[customerCount, seq[int]]

proc readAllInput(): string =
  var line = ""
  result = ""
  while readLine(stdin, line):
    result.add line
    result.add '\n'

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digitCode = int(inputData[scanPos]) - firstDigitValue
    if digitCode < 0 or digitCode > 9:
      break
    value = value * 10 + digitCode
    inc scanPos
  return value

proc flushIfNeeded(outputBuffer: var string) =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc buildTables() =
  smallReach[0] = 1'u64
  for sideLength in 1..smallTableLimit:
    let shiftBits = sideLength * sideLength
    smallReach[sideLength] = smallReach[sideLength - 1] or (smallReach[sideLength - 1] shl shiftBits)
  var reachable: array[maxImpossibleArea + 1, bool]
  reachable[0] = true
  for sideLength in 1..impossibleBuildLimit:
    let squareArea = sideLength * sideLength
    var areaValue = maxImpossibleArea
    while areaValue >= squareArea:
      if reachable[areaValue - squareArea]:
        reachable[areaValue] = true
      dec areaValue
  for areaValue in 0..maxImpossibleArea:
    impossibleArea[areaValue] = not reachable[areaValue]
  prefixArea[0] = 0
  for sideLength in 1..maxBaseCount:
    prefixArea[sideLength] = prefixArea[sideLength - 1] + sideLength * sideLength

proc isImpossible(areaValue: int, nextSide: int): bool =
  if areaValue > prefixArea[nextSide]:
    return true
  if nextSide <= smallTableLimit:
    return ((smallReach[nextSide] shr areaValue) and 1'u64) == 0'u64
  if areaValue <= maxImpossibleArea:
    return impossibleArea[areaValue]
  return false

proc searchPartition(sideLength: int): bool =
  if sideLength == 0:
    return true
  let squareArea = sideLength * sideLength
  var order: array[customerCount, int] = [0, 1, 2, 3]
  for posIndex in 1..<customerCount:
    let currentCustomer = order[posIndex]
    var shiftIndex = posIndex - 1
    while shiftIndex >= 0 and remainingArea[order[shiftIndex]] < remainingArea[currentCustomer]:
      order[shiftIndex + 1] = order[shiftIndex]
      dec shiftIndex
    order[shiftIndex + 1] = currentCustomer
  var lastTriedArea = -1
  for posIndex in 0..<customerCount:
    let customerIndex = order[posIndex]
    let currentArea = remainingArea[customerIndex]
    if currentArea < squareArea or currentArea == lastTriedArea:
      continue
    let afterArea = currentArea - squareArea
    if isImpossible(afterArea, sideLength - 1):
      continue
    lastTriedArea = currentArea
    remainingArea[customerIndex] = afterArea
    groups[customerIndex].add sideLength
    if searchPartition(sideLength - 1):
      return true
    groups[customerIndex].setLen(groups[customerIndex].len - 1)
    remainingArea[customerIndex] = currentArea
  return false

proc peelFullBlock(topSide: int) =
  let startSide = topSide - (blockSize - 1)
  for blockIndex in 0..<quadCount:
    let blockBase = startSide + subBlockSize * blockIndex
    for customerIndex in 0..<customerCount:
      let pairOffset = (customerIndex + blockIndex) mod quadCount
      groups[customerIndex].add(blockBase + pairOffset)
      groups[customerIndex].add(blockBase + (subBlockSize - 1) - pairOffset)

proc sortGroup(items: var seq[int]) =
  let itemCount = items.len
  for posIndex in 1..<itemCount:
    let keyValue = items[posIndex]
    var shiftIndex = posIndex - 1
    while shiftIndex >= 0 and items[shiftIndex] > keyValue:
      items[shiftIndex + 1] = items[shiftIndex]
      dec shiftIndex
    items[shiftIndex + 1] = keyValue

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var remainingCount = nextInt(inputData, scanPos)
  if remainingCount <= 0:
    return
  buildTables()
  for customerIndex in 0..<customerCount:
    groups[customerIndex] = @[]
  while remainingCount >= peelThreshold or remainingCount == blockSize:
    peelFullBlock(remainingCount)
    remainingCount -= blockSize
  if remainingCount > 0:
    let totalArea = (remainingCount * (remainingCount + 1) * (2 * remainingCount + 1)) div 6
    let targetArea = totalArea div customerCount
    for customerIndex in 0..<customerCount:
      remainingArea[customerIndex] = targetArea
    discard searchPartition(remainingCount)
  var outputBuffer = ""
  for customerIndex in 0..<customerCount:
    if customerIndex > 0:
      outputBuffer.add ' '
    outputBuffer.add $groups[customerIndex].len
  outputBuffer.add '\n'
  flushIfNeeded(outputBuffer)
  for customerIndex in 0..<customerCount:
    sortGroup(groups[customerIndex])
    let itemCount = groups[customerIndex].len
    for itemIndex in 0..<itemCount:
      if itemIndex > 0:
        outputBuffer.add ' '
      outputBuffer.add $groups[customerIndex][itemIndex]
    outputBuffer.add '\n'
    flushIfNeeded(outputBuffer)
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
