{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitCode = 48
const lastDigitCode = 57
const maxChildren = 10
const maxActiveMasks = 55
const maxJumpLevels = 10

proc readAllInput(): string =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')
  inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let charCode = int(inputData[scanPos])
    if charCode >= firstDigitCode and charCode <= lastDigitCode:
      break
    inc scanPos
  var parsedValue = 0
  while scanPos < dataLength:
    let charCode = int(inputData[scanPos])
    if charCode < firstDigitCode or charCode > lastDigitCode:
      break
    parsedValue = parsedValue * 10 + (charCode - firstDigitCode)
    inc scanPos
  parsedValue

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let cityCount = nextInt(inputData, scanPos)
  let roadCount = nextInt(inputData, scanPos)

  var treeHead = newSeq[int32](cityCount + 1)
  var lcaHead = newSeq[int32](cityCount + 1)
  for cityIdx in 1..cityCount:
    treeHead[cityIdx] = -1
    lcaHead[cityIdx] = -1

  var treeTo = newSeq[int32](2 * cityCount)
  var treeNext = newSeq[int32](2 * cityCount)
  var treeEdgeCount = 0

  var unpavedFrom = newSeq[int32](roadCount)
  var unpavedTo = newSeq[int32](roadCount)
  var unpavedCost = newSeq[int32](roadCount)
  var lcaNext = newSeq[int32](roadCount)
  var unpavedCount = 0
  var totalUnpavedCost: int32 = 0

  for roadIdx in 0..<roadCount:
    let cityA = nextInt(inputData, scanPos)
    let cityB = nextInt(inputData, scanPos)
    let roadCost = nextInt(inputData, scanPos)
    if roadCost == 0:
      treeTo[treeEdgeCount] = int32(cityB)
      treeNext[treeEdgeCount] = treeHead[cityA]
      treeHead[cityA] = int32(treeEdgeCount)
      inc treeEdgeCount
      treeTo[treeEdgeCount] = int32(cityA)
      treeNext[treeEdgeCount] = treeHead[cityB]
      treeHead[cityB] = int32(treeEdgeCount)
      inc treeEdgeCount
    else:
      unpavedFrom[unpavedCount] = int32(cityA)
      unpavedTo[unpavedCount] = int32(cityB)
      unpavedCost[unpavedCount] = int32(roadCost)
      totalUnpavedCost += int32(roadCost)
      inc unpavedCount

  var order = newSeq[int32](cityCount)
  var parentCity = newSeq[int32](cityCount + 1)
  var depth = newSeq[int32](cityCount + 1)
  var childBit = newSeq[int8](cityCount + 1)
  var childCount = newSeq[int8](cityCount + 1)
  var jumpParent = newSeq[int32](maxJumpLevels * (cityCount + 1))

  let stride = cityCount + 1
  order[0] = 1
  parentCity[1] = 0
  depth[1] = 0
  var queueTail = 1
  var queueHead = 0
  while queueHead < queueTail:
    let currentCity = int(order[queueHead])
    inc queueHead
    var nextBit: int8 = 0
    var edgeIdx = int(treeHead[currentCity])
    while edgeIdx != -1:
      let neighborCity = int(treeTo[edgeIdx])
      if neighborCity != int(parentCity[currentCity]):
        parentCity[neighborCity] = int32(currentCity)
        jumpParent[neighborCity] = int32(currentCity)
        depth[neighborCity] = depth[currentCity] + 1
        childBit[neighborCity] = nextBit
        inc nextBit
        order[queueTail] = int32(neighborCity)
        inc queueTail
      edgeIdx = int(treeNext[edgeIdx])
    childCount[currentCity] = nextBit

  for level in 1..<maxJumpLevels:
    let prevOffset = (level - 1) * stride
    let currOffset = level * stride
    for cityIdx in 1..cityCount:
      let midCity = int(jumpParent[prevOffset + cityIdx])
      jumpParent[currOffset + cityIdx] = jumpParent[prevOffset + midCity]

  var dpOffset = newSeq[int32](cityCount + 2)
  var totalStates = 0
  for cityIdx in 1..cityCount:
    dpOffset[cityIdx] = int32(totalStates)
    totalStates += 1 shl int(childCount[cityIdx])
  dpOffset[cityCount + 1] = int32(totalStates)

  var dpValues = newSeq[int32](totalStates)

  for candIdx in 0..<unpavedCount:
    let cityA = int(unpavedFrom[candIdx])
    let cityB = int(unpavedTo[candIdx])
    if (int(depth[cityA]) and 1) != (int(depth[cityB]) and 1):
      continue
    var liftA = cityA
    var liftB = cityB
    if depth[liftA] < depth[liftB]:
      let swapCity = liftA
      liftA = liftB
      liftB = swapCity
    var depthGap = int(depth[liftA] - depth[liftB])
    var bitLevel = 0
    while depthGap > 0:
      if (depthGap and 1) != 0:
        liftA = int(jumpParent[bitLevel * stride + liftA])
      depthGap = depthGap shr 1
      inc bitLevel
    if liftA != liftB:
      for level in countdown(maxJumpLevels - 1, 0):
        let nextA = int(jumpParent[level * stride + liftA])
        let nextB = int(jumpParent[level * stride + liftB])
        if nextA != nextB:
          liftA = nextA
          liftB = nextB
      liftA = int(parentCity[liftA])
    lcaNext[candIdx] = lcaHead[liftA]
    lcaHead[liftA] = int32(candIdx)

  var bitWeight: array[maxChildren, int32]
  var singleSlot: array[maxChildren, int8]
  var pairSlot: array[maxChildren, array[maxChildren, int8]]
  var activeMasks: array[maxActiveMasks, int]
  var activeVals: array[maxActiveMasks, int32]

  for orderIdx in countdown(cityCount - 1, 0):
    let rootCity = int(order[orderIdx])
    let numChildren = int(childCount[rootCity])
    let baseOffset = int(dpOffset[rootCity])
    if numChildren == 0:
      dpValues[baseOffset] = 0
      continue

    var childSum: int32 = 0
    var edgeIdx = int(treeHead[rootCity])
    while edgeIdx != -1:
      let neighborCity = int(treeTo[edgeIdx])
      if neighborCity != int(parentCity[rootCity]):
        let bitIdx = int(childBit[neighborCity])
        let subValue = dpValues[int(dpOffset[neighborCity])]
        bitWeight[bitIdx] = subValue
        childSum += subValue
      edgeIdx = int(treeNext[edgeIdx])

    dpValues[baseOffset] = childSum
    for bitIdx in 0..<numChildren:
      let bitMask = 1 shl bitIdx
      let subValue = bitWeight[bitIdx]
      for prevMask in 0..<bitMask:
        dpValues[baseOffset + prevMask + bitMask] = dpValues[baseOffset + prevMask] - subValue

    var candIdx = int(lcaHead[rootCity])
    if candIdx == -1:
      continue

    for firstBit in 0..<numChildren:
      singleSlot[firstBit] = -1
      for secondBit in (firstBit + 1)..<numChildren:
        pairSlot[firstBit][secondBit] = -1

    var activeCount = 0
    while candIdx != -1:
      let cityA = int(unpavedFrom[candIdx])
      let cityB = int(unpavedTo[candIdx])
      var pathGain = unpavedCost[candIdx]
      var firstBit = -1
      var secondBit = -1

      if cityA != rootCity:
        var walkCity = cityA
        pathGain += dpValues[int(dpOffset[walkCity])]
        var parCity = int(parentCity[walkCity])
        while parCity != rootCity:
          pathGain += dpValues[int(dpOffset[parCity]) + (1 shl int(childBit[walkCity]))]
          walkCity = parCity
          parCity = int(parentCity[walkCity])
        firstBit = int(childBit[walkCity])

      if cityB != rootCity:
        var walkCity = cityB
        pathGain += dpValues[int(dpOffset[walkCity])]
        var parCity = int(parentCity[walkCity])
        while parCity != rootCity:
          pathGain += dpValues[int(dpOffset[parCity]) + (1 shl int(childBit[walkCity]))]
          walkCity = parCity
          parCity = int(parentCity[walkCity])
        secondBit = int(childBit[walkCity])

      if firstBit == -1:
        let slot = int(singleSlot[secondBit])
        if slot == -1:
          singleSlot[secondBit] = int8(activeCount)
          activeMasks[activeCount] = 1 shl secondBit
          activeVals[activeCount] = pathGain
          inc activeCount
        elif pathGain > activeVals[slot]:
          activeVals[slot] = pathGain
      elif secondBit == -1:
        let slot = int(singleSlot[firstBit])
        if slot == -1:
          singleSlot[firstBit] = int8(activeCount)
          activeMasks[activeCount] = 1 shl firstBit
          activeVals[activeCount] = pathGain
          inc activeCount
        elif pathGain > activeVals[slot]:
          activeVals[slot] = pathGain
      else:
        if firstBit > secondBit:
          let swapBit = firstBit
          firstBit = secondBit
          secondBit = swapBit
        let slot = int(pairSlot[firstBit][secondBit])
        if slot == -1:
          pairSlot[firstBit][secondBit] = int8(activeCount)
          activeMasks[activeCount] = (1 shl firstBit) or (1 shl secondBit)
          activeVals[activeCount] = pathGain
          inc activeCount
        elif pathGain > activeVals[slot]:
          activeVals[slot] = pathGain

      candIdx = int(lcaNext[candIdx])

    let fullMask = (1 shl numChildren) - 1
    for activeIdx in 0..<activeCount:
      let usedMask = activeMasks[activeIdx]
      let edgeValue = activeVals[activeIdx]
      let allowedMask = fullMask xor usedMask
      var subMask = allowedMask
      while true:
        let candidateValue = edgeValue + dpValues[baseOffset + (subMask or usedMask)]
        if candidateValue > dpValues[baseOffset + subMask]:
          dpValues[baseOffset + subMask] = candidateValue
        if subMask == 0:
          break
        subMask = (subMask - 1) and allowedMask

  let minimumBlockCost = totalUnpavedCost - dpValues[int(dpOffset[1])]
  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add($minimumBlockCost)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
