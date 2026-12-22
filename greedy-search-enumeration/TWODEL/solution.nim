{.push checks: off.}
{.passC: "-O3".}

const
  flushThreshold = 1 shl 18
  readChunkSize = 1 shl 18
  coordOffset = 100_000_000'i32
  radixBits = 14
  radixSize = 1 shl radixBits
  radixMask = radixSize - 1
  indexBits = 17
  indexMask = (1'u64 shl indexBits) - 1'u64
  infVal = 4_000_000_000_000_000_000'i64

var
  inputData = ""
  inputLength = 0
  scanPos = 0
  outputBuffer = newStringOfCap(flushThreshold + 64)
  digitScratch: array[24, char]
  buckets: array[radixSize, int32]

proc loadInput() =
  var totalRead = 0
  while true:
    inputData.setLen(totalRead + readChunkSize)
    let got = stdin.readBuffer(addr inputData[totalRead], readChunkSize)
    totalRead += got
    if got < readChunkSize:
      break
  inputData.setLen(totalRead)
  inputLength = totalRead

proc nextInt32(): int32 =
  while scanPos < inputLength and ord(inputData[scanPos]) <= 32:
    scanPos += 1
  var neg = false
  if scanPos < inputLength:
    let ch = inputData[scanPos]
    if ch == '-':
      neg = true
      scanPos += 1
    elif ch == '+':
      scanPos += 1
  var value: int32 = 0
  while scanPos < inputLength:
    let code = ord(inputData[scanPos])
    if code < 48 or code > 57:
      break
    value = value * 10'i32 + int32(code - 48)
    scanPos += 1
  if neg:
    return -value
  return value

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendInt64(value: int64) =
  var remaining = value
  if remaining < 0'i64:
    outputBuffer.add('-')
    remaining = -remaining
  if remaining == 0'i64:
    outputBuffer.add('0')
    return
  var digitCount = 0
  while remaining > 0'i64:
    let q = remaining div 10'i64
    let r = remaining - q * 10'i64
    digitScratch[digitCount] = char(48 + int(r))
    digitCount += 1
    remaining = q
  while digitCount > 0:
    digitCount -= 1
    outputBuffer.add(digitScratch[digitCount])

proc radixPass(src: seq[uint64], dst: var seq[uint64], count: int, shift: int) =
  for b in 0 ..< radixSize:
    buckets[b] = 0
  for i in 0 ..< count:
    let key = int((src[i] shr shift) and uint64(radixMask))
    buckets[key] += 1
  var running: int32 = 0
  for b in 0 ..< radixSize:
    let c = buckets[b]
    buckets[b] = running
    running += c
  for i in 0 ..< count:
    let item = src[i]
    let key = int((item shr shift) and uint64(radixMask))
    let pos = int(buckets[key])
    dst[pos] = item
    buckets[key] = int32(pos + 1)

proc solve() =
  loadInput()
  if inputLength == 0:
    return
  let n = int(nextInt32())
  var orders = newSeq[int32](n)
  var orderCount = 0
  var prevRaw: int32 = 0
  for _ in 0 ..< n:
    let pos = nextInt32()
    if pos != prevRaw:
      orders[orderCount] = pos
      orderCount += 1
      prevRaw = pos
  if orderCount == 0:
    outputBuffer.add('0')
    outputBuffer.add('\n')
    flushOutput()
    return

  let totalItems = orderCount + 1
  var packed = newSeq[uint64](totalItems)
  var scratch = newSeq[uint64](totalItems)
  packed[0] = uint64(coordOffset) shl indexBits
  for i in 0 ..< orderCount:
    let shifted = uint64(orders[i] + coordOffset)
    packed[i + 1] = (shifted shl indexBits) or uint64(i + 1)

  radixPass(packed, scratch, totalItems, indexBits)
  radixPass(scratch, packed, totalItems, indexBits + radixBits)

  var ranks = newSeq[int32](totalItems)
  var distinctCount: int32 = 0
  var lastKey = not 0'u64
  for i in 0 ..< totalItems:
    let item = packed[i]
    let key = item shr indexBits
    if key != lastKey:
      distinctCount += 1
      lastKey = key
    ranks[int(item and indexMask)] = distinctCount

  let size = int(distinctCount) + 1
  var bitPref = newSeq[int64](size)
  var bitSuff = newSeq[int64](size)
  for i in 1 ..< size:
    bitPref[i] = infVal
    bitSuff[i] = infVal

  var prevRank = ranks[0]
  var idx = prevRank
  while idx <= distinctCount:
    if 0'i64 >= bitPref[idx]:
      break
    bitPref[idx] = 0'i64
    idx += idx and -idx
  idx = prevRank
  while idx > 0:
    if 0'i64 >= bitSuff[idx]:
      break
    bitSuff[idx] = 0'i64
    idx -= idx and -idx

  var prevPos: int64 = 0
  var offset: int64 = 0
  var minShifted: int64 = 0

  for i in 0 ..< orderCount:
    let curPos = int64(orders[i])
    let curRank = ranks[i + 1]
    var step = curPos - prevPos
    if step < 0:
      step = -step

    var prefMin = infVal
    idx = curRank
    while idx > 0:
      let v = bitPref[idx]
      if v < prefMin:
        prefMin = v
      idx -= idx and -idx

    var suffMin = infVal
    idx = curRank
    while idx <= distinctCount:
      let v = bitSuff[idx]
      if v < suffMin:
        suffMin = v
      idx += idx and -idx

    let leftBest = prefMin + curPos
    let rightBest = suffMin - curPos
    let switchBest = if leftBest < rightBest: leftBest else: rightBest
    let cand = switchBest - step
    if cand < minShifted:
      minShifted = cand

    let prefVal = cand - prevPos
    idx = prevRank
    while idx <= distinctCount:
      if prefVal >= bitPref[idx]:
        break
      bitPref[idx] = prefVal
      idx += idx and -idx

    let suffVal = cand + prevPos
    idx = prevRank
    while idx > 0:
      if suffVal >= bitSuff[idx]:
        break
      bitSuff[idx] = suffVal
      idx -= idx and -idx

    offset += step
    prevPos = curPos
    prevRank = curRank

  appendInt64(minShifted + offset)
  outputBuffer.add('\n')
  flushOutput()

solve()
