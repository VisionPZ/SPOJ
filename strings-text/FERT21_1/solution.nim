{.push checks: off.}
{.passC: "-O3".}

const letterCount = 26
const popShift = 26
const flushBlockBytes = 1 shl 18
const readBlockBytes = 1 shl 18
const radixBuckets = 256
const insertionThreshold = 32
const groupOneShift = 17
const groupTwoShift = 8
const groupOneWidth = 9
const groupTwoWidth = 9
const groupThreeWidth = 8
const groupOneStart = 0
const groupTwoStart = 9
const groupThreeStart = 18
const nineBitCount = 1 shl 9
const eightBitCount = 1 shl 8
const nineBitMask = 0x1FF'u32
const eightBitMask = 0xFF'u32
const letterMaskAll = (1'u32 shl 26) - 1'u32

type
  TermSlice = object
    offset: int
    length: int

var inputData = ""
var readChunk = newString(readBlockBytes)
while true:
  let bytesRead = readBuffer(stdin, addr readChunk[0], readBlockBytes)
  if bytesRead <= 0:
    break
  let previousLen = inputData.len
  inputData.setLen previousLen + bytesRead
  copyMem(addr inputData[previousLen], addr readChunk[0], bytesRead)

var partGroupOne: array[nineBitCount, string]
var partGroupTwo: array[nineBitCount, string]
var partGroupThree: array[eightBitCount, string]

proc buildPartTable(table: var openArray[string], startLetter: int, width: int) =
  let totalPatterns = 1 shl width
  for pattern in 1 ..< totalPatterns:
    var text = ""
    for bitIndex in 0 ..< width:
      let bitPos = width - 1 - bitIndex
      if ((pattern shr bitPos) and 1) != 0:
        if text.len > 0:
          text.add '*'
        text.add chr(ord('A') + startLetter + bitIndex)
    table[pattern] = text

buildPartTable(partGroupOne, groupOneStart, groupOneWidth)
buildPartTable(partGroupTwo, groupTwoStart, groupTwoWidth)
buildPartTable(partGroupThree, groupThreeStart, groupThreeWidth)

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + (ord(data[pos]) - ord('0'))
    pos += 1
  return value

var exprBuf: array[128, char]
var exprLen = 0
var exprPos = 0

proc readNextExpression(): bool =
  exprLen = 0
  while scanPos < inputData.len:
    let ch = inputData[scanPos]
    scanPos += 1
    if ch == '\n':
      if exprLen > 0:
        exprPos = 0
        return true
      continue
    if ch == ' ' or ch == '\t' or ch == '\r':
      continue
    if exprLen < exprBuf.len:
      exprBuf[exprLen] = ch
      exprLen += 1
  if exprLen > 0:
    exprPos = 0
    return true
  return false

var termPool = newSeq[uint32](32768)
var multiplyScratch = newSeq[uint32](32768)
var poolTop = 0

proc ensurePoolCapacity(needed: int) =
  if needed > termPool.len:
    var nextCap = termPool.len
    while nextCap < needed:
      nextCap = nextCap shl 1
    termPool.setLen nextCap

proc ensureScratchCapacity(needed: int) =
  if needed > multiplyScratch.len:
    var nextCap = multiplyScratch.len
    while nextCap < needed:
      nextCap = nextCap shl 1
    multiplyScratch.setLen nextCap

proc parseExpression(): TermSlice

proc parseFactor(): TermSlice =
  if exprPos < exprLen and exprBuf[exprPos] == '(':
    exprPos += 1
    let inner = parseExpression()
    if exprPos < exprLen and exprBuf[exprPos] == ')':
      exprPos += 1
    return inner
  let ch = exprBuf[exprPos]
  exprPos += 1
  let letterIndex = ord(ch) - ord('A')
  let letterKey = (1'u32 shl popShift) or (1'u32 shl (letterCount - 1 - letterIndex))
  let writeOffset = poolTop
  ensurePoolCapacity(writeOffset + 1)
  termPool[writeOffset] = letterKey
  poolTop = writeOffset + 1
  return TermSlice(offset: writeOffset, length: 1)

proc parseProduct(): TermSlice =
  let leftStart = poolTop
  let firstFactor = parseFactor()
  var currentLen = firstFactor.length
  while exprPos < exprLen and exprBuf[exprPos] == '*':
    exprPos += 1
    let rightStart = poolTop
    let nextFactor = parseFactor()
    let rightLen = nextFactor.length
    if currentLen == 1 and rightLen == 1:
      termPool[leftStart] = termPool[leftStart] + termPool[rightStart]
      poolTop = leftStart + 1
    elif rightLen == 1:
      let rightKey = termPool[rightStart]
      for idx in 0 ..< currentLen:
        termPool[leftStart + idx] = termPool[leftStart + idx] + rightKey
      poolTop = leftStart + currentLen
    elif currentLen == 1:
      let leftKey = termPool[leftStart]
      for idx in 0 ..< rightLen:
        termPool[leftStart + idx] = leftKey + termPool[rightStart + idx]
      currentLen = rightLen
      poolTop = leftStart + currentLen
    else:
      let productLen = currentLen * rightLen
      ensureScratchCapacity(productLen)
      var outIdx = 0
      for leftIdx in 0 ..< currentLen:
        let leftKey = termPool[leftStart + leftIdx]
        for rightIdx in 0 ..< rightLen:
          multiplyScratch[outIdx] = leftKey + termPool[rightStart + rightIdx]
          outIdx += 1
      ensurePoolCapacity(leftStart + productLen)
      copyMem(addr termPool[leftStart], addr multiplyScratch[0], productLen * sizeof(uint32))
      currentLen = productLen
      poolTop = leftStart + currentLen
  return TermSlice(offset: leftStart, length: currentLen)

proc parseExpression(): TermSlice =
  let startOffset = poolTop
  discard parseProduct()
  while exprPos < exprLen and exprBuf[exprPos] == '+':
    exprPos += 1
    discard parseProduct()
  return TermSlice(offset: startOffset, length: poolTop - startOffset)

proc sortTermsDescending(termCount: int): bool =
  if termCount <= 1:
    return false
  if termCount <= insertionThreshold:
    for idx in 1 ..< termCount:
      let currentKey = termPool[idx]
      var scanIdx = idx - 1
      while scanIdx >= 0 and termPool[scanIdx] < currentKey:
        termPool[scanIdx + 1] = termPool[scanIdx]
        scanIdx -= 1
      termPool[scanIdx + 1] = currentKey
    return false
  ensureScratchCapacity(termCount)
  let firstKey = termPool[0]
  var diffBits = 0'u32
  for idx in 1 ..< termCount:
    diffBits = diffBits or (termPool[idx] xor firstKey)
  var srcIsScratch = false
  var counts: array[radixBuckets, int]
  var offsets: array[radixBuckets, int]
  for shiftBits in [0, 8, 16, 24]:
    if ((diffBits shr shiftBits) and 0xFF'u32) == 0:
      continue
    for bucket in 0 ..< radixBuckets:
      counts[bucket] = 0
    if not srcIsScratch:
      for idx in 0 ..< termCount:
        let bucket = int((termPool[idx] shr shiftBits) and 0xFF'u32)
        counts[bucket] += 1
      var running = 0
      for bucket in countdown(radixBuckets - 1, 0):
        offsets[bucket] = running
        running += counts[bucket]
      for idx in 0 ..< termCount:
        let keyVal = termPool[idx]
        let bucket = int((keyVal shr shiftBits) and 0xFF'u32)
        multiplyScratch[offsets[bucket]] = keyVal
        offsets[bucket] += 1
    else:
      for idx in 0 ..< termCount:
        let bucket = int((multiplyScratch[idx] shr shiftBits) and 0xFF'u32)
        counts[bucket] += 1
      var running = 0
      for bucket in countdown(radixBuckets - 1, 0):
        offsets[bucket] = running
        running += counts[bucket]
      for idx in 0 ..< termCount:
        let keyVal = multiplyScratch[idx]
        let bucket = int((keyVal shr shiftBits) and 0xFF'u32)
        termPool[offsets[bucket]] = keyVal
        offsets[bucket] += 1
    srcIsScratch = not srcIsScratch
  return srcIsScratch

var outputBuffer = newStringOfCap(flushBlockBytes + 1024)

proc maybeFlushOutput() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendTermMask(rawKey: uint32) =
  let mask = rawKey and letterMaskAll
  let partOne = int((mask shr groupOneShift) and nineBitMask)
  let partTwo = int((mask shr groupTwoShift) and nineBitMask)
  let partThree = int(mask and eightBitMask)
  var wrotePart = false
  if partOne != 0:
    outputBuffer.add partGroupOne[partOne]
    wrotePart = true
  if partTwo != 0:
    if wrotePart:
      outputBuffer.add '*'
    outputBuffer.add partGroupTwo[partTwo]
    wrotePart = true
  if partThree != 0:
    if wrotePart:
      outputBuffer.add '*'
    outputBuffer.add partGroupThree[partThree]

let caseCount = nextInt(inputData, scanPos)
for caseIdx in 0 ..< caseCount:
  if not readNextExpression():
    break
  poolTop = 0
  let expanded = parseExpression()
  let termCount = expanded.length
  let inScratch = sortTermsDescending(termCount)
  if not inScratch:
    for idx in 0 ..< termCount:
      if idx > 0:
        outputBuffer.add '+'
      appendTermMask(termPool[idx])
      maybeFlushOutput()
  else:
    for idx in 0 ..< termCount:
      if idx > 0:
        outputBuffer.add '+'
      appendTermMask(multiplyScratch[idx])
      maybeFlushOutput()
  outputBuffer.add '\n'
  maybeFlushOutput()

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
