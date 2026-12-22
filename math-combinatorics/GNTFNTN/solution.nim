{.push checks: off.}
{.passC: "-O3".}

const
  InChunk = 1 shl 16
  OutChunk = 1 shl 18

var
  outBuf = newString(OutChunk)
  outPos = 0
  blockStart: seq[uint32] = @[]
  blockEnd: seq[uint32] = @[]
  blockCap: seq[int64] = @[]
  pourStart: seq[uint32] = @[]
  pourEnd: seq[uint32] = @[]
  pourWater: seq[int64] = @[]
  coords: seq[uint32] = @[]
  tmpCoords: seq[uint32] = @[]
  diffArr: seq[int64] = @[]

proc readInputBuffer(): string =
  var data = newString(InChunk)
  var totalLen = 0
  while true:
    if totalLen + InChunk > data.len:
      data.setLen(data.len * 2)
    let got = stdin.readBuffer(addr data[totalLen], InChunk)
    if got <= 0:
      break
    totalLen += got
  data.setLen(totalLen)
  return data

proc nextInt64(buf: string; pos: var int; value: var int64): bool =
  let totalLen = buf.len
  while pos < totalLen and buf[pos] <= ' ':
    inc pos
  if pos >= totalLen:
    return false
  var acc: int64 = 0'i64
  while pos < totalLen and buf[pos] >= '0' and buf[pos] <= '9':
    acc = acc * 10'i64 + int64(ord(buf[pos]) - ord('0'))
    inc pos
  value = acc
  return true

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc appendUint64(val: uint64) =
  var digits: array[24, char]
  var count = 0
  var rem = val
  if rem == 0'u64:
    digits[0] = '0'
    count = 1
  else:
    while rem > 0'u64:
      let nextRem = rem div 10'u64
      digits[count] = chr(ord('0') + int(rem - nextRem * 10'u64))
      inc count
      rem = nextRem
  for i in countdown(count - 1, 0):
    outBuf[outPos] = digits[i]
    inc outPos

proc writePairLine(overflow: uint64; filled: uint64) =
  if outPos + 64 > OutChunk:
    flushOut()
  appendUint64(overflow)
  outBuf[outPos] = ' '
  inc outPos
  appendUint64(filled)
  outBuf[outPos] = '\n'
  inc outPos

proc radixSort(arr: var seq[uint32]; scratch: var seq[uint32]; count: int) =
  if count <= 1:
    return
  if scratch.len < count:
    scratch.setLen(count)
  var counts: array[256, int]
  for shiftIdx in 0 .. 3:
    let shift = shiftIdx * 8
    for i in 0 .. 255:
      counts[i] = 0
    for i in 0 ..< count:
      let bucket = int((arr[i] shr shift) and 255'u32)
      inc counts[bucket]
    var sum = 0
    for i in 0 .. 255:
      let c = counts[i]
      counts[i] = sum
      sum += c
    for i in 0 ..< count:
      let val = arr[i]
      let bucket = int((val shr shift) and 255'u32)
      scratch[counts[bucket]] = val
      inc counts[bucket]
    swap(arr, scratch)

proc lowerBound(arr: seq[uint32]; count: int; target: uint32): int {.inline.} =
  var lo = 0
  var hi = count
  while lo < hi:
    let mid = (lo + hi) shr 1
    if arr[mid] < target:
      lo = mid + 1
    else:
      hi = mid
  return lo

proc solveCase(buf: string; pos: var int) =
  var totalLevels64: int64 = 0'i64
  var blockCount64: int64 = 0'i64
  var pourCount64: int64 = 0'i64
  if not nextInt64(buf, pos, totalLevels64):
    return
  discard nextInt64(buf, pos, blockCount64)
  discard nextInt64(buf, pos, pourCount64)
  let blockCount = int(blockCount64)
  let pourCount = int(pourCount64)
  let maxCoords = blockCount + 2 * pourCount + 2
  if blockStart.len < blockCount:
    blockStart.setLen(blockCount)
    blockEnd.setLen(blockCount)
    blockCap.setLen(blockCount)
  if pourStart.len < pourCount:
    pourStart.setLen(pourCount)
    pourEnd.setLen(pourCount)
    pourWater.setLen(pourCount)
  if coords.len < maxCoords:
    coords.setLen(maxCoords)

  var coordCount = 0
  var validBlocks = 0
  var curPos: uint32 = 1'u32
  coords[coordCount] = 1'u32
  inc coordCount
  for i in 0 ..< blockCount:
    var lenVal: int64 = 0'i64
    var capVal: int64 = 0'i64
    discard nextInt64(buf, pos, lenVal)
    discard nextInt64(buf, pos, capVal)
    if lenVal > 0'i64:
      let nextPos = curPos + uint32(lenVal)
      blockStart[validBlocks] = curPos
      blockEnd[validBlocks] = nextPos
      blockCap[validBlocks] = capVal
      inc validBlocks
      coords[coordCount] = nextPos
      inc coordCount
      curPos = nextPos

  var validPours = 0
  for i in 0 ..< pourCount:
    var leftVal: int64 = 0'i64
    var rightVal: int64 = 0'i64
    var waterVal: int64 = 0'i64
    discard nextInt64(buf, pos, leftVal)
    discard nextInt64(buf, pos, rightVal)
    discard nextInt64(buf, pos, waterVal)
    if waterVal > 0'i64 and leftVal <= rightVal:
      let startU = uint32(leftVal)
      let endU = uint32(rightVal) + 1'u32
      pourStart[validPours] = startU
      pourEnd[validPours] = endU
      pourWater[validPours] = waterVal
      inc validPours
      coords[coordCount] = startU
      inc coordCount
      coords[coordCount] = endU
      inc coordCount

  if totalLevels64 <= 0'i64 or validBlocks == 0:
    writePairLine(0'u64, 0'u64)
    return

  radixSort(coords, tmpCoords, coordCount)
  var uniqCount = 0
  for i in 0 ..< coordCount:
    if uniqCount == 0 or coords[i] != coords[uniqCount - 1]:
      coords[uniqCount] = coords[i]
      inc uniqCount

  if diffArr.len < uniqCount + 1:
    diffArr.setLen(uniqCount + 1)
  for i in 0 .. uniqCount:
    diffArr[i] = 0'i64

  for i in 0 ..< validPours:
    let li = lowerBound(coords, uniqCount, pourStart[i])
    let ri = lowerBound(coords, uniqCount, pourEnd[i])
    diffArr[li] += pourWater[i]
    diffArr[ri] -= pourWater[i]

  var addedWater: int64 = 0'i64
  var carry: uint64 = 0'u64
  var filled: uint64 = 0'u64
  var blkIdx = 0
  for segIdx in 0 ..< uniqCount - 1:
    addedWater += diffArr[segIdx]
    let segLeft = coords[segIdx]
    let segRight = coords[segIdx + 1]
    while blkIdx < validBlocks and blockEnd[blkIdx] <= segLeft:
      inc blkIdx
    if blkIdx >= validBlocks:
      break
    let segLen = uint64(segRight - segLeft)
    let capVal = blockCap[blkIdx]
    if addedWater >= capVal:
      filled += segLen
      carry += segLen * uint64(addedWater - capVal)
    else:
      let deficit = uint64(capVal - addedWater)
      let canFill = carry div deficit
      if canFill >= segLen:
        filled += segLen
        carry -= segLen * deficit
      else:
        filled += canFill
        carry = 0'u64

  writePairLine(carry, filled)

proc main() =
  let inputData = readInputBuffer()
  var pos = 0
  var testCount: int64 = 0'i64
  if not nextInt64(inputData, pos, testCount):
    return
  for tc in 0 ..< int(testCount):
    solveCase(inputData, pos)
  flushOut()

main()
{.pop.}
