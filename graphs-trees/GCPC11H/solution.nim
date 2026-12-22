{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  impossibleCost = 1'i64 shl 60
  spaceByte = 32
  zeroByte = 48
  nineByte = 57
  minusByte = 45
  plusByte = 43

var
  inputBuf = newString(readChunkBytes)
  inputPos = 0
  inputLen = 0
  inputEof = false
  outputBuf = newString(flushBlockBytes)
  outputPos = 0

proc readByte(): int {.inline.} =
  if inputPos >= inputLen:
    if inputEof:
      return -1
    inputLen = stdin.readBuffer(addr inputBuf[0], readChunkBytes)
    inputPos = 0
    if inputLen <= 0:
      inputEof = true
      return -1
  result = ord(inputBuf[inputPos])
  inc inputPos

proc nextInt64(): int64 =
  var ch = readByte()
  while ch != -1 and ch <= spaceByte:
    ch = readByte()
  if ch == -1:
    return 0'i64
  var sign = 1'i64
  if ch == minusByte:
    sign = -1'i64
    ch = readByte()
  elif ch == plusByte:
    ch = readByte()
  var value = 0'i64
  while ch >= zeroByte and ch <= nineByte:
    value = value * 10'i64 + int64(ch - zeroByte)
    ch = readByte()
  result = sign * value

proc flushOutput() =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputPos)
    outputPos = 0

proc writeByte(ch: char) {.inline.} =
  if outputPos >= flushBlockBytes:
    flushOutput()
  outputBuf[outputPos] = ch
  inc outputPos

proc writeSlice(data: string, count: int) =
  var offset = 0
  while offset < count:
    let spaceLeft = flushBlockBytes - outputPos
    let remaining = count - offset
    let chunk = if remaining < spaceLeft: remaining else: spaceLeft
    copyMem(addr outputBuf[outputPos], unsafeAddr data[offset], chunk)
    outputPos += chunk
    offset += chunk
    if outputPos >= flushBlockBytes:
      flushOutput()

proc writeImpossible() =
  const label = "IMPOSSIBLE\n"
  writeSlice(label, label.len)

proc solve() =
  let caseCount = int(nextInt64())
  var parentBits = newSeq[uint8](0)
  var directions = newString(0)

  for caseIdx in 0 ..< caseCount:
    let trackCount = int(nextInt64())
    let timeBudget = nextInt64()
    if parentBits.len < trackCount:
      parentBits.setLen(trackCount)
    if directions.len < trackCount:
      directions.setLen(trackCount)

    var trackLengthSum = 0'i64
    var startFDirF = 0'i64
    var startFDirB = impossibleCost
    var startBDirF = impossibleCost
    var startBDirB = 0'i64

    for trackIdx in 0 ..< trackCount:
      let trackLen = nextInt64()
      let costBB = nextInt64()
      let costBE = nextInt64()
      let costEB = nextInt64()
      let costEE = nextInt64()
      trackLengthSum += trackLen

      var bits = 0'u8

      let ffFromF = startFDirF + costEB
      let ffFromB = startFDirB + costBB
      var nextFF: int64
      if ffFromF <= ffFromB:
        nextFF = ffFromF
      else:
        nextFF = ffFromB
        bits = bits or 1'u8

      let fbFromF = startFDirF + costEE
      let fbFromB = startFDirB + costBE
      var nextFB: int64
      if fbFromF <= fbFromB:
        nextFB = fbFromF
      else:
        nextFB = fbFromB
        bits = bits or 2'u8

      let bfFromF = startBDirF + costEB
      let bfFromB = startBDirB + costBB
      var nextBF: int64
      if bfFromF <= bfFromB:
        nextBF = bfFromF
      else:
        nextBF = bfFromB
        bits = bits or 4'u8

      let bbFromF = startBDirF + costEE
      let bbFromB = startBDirB + costBE
      var nextBB: int64
      if bbFromF <= bbFromB:
        nextBB = bbFromF
      else:
        nextBB = bbFromB
        bits = bits or 8'u8

      parentBits[trackIdx] = bits
      startFDirF = nextFF
      startFDirB = nextFB
      startBDirF = nextBF
      startBDirB = nextBB

    let bestStart = if startFDirF <= startBDirB: 0 else: 1
    let bestTrans = if bestStart == 0: startFDirF else: startBDirB

    if trackLengthSum > timeBudget or bestTrans > timeBudget - trackLengthSum:
      writeImpossible()
    else:
      let bitShift = bestStart shl 1
      var curDir = bestStart
      for trackIdx in countdown(trackCount - 1, 1):
        let parentDir = int((parentBits[trackIdx] shr (bitShift + curDir)) and 1'u8)
        directions[trackIdx] = if parentDir == 0: 'F' else: 'B'
        curDir = parentDir
      directions[0] = if bestStart == 0: 'F' else: 'B'
      writeSlice(directions, trackCount)
      writeByte('\n')

  flushOutput()

solve()
