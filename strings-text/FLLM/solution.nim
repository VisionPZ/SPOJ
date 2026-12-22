{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  asciiZero = 48
  asciiNine = 57
  asciiMinus = 45
  radixMask = 65535'u64
  radixBuckets = 65536
  signBias = 0x80000000'u32
  directSpanLimit = 2000000'i64
  lowMask32 = 0xFFFFFFFF'u64

var
  inputData = ""
  inputLength = 0
  scanPos = 0
  outputBuffer = newStringOfCap(flushBlockBytes + 64)
  digitScratch: array[16, char]
  radixCounts: array[radixBuckets, int32]

proc loadInput() =
  var totalRead = 0
  while true:
    inputData.setLen(totalRead + readChunkBytes)
    let bytesRead = stdin.readBuffer(addr inputData[totalRead], readChunkBytes)
    totalRead += bytesRead
    if bytesRead < readChunkBytes:
      break
  inputData.setLen(totalRead)
  inputLength = totalRead

proc nextInt32(): int32 =
  while scanPos < inputLength and int(inputData[scanPos]) <= 32:
    scanPos += 1
  var isNegative = false
  if scanPos < inputLength and int(inputData[scanPos]) == asciiMinus:
    isNegative = true
    scanPos += 1
  var value: int64 = 0
  while scanPos < inputLength:
    let charCode = int(inputData[scanPos])
    if charCode < asciiZero or charCode > asciiNine:
      break
    value = value * 10 + int64(charCode - asciiZero)
    scanPos += 1
  if isNegative:
    return int32(-value)
  return int32(value)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendValue(value: int32, needSpace: bool) =
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()
  if needSpace:
    outputBuffer.add(' ')
  if value == 0'i32:
    outputBuffer.add('0')
    return
  var magnitude: uint32
  if value < 0'i32:
    outputBuffer.add('-')
    magnitude = uint32(-int64(value))
  else:
    magnitude = uint32(value)
  var digitCount = 0
  while magnitude > 0'u32:
    let nextMagnitude = magnitude div 10'u32
    digitScratch[digitCount] = char(asciiZero + int(magnitude - nextMagnitude * 10'u32))
    magnitude = nextMagnitude
    digitCount += 1
  var writeIndex = digitCount - 1
  while writeIndex >= 0:
    outputBuffer.add(digitScratch[writeIndex])
    writeIndex -= 1

proc induceSort(text: seq[int32], suffixArray: var seq[int32], isTypeS: seq[bool],
                bucketCounts: seq[int32], bucketPtr: var seq[int32],
                textLen: int, alphabetSize: int) =
  var prefixSum = 0'i32
  for symbol in 0 ..< alphabetSize:
    bucketPtr[symbol] = prefixSum
    prefixSum += bucketCounts[symbol]
  for i in 0 ..< textLen:
    let prevPos = int(suffixArray[i]) - 1
    if prevPos >= 0 and not isTypeS[prevPos]:
      let symbol = int(text[prevPos])
      let destIndex = int(bucketPtr[symbol])
      suffixArray[destIndex] = int32(prevPos)
      bucketPtr[symbol] = int32(destIndex + 1)
  prefixSum = 0'i32
  for symbol in 0 ..< alphabetSize:
    prefixSum += bucketCounts[symbol]
    bucketPtr[symbol] = prefixSum
  for i in countdown(textLen - 1, 0):
    let prevPos = int(suffixArray[i]) - 1
    if prevPos >= 0 and isTypeS[prevPos]:
      let symbol = int(text[prevPos])
      let destIndex = int(bucketPtr[symbol]) - 1
      suffixArray[destIndex] = int32(prevPos)
      bucketPtr[symbol] = int32(destIndex)

proc buildSuffixArray(text: seq[int32], suffixArray: var seq[int32], alphabetSize: int) =
  let textLen = text.len
  if textLen == 0:
    return
  if textLen == 1:
    suffixArray[0] = 0'i32
    return
  var isTypeS = newSeq[bool](textLen)
  isTypeS[textLen - 1] = true
  for i in countdown(textLen - 2, 0):
    if text[i] < text[i + 1]:
      isTypeS[i] = true
    elif text[i] > text[i + 1]:
      isTypeS[i] = false
    else:
      isTypeS[i] = isTypeS[i + 1]
  var bucketCounts = newSeq[int32](alphabetSize)
  for i in 0 ..< textLen:
    bucketCounts[int(text[i])] += 1'i32
  var bucketPtr = newSeq[int32](alphabetSize)
  var prefixSum = 0'i32
  for symbol in 0 ..< alphabetSize:
    prefixSum += bucketCounts[symbol]
    bucketPtr[symbol] = prefixSum
  for i in 0 ..< textLen:
    suffixArray[i] = -1'i32
  for i in 1 ..< textLen:
    if isTypeS[i] and not isTypeS[i - 1]:
      let symbol = int(text[i])
      let destIndex = int(bucketPtr[symbol]) - 1
      suffixArray[destIndex] = int32(i)
      bucketPtr[symbol] = int32(destIndex)
  induceSort(text, suffixArray, isTypeS, bucketCounts, bucketPtr, textLen, alphabetSize)
  var lmsCount = 0
  for i in 0 ..< textLen:
    let cardPos = int(suffixArray[i])
    if cardPos > 0 and isTypeS[cardPos] and not isTypeS[cardPos - 1]:
      suffixArray[lmsCount] = int32(cardPos)
      lmsCount += 1
  for i in lmsCount ..< textLen:
    suffixArray[i] = -1'i32
  var nameCount = 0'i32
  var prevPos = -1
  for i in 0 ..< lmsCount:
    let curPos = int(suffixArray[i])
    var isDifferent = false
    if prevPos == -1:
      isDifferent = true
    else:
      var offset = 0
      while true:
        if prevPos + offset >= textLen or curPos + offset >= textLen:
          isDifferent = (prevPos + offset) != (curPos + offset)
          break
        let prevSymbol = text[prevPos + offset]
        let curSymbol = text[curPos + offset]
        let prevS = isTypeS[prevPos + offset]
        let curS = isTypeS[curPos + offset]
        if prevSymbol != curSymbol or prevS != curS:
          isDifferent = true
          break
        if offset > 0:
          let prevLms = prevS and not isTypeS[prevPos + offset - 1]
          let curLms = curS and not isTypeS[curPos + offset - 1]
          if prevLms or curLms:
            isDifferent = prevLms != curLms
            break
        offset += 1
    if isDifferent:
      if prevPos != -1:
        nameCount += 1'i32
      prevPos = curPos
    suffixArray[lmsCount + (curPos shr 1)] = nameCount
  let nextAlphabet = int(nameCount) + 1
  var reducedText = newSeq[int32](lmsCount)
  var writeIndex = 0
  for i in lmsCount ..< textLen:
    if suffixArray[i] >= 0'i32:
      reducedText[writeIndex] = suffixArray[i]
      writeIndex += 1
  var reducedSa = newSeq[int32](lmsCount)
  if nextAlphabet < lmsCount:
    buildSuffixArray(reducedText, reducedSa, nextAlphabet)
  else:
    for i in 0 ..< lmsCount:
      reducedSa[int(reducedText[i])] = int32(i)
  var lmsOrder = newSeq[int32](lmsCount)
  writeIndex = 0
  for i in 1 ..< textLen:
    if isTypeS[i] and not isTypeS[i - 1]:
      lmsOrder[writeIndex] = int32(i)
      writeIndex += 1
  var sortedLms = newSeq[int32](lmsCount)
  for i in 0 ..< lmsCount:
    sortedLms[i] = lmsOrder[int(reducedSa[i])]
  prefixSum = 0'i32
  for symbol in 0 ..< alphabetSize:
    prefixSum += bucketCounts[symbol]
    bucketPtr[symbol] = prefixSum
  for i in 0 ..< textLen:
    suffixArray[i] = -1'i32
  for i in countdown(lmsCount - 1, 0):
    let cardPos = int(sortedLms[i])
    let symbol = int(text[cardPos])
    let destIndex = int(bucketPtr[symbol]) - 1
    suffixArray[destIndex] = int32(cardPos)
    bucketPtr[symbol] = int32(destIndex)
  induceSort(text, suffixArray, isTypeS, bucketCounts, bucketPtr, textLen, alphabetSize)

proc compressValues(rawCards: seq[int32], seqStart: seq[int32], seqEnd: seq[int32],
                    sequenceCount: int, totalCards: int, minCard: int32, maxCard: int32,
                    text: var seq[int32]): int32 =
  let valueSpan = int64(maxCard) - int64(minCard)
  var distinctCount = 0'i32
  if valueSpan <= directSpanLimit:
    let spanLen = int(valueSpan) + 1
    var presentMap = newSeq[int32](spanLen)
    let minWide = int64(minCard)
    for seqIdx in 0 ..< sequenceCount:
      let startPos = int(seqStart[seqIdx])
      let endPos = int(seqEnd[seqIdx])
      for cardPos in startPos ..< endPos:
        presentMap[int(int64(rawCards[cardPos]) - minWide)] = 1'i32
    for offset in 0 ..< spanLen:
      if presentMap[offset] != 0'i32:
        distinctCount += 1'i32
        presentMap[offset] = distinctCount
    for seqIdx in 0 ..< sequenceCount:
      let startPos = int(seqStart[seqIdx])
      let endPos = int(seqEnd[seqIdx])
      for cardPos in startPos ..< endPos:
        text[cardPos] = presentMap[int(int64(rawCards[cardPos]) - minWide)]
    return distinctCount
  var packedPrimary = newSeq[uint64](totalCards)
  var packedScratch = newSeq[uint64](totalCards)
  var fillIndex = 0
  for seqIdx in 0 ..< sequenceCount:
    let startPos = int(seqStart[seqIdx])
    let endPos = int(seqEnd[seqIdx])
    for cardPos in startPos ..< endPos:
      let biasedKey = uint32(rawCards[cardPos]) xor signBias
      packedPrimary[fillIndex] = (uint64(biasedKey) shl 32) or uint64(cardPos)
      fillIndex += 1
  for i in 0 ..< radixBuckets:
    radixCounts[i] = 0'i32
  for i in 0 ..< totalCards:
    radixCounts[int((packedPrimary[i] shr 32) and radixMask)] += 1'i32
  var runningOffset = 0'i32
  for i in 0 ..< radixBuckets:
    let bucketCount = radixCounts[i]
    radixCounts[i] = runningOffset
    runningOffset += bucketCount
  for i in 0 ..< totalCards:
    let entry = packedPrimary[i]
    let bucket = int((entry shr 32) and radixMask)
    let destIndex = int(radixCounts[bucket])
    packedScratch[destIndex] = entry
    radixCounts[bucket] = int32(destIndex + 1)
  for i in 0 ..< radixBuckets:
    radixCounts[i] = 0'i32
  for i in 0 ..< totalCards:
    radixCounts[int((packedScratch[i] shr 48) and radixMask)] += 1'i32
  runningOffset = 0'i32
  for i in 0 ..< radixBuckets:
    let bucketCount = radixCounts[i]
    radixCounts[i] = runningOffset
    runningOffset += bucketCount
  for i in 0 ..< totalCards:
    let entry = packedScratch[i]
    let bucket = int((entry shr 48) and radixMask)
    let destIndex = int(radixCounts[bucket])
    packedPrimary[destIndex] = entry
    radixCounts[bucket] = int32(destIndex + 1)
  var prevKey = 0'u32
  for i in 0 ..< totalCards:
    let entry = packedPrimary[i]
    let key = uint32(entry shr 32)
    let cardPos = int(entry and lowMask32)
    if i == 0 or key != prevKey:
      distinctCount += 1'i32
      prevKey = key
    text[cardPos] = distinctCount
  return distinctCount

proc solve() =
  loadInput()
  let sequenceCount = int(nextInt32())
  var seqStart = newSeq[int32](sequenceCount)
  var seqEnd = newSeq[int32](sequenceCount)
  var rawCards = newSeqOfCap[int32](sequenceCount * 16 + 16)
  var minCard = high(int32)
  var maxCard = low(int32)
  var totalCards = 0
  for seqIdx in 0 ..< sequenceCount:
    seqStart[seqIdx] = int32(rawCards.len)
    let lengthValue = int(nextInt32())
    for cardOffset in 0 ..< lengthValue:
      let cardValue = nextInt32()
      rawCards.add(cardValue)
      if cardValue < minCard:
        minCard = cardValue
      if cardValue > maxCard:
        maxCard = cardValue
    seqEnd[seqIdx] = int32(rawCards.len)
    totalCards += lengthValue
    rawCards.add(0'i32)
  rawCards.add(0'i32)
  let totalLen = rawCards.len
  var text = newSeq[int32](totalLen)
  let distinctCount = compressValues(rawCards, seqStart, seqEnd, sequenceCount,
                                     totalCards, minCard, maxCard, text)
  let separatorSymbol = distinctCount + 1'i32
  for seqIdx in 0 ..< sequenceCount:
    text[int(seqEnd[seqIdx])] = separatorSymbol
  text[totalLen - 1] = 0'i32
  var suffixArray = newSeq[int32](totalLen)
  buildSuffixArray(text, suffixArray, int(distinctCount) + 2)
  var suffixRank = newSeq[int32](totalLen)
  for i in 0 ..< totalLen:
    suffixRank[int(suffixArray[i])] = int32(i)
  var heapRank = newSeq[int32](sequenceCount)
  var heapSeq = newSeq[int32](sequenceCount)
  var heapSize = 0
  for seqIdx in 0 ..< sequenceCount:
    if seqStart[seqIdx] < seqEnd[seqIdx]:
      let startRank = suffixRank[int(seqStart[seqIdx])]
      var heapIndex = heapSize
      heapSize += 1
      while heapIndex > 0:
        let parentIndex = (heapIndex - 1) shr 1
        if heapRank[parentIndex] <= startRank:
          break
        heapRank[heapIndex] = heapRank[parentIndex]
        heapSeq[heapIndex] = heapSeq[parentIndex]
        heapIndex = parentIndex
      heapRank[heapIndex] = startRank
      heapSeq[heapIndex] = int32(seqIdx)
  var wroteAny = false
  while heapSize > 0:
    let chosenSeq = int(heapSeq[0])
    let cardPos = int(seqStart[chosenSeq])
    appendValue(rawCards[cardPos], wroteAny)
    wroteAny = true
    let nextPos = cardPos + 1
    seqStart[chosenSeq] = int32(nextPos)
    var moveRank: int32
    var moveSeq: int32
    if nextPos < int(seqEnd[chosenSeq]):
      moveRank = suffixRank[nextPos]
      moveSeq = int32(chosenSeq)
    else:
      heapSize -= 1
      if heapSize == 0:
        break
      moveRank = heapRank[heapSize]
      moveSeq = heapSeq[heapSize]
    var heapIndex = 0
    while true:
      let leftChild = (heapIndex shl 1) + 1
      if leftChild >= heapSize:
        break
      var bestChild = leftChild
      let rightChild = leftChild + 1
      if rightChild < heapSize and heapRank[rightChild] < heapRank[leftChild]:
        bestChild = rightChild
      if moveRank <= heapRank[bestChild]:
        break
      heapRank[heapIndex] = heapRank[bestChild]
      heapSeq[heapIndex] = heapSeq[bestChild]
      heapIndex = bestChild
    heapRank[heapIndex] = moveRank
    heapSeq[heapIndex] = moveSeq
  outputBuffer.add('\n')
  flushOutput()

solve()
