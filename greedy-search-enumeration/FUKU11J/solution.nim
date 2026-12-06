{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const maskCount = 1 shl 10
const targetMask = 63
const reachInfinity = 1 shl 28

type EdgeList = object
  startIndex: seq[int32]
  packedEdge: seq[int32]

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

proc buildEdges(townCount: int, roads: seq[tuple[first: int, second: int, cost: int]], altitudes: seq[int], wantGo: bool, sameLevel: bool): EdgeList =
  result.startIndex = newSeq[int32](townCount + 1)
  var counts = newSeq[int32](townCount)
  for road in roads:
    let sourceTown = if wantGo: road.first else: road.second
    let usable = if wantGo: altitudes[road.first] <= altitudes[road.second] else: altitudes[road.first] >= altitudes[road.second]
    if usable and ((altitudes[road.first] == altitudes[road.second]) == sameLevel):
      counts[sourceTown] += 1
  var running = 0'i32
  for townIndex in 0 .. townCount - 1:
    result.startIndex[townIndex] = running
    running += counts[townIndex]
  result.startIndex[townCount] = running
  result.packedEdge = newSeq[int32](running)
  var fillIndex = newSeq[int32](townCount)
  for road in roads:
    let sourceTown = if wantGo: road.first else: road.second
    let targetTown = if wantGo: road.second else: road.first
    let usable = if wantGo: altitudes[road.first] <= altitudes[road.second] else: altitudes[road.first] >= altitudes[road.second]
    if usable and ((altitudes[road.first] == altitudes[road.second]) == sameLevel):
      result.packedEdge[result.startIndex[sourceTown] + fillIndex[sourceTown]] = int32(targetTown) or (int32(road.cost) shl 6)
      fillIndex[sourceTown] += 1

proc reachesDestination(townCount, destinationTown: int, sameEdges, upEdges: EdgeList): bool =
  var visited = newSeq[bool](townCount)
  var stack = newSeq[int]()
  stack.add 0
  visited[0] = true
  while stack.len > 0:
    let townIndex = stack[stack.len - 1]
    stack.setLen stack.len - 1
    if townIndex == destinationTown:
      return true
    for list in [sameEdges, upEdges]:
      var edgeIndex = int(list.startIndex[townIndex])
      let edgeEnd = int(list.startIndex[townIndex + 1])
      while edgeIndex < edgeEnd:
        let nextTown = int(list.packedEdge[edgeIndex] and targetMask)
        edgeIndex += 1
        if not visited[nextTown]:
          visited[nextTown] = true
          stack.add nextTown
  return false

var distances: seq[int32]
var pairBest: seq[int32]
var distanceGeneration: int32
var generationPrefix: int32
var pairFirst: seq[int16]
var pairSecond: seq[int16]
var pairBase: seq[int32]
var heapKeys = newSeq[int64]()
var goFeeBound: seq[int32]
var returnFeeBound: seq[int32]
var minFeeAbove: seq[int32]
var goToDestination: seq[int32]
var returnToDestination: seq[int32]
var lowerBound: seq[int32]

proc heapPush(key: int64) =
  heapKeys.add key
  var childIndex = heapKeys.len - 1
  while childIndex > 0:
    let parentIndex = (childIndex - 1) shr 1
    if heapKeys[parentIndex] <= heapKeys[childIndex]:
      break
    swap heapKeys[parentIndex], heapKeys[childIndex]
    childIndex = parentIndex

proc heapPop(): int64 =
  result = heapKeys[0]
  let lastIndex = heapKeys.len - 1
  heapKeys[0] = heapKeys[lastIndex]
  heapKeys.setLen lastIndex
  var parentIndex = 0
  while true:
    let leftIndex = parentIndex * 2 + 1
    if leftIndex >= heapKeys.len:
      break
    let rightIndex = leftIndex + 1
    var smallerIndex = leftIndex
    if rightIndex < heapKeys.len and heapKeys[rightIndex] < heapKeys[leftIndex]:
      smallerIndex = rightIndex
    if heapKeys[parentIndex] <= heapKeys[smallerIndex]:
      break
    swap heapKeys[parentIndex], heapKeys[smallerIndex]
    parentIndex = smallerIndex

proc relaxState(stateIndex: int32, candidateCost: int32) =
  let pairIndex = int(stateIndex) shr 10
  if lowerBound[pairIndex] >= reachInfinity:
    return
  let stored = distances[stateIndex]
  if (stored shr 24) != distanceGeneration or candidateCost + 1 < (stored and 0xFFFFFF):
    distances[stateIndex] = generationPrefix or (candidateCost + 1)
    heapPush((int64(candidateCost + lowerBound[pairIndex]) shl 32) or int64(stateIndex))

proc solveDataset(townCount: int, visaFees: seq[int], altitudes: seq[int], roads: seq[tuple[first: int, second: int, cost: int]]): int32 =
  let destinationTown = townCount - 1
  let goSame = buildEdges(townCount, roads, altitudes, true, true)
  let goUp = buildEdges(townCount, roads, altitudes, true, false)
  let returnSame = buildEdges(townCount, roads, altitudes, false, true)
  let returnUp = buildEdges(townCount, roads, altitudes, false, false)
  if not reachesDestination(townCount, destinationTown, goSame, goUp) or not reachesDestination(townCount, destinationTown, returnSame, returnUp):
    return -1
  var levelOf = newSeq[int32](townCount)
  var townBits = newSeq[int32](townCount)
  var levelCount = 0
  for altitudeValue in 0 .. 1000:
    var memberCount = 0
    for townIndex in 0 .. townCount - 1:
      if altitudes[townIndex] == altitudeValue:
        levelOf[townIndex] = int32(levelCount)
        townBits[townIndex] = int32(1 shl memberCount)
        memberCount += 1
    if memberCount > 0:
      levelCount += 1
  for pairIndex in 0 .. townCount * townCount - 1:
    pairFirst[pairIndex] = int16(pairIndex div townCount)
    pairSecond[pairIndex] = int16(pairIndex mod townCount)
  var goMatrix = newSeq[int32](townCount * townCount)
  var returnMatrix = newSeq[int32](townCount * townCount)
  for cellIndex in 0 .. townCount * townCount - 1:
    goMatrix[cellIndex] = reachInfinity
    returnMatrix[cellIndex] = reachInfinity
  for townIndex in 0 .. townCount - 1:
    goMatrix[townIndex * townCount + townIndex] = 0
    returnMatrix[townIndex * townCount + townIndex] = 0
  for road in roads:
    if altitudes[road.first] <= altitudes[road.second]:
      let cellIndex = road.first * townCount + road.second
      if int32(road.cost) < goMatrix[cellIndex]:
        goMatrix[cellIndex] = int32(road.cost)
    if altitudes[road.first] >= altitudes[road.second]:
      let cellIndex = road.second * townCount + road.first
      if int32(road.cost) < returnMatrix[cellIndex]:
        returnMatrix[cellIndex] = int32(road.cost)
  for middleTown in 0 .. townCount - 1:
    for startTown in 0 .. townCount - 1:
      let firstPart = goMatrix[startTown * townCount + middleTown]
      if firstPart >= reachInfinity:
        continue
      for endTown in 0 .. townCount - 1:
        let secondPart = goMatrix[middleTown * townCount + endTown]
        if secondPart < reachInfinity and firstPart + secondPart < goMatrix[startTown * townCount + endTown]:
          goMatrix[startTown * townCount + endTown] = firstPart + secondPart
  for middleTown in 0 .. townCount - 1:
    for startTown in 0 .. townCount - 1:
      let firstPart = returnMatrix[startTown * townCount + middleTown]
      if firstPart >= reachInfinity:
        continue
      for endTown in 0 .. townCount - 1:
        let secondPart = returnMatrix[middleTown * townCount + endTown]
        if secondPart < reachInfinity and firstPart + secondPart < returnMatrix[startTown * townCount + endTown]:
          returnMatrix[startTown * townCount + endTown] = firstPart + secondPart
  for townIndex in 0 .. townCount - 1:
    goToDestination[townIndex] = goMatrix[townIndex * townCount + destinationTown]
    returnToDestination[townIndex] = returnMatrix[townIndex * townCount + destinationTown]
  for townIndex in 0 .. townCount - 1:
    goFeeBound[townIndex] = reachInfinity
    returnFeeBound[townIndex] = reachInfinity
  goFeeBound[destinationTown] = 0
  returnFeeBound[destinationTown] = 0
  for _ in 0 .. townCount - 1:
    for road in roads:
      if altitudes[road.first] <= altitudes[road.second]:
        var edgeFee = 0'i32
        if levelOf[road.second] > levelOf[road.first]:
          edgeFee = int32(visaFees[road.second])
        if goFeeBound[road.second] < reachInfinity:
          let candidate = edgeFee + goFeeBound[road.second]
          if candidate < goFeeBound[road.first]:
            goFeeBound[road.first] = candidate
      if altitudes[road.first] >= altitudes[road.second]:
        var edgeFee = 0'i32
        if levelOf[road.first] > levelOf[road.second]:
          edgeFee = int32(visaFees[road.first])
        if returnFeeBound[road.first] < reachInfinity:
          let candidate = edgeFee + returnFeeBound[road.first]
          if candidate < returnFeeBound[road.second]:
            returnFeeBound[road.second] = candidate
  for levelIndex in 0 .. levelCount - 1:
    minFeeAbove[levelIndex] = reachInfinity
  for townIndex in 0 .. townCount - 1:
    let levelIndex = int(levelOf[townIndex])
    var townBound = goFeeBound[townIndex]
    if returnFeeBound[townIndex] < townBound:
      townBound = returnFeeBound[townIndex]
    if townBound < minFeeAbove[levelIndex]:
      minFeeAbove[levelIndex] = townBound
  for pairIndex in 0 .. townCount * townCount - 1:
    let first = int(pairFirst[pairIndex])
    let second = int(pairSecond[pairIndex])
    let firstLevel = int(levelOf[first])
    let secondLevel = int(levelOf[second])
    let higherLevel = if firstLevel > secondLevel: firstLevel else: secondLevel
    lowerBound[pairIndex] = goToDestination[first] + returnToDestination[second] + minFeeAbove[higherLevel]
  distanceGeneration += 1
  if distanceGeneration >= 127:
    zeroMem(addr distances[0], 50 * 50 * maskCount * 4)
    distanceGeneration = 1
  generationPrefix = distanceGeneration shl 24
  for pairIndex in 0 .. townCount * townCount - 1:
    pairBest[pairIndex] = reachInfinity
  if lowerBound[0] >= reachInfinity:
    return -1
  heapKeys.setLen 0
  distances[0] = generationPrefix or 1
  heapPush((int64(lowerBound[0]) shl 32) or 0'i64)
  while heapKeys.len > 0:
    let packedKey = heapPop()
    let stateIndex = int(packedKey and 0xFFFFFFFF'i64)
    let paidMask = stateIndex and (maskCount - 1)
    let pairIndex = stateIndex shr 10
    let currentCost = int32(packedKey shr 32) - lowerBound[pairIndex]
    let currentStored = distances[stateIndex]
    if (currentStored shr 24) != distanceGeneration or (currentStored and 0xFFFFFF) != currentCost + 1:
      continue
    let firstTown = int(pairFirst[pairIndex])
    let secondTown = int(pairSecond[pairIndex])
    if firstTown == destinationTown and secondTown == destinationTown:
      return currentCost
    let sameLevel = levelOf[firstTown] == levelOf[secondTown]
    var expandUp = sameLevel
    if currentCost < pairBest[pairIndex]:
      pairBest[pairIndex] = currentCost
      expandUp = true
    if levelOf[firstTown] < levelOf[secondTown]:
      var edgeIndex = int(goSame.startIndex[firstTown])
      let edgeEnd = int(goSame.startIndex[firstTown + 1])
      while edgeIndex < edgeEnd:
        let packedEdgeValue = goSame.packedEdge[edgeIndex]
        edgeIndex += 1
        let nextTown = int(packedEdgeValue and targetMask)
        let townFee = int32(visaFees[nextTown])
        var addedCost = int32(packedEdgeValue shr 6)
        if (paidMask and townBits[nextTown]) != 0:
          addedCost -= townFee
        let nextMask = paidMask or townBits[nextTown]
        let nextCost = currentCost + addedCost + townFee
        let nextIndex = int(pairBase[nextTown * townCount + secondTown]) + nextMask
        relaxState(int32(nextIndex), nextCost)
      if expandUp:
        edgeIndex = int(goUp.startIndex[firstTown])
        let upEnd = int(goUp.startIndex[firstTown + 1])
        while edgeIndex < upEnd:
          let packedEdgeValue = goUp.packedEdge[edgeIndex]
          edgeIndex += 1
          let nextTown = int(packedEdgeValue and targetMask)
          let townFee = int32(visaFees[nextTown])
          var addedCost = int32(packedEdgeValue shr 6) + townFee
          var nextMask = 0
          if levelOf[nextTown] >= levelOf[secondTown]:
            nextMask = townBits[secondTown]
            if levelOf[nextTown] == levelOf[secondTown]:
              nextMask = nextMask or townBits[nextTown]
            if nextTown == secondTown:
              addedCost -= townFee
          else:
            nextMask = townBits[nextTown]
          let nextCost = currentCost + addedCost
          let nextIndex = int(pairBase[nextTown * townCount + secondTown]) + nextMask
          relaxState(int32(nextIndex), nextCost)
    else:
      var edgeIndex = int(returnSame.startIndex[secondTown])
      let edgeEnd = int(returnSame.startIndex[secondTown + 1])
      while edgeIndex < edgeEnd:
        let packedEdgeValue = returnSame.packedEdge[edgeIndex]
        edgeIndex += 1
        let nextTown = int(packedEdgeValue and targetMask)
        let townFee = int32(visaFees[nextTown])
        var addedCost = int32(packedEdgeValue shr 6) + townFee
        if (paidMask and townBits[nextTown]) != 0:
          addedCost -= townFee
        let nextMask = paidMask or townBits[nextTown]
        let nextCost = currentCost + addedCost
        let nextIndex = int(pairBase[firstTown * townCount + nextTown]) + nextMask
        relaxState(int32(nextIndex), nextCost)
      if expandUp:
        edgeIndex = int(returnUp.startIndex[secondTown])
        let upEnd = int(returnUp.startIndex[secondTown + 1])
        while edgeIndex < upEnd:
          let packedEdgeValue = returnUp.packedEdge[edgeIndex]
          edgeIndex += 1
          let nextTown = int(packedEdgeValue and targetMask)
          let townFee = int32(visaFees[nextTown])
          var addedCost = int32(packedEdgeValue shr 6) + townFee
          var nextMask = if sameLevel: paidMask else: 0
          if levelOf[nextTown] >= levelOf[firstTown]:
            nextMask = nextMask or townBits[firstTown]
            if levelOf[nextTown] == levelOf[firstTown]:
              nextMask = nextMask or townBits[nextTown]
            if nextTown == firstTown:
              addedCost -= townFee
          else:
            nextMask = nextMask or townBits[nextTown]
          let nextCost = currentCost + addedCost
          let nextIndex = int(pairBase[firstTown * townCount + nextTown]) + nextMask
          relaxState(int32(nextIndex), nextCost)
  return -1

distances = newSeq[int32](50 * 50 * maskCount)
lowerBound = newSeq[int32](50 * 50)
goFeeBound = newSeq[int32](50)
returnFeeBound = newSeq[int32](50)
minFeeAbove = newSeq[int32](50)
goToDestination = newSeq[int32](50)
returnToDestination = newSeq[int32](50)
pairBest = newSeq[int32](50 * 50)
pairFirst = newSeq[int16](50 * 50)
pairSecond = newSeq[int16](50 * 50)
pairBase = newSeq[int32](50 * 50)
for pairIndex in 0 .. 50 * 50 - 1:
  pairBase[pairIndex] = int32(pairIndex * maskCount)

while true:
  let townCount = nextInt(inputData, scanPos)
  let roadCount = nextInt(inputData, scanPos)
  if townCount == 0 and roadCount == 0:
    break
  var visaFees = newSeq[int](townCount)
  var altitudes = newSeq[int](townCount)
  altitudes[0] = 0
  altitudes[townCount - 1] = 1000
  for townIndex in 1 .. townCount - 2:
    visaFees[townIndex] = nextInt(inputData, scanPos)
    altitudes[townIndex] = nextInt(inputData, scanPos)
  var roads = newSeq[tuple[first: int, second: int, cost: int]]()
  for roadIndex in 0 .. roadCount - 1:
    let startingTown = nextInt(inputData, scanPos) - 1
    let endingTown = nextInt(inputData, scanPos) - 1
    let travelCost = nextInt(inputData, scanPos)
    roads.add (startingTown, endingTown, travelCost)
  let bestCost = solveDataset(townCount, visaFees, altitudes, roads)
  appendOutput($bestCost)
  appendOutput("\n")
stdout.write outputBuffer
outputBuffer.setLen 0
