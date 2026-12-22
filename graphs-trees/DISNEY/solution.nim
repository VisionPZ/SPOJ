{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  maxLocations = 50
  maxAttractions = 8
  maxStateCount = 6561
  maxMaskCount = 1 shl maxAttractions
  infTime = 1000000000'i32

proc nextInt(text: string, scanPos: var int): int =
  let totalLen = text.len
  while scanPos < totalLen and (text[scanPos] < '0' or text[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < totalLen:
    let digitCode = int(text[scanPos]) - firstDigitCode
    if digitCode < 0 or digitCode > 9:
      break
    parsedValue = parsedValue * 10 + digitCode
    inc scanPos
  result = parsedValue

var inputData = ""
var lineBuf = ""
while readLine(stdin, lineBuf):
  inputData.add lineBuf
  inputData.add '\n'

var scanPos = 0
var outputBuffer = newStringOfCap(flushBlockBytes)

var powThree: array[maxAttractions + 1, int]
powThree[0] = 1
for idx in 1 .. maxAttractions:
  powThree[idx] = powThree[idx - 1] * 3

var baseThreeFromBit: array[maxMaskCount, int]
for mask in 1 ..< maxMaskCount:
  var encoded = 0
  for idx in 0 ..< maxAttractions:
    if (mask and (1 shl idx)) != 0:
      encoded += powThree[idx]
  baseThreeFromBit[mask] = encoded

var doneMaskTable: array[maxStateCount, int]
var heldMaskTable: array[maxStateCount, int]
for state in 0 ..< maxStateCount:
  var remState = state
  var doneMask = 0
  var heldMask = 0
  for idx in 0 ..< maxAttractions:
    let digit = remState mod 3
    remState = remState div 3
    if digit == 1:
      heldMask = heldMask or (1 shl idx)
    elif digit == 2:
      doneMask = doneMask or (1 shl idx)
  doneMaskTable[state] = doneMask
  heldMaskTable[state] = heldMask

var rawDist: array[maxLocations * maxLocations, int32]
var distTable: array[maxLocations * maxLocations, int32]
var rawPassMask: array[maxLocations, int]
var hasAttr: array[maxLocations, bool]
var nodeMap: array[maxLocations, int]
var keptOrig: array[maxLocations, int]
var passMask: array[maxLocations, int]
var pickupNodes: array[maxLocations, int]
var rawAttrNode: array[maxAttractions, int]
var attrNode: array[maxAttractions, int]
var attrSlowWait: array[maxAttractions, int32]
var attrFastWait: array[maxAttractions, int32]
var fromNodes: array[maxLocations, int]
var fromCosts: array[maxLocations, int32]
var dpTable = newSeq[int32](maxStateCount * maxLocations)

let caseCount = nextInt(inputData, scanPos)
for caseNumber in 1 .. caseCount:
  let locationCount = nextInt(inputData, scanPos)
  let roadCount = nextInt(inputData, scanPos)
  let attractionCount = nextInt(inputData, scanPos)

  for row in 0 ..< locationCount:
    let rowBase = row * maxLocations
    for col in 0 ..< locationCount:
      rawDist[rowBase + col] = if row == col: 0'i32 else: infTime
    rawPassMask[row] = 0
    hasAttr[row] = false

  for edgeIdx in 0 ..< roadCount:
    let firstNode = nextInt(inputData, scanPos) - 1
    let secondNode = nextInt(inputData, scanPos) - 1
    let travelTime = int32(nextInt(inputData, scanPos))
    let forwardIdx = firstNode * maxLocations + secondNode
    let reverseIdx = secondNode * maxLocations + firstNode
    if travelTime < rawDist[forwardIdx]:
      rawDist[forwardIdx] = travelTime
      rawDist[reverseIdx] = travelTime

  for attrIdx in 0 ..< attractionCount:
    let place = nextInt(inputData, scanPos) - 1
    let slowWait = int32(nextInt(inputData, scanPos))
    let fastWait = int32(nextInt(inputData, scanPos))
    let ticketCount = nextInt(inputData, scanPos)
    rawAttrNode[attrIdx] = place
    attrSlowWait[attrIdx] = slowWait
    attrFastWait[attrIdx] = fastWait
    hasAttr[place] = true
    let attrBit = 1 shl attrIdx
    for ticketIdx in 0 ..< ticketCount:
      let ticketNode = nextInt(inputData, scanPos) - 1
      rawPassMask[ticketNode] = rawPassMask[ticketNode] or attrBit

  var bestAnswer: int32 = 0
  if attractionCount > 0:
    for mid in 0 ..< locationCount:
      let midRow = mid * maxLocations
      for row in 0 ..< locationCount:
        let viaMid = rawDist[row * maxLocations + mid]
        if viaMid < infTime:
          let rowBase = row * maxLocations
          for col in 0 ..< locationCount:
            let candidate = viaMid + rawDist[midRow + col]
            if candidate < rawDist[rowBase + col]:
              rawDist[rowBase + col] = candidate

    var nodeCount = 0
    for nodeIdx in 0 ..< locationCount:
      if nodeIdx == 0 or hasAttr[nodeIdx] or rawPassMask[nodeIdx] != 0:
        nodeMap[nodeIdx] = nodeCount
        keptOrig[nodeCount] = nodeIdx
        passMask[nodeCount] = rawPassMask[nodeIdx]
        inc nodeCount
      else:
        nodeMap[nodeIdx] = -1

    var pickupCount = 0
    for compIdx in 0 ..< nodeCount:
      let origRow = keptOrig[compIdx] * maxLocations
      let rowBase = compIdx * nodeCount
      for otherIdx in 0 ..< nodeCount:
        distTable[rowBase + otherIdx] = rawDist[origRow + keptOrig[otherIdx]]
      if passMask[compIdx] != 0:
        pickupNodes[pickupCount] = compIdx
        inc pickupCount

    for attrIdx in 0 ..< attractionCount:
      attrNode[attrIdx] = nodeMap[rawAttrNode[attrIdx]]

    var greedyTime: int32 = 0
    var greedyNode = 0
    var greedyDone = 0
    var greedyHeld = passMask[0]
    for step in 0 ..< attractionCount:
      var pickIdx = -1
      var pickCost = infTime
      let nodeRow = greedyNode * nodeCount
      for attrIdx in 0 ..< attractionCount:
        let attrBit = 1 shl attrIdx
        if (greedyDone and attrBit) == 0:
          let site = attrNode[attrIdx]
          let hasPass = ((greedyHeld or passMask[site]) and attrBit) != 0
          let rideWait = if hasPass: attrFastWait[attrIdx] else: attrSlowWait[attrIdx]
          let moveCost = distTable[nodeRow + site] + rideWait
          if moveCost < pickCost:
            pickCost = moveCost
            pickIdx = attrIdx
      let nextSite = attrNode[pickIdx]
      greedyTime += pickCost
      greedyNode = nextSite
      greedyDone = greedyDone or (1 shl pickIdx)
      greedyHeld = (greedyHeld or passMask[nextSite]) and (not greedyDone)
    greedyTime += distTable[greedyNode * nodeCount]
    bestAnswer = greedyTime

    let stateCount = powThree[attractionCount]
    let fullMask = (1 shl attractionCount) - 1
    let totalCells = stateCount * nodeCount
    for cellIdx in 0 ..< totalCells:
      dpTable[cellIdx] = infTime

    let startState = baseThreeFromBit[passMask[0]]
    dpTable[startState * nodeCount] = 0'i32

    let finalState = stateCount - 1
    for state in startState ..< finalState:
      let rowBase = state * nodeCount
      var fromCount = 0
      for nodeIdx in 0 ..< nodeCount:
        let curCost = dpTable[rowBase + nodeIdx]
        if curCost < infTime and curCost + distTable[nodeIdx * nodeCount] < bestAnswer:
          fromNodes[fromCount] = nodeIdx
          fromCosts[fromCount] = curCost
          inc fromCount
      if fromCount == 0:
        continue

      let doneMask = doneMaskTable[state]
      let heldMask = heldMaskTable[state]
      let availMask = fullMask xor (doneMask or heldMask)

      if availMask != 0:
        for pickPos in 0 ..< pickupCount:
          let targetNode = pickupNodes[pickPos]
          let gainMask = passMask[targetNode] and availMask
          if gainMask != 0:
            let targetRow = targetNode * nodeCount
            let nextCell = (state + baseThreeFromBit[gainMask]) * nodeCount + targetNode
            var bestTarget = dpTable[nextCell]
            for fromIdx in 0 ..< fromCount:
              let candidate = fromCosts[fromIdx] + distTable[targetRow + fromNodes[fromIdx]]
              if candidate < bestTarget:
                bestTarget = candidate
            dpTable[nextCell] = bestTarget

      let remainingAttr = fullMask xor doneMask
      for attrIdx in 0 ..< attractionCount:
        let attrBit = 1 shl attrIdx
        if (remainingAttr and attrBit) != 0:
          let site = attrNode[attrIdx]
          let hasPass = ((heldMask or passMask[site]) and attrBit) != 0
          let rideWait = if hasPass: attrFastWait[attrIdx] else: attrSlowWait[attrIdx]
          let gainMask = passMask[site] and (availMask and (not attrBit))
          let stepDelta = (if (heldMask and attrBit) != 0: powThree[attrIdx] else: 2 * powThree[attrIdx]) + baseThreeFromBit[gainMask]
          let nextCell = (state + stepDelta) * nodeCount + site
          let siteRow = site * nodeCount
          var minArrive = infTime
          for fromIdx in 0 ..< fromCount:
            let candidate = fromCosts[fromIdx] + distTable[siteRow + fromNodes[fromIdx]]
            if candidate < minArrive:
              minArrive = candidate
          let nextCost = minArrive + rideWait
          if nextCost < dpTable[nextCell]:
            dpTable[nextCell] = nextCost

    let finalBase = finalState * nodeCount
    for nodeIdx in 0 ..< nodeCount:
      let curCost = dpTable[finalBase + nodeIdx]
      if curCost < infTime:
        let totalTime = curCost + distTable[nodeIdx * nodeCount]
        if totalTime < bestAnswer:
          bestAnswer = totalTime

  outputBuffer.add "Case #"
  outputBuffer.add $caseNumber
  outputBuffer.add ": "
  outputBuffer.add $bestAnswer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
