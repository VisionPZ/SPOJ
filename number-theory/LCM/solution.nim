{.push checks: off.}
{.passC: "-O3".}

const
  maxPointerCount = 40
  radixTwo = 6
  radixThree = 4
  radixFive = 3
  smallStateCount = radixTwo * radixThree * radixFive
  largePrimeCount = 9
  largeStateCount = 1 shl largePrimeCount
  totalStateCount = smallStateCount * largeStateCount
  totalTableCapacity = 300000
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  largePrimes: array[largePrimeCount, int64] = [
    7'i64, 11'i64, 13'i64, 17'i64, 19'i64, 23'i64, 29'i64, 31'i64, 37'i64
  ]

proc readAllInput(): string =
  result = ""
  var line = ""
  while readLine(stdin, line):
    result.add(line)
    result.add(' ')

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc(scanPos)
  var value = 0'i64
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10'i64 + int64(digit)
    inc(scanPos)
  return value

proc sortStatesByLcm(stateLcm: seq[int64], sortedStates: var seq[int]) =
  let count = sortedStates.len
  var scratch = newSeq[int](count)
  var width = 1
  while width < count:
    var leftStart = 0
    while leftStart < count:
      let mid = min(leftStart + width, count)
      let rightEnd = min(leftStart + width + width, count)
      var leftIndex = leftStart
      var rightIndex = mid
      var writeIndex = leftStart
      while leftIndex < mid and rightIndex < rightEnd:
        if stateLcm[sortedStates[leftIndex]] <= stateLcm[sortedStates[rightIndex]]:
          scratch[writeIndex] = sortedStates[leftIndex]
          inc(leftIndex)
        else:
          scratch[writeIndex] = sortedStates[rightIndex]
          inc(rightIndex)
        inc(writeIndex)
      while leftIndex < mid:
        scratch[writeIndex] = sortedStates[leftIndex]
        inc(leftIndex)
        inc(writeIndex)
      while rightIndex < rightEnd:
        scratch[writeIndex] = sortedStates[rightIndex]
        inc(rightIndex)
        inc(writeIndex)
      leftStart = rightEnd
    swap(sortedStates, scratch)
    width = width + width

proc precomputeTables(
  tableStart: var array[maxPointerCount + 1, int],
  tableLen: var array[maxPointerCount + 1, int],
  maxLcmForN: var array[maxPointerCount + 1, int64],
  tableLcm: var seq[int64],
  tableSuffix: var seq[int64]
) =
  var powTwo: array[radixTwo, int64]
  var powThree: array[radixThree, int64]
  var powFive: array[radixFive, int64]
  powTwo[0] = 1'i64
  for expTwo in 1 ..< radixTwo:
    powTwo[expTwo] = powTwo[expTwo - 1] * 2'i64
  powThree[0] = 1'i64
  for expThree in 1 ..< radixThree:
    powThree[expThree] = powThree[expThree - 1] * 3'i64
  powFive[0] = 1'i64
  for expFive in 1 ..< radixFive:
    powFive[expFive] = powFive[expFive - 1] * 5'i64

  var largeProduct: array[largeStateCount, int64]
  for mask in 0 ..< largeStateCount:
    var product = 1'i64
    for bitIndex in 0 ..< largePrimeCount:
      if (mask and (1 shl bitIndex)) != 0:
        product = product * largePrimes[bitIndex]
    largeProduct[mask] = product

  var stateLcm = newSeq[int64](totalStateCount)
  var sortedStates = newSeq[int](totalStateCount)
  for expTwo in 0 ..< radixTwo:
    for expThree in 0 ..< radixThree:
      for expFive in 0 ..< radixFive:
        let smallIndex = (expTwo * radixThree + expThree) * radixFive + expFive
        let smallValue = powTwo[expTwo] * powThree[expThree] * powFive[expFive]
        let baseState = smallIndex shl largePrimeCount
        for mask in 0 ..< largeStateCount:
          let stateId = baseState or mask
          stateLcm[stateId] = smallValue * largeProduct[mask]
          sortedStates[stateId] = stateId

  sortStatesByLcm(stateLcm, sortedStates)

  var counts = newSeq[int64](totalStateCount)
  var nextCounts = newSeq[int64](totalStateCount)
  var smallNext: array[smallStateCount, int]
  counts[0] = 1'i64
  var writePos = 0

  for pointerValue in 1 .. maxPointerCount:
    var remaining = pointerValue
    var itemExpTwo = 0
    while (remaining mod 2) == 0:
      remaining = remaining div 2
      inc(itemExpTwo)
    var itemExpThree = 0
    while (remaining mod 3) == 0:
      remaining = remaining div 3
      inc(itemExpThree)
    var itemExpFive = 0
    while (remaining mod 5) == 0:
      remaining = remaining div 5
      inc(itemExpFive)
    var itemMask = 0
    for bitIndex in 0 ..< largePrimeCount:
      if remaining == int(largePrimes[bitIndex]):
        itemMask = 1 shl bitIndex
        break

    for expTwo in 0 ..< radixTwo:
      let mergedTwo = if expTwo > itemExpTwo: expTwo else: itemExpTwo
      for expThree in 0 ..< radixThree:
        let mergedThree = if expThree > itemExpThree: expThree else: itemExpThree
        for expFive in 0 ..< radixFive:
          let mergedFive = if expFive > itemExpFive: expFive else: itemExpFive
          let srcSmall = (expTwo * radixThree + expThree) * radixFive + expFive
          let dstSmall = (mergedTwo * radixThree + mergedThree) * radixFive + mergedFive
          smallNext[srcSmall] = dstSmall

    for stateId in 0 ..< totalStateCount:
      nextCounts[stateId] = counts[stateId]

    for smallIndex in 0 ..< smallStateCount:
      let srcBase = smallIndex shl largePrimeCount
      let dstBase = smallNext[smallIndex] shl largePrimeCount
      for mask in 0 ..< largeStateCount:
        let ways = counts[srcBase or mask]
        if ways != 0'i64:
          let dstState = dstBase or (mask or itemMask)
          nextCounts[dstState] += ways

    swap(counts, nextCounts)

    let startPos = writePos
    for rank in 0 ..< totalStateCount:
      let stateId = sortedStates[rank]
      let rawWays = counts[stateId]
      let ways = if stateId == 0: rawWays - 1'i64 else: rawWays
      if ways > 0'i64:
        tableLcm[writePos] = stateLcm[stateId]
        tableSuffix[writePos] = ways
        inc(writePos)

    let length = writePos - startPos
    tableStart[pointerValue] = startPos
    tableLen[pointerValue] = length
    maxLcmForN[pointerValue] = tableLcm[writePos - 1]

    var idx = writePos - 2
    while idx >= startPos:
      tableSuffix[idx] += tableSuffix[idx + 1]
      dec(idx)

proc countSubsets(
  pointerCount: int,
  targetLcm: int64,
  tableStart: array[maxPointerCount + 1, int],
  tableLen: array[maxPointerCount + 1, int],
  maxLcmForN: array[maxPointerCount + 1, int64],
  tableLcm: seq[int64],
  tableSuffix: seq[int64]
): int64 =
  if targetLcm > maxLcmForN[pointerCount]:
    return 0'i64
  var leftIndex = tableStart[pointerCount]
  var rightIndex = leftIndex + tableLen[pointerCount] - 1
  while leftIndex < rightIndex:
    let midIndex = leftIndex + ((rightIndex - leftIndex) shr 1)
    if tableLcm[midIndex] >= targetLcm:
      rightIndex = midIndex
    else:
      leftIndex = midIndex + 1
  return tableSuffix[leftIndex]

proc main() =
  var tableStart: array[maxPointerCount + 1, int]
  var tableLen: array[maxPointerCount + 1, int]
  var maxLcmForN: array[maxPointerCount + 1, int64]
  var tableLcm = newSeq[int64](totalTableCapacity)
  var tableSuffix = newSeq[int64](totalTableCapacity)
  precomputeTables(tableStart, tableLen, maxLcmForN, tableLcm, tableSuffix)

  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = int(nextInt64(inputData, scanPos))
  var outputBuffer = ""
  for caseNumber in 1 .. caseCount:
    let pointerCount = int(nextInt64(inputData, scanPos))
    let targetLcm = nextInt64(inputData, scanPos)
    let answer = countSubsets(
      pointerCount,
      targetLcm,
      tableStart,
      tableLen,
      maxLcmForN,
      tableLcm,
      tableSuffix
    )
    outputBuffer.add("Case #")
    outputBuffer.add($caseNumber)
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
