{.push checks: off.}
{.passC: "-O3".}

const
  MaxStations = 1_000_005
  InCap = 1 shl 18
  OutCap = 1 shl 18

var
  inBuf: array[InCap, char]
  inPos: int
  inLen: int
  outBuf: array[OutCap, char]
  outPos: int
  cwDiff: array[MaxStations, int32]
  ccwDiff: array[MaxStations, int32]
  status: array[MaxStations, uint8]

proc refill(): bool {.inline.} =
  inPos = 0
  inLen = stdin.readBuffer(addr inBuf[0], InCap)
  result = inLen > 0

proc nextByte(): int {.inline.} =
  if inPos >= inLen:
    if not refill():
      return -1
  result = ord(inBuf[inPos])
  inc inPos

proc readInt64(): int64 =
  var ch = nextByte()
  while ch >= 0 and ch <= 32:
    ch = nextByte()
  var neg = false
  if ch == ord('-'):
    neg = true
    ch = nextByte()
  var value: int64 = 0
  while ch >= ord('0') and ch <= ord('9'):
    value = value * 10 + int64(ch - ord('0'))
    ch = nextByte()
  if neg: -value else: value

proc flushOut() =
  var written = 0
  while written < outPos:
    let chunk = stdout.writeBuffer(addr outBuf[written], outPos - written)
    if chunk <= 0:
      break
    written += chunk
  outPos = 0

proc writeAllNo(count: int) =
  var blockSize = 0
  while blockSize < OutCap:
    outBuf[blockSize] = 'N'
    outBuf[blockSize + 1] = 'I'
    outBuf[blockSize + 2] = 'E'
    outBuf[blockSize + 3] = '\n'
    blockSize += 4
  var remaining = count * 4
  while remaining > 0:
    let take = if remaining < OutCap: remaining else: OutCap
    var written = 0
    while written < take:
      let chunk = stdout.writeBuffer(addr outBuf[written], take - written)
      if chunk <= 0:
        break
      written += chunk
    remaining -= take

proc writeAnswers(count: int) =
  var i = 0
  while i < count:
    if outPos == OutCap:
      flushOut()
    if status[i] != 0'u8:
      outBuf[outPos] = 'T'
      outBuf[outPos + 1] = 'A'
      outBuf[outPos + 2] = 'K'
      outBuf[outPos + 3] = '\n'
    else:
      outBuf[outPos] = 'N'
      outBuf[outPos + 1] = 'I'
      outBuf[outPos + 2] = 'E'
      outBuf[outPos + 3] = '\n'
    outPos += 4
    inc i
  if outPos > 0:
    flushOut()

proc main() =
  let stationCount = int(readInt64())
  var totalFuelBalance: int64 = 0
  var firstFuel: int32 = 0
  var prevDist: int32 = 0
  var i = 0
  while i < stationCount:
    let fuel = int32(readInt64())
    let dist = int32(readInt64())
    let diff = fuel - dist
    cwDiff[i] = diff
    totalFuelBalance += int64(diff)
    if i == 0:
      firstFuel = fuel
    else:
      ccwDiff[i] = fuel - prevDist
    prevDist = dist
    inc i
  if totalFuelBalance < 0:
    writeAllNo(stationCount)
    return
  ccwDiff[0] = firstFuel - prevDist

  var cwSum: int64 = 0
  var cwPrefixMin: int64 = 0
  var ccwSum: int64 = totalFuelBalance
  var ccwPrefixMin: int64 = totalFuelBalance
  i = 0
  while i < stationCount:
    var flags: uint8 = 0'u8
    if cwSum <= cwPrefixMin + totalFuelBalance:
      flags = flags or 1'u8
    if cwSum < cwPrefixMin:
      cwPrefixMin = cwSum
    cwSum += int64(cwDiff[i])
    ccwSum -= int64(ccwDiff[i])
    if ccwSum <= ccwPrefixMin:
      flags = flags or 2'u8
    if ccwSum < ccwPrefixMin:
      ccwPrefixMin = ccwSum
    status[i] = flags
    inc i

  cwSum = totalFuelBalance
  var cwSuffixMin: int64 = totalFuelBalance
  ccwSum = 0
  var ccwSuffixMin: int64 = 0
  i = stationCount - 1
  while i >= 0:
    let flags = status[i]
    cwSum -= int64(cwDiff[i])
    let cwValid = (flags and 1'u8) != 0'u8 and cwSum <= cwSuffixMin
    if cwSum < cwSuffixMin:
      cwSuffixMin = cwSum
    let ccwValid = (flags and 2'u8) != 0'u8 and ccwSum <= ccwSuffixMin + totalFuelBalance
    if ccwSum < ccwSuffixMin:
      ccwSuffixMin = ccwSum
    ccwSum += int64(ccwDiff[i])
    status[i] = if cwValid or ccwValid: 1'u8 else: 0'u8
    dec i

  writeAnswers(stationCount)

main()
