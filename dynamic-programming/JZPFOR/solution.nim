{.push checks: off.}
{.passC: "-O3".}

const
  moduloValue = 1000000007'u32
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxPoints = 400
  maxSliceWidth = 8
  maxStateCount = 7200
  hashTableSize = 1 shl 15
  hashTableMask = uint32(hashTableSize - 1)
  unusedMark = 8'i8
  closedMark = 9'i8
  invalidTransition = -1'i16
  cycleCloseTransition = -2'i16

type
  Point3D = object
    coordX: int64
    coordY: int64
    coordZ: int64

  StateTuple = array[maxSliceWidth, int8]

  StateSpace = object
    ready: bool
    width: int
    count: int
    emptyStateId: int
    states: seq[StateTuple]
    hashKeys: seq[uint32]
    hashIds: seq[int16]
    edgeBuilt: array[64, bool]
    transitions: array[64, seq[int16]]

var
  spaces: array[2..maxSliceWidth, StateSpace]
  points: array[maxPoints, Point3D]
  workState: StateTuple
  genSpace: ptr StateSpace
  curDp = newSeq[uint32](maxStateCount)
  nextDp = newSeq[uint32](maxStateCount)
  carryDp = newSeq[uint32](maxStateCount)

proc readAllInput(): string =
  result = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    result.add lineBuffer
    result.add '\n'

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let dataLength = inputData.len
  while scanPos < dataLength and ord(inputData[scanPos]) <= 32:
    scanPos.inc
  if scanPos >= dataLength:
    return 0
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    scanPos.inc
  elif inputData[scanPos] == '+':
    scanPos.inc
  var parsedValue = 0'i64
  while scanPos < dataLength:
    let digitCode = ord(inputData[scanPos]) - firstDigitValue
    if digitCode < 0 or digitCode > 9:
      break
    parsedValue = parsedValue * 10 + int64(digitCode)
    scanPos.inc
  if isNegative:
    return -parsedValue
  return parsedValue

proc addMod(target: var uint32, delta: uint32) {.inline.} =
  var summed = target + delta
  if summed >= moduloValue:
    summed -= moduloValue
  target = summed

proc pointLess(leftPoint: Point3D, rightPoint: Point3D): bool =
  if leftPoint.coordX != rightPoint.coordX:
    return leftPoint.coordX < rightPoint.coordX
  if leftPoint.coordY != rightPoint.coordY:
    return leftPoint.coordY < rightPoint.coordY
  return leftPoint.coordZ < rightPoint.coordZ

proc sortPoints(pointCount: int) =
  for rightIdx in 1 ..< pointCount:
    let keyPoint = points[rightIdx]
    var shiftIdx = rightIdx - 1
    while shiftIdx >= 0 and pointLess(keyPoint, points[shiftIdx]):
      points[shiftIdx + 1] = points[shiftIdx]
      shiftIdx.dec
    points[shiftIdx + 1] = keyPoint

proc packStateKey(status: StateTuple, width: int): uint32 {.inline.} =
  var packed = 0'u32
  for slotIdx in 0 ..< width:
    packed = (packed shl 4) or uint32(status[slotIdx])
  return packed

proc lookupState(space: StateSpace, status: StateTuple): int {.inline.} =
  let packedKey = packStateKey(status, space.width)
  var probeSlot = int(((packedKey * 2654435761'u32) shr 17) and hashTableMask)
  while true:
    let candidateId = int(space.hashIds[probeSlot])
    if candidateId == -1:
      return -1
    if space.hashKeys[probeSlot] == packedKey:
      return candidateId
    probeSlot = (probeSlot + 1) and int(hashTableMask)

proc insertState(space: var StateSpace, status: StateTuple, stateId: int) =
  let packedKey = packStateKey(status, space.width)
  var probeSlot = int(((packedKey * 2654435761'u32) shr 17) and hashTableMask)
  while int(space.hashIds[probeSlot]) != -1:
    probeSlot = (probeSlot + 1) and int(hashTableMask)
  space.hashKeys[probeSlot] = packedKey
  space.hashIds[probeSlot] = int16(stateId)

proc generateStates(slotIdx: int, width: int) =
  if slotIdx == width:
    let newId = genSpace[].count
    genSpace[].states.add workState
    insertState(genSpace[], workState, newId)
    genSpace[].count.inc
    return
  if workState[slotIdx] != -1'i8:
    generateStates(slotIdx + 1, width)
    return
  workState[slotIdx] = unusedMark
  generateStates(slotIdx + 1, width)
  workState[slotIdx] = closedMark
  generateStates(slotIdx + 1, width)
  for partnerIdx in (slotIdx + 1) ..< width:
    if workState[partnerIdx] == -1'i8:
      workState[slotIdx] = int8(partnerIdx)
      workState[partnerIdx] = int8(slotIdx)
      generateStates(slotIdx + 1, width)
      workState[partnerIdx] = -1'i8
  workState[slotIdx] = -1'i8

proc ensureSpace(width: int) =
  if spaces[width].ready:
    return
  spaces[width].ready = true
  spaces[width].width = width
  spaces[width].count = 0
  spaces[width].states = @[]
  spaces[width].hashKeys = newSeq[uint32](hashTableSize)
  spaces[width].hashIds = newSeq[int16](hashTableSize)
  for tableIdx in 0 ..< hashTableSize:
    spaces[width].hashIds[tableIdx] = -1'i16
  for slotIdx in 0 ..< maxSliceWidth:
    workState[slotIdx] = -1'i8
  genSpace = addr spaces[width]
  generateStates(0, width)
  var emptyTuple: StateTuple
  for slotIdx in 0 ..< maxSliceWidth:
    emptyTuple[slotIdx] = unusedMark
  spaces[width].emptyStateId = lookupState(spaces[width], emptyTuple)

proc ensureEdgeTransition(width: int, firstSlot: int, secondSlot: int): int =
  let edgeKey = firstSlot * maxSliceWidth + secondSlot
  if spaces[width].edgeBuilt[edgeKey]:
    return edgeKey
  spaces[width].edgeBuilt[edgeKey] = true
  let totalStates = spaces[width].count
  var table = newSeq[int16](totalStates)
  for stateId in 0 ..< totalStates:
    let baseStatus = spaces[width].states[stateId]
    let firstMark = baseStatus[firstSlot]
    let secondMark = baseStatus[secondSlot]
    if firstMark == closedMark or secondMark == closedMark:
      table[stateId] = invalidTransition
    elif firstMark == unusedMark and secondMark == unusedMark:
      var nextStatus = baseStatus
      nextStatus[firstSlot] = int8(secondSlot)
      nextStatus[secondSlot] = int8(firstSlot)
      table[stateId] = int16(lookupState(spaces[width], nextStatus))
    elif firstMark == unusedMark:
      var nextStatus = baseStatus
      let partnerSlot = int(secondMark)
      nextStatus[secondSlot] = closedMark
      nextStatus[firstSlot] = int8(partnerSlot)
      nextStatus[partnerSlot] = int8(firstSlot)
      table[stateId] = int16(lookupState(spaces[width], nextStatus))
    elif secondMark == unusedMark:
      var nextStatus = baseStatus
      let partnerSlot = int(firstMark)
      nextStatus[firstSlot] = closedMark
      nextStatus[secondSlot] = int8(partnerSlot)
      nextStatus[partnerSlot] = int8(secondSlot)
      table[stateId] = int16(lookupState(spaces[width], nextStatus))
    elif int(firstMark) == secondSlot:
      var activePlugs = 0
      for slotIdx in 0 ..< width:
        if baseStatus[slotIdx] < unusedMark:
          activePlugs.inc
      if activePlugs == 2:
        table[stateId] = cycleCloseTransition
      else:
        table[stateId] = invalidTransition
    else:
      var nextStatus = baseStatus
      let firstPartner = int(firstMark)
      let secondPartner = int(secondMark)
      nextStatus[firstSlot] = closedMark
      nextStatus[secondSlot] = closedMark
      nextStatus[firstPartner] = int8(secondPartner)
      nextStatus[secondPartner] = int8(firstPartner)
      table[stateId] = int16(lookupState(spaces[width], nextStatus))
  spaces[width].transitions[edgeKey] = table
  return edgeKey

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let pointCount = int(nextInt64(inputData, scanPos))
  for pointIdx in 0 ..< pointCount:
    points[pointIdx].coordX = nextInt64(inputData, scanPos)
    points[pointIdx].coordY = nextInt64(inputData, scanPos)
    points[pointIdx].coordZ = nextInt64(inputData, scanPos)
  if pointCount < 4:
    var outputBuffer = "0\n"
    stdout.write outputBuffer
    return
  sortPoints(pointCount)

  var totalCycles = 0'u32
  var hasPrevSlice = false
  var prevSliceX = 0'i64
  var prevStart = 0
  var prevWidth = 0
  var sliceStart = 0

  while sliceStart < pointCount:
    let sliceX = points[sliceStart].coordX
    var sliceEnd = sliceStart + 1
    while sliceEnd < pointCount and points[sliceEnd].coordX == sliceX:
      sliceEnd.inc
    let sliceWidth = sliceEnd - sliceStart
    if sliceWidth < 2:
      hasPrevSlice = false
      sliceStart = sliceEnd
      continue

    ensureSpace(sliceWidth)
    let curStateCount = spaces[sliceWidth].count

    if not hasPrevSlice or sliceX != prevSliceX + 1:
      zeroMem(addr curDp[0], curStateCount * sizeof(uint32))
      curDp[spaces[sliceWidth].emptyStateId] = 1'u32
    else:
      var matchPrev: array[maxSliceWidth, int]
      var matchNext: array[maxSliceWidth, int]
      for slotIdx in 0 ..< sliceWidth:
        matchPrev[slotIdx] = -1
      for slotIdx in 0 ..< prevWidth:
        matchNext[slotIdx] = -1
      var matchCount = 0
      for prevSlot in 0 ..< prevWidth:
        let prevPoint = points[prevStart + prevSlot]
        for curSlot in 0 ..< sliceWidth:
          let curPoint = points[sliceStart + curSlot]
          if prevPoint.coordY == curPoint.coordY and prevPoint.coordZ == curPoint.coordZ:
            matchPrev[curSlot] = prevSlot
            matchNext[prevSlot] = curSlot
            matchCount.inc
            break

      let prevStateCount = spaces[prevWidth].count
      zeroMem(addr carryDp[0], curStateCount * sizeof(uint32))
      if matchCount < 2:
        var emptyWays = 0'u32
        for prevStateId in 0 ..< prevStateCount:
          let ways = curDp[prevStateId]
          if ways == 0'u32:
            continue
          let prevStatus = spaces[prevWidth].states[prevStateId]
          var hasOpenPlug = false
          for prevSlot in 0 ..< prevWidth:
            if prevStatus[prevSlot] < unusedMark:
              hasOpenPlug = true
              break
          if not hasOpenPlug:
            addMod(emptyWays, ways)
        carryDp[spaces[sliceWidth].emptyStateId] = emptyWays
      else:
        for prevStateId in 0 ..< prevStateCount:
          let ways = curDp[prevStateId]
          if ways == 0'u32:
            continue
          let prevStatus = spaces[prevWidth].states[prevStateId]
          var canCarry = true
          for prevSlot in 0 ..< prevWidth:
            if prevStatus[prevSlot] < unusedMark and matchNext[prevSlot] == -1:
              canCarry = false
              break
          if not canCarry:
            continue
          var carriedStatus: StateTuple
          for curSlot in 0 ..< sliceWidth:
            let prevSlot = matchPrev[curSlot]
            if prevSlot == -1:
              carriedStatus[curSlot] = unusedMark
            else:
              let prevMark = prevStatus[prevSlot]
              if prevMark >= unusedMark:
                carriedStatus[curSlot] = unusedMark
              else:
                carriedStatus[curSlot] = int8(matchNext[int(prevMark)])
          let nextStateId = lookupState(spaces[sliceWidth], carriedStatus)
          addMod(carryDp[nextStateId], ways)
      swap(curDp, carryDp)

    for firstSlot in 0 ..< sliceWidth:
      let firstPoint = points[sliceStart + firstSlot]
      for secondSlot in (firstSlot + 1) ..< sliceWidth:
        let secondPoint = points[sliceStart + secondSlot]
        let deltaY = abs(firstPoint.coordY - secondPoint.coordY)
        let deltaZ = abs(firstPoint.coordZ - secondPoint.coordZ)
        if deltaY + deltaZ != 1:
          continue
        let edgeKey = ensureEdgeTransition(sliceWidth, firstSlot, secondSlot)
        copyMem(addr nextDp[0], addr curDp[0], curStateCount * sizeof(uint32))
        for stateId in 0 ..< curStateCount:
          let ways = curDp[stateId]
          if ways == 0'u32:
            continue
          let targetId = int(spaces[sliceWidth].transitions[edgeKey][stateId])
          if targetId >= 0:
            addMod(nextDp[targetId], ways)
          elif targetId == int(cycleCloseTransition):
            addMod(totalCycles, ways)
        swap(curDp, nextDp)

    hasPrevSlice = true
    prevSliceX = sliceX
    prevStart = sliceStart
    prevWidth = sliceWidth
    sliceStart = sliceEnd

  var outputBuffer = newStringOfCap(32)
  outputBuffer.add $totalCycles
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

solve()
