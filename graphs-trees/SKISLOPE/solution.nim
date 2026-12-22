{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const ratioScale = 10000'i64
const optimalSpeed = 60
const lowSpeedBase = 70
const optimalUnitEffort = 10
const unreachableCost = 1'i64 shl 60
const firstDigitValue = 48

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLen = inputData.len
  while scanPos < inputLen and ord(inputData[scanPos]) <= 32:
    inc(scanPos)
  var isNegative = false
  if scanPos < inputLen and inputData[scanPos] == '-':
    isNegative = true
    inc(scanPos)
  var parsedValue = 0
  while scanPos < inputLen:
    let digitVal = ord(inputData[scanPos]) - firstDigitValue
    if digitVal < 0 or digitVal > 9:
      break
    parsedValue = parsedValue * 10 + digitVal
    inc(scanPos)
  if isNegative:
    return -parsedValue
  return parsedValue

proc unitEffortForSpeed(maxSpeed: int): int =
  if maxSpeed >= optimalSpeed:
    return optimalUnitEffort
  return lowSpeedBase - maxSpeed

proc canReachWithinRatio(
  nodeCount: int,
  headOffset: seq[int],
  edgeTo: seq[int],
  edgeUnitEffort: seq[int],
  edgeLength: seq[int],
  topoOrder: seq[int],
  targetScaled: int64,
  distTable: var seq[int64]
): bool =
  for nodeIdx in 1..nodeCount:
    distTable[nodeIdx] = unreachableCost
  distTable[1] = 0'i64
  for orderIdx in 0..<nodeCount:
    let currNode = topoOrder[orderIdx]
    let currDist = distTable[currNode]
    if currDist == unreachableCost:
      continue
    if currNode == nodeCount:
      return currDist <= 0'i64
    let edgeStart = headOffset[currNode]
    let edgeEnd = headOffset[currNode + 1]
    for edgeIdx in edgeStart..<edgeEnd:
      let nextNode = edgeTo[edgeIdx]
      let edgeWeight = (int64(edgeUnitEffort[edgeIdx]) * ratioScale - targetScaled) * int64(edgeLength[edgeIdx])
      let candDist = currDist + edgeWeight
      if candDist < distTable[nextNode]:
        distTable[nextNode] = candDist
        if nextNode == nodeCount and candDist <= 0'i64:
          return true
  return distTable[nodeCount] <= 0'i64

proc buildTopoOrder(
  nodeCount: int,
  headOffset: seq[int],
  edgeTo: seq[int],
  inDegree: var seq[int],
  topoOrder: var seq[int]
) =
  for nodeIdx in 1..nodeCount:
    inDegree[nodeIdx] = 0
  let totalEdges = headOffset[nodeCount + 1]
  for edgeIdx in 0..<totalEdges:
    inc(inDegree[edgeTo[edgeIdx]])
  var writeIdx = 0
  for nodeIdx in 1..nodeCount:
    if inDegree[nodeIdx] == 0:
      topoOrder[writeIdx] = nodeIdx
      inc(writeIdx)
  var readIdx = 0
  while readIdx < writeIdx:
    let currNode = topoOrder[readIdx]
    inc(readIdx)
    let edgeStart = headOffset[currNode]
    let edgeEnd = headOffset[currNode + 1]
    for edgeIdx in edgeStart..<edgeEnd:
      let nextNode = edgeTo[edgeIdx]
      dec(inDegree[nextNode])
      if inDegree[nextNode] == 0:
        topoOrder[writeIdx] = nextNode
        inc(writeIdx)

proc appendFormattedRatio(outputBuffer: var string, scaledRatio: int64) =
  let wholePart = scaledRatio div ratioScale
  let fracPart = scaledRatio mod ratioScale
  outputBuffer.add($wholePart)
  outputBuffer.add('.')
  if fracPart < 1000'i64:
    outputBuffer.add('0')
  if fracPart < 100'i64:
    outputBuffer.add('0')
  if fracPart < 10'i64:
    outputBuffer.add('0')
  outputBuffer.add($fracPart)
  outputBuffer.add('\n')

proc solve() =
  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add(inputLine)
    inputData.add(' ')
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var rawFrom: seq[int] = @[]
  var rawTo: seq[int] = @[]
  var rawUnitEffort: seq[int] = @[]
  var rawLength: seq[int] = @[]
  var headOffset: seq[int] = @[]
  var writePos: seq[int] = @[]
  var edgeTo: seq[int] = @[]
  var edgeUnitEffort: seq[int] = @[]
  var edgeLength: seq[int] = @[]
  var inDegree: seq[int] = @[]
  var topoOrder: seq[int] = @[]
  var distTable: seq[int64] = @[]
  for caseIdx in 0..<caseCount:
    let nodeCount = nextInt(inputData, scanPos)
    let edgeCount = nextInt(inputData, scanPos)
    if rawFrom.len < edgeCount:
      rawFrom.setLen(edgeCount)
      rawTo.setLen(edgeCount)
      rawUnitEffort.setLen(edgeCount)
      rawLength.setLen(edgeCount)
      edgeTo.setLen(edgeCount)
      edgeUnitEffort.setLen(edgeCount)
      edgeLength.setLen(edgeCount)
    if headOffset.len < nodeCount + 2:
      headOffset.setLen(nodeCount + 2)
      writePos.setLen(nodeCount + 2)
      inDegree.setLen(nodeCount + 2)
      topoOrder.setLen(nodeCount + 2)
      distTable.setLen(nodeCount + 2)
    for nodeIdx in 0..nodeCount + 1:
      headOffset[nodeIdx] = 0
    var minUnitEffort = high(int)
    var maxUnitEffort = low(int)
    var isAscendingDag = true
    for edgeIdx in 0..<edgeCount:
      let topFlat = nextInt(inputData, scanPos)
      let bottomFlat = nextInt(inputData, scanPos)
      let maxSpeed = nextInt(inputData, scanPos)
      let slopeLength = nextInt(inputData, scanPos)
      let unitEffort = unitEffortForSpeed(maxSpeed)
      rawFrom[edgeIdx] = topFlat
      rawTo[edgeIdx] = bottomFlat
      rawUnitEffort[edgeIdx] = unitEffort
      rawLength[edgeIdx] = slopeLength
      if topFlat >= bottomFlat:
        isAscendingDag = false
      if unitEffort < minUnitEffort:
        minUnitEffort = unitEffort
      if unitEffort > maxUnitEffort:
        maxUnitEffort = unitEffort
      inc(headOffset[topFlat + 1])
    if edgeCount == 0 or nodeCount <= 1:
      appendFormattedRatio(outputBuffer, 0'i64)
      continue
    var runningOffset = 0
    for nodeIdx in 1..nodeCount + 1:
      runningOffset = runningOffset + headOffset[nodeIdx]
      headOffset[nodeIdx] = runningOffset
      writePos[nodeIdx] = runningOffset
    for nodeIdx in 1..nodeCount:
      writePos[nodeIdx] = headOffset[nodeIdx]
    for edgeIdx in 0..<edgeCount:
      let topFlat = rawFrom[edgeIdx]
      let destIdx = writePos[topFlat]
      edgeTo[destIdx] = rawTo[edgeIdx]
      edgeUnitEffort[destIdx] = rawUnitEffort[edgeIdx]
      edgeLength[destIdx] = rawLength[edgeIdx]
      inc(writePos[topFlat])
    var lowRatio = int64(minUnitEffort) * ratioScale
    var highRatio = int64(maxUnitEffort) * ratioScale
    if lowRatio < highRatio:
      if isAscendingDag:
        for nodeIdx in 1..nodeCount:
          topoOrder[nodeIdx - 1] = nodeIdx
      else:
        buildTopoOrder(nodeCount, headOffset, edgeTo, inDegree, topoOrder)
      while lowRatio < highRatio:
        let midRatio = (lowRatio + highRatio) div 2'i64
        if canReachWithinRatio(nodeCount, headOffset, edgeTo, edgeUnitEffort, edgeLength, topoOrder, midRatio, distTable):
          highRatio = midRatio
        else:
          lowRatio = midRatio + 1'i64
    appendFormattedRatio(outputBuffer, lowRatio)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

solve()
