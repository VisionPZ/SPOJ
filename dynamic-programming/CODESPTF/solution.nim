{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkBytes = 1 shl 18
  OutputBufferCap = 1 shl 18
  CacheSize = 256
  CacheMask = 255'u32
  MaxStatesPerPartition = 16

  Perms1: array[1, array[4, int8]] = [
    [0'i8, 1'i8, 2'i8, 3'i8]
  ]

  Perms2: array[2, array[4, int8]] = [
    [0'i8, 1'i8, 2'i8, 3'i8],
    [1'i8, 0'i8, 2'i8, 3'i8]
  ]

  Perms3: array[6, array[4, int8]] = [
    [0'i8, 1'i8, 2'i8, 3'i8],
    [0'i8, 2'i8, 1'i8, 3'i8],
    [1'i8, 0'i8, 2'i8, 3'i8],
    [1'i8, 2'i8, 0'i8, 3'i8],
    [2'i8, 0'i8, 1'i8, 3'i8],
    [2'i8, 1'i8, 0'i8, 3'i8]
  ]

  Perms4: array[24, array[4, int8]] = [
    [0'i8, 1'i8, 2'i8, 3'i8],
    [0'i8, 1'i8, 3'i8, 2'i8],
    [0'i8, 2'i8, 1'i8, 3'i8],
    [0'i8, 2'i8, 3'i8, 1'i8],
    [0'i8, 3'i8, 1'i8, 2'i8],
    [0'i8, 3'i8, 2'i8, 1'i8],
    [1'i8, 0'i8, 2'i8, 3'i8],
    [1'i8, 0'i8, 3'i8, 2'i8],
    [1'i8, 2'i8, 0'i8, 3'i8],
    [1'i8, 2'i8, 3'i8, 0'i8],
    [1'i8, 3'i8, 0'i8, 2'i8],
    [1'i8, 3'i8, 2'i8, 0'i8],
    [2'i8, 0'i8, 1'i8, 3'i8],
    [2'i8, 0'i8, 3'i8, 1'i8],
    [2'i8, 1'i8, 0'i8, 3'i8],
    [2'i8, 1'i8, 3'i8, 0'i8],
    [2'i8, 3'i8, 0'i8, 1'i8],
    [2'i8, 3'i8, 1'i8, 0'i8],
    [3'i8, 0'i8, 1'i8, 2'i8],
    [3'i8, 0'i8, 2'i8, 1'i8],
    [3'i8, 1'i8, 0'i8, 2'i8],
    [3'i8, 1'i8, 2'i8, 0'i8],
    [3'i8, 2'i8, 0'i8, 1'i8],
    [3'i8, 2'i8, 1'i8, 0'i8]
  ]

var
  inputData: seq[char]
  inputLen: int
  scanPos: int
  outputBuffer: seq[char]
  outputLen: int
  cacheUsed: array[CacheSize, bool]
  cacheKeys: array[CacheSize, uint32]
  cacheVals: array[CacheSize, float64]

proc loadInputBuffer() =
  inputData = newSeq[char](ReadChunkBytes)
  inputLen = 0
  while true:
    if inputLen + ReadChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let gotBytes = stdin.readBuffer(addr inputData[inputLen], ReadChunkBytes)
    if gotBytes <= 0:
      break
    inputLen += gotBytes
  inputData.setLen(inputLen)
  scanPos = 0

proc readCaseCount(): int =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  result = value

proc readWord(wordBuf: var array[8, uint8]): int =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    inc scanPos
  var length = 0
  while scanPos < inputLen and inputData[scanPos] > ' ':
    if length < 8:
      wordBuf[length] = uint8(ord(inputData[scanPos]) - ord('a'))
    inc length
    inc scanPos
  result = length

proc flushOutput() =
  if outputLen > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLen)
    outputLen = 0

proc appendFixed4(expectedValue: float64) =
  if outputLen + 16 > OutputBufferCap:
    flushOutput()
  let scaled = int64(expectedValue * 10000.0 + 0.5)
  var wholePart = scaled div 10000
  let fracPart = scaled mod 10000
  var digitBuf: array[12, char]
  var digitCount = 0
  if wholePart == 0:
    digitBuf[0] = '0'
    digitCount = 1
  else:
    while wholePart > 0:
      digitBuf[digitCount] = chr(ord('0') + int(wholePart mod 10))
      wholePart = wholePart div 10
      inc digitCount
  for idx in countdown(digitCount - 1, 0):
    outputBuffer[outputLen] = digitBuf[idx]
    inc outputLen
  outputBuffer[outputLen] = '.'
  inc outputLen
  outputBuffer[outputLen] = chr(ord('0') + int(fracPart div 1000))
  outputBuffer[outputLen + 1] = chr(ord('0') + int((fracPart div 100) mod 10))
  outputBuffer[outputLen + 2] = chr(ord('0') + int((fracPart div 10) mod 10))
  outputBuffer[outputLen + 3] = chr(ord('0') + int(fracPart mod 10))
  outputBuffer[outputLen + 4] = '\n'
  outputLen += 5

proc isWordPalindrome(word: array[8, uint8]; length: int): bool {.inline.} =
  let halfLen = length shr 1
  for idx in 0 ..< halfLen:
    if word[idx] != word[length - 1 - idx]:
      return false
  result = true

proc isLabelPalindrome(labels: array[8, int8]; length: int): bool {.inline.} =
  let halfLen = length shr 1
  for idx in 0 ..< halfLen:
    if labels[idx] != labels[length - 1 - idx]:
      return false
  result = true

proc normalizeLabels(word: array[8, uint8]; length: int; labels: var array[8, int8]): int {.inline.} =
  var distinctCount = 0
  for idx in 0 ..< length:
    var mapped = -1
    for prevIdx in 0 ..< idx:
      if word[prevIdx] == word[idx]:
        mapped = int(labels[prevIdx])
        break
    if mapped < 0:
      labels[idx] = int8(distinctCount)
      inc distinctCount
    else:
      labels[idx] = int8(mapped)
  result = distinctCount

proc packWithPerm(
  leftChars: array[4, int8];
  rightChars: array[4, int8];
  halfLen: int;
  midChar: int8;
  length: int;
  perm: array[4, int8]
): uint32 {.inline.} =
  var encodedPairs: array[4, uint8]
  for idx in 0 ..< halfLen:
    var first = int(perm[int(leftChars[idx])])
    var second = int(perm[int(rightChars[idx])])
    if first > second:
      let temp = first
      first = second
      second = temp
    encodedPairs[idx] = uint8((first shl 2) or second)
  for idx in 1 ..< halfLen:
    let keyVal = encodedPairs[idx]
    var shiftIdx = idx - 1
    while shiftIdx >= 0 and encodedPairs[shiftIdx] > keyVal:
      encodedPairs[shiftIdx + 1] = encodedPairs[shiftIdx]
      dec shiftIdx
    encodedPairs[shiftIdx + 1] = keyVal
  let midCode = if midChar >= 0'i8: uint32(perm[int(midChar)]) + 1'u32 else: 0'u32
  result = (uint32(length) shl 19) or
    (midCode shl 16) or
    (uint32(encodedPairs[0]) shl 12) or
    (uint32(encodedPairs[1]) shl 8) or
    (uint32(encodedPairs[2]) shl 4) or
    uint32(encodedPairs[3])

proc canonicalStateKey(labels: array[8, int8]; length: int; distinctCount: int): uint32 =
  let halfLen = length shr 1
  var leftChars: array[4, int8]
  var rightChars: array[4, int8]
  for idx in 0 ..< halfLen:
    leftChars[idx] = labels[idx]
    rightChars[idx] = labels[length - 1 - idx]
  let midChar = if (length and 1) == 1: labels[halfLen] else: -1'i8
  var bestKey = high(uint32)
  case distinctCount
  of 1:
    bestKey = packWithPerm(leftChars, rightChars, halfLen, midChar, length, Perms1[0])
  of 2:
    for pIdx in 0 .. 1:
      let cand = packWithPerm(leftChars, rightChars, halfLen, midChar, length, Perms2[pIdx])
      if cand < bestKey:
        bestKey = cand
  of 3:
    for pIdx in 0 .. 5:
      let cand = packWithPerm(leftChars, rightChars, halfLen, midChar, length, Perms3[pIdx])
      if cand < bestKey:
        bestKey = cand
  else:
    for pIdx in 0 .. 23:
      let cand = packWithPerm(leftChars, rightChars, halfLen, midChar, length, Perms4[pIdx])
      if cand < bestKey:
        bestKey = cand
  result = bestKey

proc hashStateKey(key: uint32): uint32 {.inline.} =
  result = ((key xor (key shr 11)) * 2654435761'u32) and CacheMask

proc cacheLookup(key: uint32; found: var bool): float64 {.inline.} =
  var slot = hashStateKey(key)
  while cacheUsed[int(slot)]:
    if cacheKeys[int(slot)] == key:
      found = true
      return cacheVals[int(slot)]
    slot = (slot + 1'u32) and CacheMask
  found = false
  result = 0.0

proc cacheStore(key: uint32; value: float64) {.inline.} =
  var slot = hashStateKey(key)
  while cacheUsed[int(slot)]:
    if cacheKeys[int(slot)] == key:
      cacheVals[int(slot)] = value
      return
    slot = (slot + 1'u32) and CacheMask
  cacheUsed[int(slot)] = true
  cacheKeys[int(slot)] = key
  cacheVals[int(slot)] = value

proc findLocalState(
  stateKeys: array[MaxStatesPerPartition, uint32];
  stateCount: int;
  targetKey: uint32
): int {.inline.} =
  for idx in 0 ..< stateCount:
    if stateKeys[idx] == targetKey:
      return idx
  result = -1

proc solvePartition(
  startLabels: array[8, int8];
  length: int;
  distinctCount: int;
  queryKey: uint32
): float64 =
  var stateKeys: array[MaxStatesPerPartition, uint32]
  var stateSamples: array[MaxStatesPerPartition, array[8, int8]]
  var stateIsPal: array[MaxStatesPerPartition, bool]
  var stateCount = 1
  stateKeys[0] = queryKey
  stateSamples[0] = startLabels
  stateIsPal[0] = isLabelPalindrome(startLabels, length)
  var head = 0
  while head < stateCount:
    var working = stateSamples[head]
    inc head
    for leftIdx in 0 ..< length:
      for rightIdx in leftIdx + 1 ..< length:
        if working[leftIdx] == working[rightIdx]:
          continue
        let temp = working[leftIdx]
        working[leftIdx] = working[rightIdx]
        working[rightIdx] = temp
        let nextKey = canonicalStateKey(working, length, distinctCount)
        if findLocalState(stateKeys, stateCount, nextKey) < 0:
          stateKeys[stateCount] = nextKey
          stateSamples[stateCount] = working
          stateIsPal[stateCount] = isLabelPalindrome(working, length)
          inc stateCount
        working[rightIdx] = working[leftIdx]
        working[leftIdx] = temp

  var unknownIndex: array[MaxStatesPerPartition, int]
  var unknownCount = 0
  for idx in 0 ..< stateCount:
    if stateIsPal[idx]:
      unknownIndex[idx] = -1
    else:
      unknownIndex[idx] = unknownCount
      inc unknownCount

  var matrix: array[MaxStatesPerPartition, array[MaxStatesPerPartition + 1, float64]]
  let totalSwaps = float64(length * (length - 1) div 2)
  for stateIdx in 0 ..< stateCount:
    let row = unknownIndex[stateIdx]
    if row < 0:
      continue
    matrix[row][row] = totalSwaps
    matrix[row][unknownCount] = totalSwaps
    var working = stateSamples[stateIdx]
    for leftIdx in 0 ..< length:
      for rightIdx in leftIdx + 1 ..< length:
        if working[leftIdx] == working[rightIdx]:
          let col = row
          matrix[row][col] -= 1.0
          continue
        let temp = working[leftIdx]
        working[leftIdx] = working[rightIdx]
        working[rightIdx] = temp
        let nextKey = canonicalStateKey(working, length, distinctCount)
        let nextIdx = findLocalState(stateKeys, stateCount, nextKey)
        let col = unknownIndex[nextIdx]
        if col >= 0:
          matrix[row][col] -= 1.0
        working[rightIdx] = working[leftIdx]
        working[leftIdx] = temp

  for pivotCol in 0 ..< unknownCount:
    var bestRow = pivotCol
    var bestAbs = abs(matrix[pivotCol][pivotCol])
    for candRow in pivotCol + 1 ..< unknownCount:
      let candAbs = abs(matrix[candRow][pivotCol])
      if candAbs > bestAbs:
        bestAbs = candAbs
        bestRow = candRow
    if bestRow != pivotCol:
      for col in pivotCol .. unknownCount:
        let tempVal = matrix[pivotCol][col]
        matrix[pivotCol][col] = matrix[bestRow][col]
        matrix[bestRow][col] = tempVal
    let pivotVal = matrix[pivotCol][pivotCol]
    for col in pivotCol .. unknownCount:
      matrix[pivotCol][col] /= pivotVal
    for elimRow in 0 ..< unknownCount:
      if elimRow == pivotCol:
        continue
      let factor = matrix[elimRow][pivotCol]
      if factor != 0.0:
        for col in pivotCol .. unknownCount:
          matrix[elimRow][col] -= factor * matrix[pivotCol][col]

  result = 0.0
  for stateIdx in 0 ..< stateCount:
    let row = unknownIndex[stateIdx]
    let expectedVal = if row < 0: 0.0 else: matrix[row][unknownCount]
    cacheStore(stateKeys[stateIdx], expectedVal)
    if stateKeys[stateIdx] == queryKey:
      result = expectedVal

proc solveCase(word: array[8, uint8]; length: int): float64 =
  if isWordPalindrome(word, length):
    return 0.0
  var labels: array[8, int8]
  let distinctCount = normalizeLabels(word, length, labels)
  let stateKey = canonicalStateKey(labels, length, distinctCount)
  var found = false
  let cached = cacheLookup(stateKey, found)
  if found:
    return cached
  result = solvePartition(labels, length, distinctCount, stateKey)

proc main() =
  loadInputBuffer()
  outputBuffer = newSeq[char](OutputBufferCap)
  outputLen = 0
  let testCases = readCaseCount()
  var wordBuf: array[8, uint8]
  for caseIdx in 0 ..< testCases:
    let wordLen = readWord(wordBuf)
    let answer = solveCase(wordBuf, wordLen)
    appendFixed4(answer)
  flushOutput()

main()
