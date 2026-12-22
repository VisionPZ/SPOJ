{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  firstDigitCode = 48
  maxNodes = 15
  maxDirectedEdges = 28
  maxHeightBuckets = 8
  initialShapeCap = 4096
  initialPairCap = 8192
  initialIdCap = 2048
  initialKidPoolCap = 16384
  initialDpPoolCap = 8192
  hashMulA = 0x9e3779b97f4a7c15'u64
  hashMulB = 0xbf58476d1ce4e5b9'u64
  hashMulC = 0x94d049bb133111eb'u64

var
  kidPool: seq[int32]
  kidOff: seq[int32]
  kidLen: seq[int32]
  shapeHeight: seq[int32]
  shapeSecondHeight: seq[int32]
  shapeSlotStamp: seq[int]
  shapeSlotId: seq[int32]
  shapeMask: int
  idCount: int
  poolLen: int

  oneCenterStamp: seq[int]
  oneCenterCount: int

  pairSlotStamp: seq[int]
  pairSlotKey: seq[uint64]
  pairActive: seq[uint64]
  pairMask: int
  pairCount: int

  adjChildDir: array[maxNodes, array[maxNodes, int]]
  adjDeg: array[maxNodes, int]
  dirHead: array[maxDirectedEdges, int]
  dirAvoid: array[maxDirectedEdges, int]
  dirMaxHeight: array[maxDirectedEdges, int32]
  dpStart: array[maxDirectedEdges, int]
  dpLen: array[maxDirectedEdges, int]
  dpDone: array[maxDirectedEdges, int]
  dpPool: seq[int32]
  dpPoolLen: int

  curStates: seq[int32]
  nextStates: seq[int32]
  stateStamp: seq[int]
  heightBucketsA: array[maxHeightBuckets, seq[int32]]
  heightBucketsB: array[maxHeightBuckets, seq[int32]]

  caseStamp: int
  stepStamp: int
  maxBranchHeight: int32

proc initWorkspace() =
  kidPool = newSeq[int32](initialKidPoolCap)
  kidOff = newSeq[int32](initialIdCap)
  kidLen = newSeq[int32](initialIdCap)
  shapeHeight = newSeq[int32](initialIdCap)
  shapeSecondHeight = newSeq[int32](initialIdCap)
  oneCenterStamp = newSeq[int](initialIdCap)
  stateStamp = newSeq[int](initialIdCap)
  shapeSlotStamp = newSeq[int](initialShapeCap)
  shapeSlotId = newSeq[int32](initialShapeCap)
  shapeMask = initialShapeCap - 1
  pairSlotStamp = newSeq[int](initialPairCap)
  pairSlotKey = newSeq[uint64](initialPairCap)
  pairActive = newSeqOfCap[uint64](initialPairCap)
  pairMask = initialPairCap - 1
  dpPool = newSeq[int32](initialDpPoolCap)
  curStates = newSeqOfCap[int32](1024)
  nextStates = newSeqOfCap[int32](1024)
  for h in 0 ..< maxHeightBuckets:
    heightBucketsA[h] = newSeqOfCap[int32](256)
    heightBucketsB[h] = newSeqOfCap[int32](256)
  caseStamp = 0
  stepStamp = 0

proc mix64(value: uint64): uint64 {.inline.} =
  var mixed = value
  mixed = (mixed xor (mixed shr 30)) * hashMulB
  mixed = (mixed xor (mixed shr 27)) * hashMulC
  mixed xor (mixed shr 31)

proc hashShapeKids(kids: array[maxNodes, int32]; count: int): uint64 {.inline.} =
  var acc = uint64(count) * hashMulA
  for idx in 0 ..< count:
    acc = mix64(acc xor (uint64(kids[idx]) + hashMulA + (acc shl 6) + (acc shr 2)))
  acc

proc ensureShapeCapacity(neededId: int) =
  if neededId < kidOff.len:
    return
  let nextCap = kidOff.len * 2
  kidOff.setLen(nextCap)
  kidLen.setLen(nextCap)
  shapeHeight.setLen(nextCap)
  shapeSecondHeight.setLen(nextCap)
  oneCenterStamp.setLen(nextCap)
  stateStamp.setLen(nextCap)

proc ensureKidPoolCapacity(neededLen: int) =
  if neededLen <= kidPool.len:
    return
  var nextCap = kidPool.len * 2
  while nextCap < neededLen:
    nextCap = nextCap * 2
  kidPool.setLen(nextCap)

proc ensureDpPoolCapacity(neededLen: int) =
  if neededLen <= dpPool.len:
    return
  var nextCap = dpPool.len * 2
  while nextCap < neededLen:
    nextCap = nextCap * 2
  dpPool.setLen(nextCap)

proc growShapeTable() =
  let nextCap = shapeSlotStamp.len * 2
  let nextMask = nextCap - 1
  var nextStamps = newSeq[int](nextCap)
  var nextIds = newSeq[int32](nextCap)
  for shapeId in 1 ..< idCount:
    let base = int(kidOff[shapeId])
    let count = int(kidLen[shapeId])
    var acc = uint64(count) * hashMulA
    for idx in 0 ..< count:
      acc = mix64(acc xor (uint64(kidPool[base + idx]) + hashMulA + (acc shl 6) + (acc shr 2)))
    var slot = int(acc) and nextMask
    while nextStamps[slot] == caseStamp:
      slot = (slot + 1) and nextMask
    nextStamps[slot] = caseStamp
    nextIds[slot] = int32(shapeId)
  shapeSlotStamp = move(nextStamps)
  shapeSlotId = move(nextIds)
  shapeMask = nextMask

proc addChildShape(parentId: int32; childId: int32): int32 =
  if idCount * 2 >= shapeSlotStamp.len:
    growShapeTable()
  let parentBase = int(kidOff[int(parentId)])
  let parentCount = int(kidLen[int(parentId)])
  var merged: array[maxNodes, int32]
  var inserted = false
  var newCount = 0
  for idx in 0 ..< parentCount:
    let existing = kidPool[parentBase + idx]
    if not inserted and childId <= existing:
      merged[newCount] = childId
      inc newCount
      inserted = true
    merged[newCount] = existing
    inc newCount
  if not inserted:
    merged[newCount] = childId
    inc newCount
  let code = hashShapeKids(merged, newCount)
  var slot = int(code) and shapeMask
  while shapeSlotStamp[slot] == caseStamp:
    let candId = shapeSlotId[slot]
    let candIdx = int(candId)
    if int(kidLen[candIdx]) == newCount:
      let candBase = int(kidOff[candIdx])
      var same = true
      for idx in 0 ..< newCount:
        if kidPool[candBase + idx] != merged[idx]:
          same = false
          break
      if same:
        return candId
    slot = (slot + 1) and shapeMask
  let newId = idCount
  inc idCount
  ensureShapeCapacity(newId)
  ensureKidPoolCapacity(poolLen + newCount)
  for idx in 0 ..< newCount:
    kidPool[poolLen + idx] = merged[idx]
  kidOff[newId] = int32(poolLen)
  kidLen[newId] = int32(newCount)
  poolLen += newCount
  let childEdgeHeight = shapeHeight[int(childId)] + 1'i32
  var firstHeight = shapeHeight[int(parentId)]
  var secondHeight = shapeSecondHeight[int(parentId)]
  if childEdgeHeight >= firstHeight:
    secondHeight = firstHeight
    firstHeight = childEdgeHeight
  elif childEdgeHeight > secondHeight:
    secondHeight = childEdgeHeight
  shapeHeight[newId] = firstHeight
  shapeSecondHeight[newId] = secondHeight
  shapeSlotStamp[slot] = caseStamp
  shapeSlotId[slot] = int32(newId)
  result = int32(newId)

proc growPairTable() =
  let nextCap = pairSlotStamp.len * 2
  let nextMask = nextCap - 1
  var nextStamps = newSeq[int](nextCap)
  var nextKeys = newSeq[uint64](nextCap)
  for key in pairActive:
    var slot = int(mix64(key)) and nextMask
    while nextStamps[slot] == caseStamp:
      slot = (slot + 1) and nextMask
    nextStamps[slot] = caseStamp
    nextKeys[slot] = key
  pairSlotStamp = move(nextStamps)
  pairSlotKey = move(nextKeys)
  pairMask = nextMask

proc recordTwoCenterPair(firstId: int32; secondId: int32) {.inline.} =
  var loId = firstId
  var hiId = secondId
  if loId > hiId:
    loId = secondId
    hiId = firstId
  let packed = (uint64(loId) shl 32) or uint64(hiId)
  if pairCount * 2 >= pairSlotStamp.len:
    growPairTable()
  var slot = int(mix64(packed)) and pairMask
  while pairSlotStamp[slot] == caseStamp:
    if pairSlotKey[slot] == packed:
      return
    slot = (slot + 1) and pairMask
  pairSlotStamp[slot] = caseStamp
  pairSlotKey[slot] = packed
  pairActive.add(packed)
  inc pairCount

proc resetCaseState() =
  inc caseStamp
  if caseStamp > 1_000_000_000 or stepStamp > 1_000_000_000:
    caseStamp = 1
    stepStamp = 1
    for i in 0 ..< shapeSlotStamp.len:
      shapeSlotStamp[i] = 0
    for i in 0 ..< pairSlotStamp.len:
      pairSlotStamp[i] = 0
    for i in 0 ..< oneCenterStamp.len:
      oneCenterStamp[i] = 0
    for i in 0 ..< stateStamp.len:
      stateStamp[i] = 0
    for i in 0 ..< maxDirectedEdges:
      dpDone[i] = 0
  idCount = 1
  poolLen = 0
  kidOff[0] = 0'i32
  kidLen[0] = 0'i32
  shapeHeight[0] = 0'i32
  shapeSecondHeight[0] = 0'i32
  oneCenterStamp[0] = caseStamp
  oneCenterCount = 1
  pairCount = 0
  pairActive.setLen(0)
  dpPoolLen = 0

proc computeDirectedDp(dirId: int) =
  if dpDone[dirId] == caseStamp:
    return
  let rootNode = dirHead[dirId]
  let avoidNode = dirAvoid[dirId]
  var childDirs: array[maxNodes, int]
  var childCount = 0
  let deg = adjDeg[rootNode]
  for idx in 0 ..< deg:
    let cDir = adjChildDir[rootNode][idx]
    if dirHead[cDir] != avoidNode:
      childDirs[childCount] = cDir
      inc childCount
  for idx in 0 ..< childCount:
    computeDirectedDp(childDirs[idx])
  curStates.setLen(0)
  curStates.add(0'i32)
  for idx in 0 ..< childCount:
    let cDir = childDirs[idx]
    let cStart = dpStart[cDir]
    let cLen = dpLen[cDir]
    inc stepStamp
    nextStates.setLen(0)
    for stateIdx in 0 ..< curStates.len:
      let sid = curStates[stateIdx]
      stateStamp[int(sid)] = stepStamp
      nextStates.add(sid)
    for stateIdx in 0 ..< curStates.len:
      let sid = curStates[stateIdx]
      for poolIdx in cStart ..< cStart + cLen:
        let cid = dpPool[poolIdx]
        if shapeHeight[int(cid)] >= maxBranchHeight:
          continue
        let mergedId = addChildShape(sid, cid)
        if stateStamp[int(mergedId)] != stepStamp:
          stateStamp[int(mergedId)] = stepStamp
          nextStates.add(mergedId)
    swap(curStates, nextStates)
  ensureDpPoolCapacity(dpPoolLen + curStates.len)
  dpStart[dirId] = dpPoolLen
  dpLen[dirId] = curStates.len
  var bestHeight = 0'i32
  for idx in 0 ..< curStates.len:
    let sid = curStates[idx]
    dpPool[dpPoolLen + idx] = sid
    let h = shapeHeight[int(sid)]
    if h > bestHeight:
      bestHeight = h
  dpPoolLen += curStates.len
  dirMaxHeight[dirId] = bestHeight
  dpDone[dirId] = caseStamp

proc solveCase(nodeCount: int): int =
  resetCaseState()
  if nodeCount <= 1:
    return 1
  maxBranchHeight = int32((nodeCount - 2) div 2)
  let edgeCount = nodeCount - 1
  let totalDirs = edgeCount * 2
  for dirId in 0 ..< totalDirs:
    computeDirectedDp(dirId)
  for edgeIdx in 0 ..< edgeCount:
    let leftDir = edgeIdx * 2
    let rightDir = leftDir + 1
    let limitH = int(maxBranchHeight)
    for h in 0 .. limitH:
      heightBucketsA[h].setLen(0)
      heightBucketsB[h].setLen(0)
    let leftStart = dpStart[leftDir]
    let leftEnd = leftStart + dpLen[leftDir]
    for poolIdx in leftStart ..< leftEnd:
      let sid = dpPool[poolIdx]
      heightBucketsA[int(shapeHeight[int(sid)])].add(sid)
    let rightStart = dpStart[rightDir]
    let rightEnd = rightStart + dpLen[rightDir]
    for poolIdx in rightStart ..< rightEnd:
      let sid = dpPool[poolIdx]
      heightBucketsB[int(shapeHeight[int(sid)])].add(sid)
    for h in 0 .. limitH:
      let countA = heightBucketsA[h].len
      let countB = heightBucketsB[h].len
      if countA == 0 or countB == 0:
        continue
      for ia in 0 ..< countA:
        let idA = heightBucketsA[h][ia]
        for ib in 0 ..< countB:
          recordTwoCenterPair(idA, heightBucketsB[h][ib])
  for center in 0 ..< nodeCount:
    let deg = adjDeg[center]
    if deg < 2:
      continue
    var orderDirs: array[maxNodes, int]
    for idx in 0 ..< deg:
      orderDirs[idx] = adjChildDir[center][idx]
    for i in 1 ..< deg:
      let keyDir = orderDirs[i]
      let keyHeight = dirMaxHeight[keyDir]
      var j = i - 1
      while j >= 0 and dirMaxHeight[orderDirs[j]] < keyHeight:
        orderDirs[j + 1] = orderDirs[j]
        dec j
      orderDirs[j + 1] = keyDir
    var suffixMaxEdge: array[maxNodes + 1, int32]
    suffixMaxEdge[deg] = 0'i32
    for i in countdown(deg - 1, 0):
      let candEdge = dirMaxHeight[orderDirs[i]] + 1'i32
      if candEdge > suffixMaxEdge[i + 1]:
        suffixMaxEdge[i] = candEdge
      else:
        suffixMaxEdge[i] = suffixMaxEdge[i + 1]
    curStates.setLen(0)
    curStates.add(0'i32)
    for i in 0 ..< deg:
      let cDir = orderDirs[i]
      let cStart = dpStart[cDir]
      let cLen = dpLen[cDir]
      let remMaxEdge = suffixMaxEdge[i + 1]
      inc stepStamp
      nextStates.setLen(0)
      for stateIdx in 0 ..< curStates.len:
        let sid = curStates[stateIdx]
        let h1 = shapeHeight[int(sid)]
        let h2 = shapeSecondHeight[int(sid)]
        if h1 == h2 or h1 <= remMaxEdge:
          stateStamp[int(sid)] = stepStamp
          nextStates.add(sid)
      for stateIdx in 0 ..< curStates.len:
        let sid = curStates[stateIdx]
        let baseH1 = shapeHeight[int(sid)]
        let baseH2 = shapeSecondHeight[int(sid)]
        for poolIdx in cStart ..< cStart + cLen:
          let cid = dpPool[poolIdx]
          let hc = shapeHeight[int(cid)] + 1'i32
          var nh1 = baseH1
          var nh2 = baseH2
          if hc >= nh1:
            nh2 = nh1
            nh1 = hc
          elif hc > nh2:
            nh2 = hc
          if nh1 == nh2 or nh1 <= remMaxEdge:
            let mergedId = addChildShape(sid, cid)
            if stateStamp[int(mergedId)] != stepStamp:
              stateStamp[int(mergedId)] = stepStamp
              nextStates.add(mergedId)
      swap(curStates, nextStates)
    for stateIdx in 0 ..< curStates.len:
      let sid = curStates[stateIdx]
      let sIdx = int(sid)
      if shapeHeight[sIdx] == shapeSecondHeight[sIdx] and oneCenterStamp[sIdx] != caseStamp:
        oneCenterStamp[sIdx] = caseStamp
        inc oneCenterCount
  result = oneCenterCount + pairCount

proc readAllStdin(): string =
  result = newString(readChunkBytes)
  var totalLen = 0
  while true:
    if totalLen + readChunkBytes > result.len:
      result.setLen(result.len * 2)
    let got = readBuffer(stdin, addr result[totalLen], readChunkBytes)
    if got <= 0:
      break
    totalLen += got
  result.setLen(totalLen)

proc readNextInt(inputData: string; scanPos: var int): int {.inline.} =
  let dataLen = inputData.len
  while scanPos < dataLen and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digit = ord(inputData[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  value

proc appendInt(buffer: var string; value: int) =
  var digits: array[24, char]
  var count = 0
  var rem = value
  if rem == 0:
    buffer.add('0')
    return
  while rem > 0:
    digits[count] = char(firstDigitCode + (rem mod 10))
    rem = rem div 10
    inc count
  while count > 0:
    dec count
    buffer.add(digits[count])

proc main() =
  initWorkspace()
  let inputData = readAllStdin()
  var scanPos = 0
  let caseCount = readNextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 1 .. caseCount:
    let nodeCount = readNextInt(inputData, scanPos)
    for nodeIdx in 0 ..< nodeCount:
      adjDeg[nodeIdx] = 0
    for edgeIdx in 0 ..< nodeCount - 1:
      let nodeA = readNextInt(inputData, scanPos) - 1
      let nodeB = readNextInt(inputData, scanPos) - 1
      let dirAB = edgeIdx * 2
      let dirBA = dirAB + 1
      dirHead[dirAB] = nodeA
      dirAvoid[dirAB] = nodeB
      dirHead[dirBA] = nodeB
      dirAvoid[dirBA] = nodeA
      adjChildDir[nodeA][adjDeg[nodeA]] = dirBA
      inc adjDeg[nodeA]
      adjChildDir[nodeB][adjDeg[nodeB]] = dirAB
      inc adjDeg[nodeB]
    let answer = solveCase(nodeCount)
    outputBuffer.add("Case #")
    appendInt(outputBuffer, caseIndex)
    outputBuffer.add(": ")
    appendInt(outputBuffer, answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
