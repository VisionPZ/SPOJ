{.push checks: off.}
{.passC: "-O3".}

const
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  alphabetSize = 256
  maxQueryValue = 9223372036854775807'i64
  maxSafeMul = maxQueryValue div 10'i64

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  suffixArr: seq[int32]
  lcpArr: seq[int32]
  prefixDistinct: seq[int64]
  lcpMin: seq[int32]
  saMin: seq[int32]
  treeSize: int

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextToken(token: var string): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  token.setLen(0)
  while ch > ' ':
    token.add(ch)
    if not nextByte(ch):
      break
  return true

proc readNextInt64(parsed: var int64, isInvalid: var bool): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var isNegative = false
  if ch == '-':
    isNegative = true
    if not nextByte(ch):
      isInvalid = true
      parsed = 0'i64
      return true
  elif ch == '+':
    if not nextByte(ch):
      isInvalid = true
      parsed = 0'i64
      return true
  var acc = 0'i64
  var overflowed = false
  while ch >= '0' and ch <= '9':
    let digit = int64(ord(ch) - firstDigitCode)
    if acc > maxSafeMul or (acc == maxSafeMul and digit > 7'i64):
      overflowed = true
    elif not overflowed:
      acc = acc * 10'i64 + digit
    if not nextByte(ch):
      break
  isInvalid = isNegative or overflowed
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writePosInt(value: int) =
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  while rem > 0:
    let quot = rem div 10
    revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeAnswer(startOneBased: int, subLen: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  writePosInt(startOneBased)
  outputBuf[outputPos] = ' '
  inc outputPos
  writePosInt(subLen)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc writeNotFound() =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  outputBuf[outputPos] = '-'
  outputBuf[outputPos + 1] = '1'
  outputBuf[outputPos + 2] = '\n'
  outputPos += 3

proc buildSuffixData(text: string) =
  let textLen = text.len
  suffixArr = newSeq[int32](textLen)
  lcpArr = newSeq[int32](textLen)
  prefixDistinct = newSeq[int64](textLen)
  if textLen == 0:
    return

  var countSize = alphabetSize
  if textLen > countSize:
    countSize = textLen
  var counts = newSeq[int32](countSize)
  var rankArr = newSeq[int32](textLen)
  var nextRank = newSeq[int32](textLen)
  var orderBuf = newSeq[int32](textLen)

  for idx in 0 ..< textLen:
    inc counts[ord(text[idx])]
  for bucket in 1 ..< alphabetSize:
    counts[bucket] += counts[bucket - 1]
  for idx in countdown(textLen - 1, 0):
    let byteVal = ord(text[idx])
    dec counts[byteVal]
    suffixArr[counts[byteVal]] = int32(idx)

  rankArr[suffixArr[0]] = 0'i32
  var classCount = 1
  for idx in 1 ..< textLen:
    if text[suffixArr[idx]] != text[suffixArr[idx - 1]]:
      inc classCount
    rankArr[suffixArr[idx]] = int32(classCount - 1)

  var step = 1
  while step < textLen and classCount < textLen:
    var writePos = 0
    for idx in textLen - step ..< textLen:
      orderBuf[writePos] = int32(idx)
      inc writePos
    for idx in 0 ..< textLen:
      let cand = int(suffixArr[idx])
      if cand >= step:
        orderBuf[writePos] = int32(cand - step)
        inc writePos

    for bucket in 0 ..< classCount:
      counts[bucket] = 0'i32
    for idx in 0 ..< textLen:
      inc counts[rankArr[orderBuf[idx]]]
    for bucket in 1 ..< classCount:
      counts[bucket] += counts[bucket - 1]
    for idx in countdown(textLen - 1, 0):
      let cand = orderBuf[idx]
      let key = rankArr[cand]
      dec counts[key]
      suffixArr[counts[key]] = cand

    nextRank[suffixArr[0]] = 0'i32
    var nextClasses = 1
    for idx in 1 ..< textLen:
      let prevStart = int(suffixArr[idx - 1])
      let currStart = int(suffixArr[idx])
      let prevSecond = if prevStart + step < textLen: rankArr[prevStart + step] else: -1'i32
      let currSecond = if currStart + step < textLen: rankArr[currStart + step] else: -1'i32
      if rankArr[prevStart] != rankArr[currStart] or prevSecond != currSecond:
        inc nextClasses
      nextRank[currStart] = int32(nextClasses - 1)
    swap(rankArr, nextRank)
    classCount = nextClasses
    step = step shl 1

  var invSuffix = newSeq[int32](textLen)
  for idx in 0 ..< textLen:
    invSuffix[suffixArr[idx]] = int32(idx)

  lcpArr[0] = 0'i32
  var matchLen = 0
  for startPos in 0 ..< textLen:
    let saPos = int(invSuffix[startPos])
    if saPos == 0:
      matchLen = 0
      continue
    let prevStart = int(suffixArr[saPos - 1])
    while startPos + matchLen < textLen and prevStart + matchLen < textLen and
          text[startPos + matchLen] == text[prevStart + matchLen]:
      inc matchLen
    lcpArr[saPos] = int32(matchLen)
    if matchLen > 0:
      dec matchLen

  var totalDistinct = 0'i64
  for idx in 0 ..< textLen:
    totalDistinct += int64(textLen - int(suffixArr[idx]) - int(lcpArr[idx]))
    prefixDistinct[idx] = totalDistinct

  treeSize = 1
  while treeSize < textLen:
    treeSize = treeSize shl 1
  lcpMin = newSeq[int32](treeSize shl 1)
  saMin = newSeq[int32](treeSize shl 1)
  for idx in 0 ..< textLen:
    lcpMin[treeSize + idx] = lcpArr[idx]
    saMin[treeSize + idx] = suffixArr[idx]
  for idx in textLen ..< treeSize:
    saMin[treeSize + idx] = int32(textLen)
  for node in countdown(treeSize - 1, 1):
    let leftChild = node shl 1
    let rightChild = leftChild or 1
    lcpMin[node] = if lcpMin[leftChild] < lcpMin[rightChild]: lcpMin[leftChild] else: lcpMin[rightChild]
    saMin[node] = if saMin[leftChild] < saMin[rightChild]: saMin[leftChild] else: saMin[rightChild]

proc firstSmallerLcp(startPos: int, target: int32, textLen: int): int =
  if startPos >= textLen:
    return textLen
  var node = treeSize + startPos
  while true:
    if lcpMin[node] < target:
      break
    if (node and 1) == 1:
      inc node
      if (node and (node - 1)) == 0:
        return textLen
    node = node shr 1
  while node < treeSize:
    node = node shl 1
    if lcpMin[node] >= target:
      inc node
  result = node - treeSize
  if result > textLen:
    result = textLen

proc rangeMinSuffix(leftIdx: int, rightIdx: int): int =
  var leftNode = treeSize + leftIdx
  var rightNode = treeSize + rightIdx
  var best = high(int32)
  while leftNode <= rightNode:
    if (leftNode and 1) == 1:
      if saMin[leftNode] < best:
        best = saMin[leftNode]
      inc leftNode
    if (rightNode and 1) == 0:
      if saMin[rightNode] < best:
        best = saMin[rightNode]
      dec rightNode
    leftNode = leftNode shr 1
    rightNode = rightNode shr 1
  result = int(best)

proc findSuffixIndex(targetRank: int64, textLen: int): int =
  var lowIdx = 0
  var highIdx = textLen - 1
  while lowIdx < highIdx:
    let midIdx = (lowIdx + highIdx) shr 1
    if prefixDistinct[midIdx] < targetRank:
      lowIdx = midIdx + 1
    else:
      highIdx = midIdx
  result = lowIdx

proc main() =
  var text = ""
  if not readNextToken(text):
    return
  var queryCountVal = 0'i64
  var badQueryCount = false
  if not readNextInt64(queryCountVal, badQueryCount):
    return
  let queryCount = if badQueryCount: 0 else: int(queryCountVal)
  let textLen = text.len
  buildSuffixData(text)
  let totalDistinct = if textLen > 0: prefixDistinct[textLen - 1] else: 0'i64

  for queryIdx in 0 ..< queryCount:
    var targetRank = 0'i64
    var invalidRank = false
    if not readNextInt64(targetRank, invalidRank):
      break
    if invalidRank or targetRank <= 0'i64 or targetRank > totalDistinct:
      writeNotFound()
      continue
    let saPos = findSuffixIndex(targetRank, textLen)
    let prevDistinct = if saPos > 0: prefixDistinct[saPos - 1] else: 0'i64
    let subLen = int(lcpArr[saPos]) + int(targetRank - prevDistinct)
    let rightBound = firstSmallerLcp(saPos + 1, int32(subLen), textLen) - 1
    let firstStart = rangeMinSuffix(saPos, rightBound)
    writeAnswer(firstStart + 1, subLen)
  flushOutput()

main()
