{.push checks: off.}
{.passC: "-O3".}

const
  modulus: int64 = 100000007
  fullCircleUnits = 360000
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  insertionThreshold = 64
  stampThreshold = 32768
  radixBits = 10
  radixBuckets = 1 shl radixBits
  radixMask = radixBuckets - 1
  maxPrimeFactors = 16
  maxDivisorCount = 256

proc loadInput(inputData: var string) =
  inputData = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let gotBytes = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
    if gotBytes <= 0:
      break
    totalBytes = totalBytes + gotBytes
  inputData.setLen(totalBytes)

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int64): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] != '-' and
      (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  if scanPos >= dataLen:
    return false
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    scanPos = scanPos + 1
  var totalValue: int64 = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    totalValue = totalValue * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos = scanPos + 1
  if isNegative:
    parsedValue = -totalValue
  else:
    parsedValue = totalValue
  return true

proc modPow(baseValue, exponentValue: int64): int64 =
  var powerResult: int64 = 1
  var currentBase = baseValue mod modulus
  var remainingExp = exponentValue
  while remainingExp > 0:
    if (remainingExp and 1) != 0:
      powerResult = (powerResult * currentBase) mod modulus
    currentBase = (currentBase * currentBase) mod modulus
    remainingExp = remainingExp shr 1
  return powerResult

proc sortAngles(
  angles: var seq[int32],
  pieceCount: int,
  scratch: var seq[int32],
  angleStamp: var seq[int32],
  currentStamp: var int32,
  buckets: var array[radixBuckets, int32]
) =
  if pieceCount <= insertionThreshold:
    for rightIdx in 1 ..< pieceCount:
      let keyAngle = angles[rightIdx]
      var insertIdx = rightIdx - 1
      while insertIdx >= 0 and angles[insertIdx] > keyAngle:
        angles[insertIdx + 1] = angles[insertIdx]
        insertIdx = insertIdx - 1
      angles[insertIdx + 1] = keyAngle
    return

  if pieceCount >= stampThreshold:
    if currentStamp == high(int32):
      for i in 0 ..< fullCircleUnits:
        angleStamp[i] = 0
      currentStamp = 0
    currentStamp = currentStamp + 1
    let stampMark = currentStamp
    for i in 0 ..< pieceCount:
      angleStamp[int(angles[i])] = stampMark
    var writeIdx = 0
    for angleVal in 0 ..< fullCircleUnits:
      if angleStamp[angleVal] == stampMark:
        angles[writeIdx] = int32(angleVal)
        writeIdx = writeIdx + 1
    return

  for b in 0 ..< radixBuckets:
    buckets[b] = 0
  for i in 0 ..< pieceCount:
    let lowDigit = int(angles[i]) and radixMask
    buckets[lowDigit] = buckets[lowDigit] + 1
  var runningOffset: int32 = 0
  for b in 0 ..< radixBuckets:
    let bucketSize = buckets[b]
    buckets[b] = runningOffset
    runningOffset = runningOffset + bucketSize
  for i in 0 ..< pieceCount:
    let angleVal = angles[i]
    let lowDigit = int(angleVal) and radixMask
    scratch[int(buckets[lowDigit])] = angleVal
    buckets[lowDigit] = buckets[lowDigit] + 1

  for b in 0 ..< radixBuckets:
    buckets[b] = 0
  for i in 0 ..< pieceCount:
    let highDigit = int(scratch[i]) shr radixBits
    buckets[highDigit] = buckets[highDigit] + 1
  runningOffset = 0
  for b in 0 ..< radixBuckets:
    let bucketSize = buckets[b]
    buckets[b] = runningOffset
    runningOffset = runningOffset + bucketSize
  for i in 0 ..< pieceCount:
    let angleVal = scratch[i]
    let highDigit = int(angleVal) shr radixBits
    angles[int(buckets[highDigit])] = angleVal
    buckets[highDigit] = buckets[highDigit] + 1

proc findPeriod(
  sortedAngles: seq[int32],
  pieceCount: int,
  gapValues: var seq[int32],
  prefixLen: var seq[int32]
): int =
  if pieceCount == 1:
    return 1
  if pieceCount == fullCircleUnits:
    return 1
  for i in 0 ..< pieceCount - 1:
    gapValues[i] = sortedAngles[i + 1] - sortedAngles[i]
  gapValues[pieceCount - 1] =
    sortedAngles[0] + int32(fullCircleUnits) - sortedAngles[pieceCount - 1]
  prefixLen[0] = 0
  var matchedLen = 0
  for idx in 1 ..< pieceCount:
    let currentGap = gapValues[idx]
    while matchedLen > 0 and currentGap != gapValues[matchedLen]:
      matchedLen = int(prefixLen[matchedLen - 1])
    if currentGap == gapValues[matchedLen]:
      matchedLen = matchedLen + 1
    prefixLen[idx] = int32(matchedLen)
  let candidatePeriod = pieceCount - int(prefixLen[pieceCount - 1])
  if pieceCount mod candidatePeriod == 0:
    return candidatePeriod
  return pieceCount

proc countPlates(
  symbolCount: int64,
  periodLen: int,
  symmetryCount: int,
  factorPrimes: var array[maxPrimeFactors, int],
  factorExps: var array[maxPrimeFactors, int],
  divValues: var array[maxDivisorCount, int],
  divTotients: var array[maxDivisorCount, int]
): int64 =
  let cycleBase = modPow(symbolCount, int64(periodLen))
  if symmetryCount == 1:
    return cycleBase

  var remaining = symmetryCount
  var factorCount = 0
  var divisor = 2
  while divisor * divisor <= remaining:
    if remaining mod divisor == 0:
      var exponent = 0
      while remaining mod divisor == 0:
        remaining = remaining div divisor
        exponent = exponent + 1
      factorPrimes[factorCount] = divisor
      factorExps[factorCount] = exponent
      factorCount = factorCount + 1
    divisor = divisor + 1
  if remaining > 1:
    factorPrimes[factorCount] = remaining
    factorExps[factorCount] = 1
    factorCount = factorCount + 1

  var divCount = 1
  divValues[0] = 1
  divTotients[0] = 1
  for factorIdx in 0 ..< factorCount:
    let primeVal = factorPrimes[factorIdx]
    let expVal = factorExps[factorIdx]
    let prevCount = divCount
    var primePower = 1
    var phiFactor = 1
    for expStep in 1 .. expVal:
      primePower = primePower * primeVal
      if expStep == 1:
        phiFactor = primeVal - 1
      else:
        phiFactor = phiFactor * primeVal
      for prevIdx in 0 ..< prevCount:
        divValues[divCount] = divValues[prevIdx] * primePower
        divTotients[divCount] = divTotients[prevIdx] * phiFactor
        divCount = divCount + 1

  var totalSum: int64 = 0
  for divIdx in 0 ..< divCount:
    let cycleCount = symmetryCount div divValues[divIdx]
    let termVal = modPow(cycleBase, int64(cycleCount))
    totalSum = (totalSum + int64(divTotients[divIdx]) * termVal) mod modulus

  let inverseSym = modPow(int64(symmetryCount), modulus - 2)
  return (totalSum * inverseSym) mod modulus

proc main() =
  var inputData = ""
  loadInput(inputData)
  var scanPos = 0

  var sortedAngles = newSeq[int32](fullCircleUnits)
  var scratchAngles = newSeq[int32](stampThreshold)
  var angleStamp = newSeq[int32](fullCircleUnits)
  var gapValues = newSeq[int32](fullCircleUnits)
  var prefixLen = newSeq[int32](fullCircleUnits)
  var currentStamp: int32 = 0
  var radixCount: array[radixBuckets, int32]
  var factorPrimes: array[maxPrimeFactors, int]
  var factorExps: array[maxPrimeFactors, int]
  var divValues: array[maxDivisorCount, int]
  var divTotients: array[maxDivisorCount, int]

  var outputBuffer = newStringOfCap(flushBlockBytes)
  var symbolCount: int64 = 0
  var rawPieceCount: int64 = 0

  while readNextInt(inputData, scanPos, symbolCount):
    if not readNextInt(inputData, scanPos, rawPieceCount):
      break
    if symbolCount < 0 or rawPieceCount < 0:
      break
    let pieceCount = int(rawPieceCount)
    for i in 0 ..< pieceCount:
      var rawAngle: int64 = 0
      discard readNextInt(inputData, scanPos, rawAngle)
      sortedAngles[i] = int32(rawAngle)

    var periodLen = 1
    if pieceCount != fullCircleUnits:
      sortAngles(
        sortedAngles, pieceCount, scratchAngles,
        angleStamp, currentStamp, radixCount
      )
      periodLen = findPeriod(sortedAngles, pieceCount, gapValues, prefixLen)

    let symmetryCount = pieceCount div periodLen
    let plateCount = countPlates(
      symbolCount, periodLen, symmetryCount,
      factorPrimes, factorExps, divValues, divTotients
    )
    outputBuffer.add($plateCount)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
