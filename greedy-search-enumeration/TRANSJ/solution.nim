{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  firstDigitValue = 48
  maxSegments = 7
  leafLimit = 16

type
  RawOrder = object
    startStation: int
    destStation: int
    passengers: int64
    earning: int64

  OrderGroup = object
    earning: int64
    passengers: int64
    constraintMask: uint32
    maxCopies: int
    firstConstraint: int
    lastConstraint: int

  HalfState = object
    earning: int64
    loads: array[maxSegments, int64]

  BvhNode = object
    firstIndex: int
    lastIndex: int
    leftChild: int
    rightChild: int
    maxEarning: int64
    minLoads: array[maxSegments, int64]

  FenwickMax = object
    tree: seq[int64]

proc initFenwickMax(size: int): FenwickMax =
  result.tree = newSeq[int64](size + 1)
  for index in 0 .. size:
    result.tree[index] = -1'i64

proc updateFenwickMax(fenwick: var FenwickMax; pos: int; value: int64) {.inline.} =
  var index = pos
  let limit = fenwick.tree.len - 1
  while index <= limit:
    if value > fenwick.tree[index]:
      fenwick.tree[index] = value
    index += index and (-index)

proc queryFenwickMax(fenwick: FenwickMax; pos: int): int64 {.inline.} =
  result = -1'i64
  var index = pos
  while index > 0:
    if fenwick.tree[index] > result:
      result = fenwick.tree[index]
    index -= index and (-index)

proc sortStatesByLoad(states: var seq[HalfState]; low, high, segIndex: int) =
  if low >= high:
    return
  let pivotValue = states[(low + high) shr 1].loads[segIndex]
  var leftCursor = low
  var rightCursor = high
  while leftCursor <= rightCursor:
    while states[leftCursor].loads[segIndex] < pivotValue:
      inc leftCursor
    while states[rightCursor].loads[segIndex] > pivotValue:
      dec rightCursor
    if leftCursor <= rightCursor:
      swap(states[leftCursor], states[rightCursor])
      inc leftCursor
      dec rightCursor
  if low < rightCursor:
    sortStatesByLoad(states, low, rightCursor, segIndex)
  if leftCursor < high:
    sortStatesByLoad(states, leftCursor, high, segIndex)

proc sortStatesByEarningDesc(states: var seq[HalfState]; low, high: int) =
  if low >= high:
    return
  let pivotValue = states[(low + high) shr 1].earning
  var leftCursor = low
  var rightCursor = high
  while leftCursor <= rightCursor:
    while states[leftCursor].earning > pivotValue:
      inc leftCursor
    while states[rightCursor].earning < pivotValue:
      dec rightCursor
    if leftCursor <= rightCursor:
      swap(states[leftCursor], states[rightCursor])
      inc leftCursor
      dec rightCursor
  if low < rightCursor:
    sortStatesByEarningDesc(states, low, rightCursor)
  if leftCursor < high:
    sortStatesByEarningDesc(states, leftCursor, high)

proc sortInt64Asc(values: var seq[int64]; low, high: int) =
  if low >= high:
    return
  let pivotValue = values[(low + high) shr 1]
  var leftCursor = low
  var rightCursor = high
  while leftCursor <= rightCursor:
    while values[leftCursor] < pivotValue:
      inc leftCursor
    while values[rightCursor] > pivotValue:
      dec rightCursor
    if leftCursor <= rightCursor:
      swap(values[leftCursor], values[rightCursor])
      inc leftCursor
      dec rightCursor
  if low < rightCursor:
    sortInt64Asc(values, low, rightCursor)
  if leftCursor < high:
    sortInt64Asc(values, leftCursor, high)

proc upperBoundInt64(values: seq[int64]; target: int64): int {.inline.} =
  var low = 0
  var high = values.len
  while low < high:
    let middle = (low + high) shr 1
    if values[middle] <= target:
      low = middle + 1
    else:
      high = middle
  result = low

proc partitionByLoad(
  states: var seq[HalfState];
  firstIndex, lastIndex, segIndex: int;
  pivotValue: int64
): int =
  var leftCursor = firstIndex
  var rightCursor = lastIndex - 1
  while leftCursor <= rightCursor:
    while leftCursor <= rightCursor and states[leftCursor].loads[segIndex] < pivotValue:
      inc leftCursor
    while leftCursor <= rightCursor and states[rightCursor].loads[segIndex] >= pivotValue:
      dec rightCursor
    if leftCursor < rightCursor:
      swap(states[leftCursor], states[rightCursor])
      inc leftCursor
      dec rightCursor
  result = leftCursor

proc buildBvh(
  states: var seq[HalfState];
  nodes: var seq[BvhNode];
  firstIndex, lastIndex, joinCount: int
): int =
  let nodeIndex = nodes.len
  nodes.add(BvhNode())
  var maxEarning = states[firstIndex].earning
  var minLoads: array[maxSegments, int64]
  var maxLoads: array[maxSegments, int64]
  for segIndex in 0 ..< joinCount:
    minLoads[segIndex] = states[firstIndex].loads[segIndex]
    maxLoads[segIndex] = states[firstIndex].loads[segIndex]
  for stateIndex in (firstIndex + 1) ..< lastIndex:
    if states[stateIndex].earning > maxEarning:
      maxEarning = states[stateIndex].earning
    for segIndex in 0 ..< joinCount:
      let loadValue = states[stateIndex].loads[segIndex]
      if loadValue < minLoads[segIndex]:
        minLoads[segIndex] = loadValue
      if loadValue > maxLoads[segIndex]:
        maxLoads[segIndex] = loadValue
  nodes[nodeIndex].firstIndex = firstIndex
  nodes[nodeIndex].lastIndex = lastIndex
  nodes[nodeIndex].leftChild = -1
  nodes[nodeIndex].rightChild = -1
  nodes[nodeIndex].maxEarning = maxEarning
  nodes[nodeIndex].minLoads = minLoads
  if lastIndex - firstIndex <= leafLimit:
    return nodeIndex
  var splitSeg = 0
  var bestSpread = maxLoads[0] - minLoads[0]
  for segIndex in 1 ..< joinCount:
    let spread = maxLoads[segIndex] - minLoads[segIndex]
    if spread > bestSpread:
      bestSpread = spread
      splitSeg = segIndex
  if bestSpread == 0'i64:
    return nodeIndex
  let pivotValue = minLoads[splitSeg] + ((bestSpread + 1'i64) shr 1)
  var splitIndex = partitionByLoad(states, firstIndex, lastIndex, splitSeg, pivotValue)
  let sliceLen = lastIndex - firstIndex
  let leftSize = splitIndex - firstIndex
  if leftSize <= (sliceLen shr 3) or (sliceLen - leftSize) <= (sliceLen shr 3):
    sortStatesByLoad(states, firstIndex, lastIndex - 1, splitSeg)
    splitIndex = firstIndex + (sliceLen shr 1)
  let leftChild = buildBvh(states, nodes, firstIndex, splitIndex, joinCount)
  let rightChild = buildBvh(states, nodes, splitIndex, lastIndex, joinCount)
  nodes[nodeIndex].leftChild = leftChild
  nodes[nodeIndex].rightChild = rightChild
  result = nodeIndex

proc searchBvh(
  nodes: seq[BvhNode];
  rightStates: seq[HalfState];
  nodeIndex: int;
  leftState: HalfState;
  joinCaps: array[maxSegments, int64];
  joinCount: int;
  bestEarning: var int64
) =
  let node = nodes[nodeIndex]
  if node.maxEarning <= bestEarning - leftState.earning:
    return
  for segIndex in 0 ..< joinCount:
    if node.minLoads[segIndex] > joinCaps[segIndex] - leftState.loads[segIndex]:
      return
  if node.leftChild < 0:
    for stateIndex in node.firstIndex ..< node.lastIndex:
      let candidate = rightStates[stateIndex]
      let combined = leftState.earning + candidate.earning
      if combined <= bestEarning:
        continue
      var fits = true
      for segIndex in 0 ..< joinCount:
        if candidate.loads[segIndex] > joinCaps[segIndex] - leftState.loads[segIndex]:
          fits = false
          break
      if fits:
        bestEarning = combined
    return
  let firstChild = node.leftChild
  let secondChild = node.rightChild
  if nodes[firstChild].maxEarning >= nodes[secondChild].maxEarning:
    searchBvh(nodes, rightStates, firstChild, leftState, joinCaps, joinCount, bestEarning)
    searchBvh(nodes, rightStates, secondChild, leftState, joinCaps, joinCount, bestEarning)
  else:
    searchBvh(nodes, rightStates, secondChild, leftState, joinCaps, joinCount, bestEarning)
    searchBvh(nodes, rightStates, firstChild, leftState, joinCaps, joinCount, bestEarning)

proc generateHalfStates(
  groups: seq[OrderGroup];
  constraintCaps: array[maxSegments, int64];
  constraintCount: int;
  maxLoads: var array[maxSegments, int64]
): seq[HalfState] =
  result = newSeqOfCap[HalfState](1 shl min(groups.len, 11))
  var emptyState: HalfState
  result.add(emptyState)
  for segIndex in 0 ..< constraintCount:
    maxLoads[segIndex] = 0'i64
  for group in groups:
    let prevCount = result.len
    var activeConstraints: array[maxSegments, int]
    var activeCount = 0
    for segIndex in 0 ..< constraintCount:
      if (group.constraintMask and (1'u32 shl segIndex)) != 0'u32:
        activeConstraints[activeCount] = segIndex
        inc activeCount
    for stateIndex in 0 ..< prevCount:
      let baseState = result[stateIndex]
      var copyLimit = group.maxCopies
      for idx in 0 ..< activeCount:
        let segIndex = activeConstraints[idx]
        let fitCount = int((constraintCaps[segIndex] - baseState.loads[segIndex]) div group.passengers)
        if fitCount < copyLimit:
          copyLimit = fitCount
      if copyLimit <= 0:
        continue
      var nextState = baseState
      for copyNumber in 1 .. copyLimit:
        nextState.earning += group.earning
        for idx in 0 ..< activeCount:
          let segIndex = activeConstraints[idx]
          let updatedLoad = nextState.loads[segIndex] + group.passengers
          nextState.loads[segIndex] = updatedLoad
          if updatedLoad > maxLoads[segIndex]:
            maxLoads[segIndex] = updatedLoad
        result.add(nextState)

proc solveComponent(
  componentOrders: seq[RawOrder];
  tightSegs: seq[int];
  segmentCaps: array[maxSegments, int64]
): int64 =
  let orderCount = componentOrders.len
  var rawMasks: array[maxSegments, uint32]
  var rawCaps: array[maxSegments, int64]
  var rawCount = 0
  for segPos in 0 ..< tightSegs.len:
    let segIndex = tightSegs[segPos]
    var mask = 0'u32
    for orderIndex in 0 ..< orderCount:
      let order = componentOrders[orderIndex]
      if order.startStation <= segIndex and segIndex < order.destStation:
        mask = mask or (1'u32 shl orderIndex)
    if mask != 0'u32:
      rawMasks[rawCount] = mask
      rawCaps[rawCount] = segmentCaps[segIndex]
      inc rawCount

  var constraintMasks: array[maxSegments, uint32]
  var constraintCaps: array[maxSegments, int64]
  var constraintCount = 0
  for firstIdx in 0 ..< rawCount:
    var dominated = false
    for secondIdx in 0 ..< rawCount:
      if secondIdx == firstIdx:
        continue
      if (rawMasks[secondIdx] and rawMasks[firstIdx]) == rawMasks[firstIdx]:
        if rawCaps[secondIdx] < rawCaps[firstIdx]:
          dominated = true
          break
        if rawCaps[secondIdx] == rawCaps[firstIdx]:
          if rawMasks[secondIdx] != rawMasks[firstIdx] or secondIdx < firstIdx:
            dominated = true
            break
    if not dominated:
      constraintMasks[constraintCount] = rawMasks[firstIdx]
      constraintCaps[constraintCount] = rawCaps[firstIdx]
      inc constraintCount

  var groups = newSeq[OrderGroup]()
  for orderIndex in 0 ..< orderCount:
    let order = componentOrders[orderIndex]
    let orderBit = 1'u32 shl orderIndex
    var mask = 0'u32
    var firstConstraint = constraintCount
    var lastConstraint = -1
    for segIndex in 0 ..< constraintCount:
      if (constraintMasks[segIndex] and orderBit) != 0'u32:
        mask = mask or (1'u32 shl segIndex)
        if segIndex < firstConstraint:
          firstConstraint = segIndex
        if segIndex > lastConstraint:
          lastConstraint = segIndex
    var merged = false
    for groupIndex in 0 ..< groups.len:
      if groups[groupIndex].earning == order.earning and
         groups[groupIndex].passengers == order.passengers and
         groups[groupIndex].constraintMask == mask:
        inc groups[groupIndex].maxCopies
        merged = true
        break
    if not merged:
      var newGroup: OrderGroup
      newGroup.earning = order.earning
      newGroup.passengers = order.passengers
      newGroup.constraintMask = mask
      newGroup.maxCopies = 1
      newGroup.firstConstraint = firstConstraint
      newGroup.lastConstraint = lastConstraint
      groups.add(newGroup)

  for groupIndex in 0 ..< groups.len:
    let group = groups[groupIndex]
    var capCopies = group.maxCopies
    for segIndex in 0 ..< constraintCount:
      if (group.constraintMask and (1'u32 shl segIndex)) != 0'u32:
        let fitCount = int(constraintCaps[segIndex] div group.passengers)
        if fitCount < capCopies:
          capCopies = fitCount
    groups[groupIndex].maxCopies = capCopies

  for firstIdx in 0 ..< groups.len:
    var bestIdx = firstIdx
    for scanIdx in (firstIdx + 1) ..< groups.len:
      let candidate = groups[scanIdx]
      let current = groups[bestIdx]
      if candidate.firstConstraint < current.firstConstraint or
         (candidate.firstConstraint == current.firstConstraint and
          candidate.lastConstraint < current.lastConstraint):
        bestIdx = scanIdx
    if bestIdx != firstIdx:
      swap(groups[firstIdx], groups[bestIdx])

  var leftGroups = newSeq[OrderGroup]()
  var rightGroups = newSeq[OrderGroup]()
  if groups.len == 1:
    leftGroups.add(groups[0])
  else:
    var bestSplit = 1
    var bestDiff = 1.0e18
    var leftProduct = 1.0
    var totalProduct = 1.0
    for group in groups:
      totalProduct *= float64(group.maxCopies + 1)
    for splitPos in 1 ..< groups.len:
      leftProduct *= float64(groups[splitPos - 1].maxCopies + 1)
      let rightProduct = totalProduct / leftProduct
      let imbalance = if leftProduct >= rightProduct: leftProduct / rightProduct else: rightProduct / leftProduct
      if imbalance < bestDiff:
        bestDiff = imbalance
        bestSplit = splitPos
    for groupIndex in 0 ..< groups.len:
      if groupIndex < bestSplit:
        leftGroups.add(groups[groupIndex])
      else:
        rightGroups.add(groups[groupIndex])

  var leftMaxLoads: array[maxSegments, int64]
  var rightMaxLoads: array[maxSegments, int64]
  var leftStates = generateHalfStates(leftGroups, constraintCaps, constraintCount, leftMaxLoads)
  var rightStates = generateHalfStates(rightGroups, constraintCaps, constraintCount, rightMaxLoads)

  var joinSegs: array[maxSegments, int]
  var joinCaps: array[maxSegments, int64]
  var joinCount = 0
  for segIndex in 0 ..< constraintCount:
    if leftMaxLoads[segIndex] > 0'i64 and rightMaxLoads[segIndex] > 0'i64:
      if leftMaxLoads[segIndex] > constraintCaps[segIndex] - rightMaxLoads[segIndex]:
        joinSegs[joinCount] = segIndex
        joinCaps[joinCount] = constraintCaps[segIndex]
        inc joinCount

  if joinCount == 0:
    var bestLeft = 0'i64
    var bestRight = 0'i64
    for state in leftStates:
      if state.earning > bestLeft:
        bestLeft = state.earning
    for state in rightStates:
      if state.earning > bestRight:
        bestRight = state.earning
    return bestLeft + bestRight

  if joinCount == 1:
    let segIndex = joinSegs[0]
    let limitCap = joinCaps[0]
    if leftStates.len > 1:
      sortStatesByLoad(leftStates, 0, leftStates.len - 1, segIndex)
    if rightStates.len > 1:
      sortStatesByLoad(rightStates, 0, rightStates.len - 1, segIndex)
    var prefixMax = newSeq[int64](rightStates.len)
    var runningMax = rightStates[0].earning
    prefixMax[0] = runningMax
    for stateIndex in 1 ..< rightStates.len:
      if rightStates[stateIndex].earning > runningMax:
        runningMax = rightStates[stateIndex].earning
      prefixMax[stateIndex] = runningMax
    var bestEarning = 0'i64
    var rightIndex = rightStates.len - 1
    for leftState in leftStates:
      let remaining = limitCap - leftState.loads[segIndex]
      while rightIndex >= 0 and rightStates[rightIndex].loads[segIndex] > remaining:
        dec rightIndex
      if rightIndex < 0:
        break
      let combined = leftState.earning + prefixMax[rightIndex]
      if combined > bestEarning:
        bestEarning = combined
    return bestEarning

  if joinCount == 2:
    let firstSeg = joinSegs[0]
    let secondSeg = joinSegs[1]
    let firstCap = joinCaps[0]
    let secondCap = joinCaps[1]
    if leftStates.len > 1:
      sortStatesByLoad(leftStates, 0, leftStates.len - 1, firstSeg)
    if rightStates.len > 1:
      sortStatesByLoad(rightStates, 0, rightStates.len - 1, firstSeg)
    var sortedSecond = newSeq[int64](rightStates.len)
    for stateIndex in 0 ..< rightStates.len:
      sortedSecond[stateIndex] = rightStates[stateIndex].loads[secondSeg]
    if sortedSecond.len > 1:
      sortInt64Asc(sortedSecond, 0, sortedSecond.len - 1)
    var uniqueSecond = newSeqOfCap[int64](sortedSecond.len)
    for value in sortedSecond:
      if uniqueSecond.len == 0 or uniqueSecond[uniqueSecond.len - 1] != value:
        uniqueSecond.add(value)
    var fenwick = initFenwickMax(uniqueSecond.len)
    var bestEarning = 0'i64
    var rightIndex = 0
    for leftIndex in countdown(leftStates.len - 1, 0):
      let leftState = leftStates[leftIndex]
      let firstRemain = firstCap - leftState.loads[firstSeg]
      while rightIndex < rightStates.len and rightStates[rightIndex].loads[firstSeg] <= firstRemain:
        let compPos = upperBoundInt64(uniqueSecond, rightStates[rightIndex].loads[secondSeg])
        updateFenwickMax(fenwick, compPos, rightStates[rightIndex].earning)
        inc rightIndex
      let secondLimit = secondCap - leftState.loads[secondSeg]
      let queryPos = upperBoundInt64(uniqueSecond, secondLimit)
      if queryPos > 0:
        let bestRight = queryFenwickMax(fenwick, queryPos)
        if bestRight >= 0'i64:
          let combined = leftState.earning + bestRight
          if combined > bestEarning:
            bestEarning = combined
    return bestEarning

  for stateIndex in 0 ..< leftStates.len:
    var packedLoads: array[maxSegments, int64]
    for joinPos in 0 ..< joinCount:
      packedLoads[joinPos] = leftStates[stateIndex].loads[joinSegs[joinPos]]
    leftStates[stateIndex].loads = packedLoads
  for stateIndex in 0 ..< rightStates.len:
    var packedLoads: array[maxSegments, int64]
    for joinPos in 0 ..< joinCount:
      packedLoads[joinPos] = rightStates[stateIndex].loads[joinSegs[joinPos]]
    rightStates[stateIndex].loads = packedLoads

  if leftStates.len > rightStates.len:
    swap(leftStates, rightStates)
  if leftStates.len > 1:
    sortStatesByEarningDesc(leftStates, 0, leftStates.len - 1)

  var nodes = newSeqOfCap[BvhNode]((rightStates.len div 4) + 16)
  discard buildBvh(rightStates, nodes, 0, rightStates.len, joinCount)
  let globalRightMax = nodes[0].maxEarning
  var bestEarning = 0'i64
  for leftState in leftStates:
    if globalRightMax <= bestEarning - leftState.earning:
      break
    searchBvh(nodes, rightStates, 0, leftState, joinCaps, joinCount, bestEarning)
  result = bestEarning

proc solveBlock(capacity: int64; stationCount: int; orders: seq[RawOrder]): int64 =
  var segmentCaps: array[maxSegments, int64]
  var segmentDemand: array[maxSegments, int64]
  var isOverloaded: array[maxSegments, bool]
  for segIndex in 0 ..< stationCount:
    segmentCaps[segIndex] = capacity
    segmentDemand[segIndex] = 0'i64
    isOverloaded[segIndex] = false

  var activeOrders = newSeqOfCap[RawOrder](orders.len)
  for order in orders:
    if order.startStation < 0 or order.destStation > stationCount:
      continue
    if order.destStation <= order.startStation:
      continue
    if order.passengers <= 0'i64 or order.passengers > capacity:
      continue
    var validOrder = order
    validOrder.earning = order.passengers * int64(order.destStation - order.startStation)
    activeOrders.add(validOrder)
    for segIndex in order.startStation ..< order.destStation:
      if isOverloaded[segIndex] or order.passengers > segmentCaps[segIndex] - segmentDemand[segIndex]:
        isOverloaded[segIndex] = true
      else:
        segmentDemand[segIndex] += order.passengers

  var baseEarning = 0'i64
  var removed = newSeq[bool](activeOrders.len)
  var progress = true
  while progress:
    progress = false
    for orderIndex in 0 ..< activeOrders.len:
      if removed[orderIndex]:
        continue
      let order = activeOrders[orderIndex]
      var fitsAll = true
      for segIndex in order.startStation ..< order.destStation:
        if isOverloaded[segIndex] or segmentDemand[segIndex] > segmentCaps[segIndex]:
          fitsAll = false
          break
      if fitsAll:
        removed[orderIndex] = true
        baseEarning += order.earning
        for segIndex in order.startStation ..< order.destStation:
          segmentCaps[segIndex] -= order.passengers
          segmentDemand[segIndex] -= order.passengers
        progress = true

  var remainingOrders = newSeqOfCap[RawOrder](activeOrders.len)
  for orderIndex in 0 ..< activeOrders.len:
    if not removed[orderIndex]:
      remainingOrders.add(activeOrders[orderIndex])

  if remainingOrders.len == 0:
    return baseEarning

  var tightSegs = newSeqOfCap[int](stationCount)
  for segIndex in 0 ..< stationCount:
    if isOverloaded[segIndex] or segmentDemand[segIndex] > segmentCaps[segIndex]:
      tightSegs.add(segIndex)

  var visited = newSeq[bool](remainingOrders.len)
  var queue = newSeqOfCap[int](remainingOrders.len)
  var totalEarning = baseEarning
  for seedIndex in 0 ..< remainingOrders.len:
    if visited[seedIndex]:
      continue
    queue.setLen(0)
    queue.add(seedIndex)
    visited[seedIndex] = true
    var headIndex = 0
    while headIndex < queue.len:
      let currentOrder = remainingOrders[queue[headIndex]]
      inc headIndex
      for nextIndex in 0 ..< remainingOrders.len:
        if visited[nextIndex]:
          continue
        let candidate = remainingOrders[nextIndex]
        var sharesTight = false
        for segIndex in tightSegs:
          if currentOrder.startStation <= segIndex and segIndex < currentOrder.destStation and
             candidate.startStation <= segIndex and segIndex < candidate.destStation:
            sharesTight = true
            break
        if sharesTight:
          visited[nextIndex] = true
          queue.add(nextIndex)
    var componentOrders = newSeqOfCap[RawOrder](queue.len)
    for idx in queue:
      componentOrders.add(remainingOrders[idx])
    totalEarning += solveComponent(componentOrders, tightSegs, segmentCaps)
  result = totalEarning

proc loadInputBuffer(): string =
  result = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let oldLength = result.len
    result.setLen(oldLength + bytesRead)
    copyMem(addr result[oldLength], addr chunk[0], bytesRead)

proc readNextInt64(inputData: string; scanPos: var int; value: var int64): bool =
  let dataLength = inputData.len
  while scanPos < dataLength and ord(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos >= dataLength:
    return false
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var parsed = 0'i64
  while scanPos < dataLength:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    parsed = parsed * 10'i64 + int64(digit)
    inc scanPos
  if isNegative:
    value = -parsed
  else:
    value = parsed
  result = true

proc appendInt64(outputBuffer: var string; value: int64) =
  if value == 0'i64:
    outputBuffer.add('0')
    return
  var remaining = value
  if remaining < 0'i64:
    outputBuffer.add('-')
    remaining = -remaining
  var digits: array[24, char]
  var digitCount = 0
  while remaining > 0'i64:
    digits[digitCount] = chr(firstDigitValue + int(remaining mod 10'i64))
    remaining = remaining div 10'i64
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuffer.add(digits[digitCount])

proc main() =
  let inputData = loadInputBuffer()
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var capacity = 0'i64
  var stationRaw = 0'i64
  var orderRaw = 0'i64
  while readNextInt64(inputData, scanPos, capacity):
    if not readNextInt64(inputData, scanPos, stationRaw):
      break
    if not readNextInt64(inputData, scanPos, orderRaw):
      break
    if capacity == 0'i64 and stationRaw == 0'i64 and orderRaw == 0'i64:
      break
    let stationCount = int(stationRaw)
    let orderCount = int(orderRaw)
    var orders = newSeqOfCap[RawOrder](orderCount)
    for orderIndex in 0 ..< orderCount:
      var startRaw = 0'i64
      var destRaw = 0'i64
      var passengerRaw = 0'i64
      if not readNextInt64(inputData, scanPos, startRaw):
        break
      if not readNextInt64(inputData, scanPos, destRaw):
        break
      if not readNextInt64(inputData, scanPos, passengerRaw):
        break
      var order: RawOrder
      order.startStation = int(startRaw)
      order.destStation = int(destRaw)
      order.passengers = passengerRaw
      order.earning = 0'i64
      orders.add(order)
    let answer = solveBlock(capacity, stationCount, orders)
    appendInt64(outputBuffer, answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
