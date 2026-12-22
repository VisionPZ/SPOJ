{.push checks: off.}
{.passC: "-O3".}

const
  readChunkSize = 1 shl 18
  flushThreshold = 1 shl 18
  limbBase = 1_000_000_000'u64
  batchLimit = 9_000_000_000'u64
  initialTableSize = 8192
  initialWordsCap = 4096
  initialLimbsCap = 128

type
  WordEntry = object
    startPos: int
    wordLen: int
    freq: int
    wordHash: uint64

var
  inputData = ""
  inputLength = 0
  outputBuffer = newStringOfCap(flushThreshold + 1024)
  digitScratch: array[24, char]
  tableSize = initialTableSize
  tableMask = initialTableSize - 1
  bucketStamp = newSeq[int](initialTableSize)
  bucketWord = newSeq[int](initialTableSize)
  currentStamp = 0
  words = newSeq[WordEntry](initialWordsCap)
  uniqueCount = 0
  limbs = newSeq[uint64](initialLimbsCap)
  limbCount = 0

proc loadInput() =
  var totalRead = 0
  while true:
    inputData.setLen(totalRead + readChunkSize)
    let got = stdin.readBuffer(addr inputData[totalRead], readChunkSize)
    if got == 0:
      break
    totalRead += got
  inputData.setLen(totalRead)
  inputLength = totalRead

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendUint64(value: uint64) =
  if value == 0'u64:
    outputBuffer.add('0')
    return
  var remaining = value
  var digitCount = 0
  while remaining > 0'u64:
    let q = remaining div 10'u64
    let r = remaining - q * 10'u64
    digitScratch[digitCount] = char(48 + int(r))
    digitCount += 1
    remaining = q
  while digitCount > 0:
    digitCount -= 1
    outputBuffer.add(digitScratch[digitCount])

proc appendNineDigits(value: uint64) =
  var remaining = value
  var pos = 8
  while pos >= 0:
    let q = remaining div 10'u64
    let r = remaining - q * 10'u64
    digitScratch[pos] = char(48 + int(r))
    remaining = q
    pos -= 1
  var idx = 0
  while idx < 9:
    outputBuffer.add(digitScratch[idx])
    idx += 1

proc mulBigInt(mult: uint64) =
  var carry: uint64 = 0'u64
  var idx = 0
  while idx < limbCount:
    let prod = limbs[idx] * mult + carry
    let q = prod div limbBase
    limbs[idx] = prod - q * limbBase
    carry = q
    idx += 1
  while carry > 0'u64:
    if limbCount >= limbs.len:
      limbs.setLen(limbs.len * 2)
    let q = carry div limbBase
    limbs[limbCount] = carry - q * limbBase
    limbCount += 1
    carry = q

proc subOneBigInt() =
  var idx = 0
  while idx < limbCount:
    if limbs[idx] > 0'u64:
      limbs[idx] -= 1'u64
      break
    limbs[idx] = limbBase - 1'u64
    idx += 1
  while limbCount > 1 and limbs[limbCount - 1] == 0'u64:
    limbCount -= 1

proc appendBigInt() =
  appendUint64(limbs[limbCount - 1])
  var idx = limbCount - 2
  while idx >= 0:
    appendNineDigits(limbs[idx])
    idx -= 1

proc isAsciiWordChar(byteVal: int): bool =
  return (byteVal >= 48 and byteVal <= 57) or
         (byteVal >= 65 and byteVal <= 90) or
         (byteVal >= 97 and byteVal <= 122)

proc hashSlice(startPos, wordLen: int): uint64 =
  var acc = 0x9e3779b97f4a7c15'u64 xor (uint64(wordLen) * 1315423911'u64)
  let stopPos = startPos + wordLen
  var idx = startPos
  while idx < stopPos:
    let chVal = uint64(uint8(inputData[idx]))
    acc = (acc xor chVal) * 0xbf58476d1ce4e5b9'u64
    acc = acc xor (acc shr 30)
    idx += 1
  acc = (acc xor (acc shr 27)) * 0x94d049bb133111eb'u64
  return acc xor (acc shr 31)

proc slicesEqual(firstStart, secondStart, length: int): bool =
  var offset = 0
  while offset < length:
    if inputData[firstStart + offset] != inputData[secondStart + offset]:
      return false
    offset += 1
  return true

proc growTable() =
  let newSize = tableSize * 2
  let newMask = newSize - 1
  bucketStamp.setLen(newSize)
  bucketWord.setLen(newSize)
  var clearIdx = 0
  while clearIdx < newSize:
    bucketStamp[clearIdx] = 0
    clearIdx += 1
  currentStamp = 1
  tableSize = newSize
  tableMask = newMask
  var wordIdx = 0
  while wordIdx < uniqueCount:
    var slot = int(words[wordIdx].wordHash and uint64(tableMask))
    while bucketStamp[slot] == currentStamp:
      slot = (slot + 1) and tableMask
    bucketStamp[slot] = currentStamp
    bucketWord[slot] = wordIdx
    wordIdx += 1

proc insertWord(wordStart, wordLen: int) =
  let wordHash = hashSlice(wordStart, wordLen)
  var slot = int(wordHash and uint64(tableMask))
  while bucketStamp[slot] == currentStamp:
    let existingIdx = bucketWord[slot]
    if words[existingIdx].wordHash == wordHash and
       words[existingIdx].wordLen == wordLen and
       slicesEqual(words[existingIdx].startPos, wordStart, wordLen):
      words[existingIdx].freq += 1
      return
    slot = (slot + 1) and tableMask
  if uniqueCount >= words.len:
    words.setLen(words.len * 2)
  words[uniqueCount].startPos = wordStart
  words[uniqueCount].wordLen = wordLen
  words[uniqueCount].freq = 1
  words[uniqueCount].wordHash = wordHash
  bucketStamp[slot] = currentStamp
  bucketWord[slot] = uniqueCount
  uniqueCount += 1
  if uniqueCount * 2 >= tableSize:
    growTable()

proc solveLine(lineStart, lineEnd: int) =
  currentStamp += 1
  if currentStamp == 0:
    var clearIdx = 0
    while clearIdx < tableSize:
      bucketStamp[clearIdx] = 0
      clearIdx += 1
    currentStamp = 1
  uniqueCount = 0
  var pos = lineStart
  while pos < lineEnd:
    while pos < lineEnd and not isAsciiWordChar(int(uint8(inputData[pos]))):
      pos += 1
    if pos >= lineEnd:
      break
    let wordStart = pos
    while pos < lineEnd and isAsciiWordChar(int(uint8(inputData[pos]))):
      pos += 1
    insertWord(wordStart, pos - wordStart)
  var hasPair = false
  var batchFactor: uint64 = 1'u64
  limbCount = 1
  limbs[0] = 1'u64
  var wordIdx = 0
  while wordIdx < uniqueCount:
    let freq = words[wordIdx].freq
    if freq >= 2:
      hasPair = true
      let countU = uint64(freq)
      let factor = 1'u64 + ((countU * (countU - 1'u64)) shr 1)
      if factor <= batchLimit:
        if batchFactor <= batchLimit div factor:
          batchFactor *= factor
        else:
          mulBigInt(batchFactor)
          batchFactor = factor
      else:
        if batchFactor > 1'u64:
          mulBigInt(batchFactor)
          batchFactor = 1'u64
        mulBigInt(factor)
    wordIdx += 1
  if not hasPair:
    outputBuffer.add('0')
    outputBuffer.add('\n')
  else:
    if batchFactor > 1'u64:
      mulBigInt(batchFactor)
    subOneBigInt()
    appendBigInt()
    outputBuffer.add('\n')
  if outputBuffer.len >= flushThreshold:
    flushOutput()

proc main() =
  loadInput()
  var lineStart = 0
  while lineStart < inputLength:
    var lineEnd = lineStart
    while lineEnd < inputLength and inputData[lineEnd] != '\n':
      lineEnd += 1
    var effectiveEnd = lineEnd
    while effectiveEnd > lineStart and inputData[effectiveEnd - 1] == '\r':
      effectiveEnd -= 1
    var hasVisible = false
    var scanIdx = lineStart
    while scanIdx < effectiveEnd:
      if int(uint8(inputData[scanIdx])) > 32:
        hasVisible = true
        break
      scanIdx += 1
    if hasVisible:
      solveLine(lineStart, effectiveEnd)
    lineStart = lineEnd + 1
  flushOutput()

main()
