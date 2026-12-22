{.push checks: off.}
{.passC: "-O3".}

import algorithm

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  hashTableCap = 4096
  hashTableMask = hashTableCap - 1
  denseDepThreshold = 6
  minutePeriod = 60
  prefLen = 121
  infCost = 1.0e30
  tolFactor = 1.0e-12
  emptySlot = -1'i32
  hashOffset = 14695981039346656037'u64
  hashPrime = 1099511628211'u64
  zeroCharOrd = 48

type
  NameSlot = object
    startPos: int
    nameLen: int
    cityId: int32

  TrainEdge = object
    fromCity: int32
    toCity: int32
    depMin: int32
    depSlot: int32
    arrMin: int32
    delayLen: int32
    probCode: int32
    baseCost: float64
    probOnTime: float64
    probPerDelay: float64

  HeapNode = object
    dist: float64
    city: int32

  MinHeap = object
    items: seq[HeapNode]

  CityState = object
    depCount: int
    depMins: array[minutePeriod, int32]
    depVals: array[minutePeriod, float64]
    cycleTotal: float64
    denseIdx: int32

  DenseTable = object
    minuteDp: array[minutePeriod, float64]
    prefixSum: array[prefLen, float64]

var
  inputData: string
  scanPos: int
  outputBuf: string
  nameTable: array[hashTableCap, NameSlot]
  usedHashSlots: seq[int32]
  cityStarts: seq[int]
  cityLens: seq[int]

proc initGlobals() =
  for idx in 0 ..< hashTableCap:
    nameTable[idx].cityId = emptySlot
  usedHashSlots = newSeqOfCap[int32](2048)
  cityStarts = newSeqOfCap[int](2048)
  cityLens = newSeqOfCap[int](2048)
  outputBuf = newStringOfCap(flushBlockBytes)

proc loadAllInput() =
  inputData = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if got <= 0:
      break
    let prevLen = inputData.len
    inputData.setLen(prevLen + got)
    copyMem(addr inputData[prevLen], addr chunk[0], got)
  scanPos = 0

proc skipSpaces() {.inline.} =
  let limit = inputData.len
  while scanPos < limit and ord(inputData[scanPos]) <= 32:
    inc scanPos

proc readTokenSlice(startPos: var int; tokLen: var int) {.inline.} =
  skipSpaces()
  startPos = scanPos
  let limit = inputData.len
  while scanPos < limit and ord(inputData[scanPos]) > 32:
    inc scanPos
  tokLen = scanPos - startPos

proc readNextInt(): int {.inline.} =
  skipSpaces()
  let limit = inputData.len
  var val = 0
  while scanPos < limit:
    let digit = ord(inputData[scanPos]) - zeroCharOrd
    if digit < 0 or digit > 9:
      break
    val = val * 10 + digit
    inc scanPos
  result = val

proc hashSlice(startPos: int; tokLen: int): uint64 {.inline.} =
  var h = hashOffset
  let finish = startPos + tokLen
  for pos in startPos ..< finish:
    h = h xor uint64(ord(inputData[pos]))
    h = h * hashPrime
  result = h

proc sameSlice(aStart, aLen, bStart, bLen: int): bool {.inline.} =
  if aLen != bLen:
    return false
  for offset in 0 ..< aLen:
    if inputData[aStart + offset] != inputData[bStart + offset]:
      return false
  result = true

proc clearNameTable() =
  for slotIdx in usedHashSlots:
    nameTable[int(slotIdx)].cityId = emptySlot
  usedHashSlots.setLen(0)
  cityStarts.setLen(0)
  cityLens.setLen(0)

proc getOrAddCity(startPos: int; tokLen: int): int32 =
  var probe = int(hashSlice(startPos, tokLen) and uint64(hashTableMask))
  while true:
    let existing = nameTable[probe].cityId
    if existing == emptySlot:
      let newId = int32(cityStarts.len)
      cityStarts.add(startPos)
      cityLens.add(tokLen)
      nameTable[probe].startPos = startPos
      nameTable[probe].nameLen = tokLen
      nameTable[probe].cityId = newId
      usedHashSlots.add(int32(probe))
      return newId
    if sameSlice(nameTable[probe].startPos, nameTable[probe].nameLen, startPos, tokLen):
      return existing
    probe = (probe + 1) and hashTableMask

proc heapPush(heap: var MinHeap; dist: float64; city: int32) {.inline.} =
  heap.items.add(HeapNode(dist: dist, city: city))
  var pos = heap.items.len - 1
  while pos > 0:
    let parent = (pos - 1) shr 1
    if heap.items[parent].dist <= heap.items[pos].dist:
      break
    swap(heap.items[parent], heap.items[pos])
    pos = parent

proc heapPop(heap: var MinHeap): HeapNode {.inline.} =
  result = heap.items[0]
  let lastIdx = heap.items.len - 1
  let tail = heap.items[lastIdx]
  heap.items.setLen(lastIdx)
  if lastIdx > 0:
    var pos = 0
    while true:
      let left = (pos shl 1) + 1
      if left >= lastIdx:
        break
      var best = left
      let right = left + 1
      if right < lastIdx and heap.items[right].dist < heap.items[left].dist:
        best = right
      if tail.dist <= heap.items[best].dist:
        break
      heap.items[pos] = heap.items[best]
      pos = best
    heap.items[pos] = tail

proc appendUint(buf: var string; value: uint64) =
  if value == 0'u64:
    buf.add('0')
    return
  var tmp: array[24, char]
  var count = 0
  var rem = value
  while rem > 0'u64:
    tmp[count] = char(zeroCharOrd + int(rem mod 10'u64))
    rem = rem div 10'u64
    inc count
  while count > 0:
    dec count
    buf.add(tmp[count])

proc appendFormattedFloat(buf: var string; val: float64) =
  const scaleFactor = 1000000000'u64
  var safeVal = val
  if safeVal < 0.0:
    safeVal = 0.0
  var intPart = uint64(safeVal)
  let fracRaw = (safeVal - float64(intPart)) * float64(scaleFactor) + 0.5
  var fracPart = uint64(fracRaw)
  if fracPart >= scaleFactor:
    fracPart -= scaleFactor
    inc intPart
  appendUint(buf, intPart)
  if fracPart == 0'u64:
    return
  var digits: array[9, char]
  var rem = fracPart
  for idx in countdown(8, 0):
    digits[idx] = char(zeroCharOrd + int(rem mod 10'u64))
    rem = rem div 10'u64
  var lastNonZero = 8
  while lastNonZero > 0 and digits[lastNonZero] == '0':
    dec lastNonZero
  buf.add('.')
  for idx in 0 .. lastNonZero:
    buf.add(digits[idx])

proc flushOutput(force: bool) {.inline.} =
  if force or outputBuf.len >= flushBlockBytes:
    if outputBuf.len > 0:
      stdout.write(outputBuf)
      outputBuf.setLen(0)

proc rebuildCityDerived(cityState: var CityState; denseTables: var seq[DenseTable]) =
  let depCount = cityState.depCount
  if depCount > denseDepThreshold:
    let dIdx = int(cityState.denseIdx)
    var bestAtMin: array[minutePeriod, float64]
    for m in 0 ..< minutePeriod:
      bestAtMin[m] = infCost
    for idx in 0 ..< depCount:
      bestAtMin[int(cityState.depMins[idx])] = cityState.depVals[idx]
    for m in 0 ..< minutePeriod:
      denseTables[dIdx].minuteDp[m] = bestAtMin[m]
    for passIndex in 0 .. 1:
      for m in countdown(minutePeriod - 1, 0):
        let nextMin = if m + 1 < minutePeriod: m + 1 else: 0
        let waitCand = denseTables[dIdx].minuteDp[nextMin] + 1.0
        if waitCand < denseTables[dIdx].minuteDp[m]:
          denseTables[dIdx].minuteDp[m] = waitCand
    var running = 0.0
    denseTables[dIdx].prefixSum[0] = 0.0
    for idx in 0 ..< (minutePeriod * 2):
      let m = if idx < minutePeriod: idx else: idx - minutePeriod
      running += denseTables[dIdx].minuteDp[m]
      denseTables[dIdx].prefixSum[idx + 1] = running
    cityState.cycleTotal = denseTables[dIdx].prefixSum[minutePeriod]
  else:
    var cycleTotal = 0.0
    for idx in 0 ..< depCount:
      let prevIdx = if idx == 0: depCount - 1 else: idx - 1
      let gap = if depCount == 1: minutePeriod else: (int(cityState.depMins[idx]) - int(cityState.depMins[prevIdx]) + minutePeriod) mod minutePeriod
      let distSum = (gap * (gap - 1)) div 2
      cycleTotal += float64(gap) * cityState.depVals[idx] + float64(distSum)
    cityState.cycleTotal = cycleTotal

proc evalCityPoint(cityState: CityState; denseTables: seq[DenseTable]; minutePos: int): float64 {.inline.} =
  if cityState.depCount > denseDepThreshold:
    return denseTables[int(cityState.denseIdx)].minuteDp[minutePos]
  let depCount = cityState.depCount
  var slot = 0
  while slot < depCount and int(cityState.depMins[slot]) < minutePos:
    inc slot
  if slot == depCount:
    slot = 0
  let waitGap = (int(cityState.depMins[slot]) - minutePos + minutePeriod) mod minutePeriod
  result = cityState.depVals[slot] + float64(waitGap)

proc evalCityRange(cityState: CityState; denseTables: seq[DenseTable]; startPos: int; length: int): float64 {.inline.} =
  var total = 0.0
  var remLen = length
  if remLen >= minutePeriod:
    let fullCycles = remLen div minutePeriod
    total += float64(fullCycles) * cityState.cycleTotal
    remLen = remLen - fullCycles * minutePeriod
  if remLen == 0:
    return total
  if cityState.depCount > denseDepThreshold:
    let dIdx = int(cityState.denseIdx)
    return total + (denseTables[dIdx].prefixSum[startPos + remLen] - denseTables[dIdx].prefixSum[startPos])
  let depCount = cityState.depCount
  var slot = 0
  while slot < depCount and int(cityState.depMins[slot]) < startPos:
    inc slot
  if slot == depCount:
    slot = 0
  var curPos = startPos
  while remLen > 0:
    let dist = (int(cityState.depMins[slot]) - curPos + minutePeriod) mod minutePeriod
    let take = if remLen < dist + 1: remLen else: dist + 1
    let distSum = take * dist - ((take * (take - 1)) shr 1)
    total += float64(take) * cityState.depVals[slot] + float64(distSum)
    curPos += take
    if curPos >= minutePeriod:
      curPos -= minutePeriod
    remLen -= take
    if take == dist + 1:
      inc slot
      if slot == depCount:
        slot = 0
  result = total

proc evalEdgeCost(edge: TrainEdge; destCity: int32; states: seq[CityState]; denseTables: seq[DenseTable]): float64 {.inline.} =
  if edge.toCity == destCity:
    return edge.baseCost
  let targetState = states[int(edge.toCity)]
  var expected = edge.baseCost
  let arrMin = int(edge.arrMin)
  if edge.probCode < 100'i32:
    expected += edge.probOnTime * evalCityPoint(targetState, denseTables, arrMin)
  if edge.probCode > 0'i32:
    let delayStart = if arrMin + 1 >= minutePeriod: 0 else: arrMin + 1
    let delayLen = int(edge.delayLen)
    if delayLen == 1:
      expected += edge.probPerDelay * evalCityPoint(targetState, denseTables, delayStart)
    else:
      expected += edge.probPerDelay * evalCityRange(targetState, denseTables, delayStart, delayLen)
  result = expected

proc solveCase() =
  clearNameTable()
  var sPos = 0
  var sLen = 0
  readTokenSlice(sPos, sLen)
  let originCity = getOrAddCity(sPos, sLen)
  readTokenSlice(sPos, sLen)
  let destCity = getOrAddCity(sPos, sLen)
  let trainCount = readNextInt()
  var edges = newSeq[TrainEdge](trainCount)
  for idx in 0 ..< trainCount:
    readTokenSlice(sPos, sLen)
    let fromCity = getOrAddCity(sPos, sLen)
    readTokenSlice(sPos, sLen)
    let toCity = getOrAddCity(sPos, sLen)
    let depMin = readNextInt()
    let travelTime = readNextInt()
    let delayProb = readNextInt()
    let maxDelay = readNextInt()
    let probDelay = float64(delayProb) * 0.01
    edges[idx] = TrainEdge(
      fromCity: fromCity,
      toCity: toCity,
      depMin: int32(depMin),
      depSlot: 0'i32,
      arrMin: int32((depMin + travelTime) mod minutePeriod),
      delayLen: int32(maxDelay),
      probCode: int32(delayProb),
      baseCost: float64(travelTime) + probDelay * (float64(maxDelay + 1) * 0.5),
      probOnTime: 1.0 - probDelay,
      probPerDelay: probDelay / float64(maxDelay)
    )
  let cityCount = cityStarts.len
  var revHead = newSeq[int32](cityCount)
  for cityIdx in 0 ..< cityCount:
    revHead[cityIdx] = -1'i32
  var revNext = newSeq[int32](trainCount)
  for idx in 0 ..< trainCount:
    let target = int(edges[idx].toCity)
    revNext[idx] = revHead[target]
    revHead[target] = int32(idx)
  var upperBound = newSeq[float64](cityCount)
  for cityIdx in 0 ..< cityCount:
    upperBound[cityIdx] = infCost
  upperBound[int(destCity)] = 0.0
  var heap = MinHeap(items: newSeqOfCap[HeapNode](cityCount + 16))
  heapPush(heap, 0.0, destCity)
  while heap.items.len > 0:
    let top = heapPop(heap)
    let cityIdx = int(top.city)
    if top.dist > upperBound[cityIdx]:
      continue
    var edgeIdx = revHead[cityIdx]
    while edgeIdx >= 0'i32:
      let e = edges[int(edgeIdx)]
      let prevCity = int(e.fromCity)
      let cand = top.dist + 59.0 + e.baseCost
      if cand < upperBound[prevCity]:
        upperBound[prevCity] = cand
        heapPush(heap, cand, e.fromCity)
      edgeIdx = revNext[int(edgeIdx)]
  if upperBound[int(originCity)] >= infCost * 0.5:
    outputBuf.add("IMPOSSIBLE\n")
    return
  var filtered = newSeqOfCap[TrainEdge](trainCount)
  for idx in 0 ..< trainCount:
    let e = edges[idx]
    if e.fromCity != destCity and upperBound[int(e.fromCity)] < infCost * 0.5 and upperBound[int(e.toCity)] < infCost * 0.5:
      filtered.add(e)
  let edgeCount = filtered.len
  var outStart = newSeq[int32](cityCount + 1)
  for idx in 0 ..< edgeCount:
    inc outStart[int(filtered[idx].fromCity) + 1]
  for cityIdx in 0 ..< cityCount:
    outStart[cityIdx + 1] += outStart[cityIdx]
  var outEdges = newSeq[int32](edgeCount)
  var fillPos = outStart
  for idx in 0 ..< edgeCount:
    let fromIdx = int(filtered[idx].fromCity)
    outEdges[int(fillPos[fromIdx])] = int32(idx)
    inc fillPos[fromIdx]
  var inStart = newSeq[int32](cityCount + 1)
  for idx in 0 ..< edgeCount:
    inc inStart[int(filtered[idx].toCity) + 1]
  for cityIdx in 0 ..< cityCount:
    inStart[cityIdx + 1] += inStart[cityIdx]
  var inEdges = newSeq[int32](edgeCount)
  fillPos = inStart
  for idx in 0 ..< edgeCount:
    let toIdx = int(filtered[idx].toCity)
    inEdges[int(fillPos[toIdx])] = int32(idx)
    inc fillPos[toIdx]
  var states = newSeq[CityState](cityCount)
  var denseTables = newSeqOfCap[DenseTable](64)
  for cityIdx in 0 ..< cityCount:
    if cityIdx == int(destCity) or upperBound[cityIdx] >= infCost * 0.5:
      states[cityIdx].denseIdx = -1'i32
      continue
    var seenMin: array[minutePeriod, bool]
    let lo = int(outStart[cityIdx])
    let hi = int(outStart[cityIdx + 1])
    for ptrIdx in lo ..< hi:
      seenMin[int(filtered[int(outEdges[ptrIdx])].depMin)] = true
    var slotOfMin: array[minutePeriod, int32]
    var depCount = 0
    for m in 0 ..< minutePeriod:
      if seenMin[m]:
        states[cityIdx].depMins[depCount] = int32(m)
        states[cityIdx].depVals[depCount] = upperBound[cityIdx]
        slotOfMin[m] = int32(depCount)
        inc depCount
    states[cityIdx].depCount = depCount
    for ptrIdx in lo ..< hi:
      let eIdx = int(outEdges[ptrIdx])
      filtered[eIdx].depSlot = slotOfMin[int(filtered[eIdx].depMin)]
    if depCount > denseDepThreshold:
      let dIdx = int32(denseTables.len)
      states[cityIdx].denseIdx = dIdx
      denseTables.setLen(denseTables.len + 1)
    else:
      states[cityIdx].denseIdx = -1'i32
    rebuildCityDerived(states[cityIdx], denseTables)
  var disc = newSeq[int32](cityCount)
  var low = newSeq[int32](cityCount)
  var onStack = newSeq[bool](cityCount)
  var sccId = newSeq[int32](cityCount)
  for cityIdx in 0 ..< cityCount:
    disc[cityIdx] = -1'i32
    sccId[cityIdx] = -1'i32
  var tarjanStack = newSeqOfCap[int32](cityCount)
  var dfsCity = newSeqOfCap[int32](cityCount)
  var dfsEdge = newSeqOfCap[int32](cityCount)
  var sccGroups = newSeqOfCap[seq[int32]](cityCount)
  var timer = 0'i32
  for startCity in 0 ..< cityCount:
    if startCity == int(destCity) or upperBound[startCity] >= infCost * 0.5 or disc[startCity] != -1'i32:
      continue
    disc[startCity] = timer
    low[startCity] = timer
    inc timer
    tarjanStack.add(int32(startCity))
    onStack[startCity] = true
    dfsCity.add(int32(startCity))
    dfsEdge.add(outStart[startCity])
    while dfsCity.len > 0:
      let topIdx = dfsCity.len - 1
      let u = int(dfsCity[topIdx])
      let edgePtr = int(dfsEdge[topIdx])
      if edgePtr < int(outStart[u + 1]):
        inc dfsEdge[topIdx]
        let v = int(filtered[int(outEdges[edgePtr])].toCity)
        if v == int(destCity):
          continue
        if disc[v] == -1'i32:
          disc[v] = timer
          low[v] = timer
          inc timer
          tarjanStack.add(int32(v))
          onStack[v] = true
          dfsCity.add(int32(v))
          dfsEdge.add(outStart[v])
        elif onStack[v]:
          if disc[v] < low[u]:
            low[u] = disc[v]
      else:
        if low[u] == disc[u]:
          let groupNum = int32(sccGroups.len)
          var group = newSeqOfCap[int32](4)
          while true:
            let member = tarjanStack.pop()
            onStack[int(member)] = false
            sccId[int(member)] = groupNum
            group.add(member)
            if int(member) == u:
              break
          sccGroups.add(group)
        dfsCity.setLen(topIdx)
        dfsEdge.setLen(topIdx)
        if dfsCity.len > 0:
          let parent = int(dfsCity[dfsCity.len - 1])
          if low[u] < low[parent]:
            low[parent] = low[u]
  var inQueue = newSeq[bool](cityCount)
  var ringQueue = newSeq[int32](cityCount + 4)
  var bestSlotVals: array[minutePeriod, float64]
  var nextVals: array[minutePeriod, float64]
  for groupNum in 0 ..< sccGroups.len:
    var group = sccGroups[groupNum]
    let groupLen = group.len
    if groupLen > 1:
      group.sort(proc (a, b: int32): int = cmp(upperBound[int(a)], upperBound[int(b)]))
    if groupLen == 1:
      let cityIdx = int(group[0])
      let depCount = states[cityIdx].depCount
      for slot in 0 ..< depCount:
        bestSlotVals[slot] = states[cityIdx].depVals[slot]
      let lo = int(outStart[cityIdx])
      let hi = int(outStart[cityIdx + 1])
      for ptrIdx in lo ..< hi:
        let e = filtered[int(outEdges[ptrIdx])]
        let cand = evalEdgeCost(e, destCity, states, denseTables)
        let slot = int(e.depSlot)
        if cand < bestSlotVals[slot]:
          bestSlotVals[slot] = cand
      for passIndex in 0 .. 1:
        for slot in countdown(depCount - 1, 0):
          let nxt = if slot + 1 < depCount: slot + 1 else: 0
          let gap = if depCount == 1: minutePeriod else: (int(states[cityIdx].depMins[nxt]) - int(states[cityIdx].depMins[slot]) + minutePeriod) mod minutePeriod
          let cand = bestSlotVals[nxt] + float64(gap)
          if cand < bestSlotVals[slot]:
            bestSlotVals[slot] = cand
      for slot in 0 ..< depCount:
        states[cityIdx].depVals[slot] = bestSlotVals[slot]
      rebuildCityDerived(states[cityIdx], denseTables)
      continue
    let qCap = ringQueue.len
    var qHead = 0
    var qTail = 0
    for member in group:
      ringQueue[qTail] = member
      inc qTail
      if qTail == qCap:
        qTail = 0
      inQueue[int(member)] = true
    let groupId = int32(groupNum)
    while qHead != qTail:
      let u = ringQueue[qHead]
      inc qHead
      if qHead == qCap:
        qHead = 0
      let cityIdx = int(u)
      inQueue[cityIdx] = false
      let depCount = states[cityIdx].depCount
      for slot in 0 ..< depCount:
        nextVals[slot] = states[cityIdx].depVals[slot]
      let lo = int(outStart[cityIdx])
      let hi = int(outStart[cityIdx + 1])
      for ptrIdx in lo ..< hi:
        let e = filtered[int(outEdges[ptrIdx])]
        let cand = evalEdgeCost(e, destCity, states, denseTables)
        let slot = int(e.depSlot)
        if cand < nextVals[slot]:
          nextVals[slot] = cand
      for passIndex in 0 .. 1:
        for slot in countdown(depCount - 1, 0):
          let nxt = if slot + 1 < depCount: slot + 1 else: 0
          let gap = if depCount == 1: minutePeriod else: (int(states[cityIdx].depMins[nxt]) - int(states[cityIdx].depMins[slot]) + minutePeriod) mod minutePeriod
          let cand = nextVals[nxt] + float64(gap)
          if cand < nextVals[slot]:
            nextVals[slot] = cand
      var changed = false
      var improved = false
      for slot in 0 ..< depCount:
        let oldVal = states[cityIdx].depVals[slot]
        let newVal = nextVals[slot]
        if newVal < oldVal:
          changed = true
          if oldVal - newVal > tolFactor * (1.0 + oldVal):
            improved = true
          states[cityIdx].depVals[slot] = newVal
      if changed:
        rebuildCityDerived(states[cityIdx], denseTables)
      if improved:
        let inLo = int(inStart[cityIdx])
        let inHi = int(inStart[cityIdx + 1])
        for ptrIdx in inLo ..< inHi:
          let pred = filtered[int(inEdges[ptrIdx])].fromCity
          let predIdx = int(pred)
          if sccId[predIdx] == groupId and not inQueue[predIdx]:
            inQueue[predIdx] = true
            ringQueue[qTail] = pred
            inc qTail
            if qTail == qCap:
              qTail = 0
  let origIdx = int(originCity)
  var answer = infCost
  for slot in 0 ..< states[origIdx].depCount:
    if states[origIdx].depVals[slot] < answer:
      answer = states[origIdx].depVals[slot]
  appendFormattedFloat(outputBuf, answer)
  outputBuf.add('\n')
  flushOutput(false)

proc main() =
  initGlobals()
  loadAllInput()
  let caseCount = readNextInt()
  for caseIndex in 0 ..< caseCount:
    solveCase()
  flushOutput(true)

main()
