{.push checks: off.}
{.passC: "-O3".}

const
  maxAlphabet = 26
  maxWordLength = 10
  featureCount = maxAlphabet * maxWordLength
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  lowerCaseBase = int('a')
  bitsPerWord = 64
  wordShift = 6
  wordMask = 63
  keyBitsPerLetter = 5
  keyLetterMask = 31'u64

type
  WordEntry = object
    startPos: int32
    wordLen: int8
    canonicalKey: uint64

proc readAllInput(): string =
  result = newString(0)
  var readBufferChunk = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr readBufferChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = result.len
    result.setLen(previousLen + bytesRead)
    copyMem(addr result[previousLen], addr readBufferChunk[0], bytesRead)

proc sortByKey(entries: var seq[WordEntry], scratch: var seq[WordEntry]) =
  let totalCount = entries.len
  if totalCount <= 1:
    return
  if scratch.len < totalCount:
    scratch.setLen(totalCount)
  var runWidth = 1
  var fromScratch = false
  while runWidth < totalCount:
    let stepWidth = runWidth shl 1
    var startIdx = 0
    while startIdx < totalCount:
      let midIdx = if startIdx + runWidth < totalCount: startIdx + runWidth else: totalCount
      let endIdx = if startIdx + stepWidth < totalCount: startIdx + stepWidth else: totalCount
      var leftIdx = startIdx
      var rightIdx = midIdx
      var writeIdx = startIdx
      if not fromScratch:
        while leftIdx < midIdx and rightIdx < endIdx:
          if entries[leftIdx].canonicalKey <= entries[rightIdx].canonicalKey:
            scratch[writeIdx] = entries[leftIdx]
            leftIdx += 1
          else:
            scratch[writeIdx] = entries[rightIdx]
            rightIdx += 1
          writeIdx += 1
        while leftIdx < midIdx:
          scratch[writeIdx] = entries[leftIdx]
          leftIdx += 1
          writeIdx += 1
        while rightIdx < endIdx:
          scratch[writeIdx] = entries[rightIdx]
          rightIdx += 1
          writeIdx += 1
      else:
        while leftIdx < midIdx and rightIdx < endIdx:
          if scratch[leftIdx].canonicalKey <= scratch[rightIdx].canonicalKey:
            entries[writeIdx] = scratch[leftIdx]
            leftIdx += 1
          else:
            entries[writeIdx] = scratch[rightIdx]
            rightIdx += 1
          writeIdx += 1
        while leftIdx < midIdx:
          entries[writeIdx] = scratch[leftIdx]
          leftIdx += 1
          writeIdx += 1
        while rightIdx < endIdx:
          entries[writeIdx] = scratch[rightIdx]
          rightIdx += 1
          writeIdx += 1
      startIdx += stepWidth
    fromScratch = not fromScratch
    runWidth = stepWidth
  if fromScratch:
    for copyIdx in 0 ..< totalCount:
      entries[copyIdx] = scratch[copyIdx]

proc isWordLessOrEqual(inputData: string, leftEntry: WordEntry, rightEntry: WordEntry): bool =
  let leftLen = int(leftEntry.wordLen)
  let rightLen = int(rightEntry.wordLen)
  let minLen = if leftLen < rightLen: leftLen else: rightLen
  let leftBase = int(leftEntry.startPos)
  let rightBase = int(rightEntry.startPos)
  for offset in 0 ..< minLen:
    let leftChar = inputData[leftBase + offset]
    let rightChar = inputData[rightBase + offset]
    if leftChar != rightChar:
      return leftChar < rightChar
  return leftLen <= rightLen

proc sortByWord(entries: var seq[WordEntry], scratch: var seq[WordEntry], inputData: string) =
  let totalCount = entries.len
  if totalCount <= 1:
    return
  if scratch.len < totalCount:
    scratch.setLen(totalCount)
  var runWidth = 1
  var fromScratch = false
  while runWidth < totalCount:
    let stepWidth = runWidth shl 1
    var startIdx = 0
    while startIdx < totalCount:
      let midIdx = if startIdx + runWidth < totalCount: startIdx + runWidth else: totalCount
      let endIdx = if startIdx + stepWidth < totalCount: startIdx + stepWidth else: totalCount
      var leftIdx = startIdx
      var rightIdx = midIdx
      var writeIdx = startIdx
      if not fromScratch:
        while leftIdx < midIdx and rightIdx < endIdx:
          if isWordLessOrEqual(inputData, entries[leftIdx], entries[rightIdx]):
            scratch[writeIdx] = entries[leftIdx]
            leftIdx += 1
          else:
            scratch[writeIdx] = entries[rightIdx]
            rightIdx += 1
          writeIdx += 1
        while leftIdx < midIdx:
          scratch[writeIdx] = entries[leftIdx]
          leftIdx += 1
          writeIdx += 1
        while rightIdx < endIdx:
          scratch[writeIdx] = entries[rightIdx]
          rightIdx += 1
          writeIdx += 1
      else:
        while leftIdx < midIdx and rightIdx < endIdx:
          if isWordLessOrEqual(inputData, scratch[leftIdx], scratch[rightIdx]):
            entries[writeIdx] = scratch[leftIdx]
            leftIdx += 1
          else:
            entries[writeIdx] = scratch[rightIdx]
            rightIdx += 1
          writeIdx += 1
        while leftIdx < midIdx:
          entries[writeIdx] = scratch[leftIdx]
          leftIdx += 1
          writeIdx += 1
        while rightIdx < endIdx:
          entries[writeIdx] = scratch[rightIdx]
          rightIdx += 1
          writeIdx += 1
      startIdx += stepWidth
    fromScratch = not fromScratch
    runWidth = stepWidth
  if fromScratch:
    for copyIdx in 0 ..< totalCount:
      entries[copyIdx] = scratch[copyIdx]

proc main() =
  var inputData = readAllInput()
  let inputLen = inputData.len
  var lengthBuckets: array[maxWordLength + 1, seq[WordEntry]]
  var sortedLetters: array[maxWordLength, int]
  var totalWords = 0
  var scanPos = 0

  while scanPos < inputLen:
    while scanPos < inputLen and inputData[scanPos] <= ' ':
      scanPos += 1
    if scanPos >= inputLen:
      break
    let wordStart = scanPos
    var wordLen = 0
    while scanPos < inputLen and inputData[scanPos] > ' ':
      let letter = int(inputData[scanPos]) - lowerCaseBase
      var insertPos = wordLen
      while insertPos > 0 and sortedLetters[insertPos - 1] > letter:
        sortedLetters[insertPos] = sortedLetters[insertPos - 1]
        insertPos -= 1
      sortedLetters[insertPos] = letter
      wordLen += 1
      scanPos += 1
    var canonicalKey = 0'u64
    for pos in 0 ..< wordLen:
      canonicalKey = (canonicalKey shl keyBitsPerLetter) or uint64(sortedLetters[pos] + 1)
    lengthBuckets[wordLen].add(WordEntry(
      startPos: int32(wordStart),
      wordLen: int8(wordLen),
      canonicalKey: canonicalKey
    ))
    totalWords += 1

  if totalWords == 0:
    return

  var entryScratch: seq[WordEntry] = @[]
  var dominantWords: seq[WordEntry] = @[]
  var pendingKeys: seq[uint64] = @[]
  let bitsetWords = (totalWords + bitsPerWord - 1) shr wordShift
  var hasAtLeast = newSeq[uint64](featureCount * bitsetWords)
  var featureCounts: array[featureCount, int32]
  var activeDomCount = 0
  var activeDomWords = 0
  var requiredFeatures: array[maxWordLength, int]

  for currentLen in countdown(maxWordLength, 1):
    let bucketLen = lengthBuckets[currentLen].len
    if bucketLen == 0:
      continue
    sortByKey(lengthBuckets[currentLen], entryScratch)
    pendingKeys.setLen(0)

    var groupStart = 0
    while groupStart < bucketLen:
      let groupKey = lengthBuckets[currentLen][groupStart].canonicalKey
      var groupEnd = groupStart + 1
      while groupEnd < bucketLen and lengthBuckets[currentLen][groupEnd].canonicalKey == groupKey:
        groupEnd += 1

      var isDominated = false
      if activeDomCount > 0:
        var keyCopy = groupKey
        var prevLetter = -1
        var runCount = 0
        var reqLen = 0
        while keyCopy != 0'u64:
          let letter = int(keyCopy and keyLetterMask) - 1
          keyCopy = keyCopy shr keyBitsPerLetter
          if letter == prevLetter:
            runCount += 1
          else:
            if prevLetter >= 0:
              requiredFeatures[reqLen] = prevLetter * maxWordLength + (runCount - 1)
              reqLen += 1
            prevLetter = letter
            runCount = 1
        if prevLetter >= 0:
          requiredFeatures[reqLen] = prevLetter * maxWordLength + (runCount - 1)
          reqLen += 1

        for sortIdx in 1 ..< reqLen:
          let featureId = requiredFeatures[sortIdx]
          let featureFreq = featureCounts[featureId]
          var moveIdx = sortIdx
          while moveIdx > 0 and featureCounts[requiredFeatures[moveIdx - 1]] > featureFreq:
            requiredFeatures[moveIdx] = requiredFeatures[moveIdx - 1]
            moveIdx -= 1
          requiredFeatures[moveIdx] = featureId

        let rarestFeature = requiredFeatures[0]
        if featureCounts[rarestFeature] > 0:
          if reqLen == 1:
            isDominated = true
          else:
            let baseOffset = rarestFeature * bitsetWords
            for wordIdx in 0 ..< activeDomWords:
              var matchBits = hasAtLeast[baseOffset + wordIdx]
              if matchBits == 0'u64:
                continue
              for reqPos in 1 ..< reqLen:
                matchBits = matchBits and hasAtLeast[requiredFeatures[reqPos] * bitsetWords + wordIdx]
                if matchBits == 0'u64:
                  break
              if matchBits != 0'u64:
                isDominated = true
                break

      if not isDominated:
        for copyIdx in groupStart ..< groupEnd:
          dominantWords.add(lengthBuckets[currentLen][copyIdx])
        if currentLen > 1:
          pendingKeys.add(groupKey)

      groupStart = groupEnd

    for keyIdx in 0 ..< pendingKeys.len:
      let domId = activeDomCount
      activeDomCount += 1
      let wordIdx = domId shr wordShift
      let bitMask = 1'u64 shl (domId and wordMask)
      if wordIdx + 1 > activeDomWords:
        activeDomWords = wordIdx + 1
      var keyCopy = pendingKeys[keyIdx]
      var prevLetter = -1
      var runCount = 0
      while keyCopy != 0'u64:
        let letter = int(keyCopy and keyLetterMask) - 1
        keyCopy = keyCopy shr keyBitsPerLetter
        if letter == prevLetter:
          runCount += 1
        else:
          prevLetter = letter
          runCount = 1
        let featureId = prevLetter * maxWordLength + (runCount - 1)
        hasAtLeast[featureId * bitsetWords + wordIdx] =
          hasAtLeast[featureId * bitsetWords + wordIdx] or bitMask
        featureCounts[featureId] += 1

  sortByWord(dominantWords, entryScratch, inputData)

  var outputBuffer = newStringOfCap(flushBlockBytes)
  for wordPos in 0 ..< dominantWords.len:
    let entry = dominantWords[wordPos]
    let wordLen = int(entry.wordLen)
    let writePos = outputBuffer.len
    outputBuffer.setLen(writePos + wordLen + 1)
    copyMem(addr outputBuffer[writePos], addr inputData[int(entry.startPos)], wordLen)
    outputBuffer[writePos + wordLen] = '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
