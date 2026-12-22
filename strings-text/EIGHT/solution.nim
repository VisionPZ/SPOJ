{.push checks: off.}
{.passC: "-O3".}

const
  MaxGrid = 1000
  MaxStride = 1003
  MaxDiags = 2000
  MaxWordLen = 10
  OutBufSize = 1 shl 18

var
  grid: array[MaxGrid, array[MaxStride, uint8]]
  rowMask: array[MaxGrid, uint16]
  colMask: array[MaxGrid, uint16]
  mainMask: array[MaxDiags, uint16]
  antiMask: array[MaxDiags, uint16]
  rowCount: array[MaxGrid, array[MaxWordLen, uint16]]
  colCount: array[MaxGrid, array[MaxWordLen, uint16]]
  mainCount: array[MaxDiags, array[MaxWordLen, uint16]]
  antiCount: array[MaxDiags, array[MaxWordLen, uint16]]
  charMap: array[26, uint8]
  wordFreq: array[MaxWordLen, uint16]
  totalCharCount: array[MaxWordLen, int]
  fwdPos: array[MaxWordLen, array[MaxWordLen, int]]
  bwdPos: array[MaxWordLen, array[MaxWordLen, int]]
  fwdCount: array[MaxWordLen, int]
  bwdCount: array[MaxWordLen, int]
  fwdSingle: array[MaxWordLen, int]
  bwdSingle: array[MaxWordLen, int]
  outBuf: array[OutBufSize, char]
  outLen: int

proc flushOut() =
  if outLen > 0:
    discard stdout.writeBuffer(addr outBuf[0], outLen)
    outLen = 0

proc writeUint64Line(value: uint64) =
  var digits: array[24, char]
  var length = 0
  var current = value
  if current == 0'u64:
    digits[0] = '0'
    length = 1
  else:
    while current > 0'u64:
      digits[length] = char(ord('0') + int(current mod 10'u64))
      current = current div 10'u64
      inc length
  if outLen + length + 1 > OutBufSize:
    flushOut()
  for idx in countdown(length - 1, 0):
    outBuf[outLen] = digits[idx]
    inc outLen
  outBuf[outLen] = '\n'
  inc outLen

proc readBulkStdin(): string =
  var capacity = 1 shl 21
  var data = newString(capacity)
  var totalRead = 0
  while true:
    if totalRead == capacity:
      capacity = capacity shl 1
      data.setLen(capacity)
    let got = stdin.readBuffer(addr data[totalRead], capacity - totalRead)
    if got <= 0:
      break
    totalRead += got
  data.setLen(totalRead)
  return data

proc main() =
  let inputData = readBulkStdin()
  let inputLen = inputData.len
  var cursor = 0

  while cursor < inputLen and inputData[cursor] <= ' ':
    inc cursor

  var gridSize = 0
  while cursor < inputLen and inputData[cursor] >= '0' and inputData[cursor] <= '9':
    gridSize = gridSize * 10 + (ord(inputData[cursor]) - ord('0'))
    inc cursor

  while cursor < inputLen and inputData[cursor] <= ' ':
    inc cursor

  var wordChars: array[MaxWordLen, uint8]
  var wordLen = 0
  while cursor < inputLen and inputData[cursor] >= 'a' and inputData[cursor] <= 'z':
    wordChars[wordLen] = uint8(ord(inputData[cursor]) - ord('a'))
    inc wordLen
    inc cursor

  for letter in 0 .. 25:
    charMap[letter] = 255'u8

  var alphaSize = 0
  var wordIds: array[MaxWordLen, int]
  for pos in 0 ..< wordLen:
    let letter = int(wordChars[pos])
    if charMap[letter] == 255'u8:
      charMap[letter] = uint8(alphaSize)
      inc alphaSize
    let cid = int(charMap[letter])
    wordIds[pos] = cid
    inc wordFreq[cid]

  var isPalindrome = true
  for pos in 0 ..< (wordLen div 2):
    if wordIds[pos] != wordIds[wordLen - 1 - pos]:
      isPalindrome = false
      break

  for pos in countdown(wordLen - 1, 0):
    let fwdId = wordIds[pos]
    fwdPos[fwdId][fwdCount[fwdId]] = pos + 1
    inc fwdCount[fwdId]
    fwdSingle[fwdId] = pos + 1

    let bwdId = wordIds[wordLen - 1 - pos]
    bwdPos[bwdId][bwdCount[bwdId]] = pos + 1
    inc bwdCount[bwdId]
    bwdSingle[bwdId] = pos + 1

  var needFreqCheck = false
  for cid in 0 ..< alphaSize:
    if wordFreq[cid] > 1'u16:
      needFreqCheck = true
      break

  let fullMask = uint16((1 shl alphaSize) - 1)
  let mainOffset = gridSize - 1

  for row in 0 ..< gridSize:
    var rMask: uint16 = 0
    for col in 0 ..< gridSize:
      while cursor < inputLen and (inputData[cursor] < 'a' or inputData[cursor] > 'z'):
        inc cursor
      let mapped = charMap[ord(inputData[cursor]) - ord('a')]
      inc cursor
      grid[row][col] = mapped
      if int(mapped) < alphaSize:
        let cid = int(mapped)
        let bit = uint16(1 shl cid)
        rMask = rMask or bit
        colMask[col] = colMask[col] or bit
        let mainIdx = mainOffset + row - col
        let antiIdx = row + col
        mainMask[mainIdx] = mainMask[mainIdx] or bit
        antiMask[antiIdx] = antiMask[antiIdx] or bit
        inc totalCharCount[cid]
        if needFreqCheck:
          inc rowCount[row][cid]
          inc colCount[col][cid]
          inc mainCount[mainIdx][cid]
          inc antiCount[antiIdx][cid]
    rowMask[row] = rMask

  for cid in 0 ..< alphaSize:
    if totalCharCount[cid] < int(wordFreq[cid]):
      writeUint64Line(0'u64)
      flushOut()
      return

  let allDistinct = (alphaSize == wordLen)
  var totalWays: uint64 = 0

  var lineFreqOk: bool

  template checkLineFreq(cntArr: untyped): bool =
    lineFreqOk = true
    if needFreqCheck:
      for cid in 0 ..< alphaSize:
        if cntArr[cid] < wordFreq[cid]:
          lineFreqOk = false
          break
    lineFreqOk

  var dpFwd: array[MaxWordLen + 1, uint64]
  var dpBwd: array[MaxWordLen + 1, uint64]

  template resetDp() =
    dpFwd[0] = 1'u64
    dpBwd[0] = 1'u64
    for idx in 1 .. wordLen:
      dpFwd[idx] = 0'u64
      dpBwd[idx] = 0'u64

  template updateDistinct(cid: int) =
    let fp = fwdSingle[cid]
    dpFwd[fp] = dpFwd[fp] + dpFwd[fp - 1]
    if not isPalindrome:
      let bp = bwdSingle[cid]
      dpBwd[bp] = dpBwd[bp] + dpBwd[bp - 1]

  template updateGeneral(cid: int) =
    for k in 0 ..< fwdCount[cid]:
      let fp = fwdPos[cid][k]
      dpFwd[fp] = dpFwd[fp] + dpFwd[fp - 1]
    if not isPalindrome:
      for k in 0 ..< bwdCount[cid]:
        let bp = bwdPos[cid][k]
        dpBwd[bp] = dpBwd[bp] + dpBwd[bp - 1]

  template addLineResult() =
    totalWays = totalWays + dpFwd[wordLen]
    if not isPalindrome:
      totalWays = totalWays + dpBwd[wordLen]

  for row in 0 ..< gridSize:
    if rowMask[row] != fullMask:
      continue
    if not checkLineFreq(rowCount[row]):
      continue
    resetDp()
    if allDistinct:
      for col in 0 ..< gridSize:
        let cid = int(grid[row][col])
        if cid < alphaSize:
          updateDistinct(cid)
    else:
      for col in 0 ..< gridSize:
        let cid = int(grid[row][col])
        if cid < alphaSize:
          updateGeneral(cid)
    addLineResult()

  for col in 0 ..< gridSize:
    if colMask[col] != fullMask:
      continue
    if not checkLineFreq(colCount[col]):
      continue
    resetDp()
    if allDistinct:
      for row in 0 ..< gridSize:
        let cid = int(grid[row][col])
        if cid < alphaSize:
          updateDistinct(cid)
    else:
      for row in 0 ..< gridSize:
        let cid = int(grid[row][col])
        if cid < alphaSize:
          updateGeneral(cid)
    addLineResult()

  let maxDiagIdx = 2 * gridSize - 2
  for mainIdx in 0 .. maxDiagIdx:
    if mainMask[mainIdx] != fullMask:
      continue
    if not checkLineFreq(mainCount[mainIdx]):
      continue
    let diff = mainIdx - mainOffset
    var row = if diff >= 0: diff else: 0
    var col = if diff >= 0: 0 else: -diff
    let steps = gridSize - (if diff >= 0: diff else: -diff)
    if steps < wordLen:
      continue
    resetDp()
    if allDistinct:
      for step in 0 ..< steps:
        let cid = int(grid[row][col])
        if cid < alphaSize:
          updateDistinct(cid)
        inc row
        inc col
    else:
      for step in 0 ..< steps:
        let cid = int(grid[row][col])
        if cid < alphaSize:
          updateGeneral(cid)
        inc row
        inc col
    addLineResult()

  for antiIdx in 0 .. maxDiagIdx:
    if antiMask[antiIdx] != fullMask:
      continue
    if not checkLineFreq(antiCount[antiIdx]):
      continue
    var row = if antiIdx < gridSize: 0 else: antiIdx - gridSize + 1
    var col = if antiIdx < gridSize: antiIdx else: gridSize - 1
    let steps = if antiIdx < gridSize: antiIdx + 1 else: 2 * gridSize - 1 - antiIdx
    if steps < wordLen:
      continue
    resetDp()
    if allDistinct:
      for step in 0 ..< steps:
        let cid = int(grid[row][col])
        if cid < alphaSize:
          updateDistinct(cid)
        inc row
        dec col
    else:
      for step in 0 ..< steps:
        let cid = int(grid[row][col])
        if cid < alphaSize:
          updateGeneral(cid)
        inc row
        dec col
    addLineResult()

  if isPalindrome:
    totalWays = totalWays shl 1

  writeUint64Line(totalWays)
  flushOut()

main()
