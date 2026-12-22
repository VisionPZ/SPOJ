{.push checks: off.}
{.passC: "-O3".}

const
  maxLength = 100000
  alphabetSize = 26
  firstLetterCode = 97
  firstDigitCode = 48
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 32

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int

  swordChars: array[maxLength + 2, char]
  suffixArr: array[maxLength + 2, int32]
  orderBuf: array[maxLength + 2, int32]
  rankArr: array[maxLength + 2, int32]
  nextRank: array[maxLength + 2, int32]
  counts: array[maxLength + 2, int32]
  lcpArr: array[maxLength + 2, int32]
  edgeHead: array[maxLength + 4, int32]
  edgeOrder: array[maxLength + 2, int32]
  dsuParent: array[maxLength + 2, int32]
  dsuSize: array[maxLength + 2, int32]
  dsuMinStart: array[maxLength + 2, int32]
  freqByStart: array[maxLength + 2, int32]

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

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc readWord(length: int) =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return
    if ch > ' ':
      break
  var written = 0
  while written < length:
    swordChars[written] = ch
    inc written
    if written >= length:
      break
    if not nextByte(ch):
      break
    while ch <= ' ':
      if not nextByte(ch):
        return

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeInt64Line(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    outputBuf[outputPos + 1] = '\n'
    outputPos += 2
    return
  var revDigits: array[24, char]
  var digitCount = 0
  var rem = value
  while rem > 0'i64:
    let quot = rem div 10'i64
    revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc buildSuffixArray(length: int) =
  for idx in 0 ..< alphabetSize:
    counts[idx] = 0'i32
  for pos in 0 ..< length:
    let charCode = ord(swordChars[pos]) - firstLetterCode
    rankArr[pos] = int32(charCode)
    inc counts[charCode]
  for idx in 1 ..< alphabetSize:
    counts[idx] += counts[idx - 1]
  for pos in countdown(length - 1, 0):
    let charCode = int(rankArr[pos])
    dec counts[charCode]
    suffixArr[int(counts[charCode])] = int32(pos)

  var numClasses = 1
  nextRank[int(suffixArr[0])] = 0'i32
  for idx in 1 ..< length:
    let curStart = int(suffixArr[idx])
    let prevStart = int(suffixArr[idx - 1])
    if rankArr[curStart] != rankArr[prevStart]:
      inc numClasses
    nextRank[curStart] = int32(numClasses - 1)
  for pos in 0 ..< length:
    rankArr[pos] = nextRank[pos]

  var step = 1
  while step < length and numClasses < length:
    var outCount = 0
    for pos in (length - step) ..< length:
      orderBuf[outCount] = int32(pos)
      inc outCount
    for idx in 0 ..< length:
      let cand = int(suffixArr[idx]) - step
      if cand >= 0:
        orderBuf[outCount] = int32(cand)
        inc outCount

    for cls in 0 ..< numClasses:
      counts[cls] = 0'i32
    for idx in 0 ..< length:
      inc counts[int(rankArr[int(orderBuf[idx])])]
    for cls in 1 ..< numClasses:
      counts[cls] += counts[cls - 1]
    for idx in countdown(length - 1, 0):
      let startPos = int(orderBuf[idx])
      let cls = int(rankArr[startPos])
      dec counts[cls]
      suffixArr[int(counts[cls])] = int32(startPos)

    var newClasses = 1
    nextRank[int(suffixArr[0])] = 0'i32
    for idx in 1 ..< length:
      let curStart = int(suffixArr[idx])
      let prevStart = int(suffixArr[idx - 1])
      let curSecond = if curStart + step < length: rankArr[curStart + step] else: -1'i32
      let prevSecond = if prevStart + step < length: rankArr[prevStart + step] else: -1'i32
      if rankArr[curStart] != rankArr[prevStart] or curSecond != prevSecond:
        inc newClasses
      nextRank[curStart] = int32(newClasses - 1)
    for pos in 0 ..< length:
      rankArr[pos] = nextRank[pos]
    numClasses = newClasses
    step = step shl 1

proc buildLcpArray(length: int) =
  var matched = 0
  for pos in 0 ..< length:
    let rankPos = int(rankArr[pos])
    if rankPos == length - 1:
      matched = 0
    else:
      let nextStart = int(suffixArr[rankPos + 1])
      while pos + matched < length and nextStart + matched < length and
            swordChars[pos + matched] == swordChars[nextStart + matched]:
        inc matched
      lcpArr[rankPos] = int32(matched)
      if matched > 0:
        dec matched

proc findRoot(node: int): int =
  var root = node
  while int(dsuParent[root]) != root:
    root = int(dsuParent[root])
  var curr = node
  while int(dsuParent[curr]) != root:
    let nextNode = int(dsuParent[curr])
    dsuParent[curr] = int32(root)
    curr = nextNode
  result = root

proc unionNodes(leftNode, rightNode: int) =
  var rootA = findRoot(leftNode)
  var rootB = findRoot(rightNode)
  if rootA == rootB:
    return
  if dsuSize[rootA] < dsuSize[rootB]:
    let saved = rootA
    rootA = rootB
    rootB = saved
  dsuParent[rootB] = int32(rootA)
  dsuSize[rootA] += dsuSize[rootB]
  if dsuMinStart[rootB] < dsuMinStart[rootA]:
    dsuMinStart[rootA] = dsuMinStart[rootB]

proc computeStrength(length: int): int64 =
  if length <= 1:
    return 0'i64
  buildSuffixArray(length)
  buildLcpArray(length)

  let edgeCount = length - 1
  for val in 0 .. length:
    counts[val] = 0'i32
  for rankPos in 0 ..< edgeCount:
    inc counts[int(lcpArr[rankPos])]
  var runningOffset = 0'i32
  for val in 0 .. length:
    edgeHead[val] = runningOffset
    runningOffset += counts[val]
  edgeHead[length + 1] = runningOffset
  for val in 0 .. length:
    counts[val] = edgeHead[val]
  for rankPos in 0 ..< edgeCount:
    let val = int(lcpArr[rankPos])
    let dst = int(counts[val])
    edgeOrder[dst] = int32(rankPos)
    counts[val] = int32(dst + 1)

  for pos in 0 ..< length:
    dsuParent[pos] = int32(pos)
    dsuSize[pos] = 1'i32
    dsuMinStart[pos] = suffixArr[pos]
    freqByStart[pos] = 0'i32

  var bestRank = int(rankArr[0])
  for subLen in countdown(length, 1):
    let bucketStart = int(edgeHead[subLen])
    let bucketEnd = int(edgeHead[subLen + 1])
    for edgeIdx in bucketStart ..< bucketEnd:
      let rankPos = int(edgeOrder[edgeIdx])
      unionNodes(rankPos, rankPos + 1)
    let addedRank = int(rankArr[length - subLen])
    if addedRank < bestRank:
      bestRank = addedRank
    let chosenStart = int(dsuMinStart[findRoot(bestRank)])
    inc freqByStart[chosenStart]

  var seenCount = 0'i64
  var seenSum = 0'i64
  var halfTotal = 0'i64
  for startPos in 0 ..< length:
    let countHere = int64(freqByStart[startPos])
    if countHere > 0'i64:
      halfTotal += countHere * (int64(startPos) * seenCount - seenSum)
      seenCount += countHere
      seenSum += int64(startPos) * countHere
  result = halfTotal * 2'i64

proc main() =
  var length = 0
  if not readNextInt(length):
    return
  readWord(length)
  writeInt64Line(computeStrength(length))
  flushOutput()

main()
