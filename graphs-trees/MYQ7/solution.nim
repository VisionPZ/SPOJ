{.push checks: off.}
{.passC: "-O3".}

const
  InCap = 1 shl 20
  OutCap = 1 shl 18
  MaxCities = 1005
  MaxSparseEdges = 16005
  RadixSize = 1024
  RadixMask = 1023'u64
  InfStored = 0xffffffff'u32

var
  inBuf: array[InCap, uint8]
  inPos: int = 0
  inLen: int = 0
  outBuf: array[OutCap, uint8]
  outPos: int = 0
  digitBuf: array[24, uint8]
  parentArr: array[MaxCities, int32]
  rankArr: array[MaxCities, int32]
  adjMatrix: array[MaxCities * MaxCities, uint32]
  bestDist: array[MaxCities, uint32]
  visitedCity: array[MaxCities, bool]
  edgeList: array[MaxSparseEdges, uint64]
  edgeScratch: array[MaxSparseEdges, uint64]
  radixCount: array[RadixSize, int32]

proc refillInput(): bool =
  inPos = 0
  inLen = stdin.readBuffer(addr inBuf[0], InCap)
  result = inLen > 0

proc readByte(): int {.inline.} =
  if inPos >= inLen:
    if not refillInput():
      return -1
  result = int(inBuf[inPos])
  inc inPos

proc readInt64(): int64 {.inline.} =
  var ch = readByte()
  while ch >= 0 and ch <= 32:
    ch = readByte()
  if ch < 0:
    return 0'i64
  var acc = 0'i64
  while ch >= ord('0') and ch <= ord('9'):
    acc = acc * 10'i64 + int64(ch - ord('0'))
    ch = readByte()
  result = acc

proc flushOutput() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeLineInt64(val: int64) =
  if outPos > OutCap - 32:
    flushOutput()
  if val == 0'i64:
    outBuf[outPos] = uint8(ord('0'))
    inc outPos
  else:
    var cur = val
    var count = 0
    while cur > 0'i64:
      let q = cur div 10'i64
      digitBuf[count] = uint8(ord('0') + int(cur - q * 10'i64))
      inc count
      cur = q
    while count > 0:
      dec count
      outBuf[outPos] = digitBuf[count]
      inc outPos
  outBuf[outPos] = uint8(ord('\n'))
  inc outPos

proc initDsu(cityCount: int) =
  for i in 0 ..< cityCount:
    parentArr[i] = int32(i)
    rankArr[i] = 0'i32

proc findRoot(city: int32): int32 {.inline.} =
  var root = city
  while parentArr[root] != root:
    root = parentArr[root]
  var cur = city
  while parentArr[cur] != root:
    let nextNode = parentArr[cur]
    parentArr[cur] = root
    cur = nextNode
  result = root

proc uniteCities(first: int32, second: int32): bool {.inline.} =
  let rootA = findRoot(first)
  let rootB = findRoot(second)
  if rootA == rootB:
    return false
  if rankArr[rootA] < rankArr[rootB]:
    parentArr[rootA] = rootB
  elif rankArr[rootA] > rankArr[rootB]:
    parentArr[rootB] = rootA
  else:
    parentArr[rootB] = rootA
    inc rankArr[rootA]
  result = true

proc radixSortEdges(edgeCount: int) =
  zeroMem(addr radixCount[0], RadixSize * sizeof(int32))
  for i in 0 ..< edgeCount:
    let bucket = int((edgeList[i] shr 20) and RadixMask)
    inc radixCount[bucket]
  var prefix = 0'i32
  for b in 0 ..< RadixSize:
    let cnt = radixCount[b]
    radixCount[b] = prefix
    prefix += cnt
  for i in 0 ..< edgeCount:
    let item = edgeList[i]
    let bucket = int((item shr 20) and RadixMask)
    let pos = radixCount[bucket]
    edgeScratch[pos] = item
    radixCount[bucket] = pos + 1'i32

  zeroMem(addr radixCount[0], RadixSize * sizeof(int32))
  for i in 0 ..< edgeCount:
    let bucket = int((edgeScratch[i] shr 30) and RadixMask)
    inc radixCount[bucket]
  prefix = 0'i32
  for b in 0 ..< RadixSize:
    let cnt = radixCount[b]
    radixCount[b] = prefix
    prefix += cnt
  for i in 0 ..< edgeCount:
    let item = edgeScratch[i]
    let bucket = int((item shr 30) and RadixMask)
    let pos = radixCount[bucket]
    edgeList[pos] = item
    radixCount[bucket] = pos + 1'i32

proc solveSparse(cityCount: int, trackCount: int): int64 =
  initDsu(cityCount)
  var baseCost = 0'i64
  var components = cityCount
  var keptEdges = 0
  for i in 0 ..< trackCount:
    let cityA = int(readInt64()) - 1
    let cityB = int(readInt64()) - 1
    let destroyCost = readInt64()
    let rebuildCost = readInt64()
    if rebuildCost <= destroyCost:
      baseCost += rebuildCost
      if cityA != cityB:
        if uniteCities(int32(cityA), int32(cityB)):
          dec components
    else:
      baseCost += destroyCost
      if cityA != cityB:
        let extra = uint64(rebuildCost - destroyCost)
        edgeList[keptEdges] = (extra shl 20) or (uint64(cityA) shl 10) or uint64(cityB)
        inc keptEdges
  if components > 1 and keptEdges > 0:
    radixSortEdges(keptEdges)
    for i in 0 ..< keptEdges:
      if components == 1:
        break
      let item = edgeList[i]
      let cityB = int32(item and 1023'u64)
      let cityA = int32((item shr 10) and 1023'u64)
      if uniteCities(cityA, cityB):
        baseCost += int64(item shr 20)
        dec components
  result = baseCost

proc solveDense(cityCount: int, trackCount: int): int64 =
  zeroMem(addr adjMatrix[0], cityCount * cityCount * sizeof(uint32))
  var baseCost = 0'i64
  for i in 0 ..< trackCount:
    var cityA = int(readInt64()) - 1
    var cityB = int(readInt64()) - 1
    let destroyCost = readInt64()
    let rebuildCost = readInt64()
    var stored: uint32
    if rebuildCost <= destroyCost:
      baseCost += rebuildCost
      stored = 1'u32
    else:
      baseCost += destroyCost
      stored = uint32(rebuildCost - destroyCost + 1'i64)
    if cityA != cityB:
      if cityA > cityB:
        let tmp = cityA
        cityA = cityB
        cityB = tmp
      let idx = cityA * cityCount + cityB
      let cur = adjMatrix[idx]
      if cur == 0'u32 or stored < cur:
        adjMatrix[idx] = stored
  for i in 0 ..< cityCount:
    let rowBase = i * cityCount
    for j in (i + 1) ..< cityCount:
      adjMatrix[j * cityCount + i] = adjMatrix[rowBase + j]
  for i in 0 ..< cityCount:
    bestDist[i] = adjMatrix[i]
    visitedCity[i] = false
  visitedCity[0] = true
  var extraCost = 0'i64
  for step in 1 ..< cityCount:
    var nextCity = -1
    var minStored = InfStored
    for v in 0 ..< cityCount:
      if not visitedCity[v]:
        let cand = bestDist[v]
        if cand != 0'u32 and cand < minStored:
          minStored = cand
          nextCity = v
    if nextCity < 0:
      for v in 0 ..< cityCount:
        if not visitedCity[v]:
          nextCity = v
          minStored = 1'u32
          break
    visitedCity[nextCity] = true
    extraCost += int64(minStored - 1'u32)
    let rowBase = nextCity * cityCount
    for v in 0 ..< cityCount:
      if not visitedCity[v]:
        let edgeStored = adjMatrix[rowBase + v]
        if edgeStored != 0'u32:
          let cur = bestDist[v]
          if cur == 0'u32 or edgeStored < cur:
            bestDist[v] = edgeStored
  result = baseCost + extraCost

proc main() =
  let testCount = int(readInt64())
  for tc in 0 ..< testCount:
    let cityCount = int(readInt64())
    let trackCount = int(readInt64())
    if cityCount <= 1:
      var totalCost = 0'i64
      for i in 0 ..< trackCount:
        discard readInt64()
        discard readInt64()
        let destroyCost = readInt64()
        let rebuildCost = readInt64()
        if rebuildCost < destroyCost:
          totalCost += rebuildCost
        else:
          totalCost += destroyCost
      writeLineInt64(totalCost)
    elif trackCount <= cityCount * 16:
      writeLineInt64(solveSparse(cityCount, trackCount))
    else:
      writeLineInt64(solveDense(cityCount, trackCount))
  flushOutput()

main()
