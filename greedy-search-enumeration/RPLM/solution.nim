{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const infiniteCost = high(int64) div 4

type
  Tunnel = object
    destination: int
    openingTime: int
    collapseTime: int
    tunnelLength: int
    travelTime: int

proc readStreamBytes(): string =
  var resultText = ""
  var chunk = newString(1 shl 16)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLength = resultText.len
    resultText.setLen(oldLength + got)
    copyMem(addr resultText[oldLength], addr chunk[0], got)
  return resultText

var inputData = readStreamBytes()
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

var heapPrimary = newSeq[int64]()
var heapSecondary = newSeq[int64]()
var heapRoom = newSeq[int]()
var heapUsed = newSeq[int]()

proc swapHeapEntries(firstIndex: int, secondIndex: int) =
  swap heapPrimary[firstIndex], heapPrimary[secondIndex]
  swap heapSecondary[firstIndex], heapSecondary[secondIndex]
  swap heapRoom[firstIndex], heapRoom[secondIndex]
  swap heapUsed[firstIndex], heapUsed[secondIndex]

proc precedes(firstIndex: int, secondIndex: int): bool =
  if heapPrimary[firstIndex] != heapPrimary[secondIndex]:
    return heapPrimary[firstIndex] < heapPrimary[secondIndex]
  return heapSecondary[firstIndex] < heapSecondary[secondIndex]

proc heapPush(primaryValue: int64, secondaryValue: int64, roomIndex: int, hammerCount: int) =
  heapPrimary.add primaryValue
  heapSecondary.add secondaryValue
  heapRoom.add roomIndex
  heapUsed.add hammerCount
  var childIndex = heapPrimary.len - 1
  while childIndex > 0:
    let parentIndex = (childIndex - 1) div 2
    if precedes(childIndex, parentIndex):
      swapHeapEntries(childIndex, parentIndex)
      childIndex = parentIndex
    else:
      break

proc heapPop(primaryResult: var int64, secondaryResult: var int64, roomResult: var int, usedResult: var int) =
  primaryResult = heapPrimary[0]
  secondaryResult = heapSecondary[0]
  roomResult = heapRoom[0]
  usedResult = heapUsed[0]
  let finalIndex = heapPrimary.len - 1
  if finalIndex > 0:
    swapHeapEntries(0, finalIndex)
  heapPrimary.setLen finalIndex
  heapSecondary.setLen finalIndex
  heapRoom.setLen finalIndex
  heapUsed.setLen finalIndex
  var parentIndex = 0
  while true:
    let leftChild = parentIndex * 2 + 1
    if leftChild >= heapPrimary.len:
      break
    let rightChild = leftChild + 1
    var smallerChild = leftChild
    if rightChild < heapPrimary.len and precedes(rightChild, leftChild):
      smallerChild = rightChild
    if precedes(smallerChild, parentIndex):
      swapHeapEntries(parentIndex, smallerChild)
      parentIndex = smallerChild
    else:
      break

proc clearHeap() =
  heapPrimary.setLen 0
  heapSecondary.setLen 0
  heapRoom.setLen 0
  heapUsed.setLen 0

let caseTotal = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseTotal - 1:
  let roomCount = nextInt(inputData, scanPos)
  let tunnelCount = nextInt(inputData, scanPos)
  let hammerSupply = nextInt(inputData, scanPos)
  var adjacency = newSeq[seq[Tunnel]](roomCount)
  for tunnelIndex in 0 .. tunnelCount - 1:
    let originRoom = nextInt(inputData, scanPos)
    let targetRoom = nextInt(inputData, scanPos)
    let openingTime = nextInt(inputData, scanPos)
    let collapseTime = nextInt(inputData, scanPos)
    let tunnelLength = nextInt(inputData, scanPos)
    let travelTime = nextInt(inputData, scanPos)
    adjacency[originRoom].add Tunnel(destination: targetRoom, openingTime: openingTime, collapseTime: collapseTime, tunnelLength: tunnelLength, travelTime: travelTime)
    adjacency[targetRoom].add Tunnel(destination: originRoom, openingTime: openingTime, collapseTime: collapseTime, tunnelLength: tunnelLength, travelTime: travelTime)
  let stateWidth = hammerSupply + 1
  let stateTotal = roomCount * stateWidth
  var bestTimes = newSeq[int64](stateTotal)
  for stateIndex in 0 .. stateTotal - 1:
    bestTimes[stateIndex] = infiniteCost
  bestTimes[0] = 0
  clearHeap()
  heapPush(0, 0, 0, 0)
  var foundTime = int64(-1)
  while heapPrimary.len > 0:
    var currentTime: int64 = 0
    var unusedSecondary: int64 = 0
    var currentRoom = 0
    var currentUsed = 0
    heapPop(currentTime, unusedSecondary, currentRoom, currentUsed)
    let currentState = currentRoom * stateWidth + currentUsed
    if currentTime != bestTimes[currentState]:
      continue
    if currentRoom == roomCount - 1:
      foundTime = currentTime
      break
    for tunnelPosition in 0 .. adjacency[currentRoom].len - 1:
      let tunnel = adjacency[currentRoom][tunnelPosition]
      if currentTime < int64(tunnel.openingTime):
        let waitingArrival = int64(tunnel.openingTime) + int64(tunnel.travelTime)
        let waitingNeed = if waitingArrival > int64(tunnel.collapseTime): 1 else: 0
        let waitingUsed = currentUsed + waitingNeed
        if waitingUsed <= hammerSupply:
          let waitingState = tunnel.destination * stateWidth + waitingUsed
          if waitingArrival < bestTimes[waitingState]:
            bestTimes[waitingState] = waitingArrival
            heapPush(waitingArrival, 0, tunnel.destination, waitingUsed)
        let directArrival = currentTime + int64(tunnel.travelTime)
        let directNeed = if directArrival > int64(tunnel.collapseTime): 2 else: 1
        let directUsed = currentUsed + directNeed
        if directUsed <= hammerSupply:
          let directState = tunnel.destination * stateWidth + directUsed
          if directArrival < bestTimes[directState]:
            bestTimes[directState] = directArrival
            heapPush(directArrival, 0, tunnel.destination, directUsed)
      elif currentTime <= int64(tunnel.collapseTime):
        let directArrival = currentTime + int64(tunnel.travelTime)
        let directNeed = if directArrival > int64(tunnel.collapseTime): 1 else: 0
        let directUsed = currentUsed + directNeed
        if directUsed <= hammerSupply:
          let directState = tunnel.destination * stateWidth + directUsed
          if directArrival < bestTimes[directState]:
            bestTimes[directState] = directArrival
            heapPush(directArrival, 0, tunnel.destination, directUsed)
      else:
        let directArrival = currentTime + int64(tunnel.travelTime)
        let directUsed = currentUsed + 1
        if directUsed <= hammerSupply:
          let directState = tunnel.destination * stateWidth + directUsed
          if directArrival < bestTimes[directState]:
            bestTimes[directState] = directArrival
            heapPush(directArrival, 0, tunnel.destination, directUsed)

  var foundDistance = int64(-1)
  if foundTime >= 0:
    var settledTime = newSeq[int64](stateTotal)
    for stateIndex in 0 .. stateTotal - 1:
      settledTime[stateIndex] = infiniteCost
    clearHeap()
    heapPush(0, 0, 0, 0)
    while heapPrimary.len > 0:
      var currentDistance: int64 = 0
      var currentTime: int64 = 0
      var currentRoom = 0
      var currentUsed = 0
      heapPop(currentDistance, currentTime, currentRoom, currentUsed)
      let currentState = currentRoom * stateWidth + currentUsed
      if currentTime >= settledTime[currentState]:
        continue
      settledTime[currentState] = currentTime
      if currentRoom == roomCount - 1:
        foundDistance = currentDistance
        break
      for tunnelPosition in 0 .. adjacency[currentRoom].len - 1:
        let tunnel = adjacency[currentRoom][tunnelPosition]
        let nextDistance = currentDistance + int64(tunnel.tunnelLength)
        if currentTime < int64(tunnel.openingTime):
          let waitingArrival = int64(tunnel.openingTime) + int64(tunnel.travelTime)
          let waitingNeed = if waitingArrival > int64(tunnel.collapseTime): 1 else: 0
          let waitingUsed = currentUsed + waitingNeed
          if waitingUsed <= hammerSupply and waitingArrival <= foundTime:
            let waitingState = tunnel.destination * stateWidth + waitingUsed
            if waitingArrival < settledTime[waitingState]:
              heapPush(nextDistance, waitingArrival, tunnel.destination, waitingUsed)
          let directArrival = currentTime + int64(tunnel.travelTime)
          let directNeed = if directArrival > int64(tunnel.collapseTime): 2 else: 1
          let directUsed = currentUsed + directNeed
          if directUsed <= hammerSupply and directArrival <= foundTime:
            let directState = tunnel.destination * stateWidth + directUsed
            if directArrival < settledTime[directState]:
              heapPush(nextDistance, directArrival, tunnel.destination, directUsed)
        elif currentTime <= int64(tunnel.collapseTime):
          let directArrival = currentTime + int64(tunnel.travelTime)
          let directNeed = if directArrival > int64(tunnel.collapseTime): 1 else: 0
          let directUsed = currentUsed + directNeed
          if directUsed <= hammerSupply and directArrival <= foundTime:
            let directState = tunnel.destination * stateWidth + directUsed
            if directArrival < settledTime[directState]:
              heapPush(nextDistance, directArrival, tunnel.destination, directUsed)
        else:
          let directArrival = currentTime + int64(tunnel.travelTime)
          let directUsed = currentUsed + 1
          if directUsed <= hammerSupply and directArrival <= foundTime:
            let directState = tunnel.destination * stateWidth + directUsed
            if directArrival < settledTime[directState]:
              heapPush(nextDistance, directArrival, tunnel.destination, directUsed)

  appendOutput("Scenario #" & $(caseIndex + 1) & ": ")
  if foundTime < 0:
    appendOutput("-1")
  else:
    appendOutput($foundTime & " " & $foundDistance)
  appendOutput("\n")
stdout.write outputBuffer
outputBuffer.setLen 0
