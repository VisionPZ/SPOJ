{.push checks: off.}
{.passC: "-O3".}

const
  MaxIntervals = 80
  MaxNodes = MaxIntervals + 1
  MaxRays = MaxIntervals * 2
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18

type
  Matrix = array[MaxIntervals * MaxIntervals, uint32]

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 64)
  mapValues: array[MaxNodes, int]
  unitNext: array[MaxRays, int]
  unitCurrent: array[MaxRays, int]
  unitStep: array[MaxRays, int]
  unitScratch: array[MaxRays, int]
  rayNext: array[MaxRays, int]
  rayCurrent: array[MaxRays, int]
  rayStep: array[MaxRays, int]
  rayScratch: array[MaxRays, int]
  intCurrent: array[MaxNodes, int]
  intStep: array[MaxNodes, int]
  intScratch: array[MaxNodes, int]
  matPool: array[3, Matrix]
  rowSums: array[MaxIntervals, uint64]

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  value = acc
  return true

proc appendLine(text: string) =
  outputBuffer.add(text)
  outputBuffer.add('\n')
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc appendIntLine(value: int) =
  var digits: array[16, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0:
      let quotient = remaining div 10
      digits[digitCount] = char(ord('0') + (remaining - quotient * 10))
      inc digitCount
      remaining = quotient
  for idx in countdown(digitCount - 1, 0):
    outputBuffer.add(digits[idx])
  outputBuffer.add('\n')
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc advanceFunctional[N: static[int]](
    nextArr: var array[N, int],
    currentArr: var array[N, int],
    stepArr: var array[N, int],
    scratchArr: var array[N, int],
    nodeCount: int,
    steps: int) =
  for i in 0 ..< nodeCount:
    currentArr[i] = i
    stepArr[i] = nextArr[i]
  var remainingSteps = steps
  while remainingSteps > 0:
    if (remainingSteps and 1) != 0:
      for i in 0 ..< nodeCount:
        let pos = currentArr[i]
        currentArr[i] = if pos < 0: -1 else: stepArr[pos]
    remainingSteps = remainingSteps shr 1
    if remainingSteps > 0:
      for i in 0 ..< nodeCount:
        let pos = stepArr[i]
        scratchArr[i] = if pos < 0: -1 else: stepArr[pos]
      for i in 0 ..< nodeCount:
        stepArr[i] = scratchArr[i]

proc multiplyMatrices(leftSlot, rightSlot, destSlot, size, modulus: int) =
  let modVal = uint64(modulus)
  for rowIdx in 0 ..< size:
    for colIdx in 0 ..< size:
      rowSums[colIdx] = 0'u64
    let rowBase = rowIdx * size
    for midIdx in 0 ..< size:
      let leftVal = matPool[leftSlot][rowBase + midIdx]
      if leftVal != 0'u32:
        let midBase = midIdx * size
        for colIdx in 0 ..< size:
          rowSums[colIdx] += uint64(leftVal * matPool[rightSlot][midBase + colIdx])
    for colIdx in 0 ..< size:
      matPool[destSlot][rowBase + colIdx] = uint32(rowSums[colIdx] mod modVal)

proc countFixedPoints(intervalCount, period, modulus: int): int =
  let rayCount = intervalCount * 2
  var hasUnitSlope = false
  for i in 0 ..< rayCount:
    unitNext[i] = -1
    rayNext[i] = -1

  for i in 0 ..< intervalCount:
    let startVal = mapValues[i]
    let endVal = mapValues[i + 1]
    let slope = endVal - startVal
    if slope == 1:
      hasUnitSlope = true
      unitNext[i * 2] = startVal * 2
      unitNext[i * 2 + 1] = startVal * 2 + 1
    elif slope == -1:
      hasUnitSlope = true
      unitNext[i * 2] = endVal * 2 + 1
      unitNext[i * 2 + 1] = endVal * 2

    if startVal < endVal:
      rayNext[i * 2] = startVal * 2
      rayNext[i * 2 + 1] = (endVal - 1) * 2 + 1
    elif startVal > endVal:
      rayNext[i * 2] = (startVal - 1) * 2 + 1
      rayNext[i * 2 + 1] = endVal * 2

  if hasUnitSlope:
    advanceFunctional(unitNext, unitCurrent, unitStep, unitScratch, rayCount, period)
    for i in 0 ..< intervalCount:
      if unitCurrent[i * 2] == i * 2:
        return -1

  var baseSlot = 0
  var resultSlot = 1
  var scratchSlot = 2
  let totalCells = intervalCount * intervalCount
  for idx in 0 ..< totalCells:
    matPool[baseSlot][idx] = 0'u32
  for i in 0 ..< intervalCount:
    var lowVal = mapValues[i]
    var highVal = mapValues[i + 1]
    if lowVal > highVal:
      let swapVal = lowVal
      lowVal = highVal
      highVal = swapVal
    let rowBase = i * intervalCount
    for j in lowVal ..< highVal:
      matPool[baseSlot][rowBase + j] = 1'u32

  var remainingSteps = period
  var hasResult = false
  while remainingSteps > 0:
    if (remainingSteps and 1) != 0:
      if not hasResult:
        for idx in 0 ..< totalCells:
          matPool[resultSlot][idx] = matPool[baseSlot][idx]
        hasResult = true
      else:
        multiplyMatrices(resultSlot, baseSlot, scratchSlot, intervalCount, modulus)
        let swapSlot = resultSlot
        resultSlot = scratchSlot
        scratchSlot = swapSlot
    remainingSteps = remainingSteps shr 1
    if remainingSteps > 0:
      multiplyMatrices(baseSlot, baseSlot, scratchSlot, intervalCount, modulus)
      let swapSlot = baseSlot
      baseSlot = scratchSlot
      scratchSlot = swapSlot

  var intervalTrace = 0
  for i in 0 ..< intervalCount:
    intervalTrace += int(matPool[resultSlot][i * intervalCount + i])
  intervalTrace = intervalTrace mod modulus

  advanceFunctional(rayNext, rayCurrent, rayStep, rayScratch, rayCount, period)
  var rayTrace = 0
  for i in 0 ..< rayCount:
    if rayCurrent[i] == i:
      inc rayTrace
  rayTrace = rayTrace mod modulus

  advanceFunctional(mapValues, intCurrent, intStep, intScratch, intervalCount + 1, period)
  var intFixed = 0
  for i in 0 .. intervalCount:
    if intCurrent[i] == i:
      inc intFixed
  intFixed = intFixed mod modulus

  result = intervalTrace - rayTrace + intFixed
  while result < 0:
    result += modulus
  while result >= modulus:
    result -= modulus

proc main() =
  inputData = readAllStdin()
  var intervalCount = 0
  while readNextInt(intervalCount) and intervalCount != 0:
    for i in 0 .. intervalCount:
      discard readNextInt(mapValues[i])
    var period = 0
    var modulus = 0
    discard readNextInt(period)
    discard readNextInt(modulus)
    let answer = countFixedPoints(intervalCount, period, modulus)
    if answer < 0:
      appendLine("Infinity")
    else:
      appendIntLine(answer)
  flushOutput()

main()
{.pop.}
