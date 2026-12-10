{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const largeCost = 1 shl 30

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var chainBuffer = newSeq[int32](0)

proc solveCase(townCount: int, reachLimit: int, scanPosition: var int): int64 =
  var edgeHead = newSeq[int](townCount)
  for townIndex in 0 .. townCount - 1:
    edgeHead[townIndex] = -1
  var roadCount = townCount - 1
  if roadCount < 0:
    roadCount = 0
  var edgeTo = newSeq[int](2 * roadCount)
  var edgeNext = newSeq[int](2 * roadCount)
  for edgeIndex in 0 .. roadCount - 1:
    let firstTown = nextInt(inputData, scanPosition)
    let secondTown = nextInt(inputData, scanPosition)
    let forwardIndex = 2 * edgeIndex
    let backwardIndex = forwardIndex + 1
    edgeTo[forwardIndex] = secondTown
    edgeTo[backwardIndex] = firstTown
    edgeNext[forwardIndex] = edgeHead[firstTown]
    edgeNext[backwardIndex] = edgeHead[secondTown]
    edgeHead[firstTown] = forwardIndex
    edgeHead[secondTown] = backwardIndex

  var parentTown = newSeq[int](townCount)
  for townIndex in 0 .. townCount - 1:
    parentTown[townIndex] = -1
  var breadthOrder = newSeq[int](townCount)
  breadthOrder[0] = 0
  var queueTail = 1
  parentTown[0] = 0
  var queueHead = 0
  while queueHead < queueTail:
    let currentTown = breadthOrder[queueHead]
    queueHead += 1
    var edgeIndex = edgeHead[currentTown]
    while edgeIndex >= 0:
      let neighborTown = edgeTo[edgeIndex]
      if parentTown[neighborTown] < 0:
        parentTown[neighborTown] = currentTown
        breadthOrder[queueTail] = neighborTown
        queueTail += 1
      edgeIndex = edgeNext[edgeIndex]

  var subtreeSize = newSeq[int](townCount)
  var distanceSum = newSeq[int](townCount)
  var chainHeight = newSeq[int](townCount)
  var orderIndex = townCount - 1
  while orderIndex >= 0:
    let currentTown = breadthOrder[orderIndex]
    subtreeSize[currentTown] = 1
    distanceSum[currentTown] = 0
    var tallestChild = 0
    var edgeIndex = edgeHead[currentTown]
    while edgeIndex >= 0:
      let childTown = edgeTo[edgeIndex]
      if parentTown[childTown] == currentTown:
        subtreeSize[currentTown] = subtreeSize[currentTown] + subtreeSize[childTown]
        distanceSum[currentTown] = distanceSum[currentTown] + distanceSum[childTown] + subtreeSize[childTown]
        if chainHeight[childTown] > tallestChild:
          tallestChild = chainHeight[childTown]
      edgeIndex = edgeNext[edgeIndex]
    if tallestChild + 1 > reachLimit + 1:
      chainHeight[currentTown] = reachLimit + 1
    else:
      chainHeight[currentTown] = tallestChild + 1
    orderIndex -= 1

  var totalDistance = newSeq[int](townCount)
  totalDistance[0] = distanceSum[0]
  for forwardIndex in 0 .. townCount - 1:
    let currentTown = breadthOrder[forwardIndex]
    var edgeIndex = edgeHead[currentTown]
    while edgeIndex >= 0:
      let childTown = edgeTo[edgeIndex]
      if parentTown[childTown] == currentTown:
        totalDistance[childTown] = totalDistance[currentTown] + townCount - 2 * subtreeSize[childTown]
      edgeIndex = edgeNext[edgeIndex]

  let chainWidth = reachLimit + 1
  let neededCells = townCount * chainWidth
  if chainBuffer.len < neededCells:
    chainBuffer.setLen(neededCells)

  orderIndex = townCount - 1
  while orderIndex >= 0:
    let currentTown = breadthOrder[orderIndex]
    var reachableLength = chainHeight[currentTown]
    if reachableLength > reachLimit:
      reachableLength = reachLimit
    chainBuffer[currentTown * chainWidth + 1] = int32(distanceSum[currentTown])
    var childCount = 0
    var onlyChild = -1
    var edgeIndex = edgeHead[currentTown]
    while edgeIndex >= 0:
      let childTown = edgeTo[edgeIndex]
      if parentTown[childTown] == currentTown:
        childCount += 1
        onlyChild = childTown
        if childCount > 1:
          break
      edgeIndex = edgeNext[edgeIndex]
    if childCount == 1:
      let childDistance = int32(distanceSum[onlyChild] + subtreeSize[onlyChild])
      let baseValue = int32(distanceSum[currentTown]) - childDistance
      for chainLength in 2 .. reachableLength:
        chainBuffer[currentTown * chainWidth + chainLength] = baseValue + chainBuffer[onlyChild * chainWidth + chainLength - 1]
    elif childCount > 1:
      for chainLength in 2 .. reachableLength:
        var bestBranch = int32(largeCost)
        var childEdge = edgeHead[currentTown]
        while childEdge >= 0:
          let childTown = edgeTo[childEdge]
          if parentTown[childTown] == currentTown and chainHeight[childTown] >= chainLength - 1:
            let candidate = chainBuffer[childTown * chainWidth + chainLength - 1] - int32(distanceSum[childTown] + subtreeSize[childTown])
            if candidate < bestBranch:
              bestBranch = candidate
          childEdge = edgeNext[childEdge]
        chainBuffer[currentTown * chainWidth + chainLength] = int32(distanceSum[currentTown]) + bestBranch
    orderIndex -= 1

  var armBest = newSeq[int32](chainWidth)
  var bestCost = int64(largeCost)
  for apexTown in 0 .. townCount - 1:
    var childCount = 0
    var onlyChild = -1
    var edgeIndex = edgeHead[apexTown]
    while edgeIndex >= 0:
      let childTown = edgeTo[edgeIndex]
      if parentTown[childTown] == apexTown:
        childCount += 1
        onlyChild = childTown
        if childCount > 1:
          break
      edgeIndex = edgeNext[edgeIndex]
    if childCount == 0:
      let candidateCost = int64(totalDistance[apexTown])
      if candidateCost < bestCost:
        bestCost = candidateCost
    elif childCount == 1:
      var childReach = chainHeight[onlyChild]
      if childReach > reachLimit:
        childReach = reachLimit
      let childDistance = int32(distanceSum[onlyChild] + subtreeSize[onlyChild])
      let bestGain = childDistance - chainBuffer[onlyChild * chainWidth + childReach]
      let candidateCost = int64(totalDistance[apexTown] - int(bestGain))
      if candidateCost < bestCost:
        bestCost = candidateCost
    else:
      for budget in 0 .. reachLimit:
        armBest[budget] = 0
      var bestPair = int32(0)
      edgeIndex = edgeHead[apexTown]
      while edgeIndex >= 0:
        let childTown = edgeTo[edgeIndex]
        if parentTown[childTown] == apexTown:
          let childDistance = int32(distanceSum[childTown] + subtreeSize[childTown])
          var childReach = chainHeight[childTown]
          if childReach > reachLimit:
            childReach = reachLimit
          for armLength in 1 .. childReach:
            let gain = childDistance - chainBuffer[childTown * chainWidth + armLength]
            let candidate = gain + armBest[reachLimit - armLength]
            if candidate > bestPair:
              bestPair = candidate
          var budget = 1
          while budget <= childReach:
            let gain = childDistance - chainBuffer[childTown * chainWidth + budget]
            if gain > armBest[budget]:
              armBest[budget] = gain
            budget += 1
          let constantGain = childDistance - chainBuffer[childTown * chainWidth + childReach]
          while budget <= reachLimit:
            if constantGain > armBest[budget]:
              armBest[budget] = constantGain
              budget += 1
            else:
              break
        edgeIndex = edgeNext[edgeIndex]
      let candidateCost = int64(totalDistance[apexTown] - int(bestPair))
      if candidateCost < bestCost:
        bestCost = candidateCost

  return bestCost

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let townCount = nextInt(inputData, scanPos)
  let reachLimit = nextInt(inputData, scanPos)
  appendOutput($solveCase(townCount, reachLimit, scanPos))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
