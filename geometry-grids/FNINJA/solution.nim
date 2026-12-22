{.push checks: off.}
{.passC: "-O3".}
import math

const
  ReadChunkBytes = 1 shl 18
  FlushBlockBytes = 1 shl 18
  MaxCircles = 1000
  MaxEvents = 4 * MaxCircles
  AngleMod = 9007199254740992'u64
  AngleMask = 9007199254740991'u64
  HalfCircleTicks = 4503599627370496'i64
  LeaveBit = 1024'u64
  WeightMask = 1023'u64
  TwoPi = 2.0 * PI
  AngleScale = 9007199254740992.0 / TwoPi
  AngleEpsTicks = 15000'i64
  CoordOffset = 1000
  InsertionLimit = 32
  BucketCount = 256

var
  inputBuf = newString(ReadChunkBytes)
  inputPos = 0
  inputLen = 0
  outputBuf = newString(FlushBlockBytes + 64)
  outputLen = 0

  rawKeys: array[MaxCircles, uint32]
  circleX: array[MaxCircles, int64]
  circleY: array[MaxCircles, int64]
  circleR: array[MaxCircles, int64]
  circleW: array[MaxCircles, int]

  eventsBuf: array[MaxEvents, uint64]
  sortedBuf: array[MaxEvents, uint64]
  bucketCounts: array[BucketCount, int]
  bucketStarts: array[BucketCount, int]
  bucketOffsets: array[BucketCount, int]

proc refillInput() {.inline.} =
  inputLen = stdin.readBuffer(addr inputBuf[0], ReadChunkBytes)
  inputPos = 0

proc readByte(): int {.inline.} =
  if inputPos >= inputLen:
    refillInput()
    if inputLen == 0:
      return -1
  result = ord(inputBuf[inputPos])
  inc inputPos

proc readInt(): int =
  var ch = readByte()
  while ch >= 0 and ch <= 32:
    ch = readByte()
  if ch < 0:
    return 0
  var negative = false
  if ch == ord('-'):
    negative = true
    ch = readByte()
  elif ch == ord('+'):
    ch = readByte()
  var acc = 0
  while ch >= ord('0') and ch <= ord('9'):
    acc = acc * 10 + (ch - ord('0'))
    ch = readByte()
  if negative:
    return -acc
  return acc

proc flushOutput() {.inline.} =
  if outputLen > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputLen)
    outputLen = 0

proc writeChar(ch: char) {.inline.} =
  outputBuf[outputLen] = ch
  inc outputLen

proc writeInt(val: int) {.inline.} =
  if val == 0:
    writeChar('0')
    return
  var num = val
  var digits: array[16, char]
  var count = 0
  while num > 0:
    digits[count] = chr(ord('0') + (num mod 10))
    num = num div 10
    inc count
  while count > 0:
    dec count
    writeChar(digits[count])

proc writeCaseLine(caseIndex, answer: int) {.inline.} =
  if outputLen >= FlushBlockBytes:
    flushOutput()
  writeChar('C')
  writeChar('a')
  writeChar('s')
  writeChar('e')
  writeChar(' ')
  writeChar('#')
  writeInt(caseIndex)
  writeChar(':')
  writeChar(' ')
  writeInt(answer)
  writeChar('\n')

proc sortRawKeys(count: int) =
  for idx in 1 ..< count:
    let key = rawKeys[idx]
    var pos = idx - 1
    while pos >= 0 and rawKeys[pos] > key:
      rawKeys[pos + 1] = rawKeys[pos]
      dec pos
    rawKeys[pos + 1] = key

proc insertionSortRange(lo, hi: int) {.inline.} =
  var idx = lo + 1
  while idx < hi:
    let key = sortedBuf[idx]
    var pos = idx - 1
    while pos >= lo and sortedBuf[pos] > key:
      sortedBuf[pos + 1] = sortedBuf[pos]
      dec pos
    sortedBuf[pos + 1] = key
    inc idx

proc siftDown(lo, size, start: int) {.inline.} =
  var root = start
  while true:
    let left = (root shl 1) + 1
    if left >= size:
      break
    var best = left
    let right = left + 1
    if right < size and sortedBuf[lo + right] > sortedBuf[lo + left]:
      best = right
    if sortedBuf[lo + root] >= sortedBuf[lo + best]:
      break
    swap(sortedBuf[lo + root], sortedBuf[lo + best])
    root = best

proc heapSortRange(lo, hi: int) =
  let size = hi - lo
  if size <= 1:
    return
  var start = (size shr 1) - 1
  while start >= 0:
    siftDown(lo, size, start)
    dec start
  var endPos = size - 1
  while endPos > 0:
    swap(sortedBuf[lo], sortedBuf[lo + endPos])
    siftDown(lo, endPos, 0)
    dec endPos

proc sortBucket(lo, hi: int) =
  let size = hi - lo
  if size <= 1:
    return
  if size <= InsertionLimit:
    insertionSortRange(lo, hi)
  else:
    heapSortRange(lo, hi)

proc sortEvents(evLen: int) =
  for b in 0 ..< BucketCount:
    bucketCounts[b] = 0
  for idx in 0 ..< evLen:
    inc bucketCounts[int(eventsBuf[idx] shr 56)]
  var running = 0
  for b in 0 ..< BucketCount:
    bucketStarts[b] = running
    bucketOffsets[b] = running
    running += bucketCounts[b]
  for idx in 0 ..< evLen:
    let ev = eventsBuf[idx]
    let bucket = int(ev shr 56)
    let dest = bucketOffsets[bucket]
    sortedBuf[dest] = ev
    bucketOffsets[bucket] = dest + 1
  for b in 0 ..< BucketCount:
    let lo = bucketStarts[b]
    let hi = bucketOffsets[b]
    if hi - lo > 1:
      sortBucket(lo, hi)

proc emitInterval(loTick, hiTick: int64; weight: int; evLen: var int; baseCount: var int) {.inline.} =
  let loKey = uint64(loTick) and AngleMask
  let hiKey = uint64(hiTick) and AngleMask
  let wBits = uint64(weight)
  if loKey <= hiKey:
    eventsBuf[evLen] = (loKey shl 11) or wBits
    inc evLen
    eventsBuf[evLen] = (hiKey shl 11) or LeaveBit or wBits
    inc evLen
  else:
    baseCount += weight
    eventsBuf[evLen] = (hiKey shl 11) or LeaveBit or wBits
    inc evLen
    eventsBuf[evLen] = (loKey shl 11) or wBits
    inc evLen

proc solveOneCase(): int =
  let rawCount = readInt()
  for idx in 0 ..< rawCount:
    let px = readInt() + CoordOffset
    let py = readInt() + CoordOffset
    let pr = readInt()
    rawKeys[idx] = (uint32(px) shl 21) or (uint32(py) shl 10) or uint32(pr)

  if rawCount <= 1:
    return rawCount

  sortRawKeys(rawCount)

  var uniqueCount = 0
  var idx = 0
  while idx < rawCount:
    let key = rawKeys[idx]
    var weight = 1
    inc idx
    while idx < rawCount and rawKeys[idx] == key:
      inc weight
      inc idx
    circleX[uniqueCount] = int64(key shr 21) - CoordOffset
    circleY[uniqueCount] = int64((key shr 10) and 2047'u32) - CoordOffset
    circleR[uniqueCount] = int64(key and 1023'u32)
    circleW[uniqueCount] = weight
    inc uniqueCount

  if uniqueCount == 1:
    return circleW[0]

  var bestCount = 0
  for i in 0 ..< uniqueCount:
    let xi = circleX[i]
    let yi = circleY[i]
    let ri = circleR[i]
    var baseCount = circleW[i]
    var evLen = 0

    for j in 0 ..< uniqueCount:
      if j == i:
        continue
      let dx = circleX[j] - xi
      let dy = circleY[j] - yi
      let distSq = dx * dx + dy * dy
      let rj = circleR[j]
      let wj = circleW[j]

      if distSq == 0:
        if rj >= ri:
          baseCount += wj
        continue

      let rDiff = ri - rj
      let rDiffSq = rDiff * rDiff
      if rDiff < 0 and rDiffSq >= distSq:
        baseCount += wj
        continue
      if rDiff > 0 and rDiffSq > distSq:
        continue

      var ang = arctan2(float64(dy), float64(dx))
      if ang < 0.0:
        ang += TwoPi
      let centerTicks = int64(ang * AngleScale + 0.5)

      let a1Rad =
        if rDiffSq == distSq:
          0.0
        else:
          arctan2(sqrt(float64(distSq - rDiffSq)), float64(rDiff))
      let a1Ticks = int64(a1Rad * AngleScale + 0.5)

      let rSum = ri + rj
      let rSumSq = rSum * rSum
      if distSq <= rSumSq:
        if a1Ticks + AngleEpsTicks >= HalfCircleTicks:
          baseCount += wj
        else:
          emitInterval(centerTicks - a1Ticks - AngleEpsTicks,
                       centerTicks + a1Ticks + AngleEpsTicks,
                       wj, evLen, baseCount)
      else:
        let a2Rad = arctan2(sqrt(float64(distSq - rSumSq)), float64(rSum))
        let a2Ticks = int64(a2Rad * AngleScale + 0.5)
        if a2Ticks <= AngleEpsTicks:
          if a1Ticks + AngleEpsTicks >= HalfCircleTicks:
            baseCount += wj
          else:
            emitInterval(centerTicks - a1Ticks - AngleEpsTicks,
                         centerTicks + a1Ticks + AngleEpsTicks,
                         wj, evLen, baseCount)
        elif a1Ticks + AngleEpsTicks >= HalfCircleTicks:
          emitInterval(centerTicks + a2Ticks - AngleEpsTicks,
                       centerTicks + int64(AngleMod) - a2Ticks + AngleEpsTicks,
                       wj, evLen, baseCount)
        else:
          emitInterval(centerTicks - a1Ticks - AngleEpsTicks,
                       centerTicks - a2Ticks + AngleEpsTicks,
                       wj, evLen, baseCount)
          emitInterval(centerTicks + a2Ticks - AngleEpsTicks,
                       centerTicks + a1Ticks + AngleEpsTicks,
                       wj, evLen, baseCount)

    if baseCount > bestCount:
      bestCount = baseCount
    if evLen > 0:
      sortEvents(evLen)
      var active = baseCount
      for pos in 0 ..< evLen:
        let ev = sortedBuf[pos]
        let weight = int(ev and WeightMask)
        if (ev and LeaveBit) == 0:
          active += weight
          if active > bestCount:
            bestCount = active
        else:
          active -= weight

  return bestCount

proc main() =
  let caseCount = readInt()
  for caseIndex in 1 .. caseCount:
    let answer = solveOneCase()
    writeCaseLine(caseIndex, answer)
  flushOutput()

main()
{.pop.}
