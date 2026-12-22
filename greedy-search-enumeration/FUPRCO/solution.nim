{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  minusCode = 45
  fastRadixBits = 11
  fastRadixBuckets = 1 shl fastRadixBits
  fastRadixMask = fastRadixBuckets - 1
  fastRadixPasses = 3
  fastRadixLimit = 1'i64 shl 33
  fullRadixBits = 10
  fullRadixBuckets = 1 shl fullRadixBits
  fullRadixMask = fullRadixBuckets - 1
  fullRadixPasses = 7
  signFlipMask = 0x8000000000000000'u64

type
  ContestRound = object
    midSum: int64
    startTime: int64
    endTime: int64
    duration: int64

proc readAllInput(): string =
  var capacity = readChunkBytes
  var inputData = newString(capacity)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > capacity:
      capacity = capacity * 2
      inputData.setLen(capacity)
    let bytesRead = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes = totalBytes + bytesRead
  inputData.setLen(totalBytes)
  result = inputData

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if (code >= firstDigitCode and code <= lastDigitCode) or code == minusCode:
      break
    inc scanPos
  var negative = false
  if scanPos < totalLen and ord(inputData[scanPos]) == minusCode:
    negative = true
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < firstDigitCode or code > lastDigitCode:
      break
    value = value * 10 + int64(code - firstDigitCode)
    inc scanPos
  if negative:
    result = -value
  else:
    result = value

proc appendBuffered(outputBuffer: var string, text: string) =
  outputBuffer.add(text)
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc fastRadixSortRounds(rounds: var seq[ContestRound], roundCount: int) =
  var scratch = newSeq[ContestRound](roundCount)
  var counts: array[fastRadixBuckets, int]
  var shiftBits = 0
  for passIdx in 0 ..< fastRadixPasses:
    for bucketIdx in 0 ..< fastRadixBuckets:
      counts[bucketIdx] = 0
    if (passIdx and 1) == 0:
      for itemIdx in 0 ..< roundCount:
        let bucket = int((rounds[itemIdx].midSum shr shiftBits) and fastRadixMask)
        inc counts[bucket]
      var runningSum = 0
      for bucketIdx in 0 ..< fastRadixBuckets:
        let bucketCount = counts[bucketIdx]
        counts[bucketIdx] = runningSum
        runningSum = runningSum + bucketCount
      for itemIdx in 0 ..< roundCount:
        let bucket = int((rounds[itemIdx].midSum shr shiftBits) and fastRadixMask)
        let destPos = counts[bucket]
        scratch[destPos] = rounds[itemIdx]
        counts[bucket] = destPos + 1
    else:
      for itemIdx in 0 ..< roundCount:
        let bucket = int((scratch[itemIdx].midSum shr shiftBits) and fastRadixMask)
        inc counts[bucket]
      var runningSum = 0
      for bucketIdx in 0 ..< fastRadixBuckets:
        let bucketCount = counts[bucketIdx]
        counts[bucketIdx] = runningSum
        runningSum = runningSum + bucketCount
      for itemIdx in 0 ..< roundCount:
        let bucket = int((scratch[itemIdx].midSum shr shiftBits) and fastRadixMask)
        let destPos = counts[bucket]
        rounds[destPos] = scratch[itemIdx]
        counts[bucket] = destPos + 1
    shiftBits = shiftBits + fastRadixBits
  if (fastRadixPasses and 1) == 1:
    for itemIdx in 0 ..< roundCount:
      rounds[itemIdx] = scratch[itemIdx]

proc fullRadixSortRounds(rounds: var seq[ContestRound], roundCount: int) =
  var scratch = newSeq[ContestRound](roundCount)
  var counts: array[fullRadixBuckets, int]
  var shiftBits = 0
  for passIdx in 0 ..< fullRadixPasses:
    for bucketIdx in 0 ..< fullRadixBuckets:
      counts[bucketIdx] = 0
    if (passIdx and 1) == 0:
      for itemIdx in 0 ..< roundCount:
        let unsignedKey = cast[uint64](rounds[itemIdx].midSum) xor signFlipMask
        let bucket = int((unsignedKey shr shiftBits) and uint64(fullRadixMask))
        inc counts[bucket]
      var runningSum = 0
      for bucketIdx in 0 ..< fullRadixBuckets:
        let bucketCount = counts[bucketIdx]
        counts[bucketIdx] = runningSum
        runningSum = runningSum + bucketCount
      for itemIdx in 0 ..< roundCount:
        let unsignedKey = cast[uint64](rounds[itemIdx].midSum) xor signFlipMask
        let bucket = int((unsignedKey shr shiftBits) and uint64(fullRadixMask))
        let destPos = counts[bucket]
        scratch[destPos] = rounds[itemIdx]
        counts[bucket] = destPos + 1
    else:
      for itemIdx in 0 ..< roundCount:
        let unsignedKey = cast[uint64](scratch[itemIdx].midSum) xor signFlipMask
        let bucket = int((unsignedKey shr shiftBits) and uint64(fullRadixMask))
        inc counts[bucket]
      var runningSum = 0
      for bucketIdx in 0 ..< fullRadixBuckets:
        let bucketCount = counts[bucketIdx]
        counts[bucketIdx] = runningSum
        runningSum = runningSum + bucketCount
      for itemIdx in 0 ..< roundCount:
        let unsignedKey = cast[uint64](scratch[itemIdx].midSum) xor signFlipMask
        let bucket = int((unsignedKey shr shiftBits) and uint64(fullRadixMask))
        let destPos = counts[bucket]
        rounds[destPos] = scratch[itemIdx]
        counts[bucket] = destPos + 1
    shiftBits = shiftBits + fullRadixBits
  if (fullRadixPasses and 1) == 1:
    for itemIdx in 0 ..< roundCount:
      rounds[itemIdx] = scratch[itemIdx]

proc tryPlaceOne(roundItem: ContestRound, hasCurrent: bool, currentTime: int64,
                 nextTime: var int64): bool =
  let chosenStart =
    if hasCurrent and currentTime > roundItem.startTime: currentTime
    else: roundItem.startTime
  let chosenEnd = chosenStart + roundItem.duration
  if chosenEnd > roundItem.endTime:
    return false
  nextTime = chosenEnd
  result = true

proc tryPlacePair(firstRound, secondRound: ContestRound, hasCurrent: bool,
                  currentTime: int64, nextTime: var int64): bool =
  var middleTime: int64 = 0
  if not tryPlaceOne(firstRound, hasCurrent, currentTime, middleTime):
    return false
  result = tryPlaceOne(secondRound, true, middleTime, nextTime)

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let roundCount = int(nextInt64(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes)
  if roundCount <= 0:
    appendBuffered(outputBuffer, "YES\n")
    flushBuffer(outputBuffer)
    return
  var rounds = newSeq[ContestRound](roundCount)
  var activeCount = 0
  var invalidInput = false
  var useFullRadix = false
  for roundIdx in 0 ..< roundCount:
    let startTime = nextInt64(inputData, scanPos)
    let endTime = nextInt64(inputData, scanPos)
    let duration = nextInt64(inputData, scanPos)
    if duration < 0 or endTime - startTime < duration:
      invalidInput = true
      break
    if duration == 0:
      continue
    let midSum = startTime + endTime
    if midSum < 0 or midSum >= fastRadixLimit:
      useFullRadix = true
    rounds[activeCount] = ContestRound(
      midSum: midSum,
      startTime: startTime,
      endTime: endTime,
      duration: duration
    )
    inc activeCount
  if invalidInput:
    appendBuffered(outputBuffer, "NO\n")
    flushBuffer(outputBuffer)
    return
  if activeCount == 0:
    appendBuffered(outputBuffer, "YES\n")
    flushBuffer(outputBuffer)
    return
  var alreadySorted = true
  for roundIdx in 1 ..< activeCount:
    if rounds[roundIdx].midSum < rounds[roundIdx - 1].midSum:
      alreadySorted = false
      break
  if not alreadySorted:
    if useFullRadix:
      fullRadixSortRounds(rounds, activeCount)
    else:
      fastRadixSortRounds(rounds, activeCount)
  var hasCurrent = false
  var currentTime: int64 = 0
  var possible = true
  var groupStart = 0
  while groupStart < activeCount:
    var groupEnd = groupStart + 1
    while groupEnd < activeCount and rounds[groupEnd].midSum == rounds[groupStart].midSum:
      inc groupEnd
    let groupSize = groupEnd - groupStart
    if groupSize == 1:
      var placedEnd: int64 = 0
      if not tryPlaceOne(rounds[groupStart], hasCurrent, currentTime, placedEnd):
        possible = false
        break
      currentTime = placedEnd
      hasCurrent = true
    elif groupSize == 2:
      var endFirstOrder: int64 = 0
      var endSecondOrder: int64 = 0
      let okFirst = tryPlacePair(rounds[groupStart], rounds[groupStart + 1],
                                 hasCurrent, currentTime, endFirstOrder)
      let okSecond = tryPlacePair(rounds[groupStart + 1], rounds[groupStart],
                                  hasCurrent, currentTime, endSecondOrder)
      if not okFirst and not okSecond:
        possible = false
        break
      if okFirst and okSecond:
        currentTime = if endFirstOrder < endSecondOrder: endFirstOrder else: endSecondOrder
      elif okFirst:
        currentTime = endFirstOrder
      else:
        currentTime = endSecondOrder
      hasCurrent = true
    else:
      possible = false
      break
    groupStart = groupEnd
  if possible:
    appendBuffered(outputBuffer, "YES\n")
  else:
    appendBuffered(outputBuffer, "NO\n")
  flushBuffer(outputBuffer)

solve()
