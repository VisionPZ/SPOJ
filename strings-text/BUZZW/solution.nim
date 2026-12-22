{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  alphabetSize = 26
  initialCap = 1024
  newlineCode = 10
  upperACode = 65
  upperZCode = 90
  zeroDigitCode = 48

type
  SolverBuffers = object
    capacity: int
    letters: seq[int]
    suffixArray: seq[int]
    tempSuffixes: seq[int]
    rankArr: seq[int]
    tempRank: seq[int]
    counts: seq[int]
    lcp: seq[int]
    stackIdx: seq[int]
    leftBound: seq[int]
    bestFreq: seq[int]
    outBuf: string
    outLen: int

proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc initBuffers(): SolverBuffers =
  result.capacity = initialCap
  result.letters = newSeq[int](initialCap)
  result.suffixArray = newSeq[int](initialCap)
  result.tempSuffixes = newSeq[int](initialCap)
  result.rankArr = newSeq[int](initialCap)
  result.tempRank = newSeq[int](initialCap)
  result.counts = newSeq[int](initialCap + 2)
  result.lcp = newSeq[int](initialCap + 1)
  result.stackIdx = newSeq[int](initialCap + 1)
  result.leftBound = newSeq[int](initialCap + 1)
  result.bestFreq = newSeq[int](initialCap + 1)
  result.outBuf = newString(flushBlockBytes)
  result.outLen = 0

proc ensureCapacity(buf: var SolverBuffers, needed: int) =
  if needed <= buf.capacity:
    return
  var nextCap = buf.capacity
  while nextCap < needed:
    nextCap = nextCap shl 1
  buf.capacity = nextCap
  buf.letters.setLen(nextCap)
  buf.suffixArray.setLen(nextCap)
  buf.tempSuffixes.setLen(nextCap)
  buf.rankArr.setLen(nextCap)
  buf.tempRank.setLen(nextCap)
  buf.counts.setLen(nextCap + 2)
  buf.lcp.setLen(nextCap + 1)
  buf.stackIdx.setLen(nextCap + 1)
  buf.leftBound.setLen(nextCap + 1)
  buf.bestFreq.setLen(nextCap + 1)

proc flushOutput(buf: var SolverBuffers) =
  if buf.outLen > 0:
    discard stdout.writeBuffer(addr buf.outBuf[0], buf.outLen)
    buf.outLen = 0

proc writeByte(buf: var SolverBuffers, ch: char) =
  if buf.outLen >= flushBlockBytes:
    flushOutput(buf)
  buf.outBuf[buf.outLen] = ch
  inc buf.outLen

proc writeIntLine(buf: var SolverBuffers, value: int) =
  if buf.outLen + 24 >= flushBlockBytes:
    flushOutput(buf)
  var temp = value
  var digits: array[24, char]
  var digitCount = 0
  if temp == 0:
    digits[0] = '0'
    digitCount = 1
  else:
    while temp > 0:
      let q = temp div 10
      digits[digitCount] = chr(zeroDigitCode + (temp - q * 10))
      temp = q
      inc digitCount
  while digitCount > 0:
    dec digitCount
    buf.outBuf[buf.outLen] = digits[digitCount]
    inc buf.outLen
  buf.outBuf[buf.outLen] = '\n'
  inc buf.outLen

proc buildSuffixArray(buf: var SolverBuffers, textLen: int) =
  for c in 0 ..< alphabetSize:
    buf.counts[c] = 0
  for pos in 0 ..< textLen:
    inc buf.counts[buf.letters[pos]]
  for c in 1 ..< alphabetSize:
    buf.counts[c] = buf.counts[c] + buf.counts[c - 1]
  for pos in countdown(textLen - 1, 0):
    let code = buf.letters[pos]
    dec buf.counts[code]
    buf.suffixArray[buf.counts[code]] = pos

  var classes = 1
  buf.rankArr[buf.suffixArray[0]] = 1
  for i in 1 ..< textLen:
    if buf.letters[buf.suffixArray[i]] != buf.letters[buf.suffixArray[i - 1]]:
      inc classes
    buf.rankArr[buf.suffixArray[i]] = classes

  var step = 1
  while step < textLen and classes < textLen:
    var outIdx = 0
    for pos in (textLen - step) ..< textLen:
      buf.tempSuffixes[outIdx] = pos
      inc outIdx
    for i in 0 ..< textLen:
      let shifted = buf.suffixArray[i] - step
      if shifted >= 0:
        buf.tempSuffixes[outIdx] = shifted
        inc outIdx

    for c in 0 .. classes:
      buf.counts[c] = 0
    for i in 0 ..< textLen:
      inc buf.counts[buf.rankArr[buf.tempSuffixes[i]]]
    for c in 1 .. classes:
      buf.counts[c] = buf.counts[c] + buf.counts[c - 1]
    for i in countdown(textLen - 1, 0):
      let pos = buf.tempSuffixes[i]
      let bucket = buf.rankArr[pos]
      dec buf.counts[bucket]
      buf.suffixArray[buf.counts[bucket]] = pos

    var newClasses = 1
    buf.tempRank[buf.suffixArray[0]] = 1
    for i in 1 ..< textLen:
      let prevPos = buf.suffixArray[i - 1]
      let currPos = buf.suffixArray[i]
      let prevTail = if prevPos + step < textLen: buf.rankArr[prevPos + step] else: 0
      let currTail = if currPos + step < textLen: buf.rankArr[currPos + step] else: 0
      if buf.rankArr[prevPos] != buf.rankArr[currPos] or prevTail != currTail:
        inc newClasses
      buf.tempRank[currPos] = newClasses

    swap(buf.rankArr, buf.tempRank)
    classes = newClasses
    step = step shl 1

proc solveLine(buf: var SolverBuffers, textLen: int) =
  if textLen <= 1:
    writeByte(buf, '\n')
    return

  buildSuffixArray(buf, textLen)

  for i in 0 ..< textLen:
    buf.rankArr[buf.suffixArray[i]] = i

  var matched = 0
  var maxLcp = 0
  for pos in 0 ..< textLen:
    let rankIdx = buf.rankArr[pos]
    if rankIdx == 0:
      matched = 0
      continue
    let prevPos = buf.suffixArray[rankIdx - 1]
    while pos + matched < textLen and prevPos + matched < textLen and
        buf.letters[pos + matched] == buf.letters[prevPos + matched]:
      inc matched
    buf.lcp[rankIdx] = matched
    if matched > maxLcp:
      maxLcp = matched
    if matched > 0:
      dec matched

  if maxLcp == 0:
    writeByte(buf, '\n')
    return

  for length in 0 .. maxLcp:
    buf.bestFreq[length] = 0

  var stackTop = 0
  for i in 1 ..< textLen:
    let height = buf.lcp[i]
    while stackTop > 0 and buf.lcp[buf.stackIdx[stackTop - 1]] >= height:
      dec stackTop
    buf.leftBound[i] = if stackTop == 0: 0 else: buf.stackIdx[stackTop - 1]
    buf.stackIdx[stackTop] = i
    inc stackTop

  stackTop = 0
  for i in countdown(textLen - 1, 1):
    let height = buf.lcp[i]
    while stackTop > 0 and buf.lcp[buf.stackIdx[stackTop - 1]] >= height:
      dec stackTop
    let rightBound = if stackTop == 0: textLen else: buf.stackIdx[stackTop - 1]
    if height > 0:
      let freq = rightBound - buf.leftBound[i]
      if freq > buf.bestFreq[height]:
        buf.bestFreq[height] = freq
    buf.stackIdx[stackTop] = i
    inc stackTop

  for length in countdown(maxLcp - 1, 1):
    if buf.bestFreq[length + 1] > buf.bestFreq[length]:
      buf.bestFreq[length] = buf.bestFreq[length + 1]

  for length in 1 .. maxLcp:
    writeIntLine(buf, buf.bestFreq[length])
  writeByte(buf, '\n')

proc main() =
  let inputData = readAllInput()
  let totalLen = inputData.len
  var buf = initBuffers()
  var scanPos = 0

  while scanPos < totalLen:
    var textLen = 0
    while scanPos < totalLen:
      let code = ord(inputData[scanPos])
      inc scanPos
      if code == newlineCode:
        break
      if code >= upperACode and code <= upperZCode:
        if textLen >= buf.capacity:
          ensureCapacity(buf, textLen + 1)
        buf.letters[textLen] = code - upperACode
        inc textLen
    if textLen == 0:
      break
    solveLine(buf, textLen)

  flushOutput(buf)

main()
