{.push checks: off.}
{.passC: "-O3".}

const
  InBufSize = 1 shl 18
  OutBufSize = 1 shl 18
  HexDigits = "0123456789ABCDEF"

var
  inBuf: array[InBufSize, char]
  inPos: int
  inLen: int
  outBuf: array[OutBufSize, char]
  outPos: int
  hexTable: array[256, int8]
  hexHi: array[256, char]
  hexLo: array[256, char]

proc initTables() =
  for code in 0 .. 255:
    hexTable[code] = -1
    hexHi[code] = HexDigits[code shr 4]
    hexLo[code] = HexDigits[code and 15]
  for digit in 0 .. 9:
    hexTable[ord('0') + digit] = int8(digit)
  for alpha in 0 .. 5:
    hexTable[ord('A') + alpha] = int8(10 + alpha)
    hexTable[ord('a') + alpha] = int8(10 + alpha)

proc nextByte(): int =
  if inPos >= inLen:
    inLen = stdin.readBuffer(addr inBuf[0], InBufSize)
    inPos = 0
    if inLen <= 0:
      return -1
  result = ord(inBuf[inPos])
  inc inPos

proc readInt(): int64 =
  var ch = nextByte()
  while ch >= 0 and ch <= 32:
    ch = nextByte()
  if ch < 0:
    return -1
  var value: int64 = 0
  while ch >= ord('0') and ch <= ord('9'):
    value = value * 10 + int64(ch - ord('0'))
    ch = nextByte()
  return value

proc readHexByte(): int =
  var ch = nextByte()
  while ch >= 0 and hexTable[ch] < 0:
    ch = nextByte()
  let hi = int(hexTable[ch])
  ch = nextByte()
  while ch >= 0 and hexTable[ch] < 0:
    ch = nextByte()
  let lo = int(hexTable[ch])
  return (hi shl 4) or lo

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc ensureSpace(needed: int) =
  if outPos + needed > OutBufSize:
    flushOut()

proc writeChar(ch: char) =
  if outPos >= OutBufSize:
    flushOut()
  outBuf[outPos] = ch
  inc outPos

proc writeInt(value: int64) =
  if value == 0:
    writeChar('0')
    return
  var digits: array[24, char]
  var length = 0
  var number = value
  while number > 0:
    digits[length] = char(ord('0') + int(number mod 10))
    inc length
    number = number div 10
  ensureSpace(length)
  while length > 0:
    dec length
    outBuf[outPos] = digits[length]
    inc outPos

proc decodeDataset(encoded: var seq[byte], encodedLen: int, datasetNumber: int64) =
  var decodedLen: int64 = 0
  var pos = 0
  while pos < encodedLen:
    let header = int(encoded[pos])
    inc pos
    if header >= 128:
      decodedLen += int64(header - 125)
      inc pos
    else:
      let literalCount = header + 1
      decodedLen += int64(literalCount)
      pos += literalCount

  ensureSpace(48)
  writeInt(datasetNumber)
  writeChar(' ')
  writeInt(decodedLen)
  writeChar('\n')

  var lineBytes = 0
  pos = 0
  while pos < encodedLen:
    let header = int(encoded[pos])
    inc pos
    if header >= 128:
      var remaining = header - 125
      let repeatByte = int(encoded[pos])
      inc pos
      let hi = hexHi[repeatByte]
      let lo = hexLo[repeatByte]
      while remaining > 0:
        let room = 40 - lineBytes
        let take = if remaining < room: remaining else: room
        ensureSpace(take * 2 + 1)
        var dst = outPos
        var step = 0
        while step < take:
          outBuf[dst] = hi
          outBuf[dst + 1] = lo
          dst += 2
          inc step
        outPos = dst
        lineBytes += take
        remaining -= take
        if lineBytes == 40:
          outBuf[outPos] = '\n'
          inc outPos
          lineBytes = 0
    else:
      var remaining = header + 1
      while remaining > 0:
        let room = 40 - lineBytes
        let take = if remaining < room: remaining else: room
        ensureSpace(take * 2 + 1)
        var dst = outPos
        var step = 0
        while step < take:
          let literalByte = int(encoded[pos + step])
          outBuf[dst] = hexHi[literalByte]
          outBuf[dst + 1] = hexLo[literalByte]
          dst += 2
          inc step
        outPos = dst
        pos += take
        lineBytes += take
        remaining -= take
        if lineBytes == 40:
          outBuf[outPos] = '\n'
          inc outPos
          lineBytes = 0

  if lineBytes > 0:
    writeChar('\n')

proc solve() =
  initTables()
  let datasetCount = readInt()
  if datasetCount < 0:
    return
  var encoded = newSeq[byte](5000)
  var index: int64 = 0
  while index < datasetCount:
    let datasetNumber = readInt()
    let encodedLen = int(readInt())
    if encodedLen > encoded.len:
      encoded.setLen(encodedLen)
    var pos = 0
    while pos < encodedLen:
      encoded[pos] = byte(readHexByte())
      inc pos
    decodeDataset(encoded, encodedLen, datasetNumber)
    inc index
  flushOut()

solve()
