{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 18
const signBitMask = 0x80000000'u32
const radixBuckets = 1 shl 16
const radixMask = radixBuckets - 1
const insertionSortCutoff = 64

type
  BoundaryEvent = object
    sortKey: uint64
    highEnd: uint32
    stoneId: int32

proc readAllInput(): string =
  result = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let gotBytes = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + gotBytes)
    copyMem(addr result[prevLen], addr chunk[0], gotBytes)

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if (ch >= '0' and ch <= '9') or ch == '-' or ch == '+':
      break
    inc(scanPos)
  var isNegative = false
  if scanPos < totalLen and (inputData[scanPos] == '-' or inputData[scanPos] == '+'):
    isNegative = inputData[scanPos] == '-'
    inc(scanPos)
  var parsedValue = 0'i64
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    parsedValue = parsedValue * 10'i64 + int64(int(ch) - firstDigitValue)
    inc(scanPos)
  if isNegative:
    return -parsedValue
  return parsedValue

proc toOrderedUint32(coord: int32): uint32 {.inline.} =
  cast[uint32](coord) xor signBitMask

proc packEventKey(lineCoord, lowEnd: int32): uint64 {.inline.} =
  (uint64(toOrderedUint32(lineCoord)) shl 32) or uint64(toOrderedUint32(lowEnd))

proc sortEvents(events: var seq[BoundaryEvent], scratch: var seq[BoundaryEvent], counts: var seq[int]) =
  let eventCount = events.len
  if eventCount <= 1:
    return
  if eventCount <= insertionSortCutoff:
    for idx in 1 ..< eventCount:
      let item = events[idx]
      var hole = idx
      while hole > 0 and events[hole - 1].sortKey > item.sortKey:
        events[hole] = events[hole - 1]
        dec(hole)
      events[hole] = item
    return
  for passIdx in 0 .. 3:
    let shiftBits = passIdx * 16
    for bucket in 0 ..< radixBuckets:
      counts[bucket] = 0
    for idx in 0 ..< eventCount:
      let bucket = int((events[idx].sortKey shr shiftBits) and uint64(radixMask))
      inc(counts[bucket])
    var runningOffset = 0
    for bucket in 0 ..< radixBuckets:
      let bucketSize = counts[bucket]
      counts[bucket] = runningOffset
      runningOffset = runningOffset + bucketSize
    for idx in 0 ..< eventCount:
      let bucket = int((events[idx].sortKey shr shiftBits) and uint64(radixMask))
      let destIdx = counts[bucket]
      scratch[destIdx] = events[idx]
      counts[bucket] = destIdx + 1
    swap(events, scratch)

proc findRoot(parent: var seq[int32], startNode: int32): int32 {.inline.} =
  var node = startNode
  while parent[node] != node:
    let nextNode = parent[node]
    parent[node] = parent[nextNode]
    node = nextNode
  return node

proc unionComponents(parent: var seq[int32], compArea: var seq[int64], compRank: var seq[int32], firstNode, secondNode: int32) {.inline.} =
  var rootA = findRoot(parent, firstNode)
  var rootB = findRoot(parent, secondNode)
  if rootA == rootB:
    return
  if compRank[rootA] < compRank[rootB]:
    swap(rootA, rootB)
  parent[rootB] = rootA
  compArea[rootA] = compArea[rootA] + compArea[rootB]
  if compRank[rootA] == compRank[rootB]:
    inc(compRank[rootA])

proc sweepEvents(events: seq[BoundaryEvent], parent: var seq[int32], compArea: var seq[int64], compRank: var seq[int32]) =
  let eventCount = events.len
  if eventCount == 0:
    return
  var activeCoord = events[0].sortKey shr 32
  var activeMaxEnd = events[0].highEnd
  var activeStone = events[0].stoneId
  for idx in 1 ..< eventCount:
    let curCoord = events[idx].sortKey shr 32
    let curStart = uint32(events[idx].sortKey and 0xFFFFFFFF'u64)
    let curEnd = events[idx].highEnd
    let curStone = events[idx].stoneId
    if curCoord == activeCoord and curStart <= activeMaxEnd:
      unionComponents(parent, compArea, compRank, activeStone, curStone)
      if curEnd > activeMaxEnd:
        activeMaxEnd = curEnd
        activeStone = curStone
    else:
      activeCoord = curCoord
      activeMaxEnd = curEnd
      activeStone = curStone

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let stoneCount = int(nextInt64(inputData, scanPos))
  var leftX = newSeq[int32](stoneCount)
  var rightX = newSeq[int32](stoneCount)
  var bottomY = newSeq[int32](stoneCount)
  var topY = newSeq[int32](stoneCount)
  var parent = newSeq[int32](stoneCount)
  var compRank = newSeq[int32](stoneCount)
  var compArea = newSeq[int64](stoneCount)
  for stoneIdx in 0 ..< stoneCount:
    let baseX = nextInt64(inputData, scanPos)
    let baseY = nextInt64(inputData, scanPos)
    let width = nextInt64(inputData, scanPos)
    let height = nextInt64(inputData, scanPos)
    leftX[stoneIdx] = int32(baseX)
    rightX[stoneIdx] = int32(baseX + width)
    bottomY[stoneIdx] = int32(baseY)
    topY[stoneIdx] = int32(baseY + height)
    parent[stoneIdx] = int32(stoneIdx)
    compArea[stoneIdx] = width * height

  let eventCount = stoneCount * 2
  var events = newSeq[BoundaryEvent](eventCount)
  var scratch = newSeq[BoundaryEvent](eventCount)
  var counts = newSeq[int](radixBuckets)

  for stoneIdx in 0 ..< stoneCount:
    let stoneId = int32(stoneIdx)
    let lowY = bottomY[stoneIdx]
    let highY = toOrderedUint32(topY[stoneIdx])
    let outIdx = stoneIdx * 2
    events[outIdx] = BoundaryEvent(sortKey: packEventKey(leftX[stoneIdx], lowY), highEnd: highY, stoneId: stoneId)
    events[outIdx + 1] = BoundaryEvent(sortKey: packEventKey(rightX[stoneIdx], lowY), highEnd: highY, stoneId: stoneId)
  sortEvents(events, scratch, counts)
  sweepEvents(events, parent, compArea, compRank)

  for stoneIdx in 0 ..< stoneCount:
    let stoneId = int32(stoneIdx)
    let lowX = leftX[stoneIdx]
    let highX = toOrderedUint32(rightX[stoneIdx])
    let outIdx = stoneIdx * 2
    events[outIdx] = BoundaryEvent(sortKey: packEventKey(bottomY[stoneIdx], lowX), highEnd: highX, stoneId: stoneId)
    events[outIdx + 1] = BoundaryEvent(sortKey: packEventKey(topY[stoneIdx], lowX), highEnd: highX, stoneId: stoneId)
  sortEvents(events, scratch, counts)
  sweepEvents(events, parent, compArea, compRank)

  var bestArea = 0'i64
  for stoneIdx in 0 ..< stoneCount:
    if parent[stoneIdx] == int32(stoneIdx) and compArea[stoneIdx] > bestArea:
      bestArea = compArea[stoneIdx]

  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add($bestArea)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
