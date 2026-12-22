{.push checks: off.}
{.passC: "-O3".}

const
  InBufCap = 1 shl 18
  OutBufCap = 1 shl 18
  MaxModulus = 1000008
  InitialSentenceCap = 1000008
  PosMask = 0x1FFFFF'u32
  MaxStamp = 2046'u32

var
  inBuf: array[InBufCap, uint8]
  outBuf: array[OutBufCap, uint8]
  inPos: int
  inEnd: int
  outPos: int
  modIntensity: array[256, int]
  firstSeen: array[MaxModulus, uint32]
  sentenceBuf: seq[uint8]
  stampCounter: uint32
  numBuf: array[24, uint8]

proc fillInput() {.inline.} =
  inEnd = readBuffer(stdin, addr inBuf[0], InBufCap)
  inPos = 0

proc readByte(): int {.inline.} =
  if inPos >= inEnd:
    fillInput()
    if inEnd == 0:
      return -1
  result = int(inBuf[inPos])
  inc inPos

proc skipToNewline() {.inline.} =
  while true:
    let ch = readByte()
    if ch == 10 or ch < 0:
      break

proc skipEmptyLines(): int {.inline.} =
  while true:
    let ch = readByte()
    if ch < 0:
      return -1
    if ch != 10 and ch != 13:
      return ch

proc readInt(stopChar: var int): int {.inline.} =
  var ch = readByte()
  while ch >= 0 and ch <= 32:
    ch = readByte()
  var val = 0
  while ch >= 48 and ch <= 57:
    val = val * 10 + (ch - 48)
    ch = readByte()
  stopChar = ch
  return val

proc flushOutput() {.inline.} =
  if outPos > 0:
    discard writeBuffer(stdout, addr outBuf[0], outPos)
    outPos = 0

proc writeByte(b: uint8) {.inline.} =
  if outPos >= OutBufCap:
    flushOutput()
  outBuf[outPos] = b
  inc outPos

proc writeInt(val: int) {.inline.} =
  if outPos + 24 > OutBufCap:
    flushOutput()
  var x = val
  var len = 0
  while x >= 10:
    let q = x div 10
    numBuf[len] = uint8(48 + (x - q * 10))
    inc len
    x = q
  numBuf[len] = uint8(48 + x)
  inc len
  while len > 0:
    dec len
    outBuf[outPos] = numBuf[len]
    inc outPos

proc writeNotFound() {.inline.} =
  if outPos + 3 > OutBufCap:
    flushOutput()
  outBuf[outPos] = uint8(ord('-'))
  outBuf[outPos + 1] = uint8(ord('1'))
  outBuf[outPos + 2] = 10'u8
  inc outPos, 3

proc writeAnswer(startIdx: int, bestLen: int) {.inline.} =
  if bestLen == 0:
    writeNotFound()
  else:
    writeInt(startIdx)
    writeByte(32'u8)
    writeInt(bestLen)
    writeByte(10'u8)

proc readSentence(firstByte: int): int =
  var length = 0
  if firstByte != 13:
    sentenceBuf[0] = uint8(firstByte)
    length = 1
  var done = false
  while not done:
    if inPos >= inEnd:
      fillInput()
      if inEnd == 0:
        break
    var idx = inPos
    let limit = inEnd
    while idx < limit:
      let b = inBuf[idx]
      inc idx
      if b == 10'u8:
        done = true
        break
      if b == 13'u8:
        continue
      if length >= sentenceBuf.len:
        sentenceBuf.setLen(sentenceBuf.len * 2)
      sentenceBuf[length] = b
      inc length
    inPos = idx
  return length

proc fillModTable(modulus: int) {.inline.} =
  var spaceVal = 32
  while spaceVal >= modulus:
    spaceVal -= modulus
  modIntensity[32] = spaceVal
  var lowerVal = 1
  while lowerVal >= modulus:
    lowerVal -= modulus
  for ch in 97 .. 122:
    modIntensity[ch] = lowerVal
    inc lowerVal
    if lowerVal == modulus:
      lowerVal = 0
  var upperVal = 51
  while upperVal >= modulus:
    upperVal -= modulus
  for ch in 65 .. 90:
    modIntensity[ch] = upperVal
    inc upperVal
    if upperVal == modulus:
      upperVal = 0

proc solveCase(sentenceLen: int, modulus: int, targetPower: int) =
  fillModTable(modulus)
  inc stampCounter
  if stampCounter > MaxStamp:
    for idx in 0 ..< MaxModulus:
      firstSeen[idx] = 0'u32
    stampCounter = 1'u32
  let curStamp = stampCounter
  let stampTag = curStamp shl 21
  firstSeen[0] = stampTag
  var curSum = 0
  var bestStart = -1
  var bestLen = 0
  for idx in 0 ..< sentenceLen:
    let weight = modIntensity[int(sentenceBuf[idx])]
    curSum += weight
    if curSum >= modulus:
      curSum -= modulus
    var needed = curSum - targetPower
    if needed < 0:
      needed += modulus
    let prevEntry = firstSeen[needed]
    if (prevEntry shr 21) == curStamp:
      let startIdx = int(prevEntry and PosMask)
      let span = idx + 1 - startIdx
      if span > bestLen:
        bestLen = span
        bestStart = startIdx
    if (firstSeen[curSum] shr 21) != curStamp:
      firstSeen[curSum] = stampTag or uint32(idx + 1)
  writeAnswer(bestStart, bestLen)

proc main() =
  sentenceBuf = newSeq[uint8](InitialSentenceCap)
  var endCh = 0
  let testCount = readInt(endCh)
  if endCh != 10 and endCh != -1:
    skipToNewline()
  for _ in 0 ..< testCount:
    let firstByte = skipEmptyLines()
    if firstByte < 0:
      break
    let sentenceLen = readSentence(firstByte)
    let modulus = readInt(endCh)
    let targetPower = readInt(endCh)
    if endCh != 10 and endCh != -1:
      skipToNewline()
    solveCase(sentenceLen, modulus, targetPower)
  flushOutput()

main()
