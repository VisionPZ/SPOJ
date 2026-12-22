{.push checks: off.}
{.passC: "-O3".}

const
  inputChunkBytes = 1 shl 20
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  radixBits = 10
  radixSize = 1 shl radixBits
  radixMask = radixSize - 1
  maxRadixPasses = 3
  initialCustomerCap = 100005
  initialAdCap = 500005
  ownerShift = 30
  lengthMask = (1'i64 shl 30) - 1'i64

var
  inputBuffer: array[inputChunkBytes, char]
  inputPos = 0
  inputLen = 0
  outputBuffer = newStringOfCap(flushBlockBytes + 64)
  clicksPrimary = newSeq[int32](initialAdCap)
  clicksScratch = newSeq[int32](initialAdCap)
  packedPrimary = newSeq[int64](initialAdCap)
  packedScratch = newSeq[int64](initialAdCap)
  bucketCounts: array[radixSize, int32]
  visitedCaseId = newSeq[int32](initialCustomerCap)
  customerSeen = newSeq[int32](initialCustomerCap)
  rankPrefixSum = newSeq[int64](initialAdCap)

proc refillInput(): bool {.inline.} =
  inputLen = readBuffer(stdin, addr inputBuffer[0], inputChunkBytes)
  inputPos = 0
  result = inputLen > 0

proc nextInt(value: var int32): bool {.inline.} =
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    let ch = int(inputBuffer[inputPos])
    if ch >= firstDigitValue and ch <= firstDigitValue + 9:
      break
    inputPos += 1
  var parsed = 0'i32
  while true:
    let ch = int(inputBuffer[inputPos])
    if ch < firstDigitValue or ch > firstDigitValue + 9:
      break
    parsed = parsed * 10'i32 + int32(ch - firstDigitValue)
    inputPos += 1
    if inputPos >= inputLen:
      if not refillInput():
        break
  value = parsed
  result = true

proc flushOutput() {.inline.} =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc ensureAdCapacity(needed: int) =
  if needed <= clicksPrimary.len:
    return
  var newCap = clicksPrimary.len
  while newCap < needed:
    newCap = newCap * 2
  clicksPrimary.setLen(newCap)
  clicksScratch.setLen(newCap)
  packedPrimary.setLen(newCap)
  packedScratch.setLen(newCap)
  rankPrefixSum.setLen(newCap)

proc radixPass(adCount, shiftAmount: int;
               srcKeys, dstKeys: var seq[int32];
               srcPacked, dstPacked: var seq[int64]) =
  for bucketIdx in 0..<radixSize:
    bucketCounts[bucketIdx] = 0
  for itemIdx in 0..<adCount:
    let bucketIdx = int((srcKeys[itemIdx] shr shiftAmount) and radixMask)
    bucketCounts[bucketIdx] += 1
  var runningOffset = 0'i32
  for bucketIdx in 0..<radixSize:
    let bucketFreq = bucketCounts[bucketIdx]
    bucketCounts[bucketIdx] = runningOffset
    runningOffset += bucketFreq
  for itemIdx in 0..<adCount:
    let keyVal = srcKeys[itemIdx]
    let bucketIdx = int((keyVal shr shiftAmount) and radixMask)
    let targetPos = int(bucketCounts[bucketIdx])
    bucketCounts[bucketIdx] = int32(targetPos + 1)
    dstKeys[targetPos] = keyVal
    dstPacked[targetPos] = srcPacked[itemIdx]

proc sortByKeys(adCount: int; maxKey: int32; startInScratch: bool): bool =
  var inScratch = startInScratch
  for passIdx in 0..<maxRadixPasses:
    let shiftAmount = passIdx * radixBits
    if passIdx > 0 and maxKey < int32(1 shl shiftAmount):
      break
    if inScratch:
      radixPass(adCount, shiftAmount, clicksScratch, clicksPrimary, packedScratch, packedPrimary)
      inScratch = false
    else:
      radixPass(adCount, shiftAmount, clicksPrimary, clicksScratch, packedPrimary, packedScratch)
      inScratch = true
  result = inScratch

proc accumulateWithStamp(packedData: openArray[int64]; adCount: int; caseId: int32): int =
  var maxRank = 0
  for itemIdx in countdown(adCount - 1, 0):
    let entry = packedData[itemIdx]
    let ownerId = int(entry shr ownerShift)
    let descLength = entry and lengthMask
    var rankVal: int32
    if visitedCaseId[ownerId] != caseId:
      visitedCaseId[ownerId] = caseId
      rankVal = 1
    else:
      rankVal = customerSeen[ownerId] + 1
    customerSeen[ownerId] = rankVal
    let rankIdx = int(rankVal)
    if rankIdx > maxRank:
      maxRank = rankIdx
    rankPrefixSum[rankIdx] += descLength
  result = maxRank

proc accumulateGrouped(packedData: openArray[int64]; adCount: int): int =
  var maxRank = 0
  var prevOwner = -1'i32
  var rankVal = 0
  for itemIdx in countdown(adCount - 1, 0):
    let entry = packedData[itemIdx]
    let ownerId = int32(entry shr ownerShift)
    let descLength = entry and lengthMask
    if ownerId != prevOwner:
      prevOwner = ownerId
      rankVal = 1
    else:
      rankVal += 1
    if rankVal > maxRank:
      maxRank = rankVal
    rankPrefixSum[rankVal] += descLength
  result = maxRank

proc solveAll() =
  var testCount = 0'i32
  if not nextInt(testCount):
    return
  for caseIndex in 1..int(testCount):
    var customerCount, adCount, queryCount: int32
    if not nextInt(customerCount):
      break
    if not nextInt(adCount):
      break
    if not nextInt(queryCount):
      break
    let totalAds = int(adCount)
    ensureAdCapacity(totalAds + 1)
    var maxClicks = 0'i32
    var maxOwner = 0'i32
    for itemIdx in 0..<totalAds:
      var ownerId, clickCount, descLength: int32
      discard nextInt(ownerId)
      discard nextInt(clickCount)
      discard nextInt(descLength)
      clicksPrimary[itemIdx] = clickCount
      packedPrimary[itemIdx] = (int64(ownerId) shl ownerShift) or int64(descLength)
      if clickCount > maxClicks:
        maxClicks = clickCount
      if ownerId > maxOwner:
        maxOwner = ownerId
    var maxRank = 0
    if totalAds > 0:
      var inScratch = sortByKeys(totalAds, maxClicks, false)
      if int(maxOwner) < visitedCaseId.len:
        if inScratch:
          maxRank = accumulateWithStamp(packedScratch, totalAds, int32(caseIndex))
        else:
          maxRank = accumulateWithStamp(packedPrimary, totalAds, int32(caseIndex))
      else:
        if inScratch:
          for itemIdx in 0..<totalAds:
            clicksScratch[itemIdx] = int32(packedScratch[itemIdx] shr ownerShift)
        else:
          for itemIdx in 0..<totalAds:
            clicksPrimary[itemIdx] = int32(packedPrimary[itemIdx] shr ownerShift)
        inScratch = sortByKeys(totalAds, maxOwner, inScratch)
        if inScratch:
          maxRank = accumulateGrouped(packedScratch, totalAds)
        else:
          maxRank = accumulateGrouped(packedPrimary, totalAds)
      for rankIdx in 1..maxRank:
        rankPrefixSum[rankIdx] += rankPrefixSum[rankIdx - 1]
    outputBuffer.add "Case #"
    outputBuffer.add $caseIndex
    outputBuffer.add ":\n"
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
    for queryIdx in 0..<int(queryCount):
      var topLimit: int32
      discard nextInt(topLimit)
      let clampedRank = if int(topLimit) > maxRank: maxRank else: int(topLimit)
      outputBuffer.add $rankPrefixSum[clampedRank]
      outputBuffer.add '\n'
      if outputBuffer.len >= flushBlockBytes:
        flushOutput()
    for rankIdx in 0..maxRank:
      rankPrefixSum[rankIdx] = 0
  flushOutput()

solveAll()
