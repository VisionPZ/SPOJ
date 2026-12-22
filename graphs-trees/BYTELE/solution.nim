{.push checks: off.}
{.passC: "-O3".}

import math

const
  gridSide = 101
  gridArea = 10201
  maxNodes = 105
  maxDist = 205
  maxAllowedCap = 105
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  invalidBasePenalty = 1_000_000'i64
  invalidDistSlope = 4_000'i64
  totalEdgeBudget = 16_000_000'i64
  maxPerCaseOps = 500_000'i64
  maxBacktrackNodes = 4_000

var
  inputData: string
  scanPos: int
  outputBuffer: string
  gridOwner: array[gridArea, int]
  finalX: array[maxNodes, int]
  finalY: array[maxNodes, int]
  curX: array[maxNodes, int]
  curY: array[maxNodes, int]
  bestX: array[maxNodes, int]
  bestY: array[maxNodes, int]
  isAllowed: array[maxDist, bool]
  allowedLengths: array[maxAllowedCap, int]
  allowedCount: int
  nearestGap: array[maxDist, int]
  adjNode: array[maxNodes, array[maxNodes, int]]
  adjMult: array[maxNodes, array[maxNodes, int]]
  adjDeg: array[maxNodes, int]
  adjSlot: array[maxNodes, array[maxNodes, int]]
  adjStamp: array[maxNodes, array[maxNodes, int]]
  caseStamp: int
  visitedComp: array[maxNodes, bool]
  compNodes: array[maxNodes, int]
  compSize: int
  compQueue: array[maxNodes, int]
  nodePlaced: array[maxNodes, bool]
  nodeColor: array[maxNodes, int]
  btPlaced: array[maxNodes, bool]
  btX: array[maxNodes, int]
  btY: array[maxNodes, int]
  btNodesLeft: int
  allEven: bool
  allOdd: bool
  parityLocked: bool
  isSingleLen: bool
  isDenseSmall: bool
  globalPlacedCount: int
  placedGlobalNodes: array[maxNodes, int]
  rngState: uint64
  nodeCount: int
  edgeCount: int
  globalOpsLeft: int64
  caseOpsLeft: int64
  remainingCases: int
  totalTestCount: int
  medBufX: array[maxNodes, int]
  medBufY: array[maxNodes, int]
  candBufX: array[512, int]
  candBufY: array[512, int]
  placedNbrCache: array[maxNodes, int]

proc readAllInput() =
  var chunk: array[65536, char]
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLen = inputData.len
    inputData.setLen(oldLen + got)
    copyMem(addr inputData[oldLen], addr chunk[0], got)

proc nextInt(): int =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc maybeFlush() =
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc nextRand(): uint64 {.inline.} =
  var state = rngState
  state = state xor (state shr 12)
  state = state xor (state shl 25)
  state = state xor (state shr 27)
  rngState = state
  state * 2685821657736338717'u64

proc randInt(limit: int): int {.inline.} =
  int(nextRand() mod uint64(limit))

proc inBounds(px, py: int): bool {.inline.} =
  px >= 0 and px < gridSide and py >= 0 and py < gridSide

proc cellIndex(px, py: int): int {.inline.} =
  px * gridSide + py

proc manhattan(ax, ay, bx, by: int): int {.inline.} =
  abs(ax - bx) + abs(ay - by)

proc clearGlobalGrid() =
  for i in 0 ..< globalPlacedCount:
    let nodeIdx = placedGlobalNodes[i]
    gridOwner[cellIndex(finalX[nodeIdx], finalY[nodeIdx])] = -1
  globalPlacedCount = 0

proc clearCompGrid() =
  for i in 0 ..< compSize:
    let nodeIdx = compNodes[i]
    if nodePlaced[nodeIdx]:
      gridOwner[cellIndex(curX[nodeIdx], curY[nodeIdx])] = -1
      nodePlaced[nodeIdx] = false

proc addUndirectedEdge(firstNode, secondNode: int) =
  if adjStamp[firstNode][secondNode] != caseStamp:
    adjStamp[firstNode][secondNode] = caseStamp
    adjStamp[secondNode][firstNode] = caseStamp
    let firstSlot = adjDeg[firstNode]
    let secondSlot = adjDeg[secondNode]
    adjSlot[firstNode][secondNode] = firstSlot
    adjSlot[secondNode][firstNode] = secondSlot
    adjNode[firstNode][firstSlot] = secondNode
    adjMult[firstNode][firstSlot] = 1
    adjNode[secondNode][secondSlot] = firstNode
    adjMult[secondNode][secondSlot] = 1
    adjDeg[firstNode] = firstSlot + 1
    adjDeg[secondNode] = secondSlot + 1
  else:
    let firstSlot = adjSlot[firstNode][secondNode]
    let secondSlot = adjSlot[secondNode][firstNode]
    inc adjMult[firstNode][firstSlot]
    inc adjMult[secondNode][secondSlot]

proc buildAllowedTables() =
  var seenDist: array[maxDist, bool]
  for i in 0 ..< maxDist:
    isAllowed[i] = false
  let rawCount = nextInt()
  allowedCount = 0
  allEven = true
  allOdd = true
  for i in 0 ..< rawCount:
    let lenVal = nextInt()
    if lenVal >= 1 and lenVal < maxDist and not seenDist[lenVal]:
      seenDist[lenVal] = true
      isAllowed[lenVal] = true
      allowedLengths[allowedCount] = lenVal
      inc allowedCount
      if (lenVal and 1) == 0:
        allOdd = false
      else:
        allEven = false
  for i in 1 ..< allowedCount:
    let keyVal = allowedLengths[i]
    var pos = i - 1
    while pos >= 0 and allowedLengths[pos] > keyVal:
      allowedLengths[pos + 1] = allowedLengths[pos]
      dec pos
    allowedLengths[pos + 1] = keyVal
  parityLocked = allEven or allOdd
  isSingleLen = allowedCount == 1
  isDenseSmall = isAllowed[1] and isAllowed[2] and isAllowed[3] and isAllowed[4]
  var lastAllowed = -1000
  for distVal in 0 ..< maxDist:
    if isAllowed[distVal]:
      lastAllowed = distVal
    nearestGap[distVal] = distVal - lastAllowed
  var nextAllowed = 1000
  for distVal in countdown(maxDist - 1, 0):
    if isAllowed[distVal]:
      nextAllowed = distVal
    let rightGap = nextAllowed - distVal
    if rightGap < nearestGap[distVal]:
      nearestGap[distVal] = rightGap

proc pickDiamondPoint(centerX, centerY, radius: int, outX, outY: var int) {.inline.} =
  let seg = randInt(4)
  let step = randInt(radius)
  if seg == 0:
    outX = centerX + radius - step
    outY = centerY + step
  elif seg == 1:
    outX = centerX - step
    outY = centerY + radius - step
  elif seg == 2:
    outX = centerX - radius + step
    outY = centerY - step
  else:
    outX = centerX + step
    outY = centerY - radius + step

proc vertexStats(nodeIdx, px, py: int, outViol: var int, outLen: var int, outCost: var int64) =
  var viol = 0
  var totalLen = 0
  var cost = 0'i64
  let deg = adjDeg[nodeIdx]
  for k in 0 ..< deg:
    let nbr = adjNode[nodeIdx][k]
    if not nodePlaced[nbr]:
      continue
    let mult = adjMult[nodeIdx][k]
    let distVal = manhattan(px, py, curX[nbr], curY[nbr])
    totalLen += mult * distVal
    if isAllowed[distVal]:
      cost += int64(mult * distVal)
    else:
      viol += mult
      cost += int64(mult) * (invalidBasePenalty + int64(nearestGap[distVal]) * invalidDistSlope + int64(distVal))
  outViol = viol
  outLen = totalLen
  outCost = cost
  caseOpsLeft -= int64(deg + 1)

proc vertexPlacedLenFeasible(nodeIdx, px, py: int, outLen: var int): bool =
  var totalLen = 0
  let deg = adjDeg[nodeIdx]
  caseOpsLeft -= int64(deg + 1)
  for k in 0 ..< deg:
    let nbr = adjNode[nodeIdx][k]
    let mult = adjMult[nodeIdx][k]
    let distVal = manhattan(px, py, curX[nbr], curY[nbr])
    if not isAllowed[distVal]:
      return false
    totalLen += mult * distVal
  outLen = totalLen
  true

proc computeComponentTotals(outViol: var int, outLen: var int, outCost: var int64) =
  var viol = 0
  var totalLen = 0
  var cost = 0'i64
  for i in 0 ..< compSize:
    let nodeIdx = compNodes[i]
    let deg = adjDeg[nodeIdx]
    for k in 0 ..< deg:
      let nbr = adjNode[nodeIdx][k]
      if nbr < nodeIdx:
        continue
      let mult = adjMult[nodeIdx][k]
      let distVal = manhattan(curX[nodeIdx], curY[nodeIdx], curX[nbr], curY[nbr])
      totalLen += mult * distVal
      if isAllowed[distVal]:
        cost += int64(mult * distVal)
      else:
        viol += mult
        cost += int64(mult) * (invalidBasePenalty + int64(nearestGap[distVal]) * invalidDistSlope + int64(distVal))
  outViol = viol
  outLen = totalLen
  outCost = cost

proc computeMedian(nodeIdx: int, medX, medY: var int): int =
  var count = 0
  let deg = adjDeg[nodeIdx]
  for k in 0 ..< deg:
    let nbr = adjNode[nodeIdx][k]
    if nodePlaced[nbr]:
      medBufX[count] = curX[nbr]
      medBufY[count] = curY[nbr]
      inc count
  if count == 0:
    medX = 50
    medY = 50
    return 0
  for i in 1 ..< count:
    let keyX = medBufX[i]
    var posX = i - 1
    while posX >= 0 and medBufX[posX] > keyX:
      medBufX[posX + 1] = medBufX[posX]
      dec posX
    medBufX[posX + 1] = keyX
    let keyY = medBufY[i]
    var posY = i - 1
    while posY >= 0 and medBufY[posY] > keyY:
      medBufY[posY + 1] = medBufY[posY]
      dec posY
    medBufY[posY + 1] = keyY
  let mid = count shr 1
  medX = medBufX[mid]
  medY = medBufY[mid]
  count

proc checkParityBipartite(startNode: int): bool =
  var head = 0
  var tail = 0
  for i in 0 ..< compSize:
    nodeColor[compNodes[i]] = -1
  nodeColor[startNode] = 0
  compQueue[tail] = startNode
  inc tail
  while head < tail:
    let cur = compQueue[head]
    inc head
    let nextColor = 1 - nodeColor[cur]
    for k in 0 ..< adjDeg[cur]:
      let nbr = adjNode[cur][k]
      if nodeColor[nbr] == -1:
        nodeColor[nbr] = nextColor
        compQueue[tail] = nbr
        inc tail
      elif nodeColor[nbr] != nextColor:
        return false
  true

proc collectDiamondIntersections(firstX, firstY, firstR, secondX, secondY, secondR: int, candCount: var int) =
  let firstU = firstX + firstY
  let firstV = firstX - firstY
  let secondU = secondX + secondY
  let secondV = secondX - secondY
  let loU1 = firstU - firstR
  let hiU1 = firstU + firstR
  let loV1 = firstV - firstR
  let hiV1 = firstV + firstR
  let loU2 = secondU - secondR
  let hiU2 = secondU + secondR
  let loV2 = secondV - secondR
  let hiV2 = secondV + secondR
  let uChoices1: array[2, int] = [loU1, hiU1]
  let vChoices1: array[2, int] = [loV1, hiV1]
  let uChoices2: array[2, int] = [loU2, hiU2]
  let vChoices2: array[2, int] = [loV2, hiV2]
  for iu in 0 .. 1:
    let uVal = uChoices1[iu]
    if uVal >= loU2 and uVal <= hiU2:
      for iv in 0 .. 1:
        let vVal = vChoices2[iv]
        if vVal >= loV1 and vVal <= hiV1:
          let sumUV = uVal + vVal
          let diffUV = uVal - vVal
          if sumUV >= 0 and sumUV <= 200 and diffUV >= 0 and diffUV <= 200 and (sumUV and 1) == 0:
            if candCount < 512:
              candBufX[candCount] = sumUV shr 1
              candBufY[candCount] = diffUV shr 1
              inc candCount
  for iv in 0 .. 1:
    let vVal = vChoices1[iv]
    if vVal >= loV2 and vVal <= hiV2:
      for iu in 0 .. 1:
        let uVal = uChoices2[iu]
        if uVal >= loU1 and uVal <= hiU1:
          let sumUV = uVal + vVal
          let diffUV = uVal - vVal
          if sumUV >= 0 and sumUV <= 200 and diffUV >= 0 and diffUV <= 200 and (sumUV and 1) == 0:
            if candCount < 512:
              candBufX[candCount] = sumUV shr 1
              candBufY[candCount] = diffUV shr 1
              inc candCount
  for iu1 in 0 .. 1:
    let uVal = uChoices1[iu1]
    for iu2 in 0 .. 1:
      if uVal == uChoices2[iu2]:
        let startV = max(loV1, loV2)
        let endV = min(hiV1, hiV2)
        if startV <= endV:
          var stepV = startV
          if ((uVal + stepV) and 1) != 0:
            inc stepV
          var added = 0
          while stepV <= endV and added < 16 and candCount < 512:
            let sumUV = uVal + stepV
            let diffUV = uVal - stepV
            if sumUV >= 0 and sumUV <= 200 and diffUV >= 0 and diffUV <= 200:
              candBufX[candCount] = sumUV shr 1
              candBufY[candCount] = diffUV shr 1
              inc candCount
              inc added
            stepV += 2
  for iv1 in 0 .. 1:
    let vVal = vChoices1[iv1]
    for iv2 in 0 .. 1:
      if vVal == vChoices2[iv2]:
        let startU = max(loU1, loU2)
        let endU = min(hiU1, hiU2)
        if startU <= endU:
          var stepU = startU
          if ((stepU + vVal) and 1) != 0:
            inc stepU
          var added = 0
          while stepU <= endU and added < 16 and candCount < 512:
            let sumUV = stepU + vVal
            let diffUV = stepU - vVal
            if sumUV >= 0 and sumUV <= 200 and diffUV >= 0 and diffUV <= 200:
              candBufX[candCount] = sumUV shr 1
              candBufY[candCount] = diffUV shr 1
              inc candCount
              inc added
            stepU += 2

proc findFreeNear(targetX, targetY: int, outX, outY: var int): bool =
  if inBounds(targetX, targetY) and gridOwner[cellIndex(targetX, targetY)] == -1:
    outX = targetX
    outY = targetY
    return true
  for radius in 1 .. 100:
    let limit = radius * 4
    for step in 0 ..< radius:
      let candX1 = targetX + radius - step
      let candY1 = targetY + step
      if inBounds(candX1, candY1) and gridOwner[cellIndex(candX1, candY1)] == -1:
        outX = candX1
        outY = candY1
        return true
      let candX2 = targetX - step
      let candY2 = targetY + radius - step
      if inBounds(candX2, candY2) and gridOwner[cellIndex(candX2, candY2)] == -1:
        outX = candX2
        outY = candY2
        return true
      let candX3 = targetX - radius + step
      let candY3 = targetY - step
      if inBounds(candX3, candY3) and gridOwner[cellIndex(candX3, candY3)] == -1:
        outX = candX3
        outY = candY3
        return true
      let candX4 = targetX + step
      let candY4 = targetY - radius + step
      if inBounds(candX4, candY4) and gridOwner[cellIndex(candX4, candY4)] == -1:
        outX = candX4
        outY = candY4
        return true
    if limit < 0:
      break
  false

proc buildGreedyComponent(startNodeIdx: int, anchorX, anchorY: int, randomized: bool) =
  clearCompGrid()
  for i in 0 ..< compSize:
    placedNbrCache[compNodes[i]] = 0
  var firstX = anchorX
  var firstY = anchorY
  if not findFreeNear(anchorX, anchorY, firstX, firstY):
    return
  curX[startNodeIdx] = firstX
  curY[startNodeIdx] = firstY
  gridOwner[cellIndex(firstX, firstY)] = startNodeIdx
  nodePlaced[startNodeIdx] = true
  for k in 0 ..< adjDeg[startNodeIdx]:
    inc placedNbrCache[adjNode[startNodeIdx][k]]
  let repairReserve = caseOpsLeft div 2
  let scanBox = if isDenseSmall: (if totalTestCount >= 100: 1 else: 2) else: (if totalTestCount >= 200: 1 else: 2)
  for placedIdx in 1 ..< compSize:
    var chosen = -1
    var bestNbrCount = -1
    var bestDeg = -1
    for i in 0 ..< compSize:
      let nodeIdx = compNodes[i]
      if nodePlaced[nodeIdx]:
        continue
      let placedNbrs = placedNbrCache[nodeIdx]
      let deg = adjDeg[nodeIdx]
      let scoreNbr = if randomized and placedNbrs > 0: placedNbrs * 4 + randInt(3) else: placedNbrs * 4
      if scoreNbr > bestNbrCount or (scoreNbr == bestNbrCount and deg > bestDeg):
        bestNbrCount = scoreNbr
        bestDeg = deg
        chosen = nodeIdx
    var medX = anchorX
    var medY = anchorY
    let placedNbrCount = computeMedian(chosen, medX, medY)
    var bestCandX = -1
    var bestCandY = -1
    var bestCandCost = high(int64)
    var candViol = 0
    var candLen = 0
    var candCost = 0'i64
    if totalTestCount >= 200 and isDenseSmall:
      const fastDX: array[5, int] = [0, 1, -1, 0, 0]
      const fastDY: array[5, int] = [0, 0, 0, 1, -1]
      for dir in 0 .. 4:
        let px = medX + fastDX[dir]
        let py = medY + fastDY[dir]
        if not inBounds(px, py) or gridOwner[cellIndex(px, py)] != -1:
          continue
        vertexStats(chosen, px, py, candViol, candLen, candCost)
        if candCost < bestCandCost:
          bestCandCost = candCost
          bestCandX = px
          bestCandY = py
      if bestCandX == -1:
        var nearX = medX
        var nearY = medY
        if findFreeNear(medX, medY, nearX, nearY):
          vertexStats(chosen, nearX, nearY, candViol, candLen, candCost)
          bestCandCost = candCost
          bestCandX = nearX
          bestCandY = nearY
    else:
      for dx in -scanBox .. scanBox:
        let px = medX + dx
        if px < 0 or px >= gridSide:
          continue
        for dy in -scanBox .. scanBox:
          let py = medY + dy
          if py < 0 or py >= gridSide:
            continue
          if gridOwner[cellIndex(px, py)] != -1:
            continue
          if allEven and (((px + py) xor (firstX + firstY)) and 1) != 0:
            continue
          vertexStats(chosen, px, py, candViol, candLen, candCost)
          if candCost < bestCandCost:
            bestCandCost = candCost
            bestCandX = px
            bestCandY = py
    if bestCandCost >= invalidBasePenalty and placedNbrCount >= 1 and caseOpsLeft > repairReserve:
      var firstNbr = -1
      var secondNbr = -1
      var bestMult = -1
      let deg = adjDeg[chosen]
      for k in 0 ..< deg:
        let nbr = adjNode[chosen][k]
        if nodePlaced[nbr]:
          if adjMult[chosen][k] > bestMult:
            secondNbr = firstNbr
            firstNbr = nbr
            bestMult = adjMult[chosen][k]
          elif secondNbr == -1:
            secondNbr = nbr
      if secondNbr != -1 and allowedCount <= 24 and caseOpsLeft > 0:
        var candCount = 0
        let tryLens = min(allowedCount, if totalTestCount >= 200: 6 else: 12)
        for ia in 0 ..< tryLens:
          if candCount >= 120 or caseOpsLeft <= 0:
            break
          let lenA = allowedLengths[ia]
          for ib in 0 ..< tryLens:
            if candCount >= 120:
              break
            let lenB = allowedLengths[ib]
            collectDiamondIntersections(curX[firstNbr], curY[firstNbr], lenA, curX[secondNbr], curY[secondNbr], lenB, candCount)
        for ci in 0 ..< candCount:
          if caseOpsLeft <= 0:
            break
          let px = candBufX[ci]
          let py = candBufY[ci]
          if gridOwner[cellIndex(px, py)] != -1:
            continue
          vertexStats(chosen, px, py, candViol, candLen, candCost)
          if candCost < bestCandCost:
            bestCandCost = candCost
            bestCandX = px
            bestCandY = py
            if candViol == 0 and isSingleLen:
              break
      if bestCandCost >= invalidBasePenalty and caseOpsLeft > 0:
        let tryLens = min(allowedCount, if totalTestCount >= 200: 6 else: 16)
        for ia in 0 ..< tryLens:
          if caseOpsLeft <= 0:
            break
          let radius = allowedLengths[ia]
          if radius <= 8 and totalTestCount < 200:
            for step in 0 ..< radius:
              if caseOpsLeft <= 0:
                break
              let triesX: array[4, int] = [
                curX[firstNbr] + radius - step,
                curX[firstNbr] - step,
                curX[firstNbr] - radius + step,
                curX[firstNbr] + step
              ]
              let triesY: array[4, int] = [
                curY[firstNbr] + step,
                curY[firstNbr] + radius - step,
                curY[firstNbr] - step,
                curY[firstNbr] - radius + step
              ]
              for side in 0 .. 3:
                let px = triesX[side]
                let py = triesY[side]
                if not inBounds(px, py) or gridOwner[cellIndex(px, py)] != -1:
                  continue
                vertexStats(chosen, px, py, candViol, candLen, candCost)
                if candCost < bestCandCost:
                  bestCandCost = candCost
                  bestCandX = px
                  bestCandY = py
                  if candViol == 0 and isSingleLen:
                    break
              if bestCandCost < invalidBasePenalty and isSingleLen:
                break
          else:
            let sampleCap = if totalTestCount >= 200: 8 else: 20
            for sampleIdx in 0 ..< sampleCap:
              if caseOpsLeft <= 0:
                break
              var px = 0
              var py = 0
              pickDiamondPoint(curX[firstNbr], curY[firstNbr], radius, px, py)
              if not inBounds(px, py) or gridOwner[cellIndex(px, py)] != -1:
                continue
              vertexStats(chosen, px, py, candViol, candLen, candCost)
              if candCost < bestCandCost:
                bestCandCost = candCost
                bestCandX = px
                bestCandY = py
                if candViol == 0 and isSingleLen:
                  break
          if bestCandCost < invalidBasePenalty and isSingleLen:
            break
    if bestCandX == -1:
      var fallbackX = anchorX
      var fallbackY = anchorY
      if not findFreeNear(medX, medY, fallbackX, fallbackY):
        return
      bestCandX = fallbackX
      bestCandY = fallbackY
    curX[chosen] = bestCandX
    curY[chosen] = bestCandY
    gridOwner[cellIndex(bestCandX, bestCandY)] = chosen
    nodePlaced[chosen] = true
    for k in 0 ..< adjDeg[chosen]:
      inc placedNbrCache[adjNode[chosen][k]]

proc saveBestComponent() =
  for i in 0 ..< compSize:
    let nodeIdx = compNodes[i]
    bestX[nodeIdx] = curX[nodeIdx]
    bestY[nodeIdx] = curY[nodeIdx]

proc restoreBestComponent() =
  clearCompGrid()
  for i in 0 ..< compSize:
    let nodeIdx = compNodes[i]
    curX[nodeIdx] = bestX[nodeIdx]
    curY[nodeIdx] = bestY[nodeIdx]
    gridOwner[cellIndex(curX[nodeIdx], curY[nodeIdx])] = nodeIdx
    nodePlaced[nodeIdx] = true

proc greedyTightenComponent(maxPasses: int, boxRadius: int) =
  for passIdx in 0 ..< maxPasses:
    if caseOpsLeft <= 0:
      break
    var improved = false
    for i in 0 ..< compSize:
      if caseOpsLeft <= 0:
        break
      let nodeIdx = compNodes[i]
      let oldX = curX[nodeIdx]
      let oldY = curY[nodeIdx]
      var oldLen = 0
      if not vertexPlacedLenFeasible(nodeIdx, oldX, oldY, oldLen):
        continue
      var bestCandX = oldX
      var bestCandY = oldY
      var bestCandLen = oldLen
      var medX = oldX
      var medY = oldY
      discard computeMedian(nodeIdx, medX, medY)
      gridOwner[cellIndex(oldX, oldY)] = -1
      for dx in -boxRadius .. boxRadius:
        let px = medX + dx
        if px < 0 or px >= gridSide:
          continue
        for dy in -boxRadius .. boxRadius:
          let py = medY + dy
          if py < 0 or py >= gridSide:
            continue
          if gridOwner[cellIndex(px, py)] != -1:
            continue
          var candLen = 0
          if vertexPlacedLenFeasible(nodeIdx, px, py, candLen) and candLen < bestCandLen:
            bestCandLen = candLen
            bestCandX = px
            bestCandY = py
      for dx in -1 .. 1:
        let px = oldX + dx
        if px < 0 or px >= gridSide:
          continue
        for dy in -1 .. 1:
          let py = oldY + dy
          if py < 0 or py >= gridSide:
            continue
          if gridOwner[cellIndex(px, py)] != -1:
            continue
          var candLen = 0
          if vertexPlacedLenFeasible(nodeIdx, px, py, candLen) and candLen < bestCandLen:
            bestCandLen = candLen
            bestCandX = px
            bestCandY = py
      curX[nodeIdx] = bestCandX
      curY[nodeIdx] = bestCandY
      gridOwner[cellIndex(bestCandX, bestCandY)] = nodeIdx
      if bestCandX != oldX or bestCandY != oldY:
        improved = true
    if not improved:
      break

proc repairFeasibilitySA(iterLimit: int, bestViol: var int, bestLen: var int): bool =
  var curViol = 0
  var curLen = 0
  var curCost = 0'i64
  computeComponentTotals(curViol, curLen, curCost)
  if curViol == 0:
    bestViol = 0
    bestLen = curLen
    saveBestComponent()
    return true
  if curViol < bestViol or (curViol == bestViol and curLen < bestLen):
    bestViol = curViol
    bestLen = curLen
    saveBestComponent()
  let startTemp = float64(invalidBasePenalty) * 0.45
  let endTemp = float64(invalidDistSlope) * 0.15
  let coolingBatch = pow(endTemp / startTemp, 64.0 / float64(max(iterLimit, 1)))
  var temp = startTemp
  var badList: array[maxNodes, int]
  var badCount = 0
  for iter in 0 ..< iterLimit:
    if caseOpsLeft <= 0:
      break
    if (iter and 63) == 0 and iter > 0:
      temp *= coolingBatch
    if (iter and 31) == 0:
      badCount = 0
      for i in 0 ..< compSize:
        let candNode = compNodes[i]
        var hasBad = false
        for k in 0 ..< adjDeg[candNode]:
          let nbr = adjNode[candNode][k]
          if not isAllowed[manhattan(curX[candNode], curY[candNode], curX[nbr], curY[nbr])]:
            hasBad = true
            break
        if hasBad:
          badList[badCount] = candNode
          inc badCount
    let nodeIdx = if badCount > 0 and (iter and 3) != 0: badList[randInt(badCount)] else: compNodes[randInt(compSize)]
    let moveRoll = randInt(100)
    if moveRoll < 16 and compSize >= 2:
      let otherIdx = compNodes[randInt(compSize)]
      if otherIdx == nodeIdx:
        continue
      var oldViolA = 0
      var oldLenA = 0
      var oldCostA = 0'i64
      var oldViolB = 0
      var oldLenB = 0
      var oldCostB = 0'i64
      vertexStats(nodeIdx, curX[nodeIdx], curY[nodeIdx], oldViolA, oldLenA, oldCostA)
      vertexStats(otherIdx, curX[otherIdx], curY[otherIdx], oldViolB, oldLenB, oldCostB)
      let ax = curX[nodeIdx]
      let ay = curY[nodeIdx]
      let bx = curX[otherIdx]
      let by = curY[otherIdx]
      curX[nodeIdx] = bx
      curY[nodeIdx] = by
      curX[otherIdx] = ax
      curY[otherIdx] = ay
      var newViolA = 0
      var newLenA = 0
      var newCostA = 0'i64
      var newViolB = 0
      var newLenB = 0
      var newCostB = 0'i64
      vertexStats(nodeIdx, bx, by, newViolA, newLenA, newCostA)
      vertexStats(otherIdx, ax, ay, newViolB, newLenB, newCostB)
      let deltaViol = (newViolA + newViolB) - (oldViolA + oldViolB)
      let deltaLen = (newLenA + newLenB) - (oldLenA + oldLenB)
      let deltaCost = (newCostA + newCostB) - (oldCostA + oldCostB)
      if deltaCost <= 0 or (temp > 0.5 and float64(deltaCost) < temp * 10.0 and float64(deltaCost) < -temp * ln(float64(nextRand() + 1'u64) / 18446744073709551616.0)):
        gridOwner[cellIndex(ax, ay)] = otherIdx
        gridOwner[cellIndex(bx, by)] = nodeIdx
        curViol += deltaViol
        curLen += deltaLen
        if curViol == 0:
          bestViol = 0
          bestLen = curLen
          saveBestComponent()
          return true
        if curViol < bestViol:
          bestViol = curViol
          bestLen = curLen
          saveBestComponent()
      else:
        curX[nodeIdx] = ax
        curY[nodeIdx] = ay
        curX[otherIdx] = bx
        curY[otherIdx] = by
    else:
      let oldX = curX[nodeIdx]
      let oldY = curY[nodeIdx]
      var newX = oldX
      var newY = oldY
      if moveRoll < 78 and adjDeg[nodeIdx] > 0:
        var pickedNbr = adjNode[nodeIdx][randInt(adjDeg[nodeIdx])]
        for k in 0 ..< adjDeg[nodeIdx]:
          let nbr = adjNode[nodeIdx][k]
          if not isAllowed[manhattan(oldX, oldY, curX[nbr], curY[nbr])]:
            pickedNbr = nbr
            if randInt(2) == 0:
              break
        let lenChoice = allowedLengths[randInt(allowedCount)]
        pickDiamondPoint(curX[pickedNbr], curY[pickedNbr], lenChoice, newX, newY)
      elif moveRoll < 92:
        if parityLocked:
          const parityDX: array[8, int] = [1, 1, -1, -1, 2, -2, 0, 0]
          const parityDY: array[8, int] = [1, -1, 1, -1, 0, 0, 2, -2]
          let dir = randInt(8)
          newX = oldX + parityDX[dir]
          newY = oldY + parityDY[dir]
        else:
          const stepDX: array[8, int] = [1, -1, 0, 0, 1, 1, -1, -1]
          const stepDY: array[8, int] = [0, 0, 1, -1, 1, -1, 1, -1]
          let dir = randInt(8)
          newX = oldX + stepDX[dir]
          newY = oldY + stepDY[dir]
      else:
        var medX = oldX
        var medY = oldY
        discard computeMedian(nodeIdx, medX, medY)
        newX = medX + randInt(5) - 2
        newY = medY + randInt(5) - 2
      if not inBounds(newX, newY) or gridOwner[cellIndex(newX, newY)] != -1:
        continue
      var oldViol = 0
      var oldLen = 0
      var oldCost = 0'i64
      var newViol = 0
      var newLen = 0
      var newCost = 0'i64
      vertexStats(nodeIdx, oldX, oldY, oldViol, oldLen, oldCost)
      vertexStats(nodeIdx, newX, newY, newViol, newLen, newCost)
      let deltaCost = newCost - oldCost
      if deltaCost <= 0 or (temp > 0.5 and float64(deltaCost) < temp * 10.0 and float64(deltaCost) < -temp * ln(float64(nextRand() + 1'u64) / 18446744073709551616.0)):
        gridOwner[cellIndex(oldX, oldY)] = -1
        gridOwner[cellIndex(newX, newY)] = nodeIdx
        curX[nodeIdx] = newX
        curY[nodeIdx] = newY
        curViol += newViol - oldViol
        curLen += newLen - oldLen
        if curViol == 0:
          bestViol = 0
          bestLen = curLen
          saveBestComponent()
          return true
        if curViol < bestViol:
          bestViol = curViol
          bestLen = curLen
          saveBestComponent()
  false

proc optimizeFeasible(iterLimit: int, bestLen: var int) =
  var curViol = 0
  var curLen = 0
  var curCost = 0'i64
  computeComponentTotals(curViol, curLen, curCost)
  if curViol != 0:
    return
  bestLen = curLen
  saveBestComponent()
  if isSingleLen:
    return
  let tightPasses = if totalTestCount >= 200: 1 else: (if isDenseSmall: 2 else: 3)
  let tightBox = if totalTestCount >= 200: 1 else: 2
  greedyTightenComponent(tightPasses, tightBox)
  computeComponentTotals(curViol, curLen, curCost)
  if curViol == 0 and curLen < bestLen:
    bestLen = curLen
    saveBestComponent()
  let startTemp = max(4.0, float64(bestLen) / float64(max(compSize * 2, 1)))
  let endTemp = 0.25
  let coolingBatch = pow(endTemp / startTemp, 64.0 / float64(max(iterLimit, 1)))
  var temp = startTemp
  for iter in 0 ..< iterLimit:
    if caseOpsLeft <= 0:
      break
    if (iter and 63) == 0 and iter > 0:
      temp *= coolingBatch
    let nodeIdx = compNodes[randInt(compSize)]
    let moveRoll = randInt(100)
    if moveRoll < 42 and compSize >= 2:
      let otherIdx = compNodes[randInt(compSize)]
      if otherIdx == nodeIdx:
        continue
      var oldLenA = 0
      var oldLenB = 0
      if not vertexPlacedLenFeasible(nodeIdx, curX[nodeIdx], curY[nodeIdx], oldLenA):
        continue
      if not vertexPlacedLenFeasible(otherIdx, curX[otherIdx], curY[otherIdx], oldLenB):
        continue
      let ax = curX[nodeIdx]
      let ay = curY[nodeIdx]
      let bx = curX[otherIdx]
      let by = curY[otherIdx]
      curX[nodeIdx] = bx
      curY[nodeIdx] = by
      curX[otherIdx] = ax
      curY[otherIdx] = ay
      var newLenA = 0
      var newLenB = 0
      if vertexPlacedLenFeasible(nodeIdx, bx, by, newLenA) and vertexPlacedLenFeasible(otherIdx, ax, ay, newLenB):
        let deltaLen = (newLenA + newLenB) - (oldLenA + oldLenB)
        if deltaLen <= 0 or (float64(deltaLen) < temp * 10.0 and float64(deltaLen) < -temp * ln(float64(nextRand() + 1'u64) / 18446744073709551616.0)):
          gridOwner[cellIndex(ax, ay)] = otherIdx
          gridOwner[cellIndex(bx, by)] = nodeIdx
          curLen += deltaLen
          if curLen < bestLen:
            bestLen = curLen
            saveBestComponent()
          continue
      curX[nodeIdx] = ax
      curY[nodeIdx] = ay
      curX[otherIdx] = bx
      curY[otherIdx] = by
    else:
      let oldX = curX[nodeIdx]
      let oldY = curY[nodeIdx]
      var newX = oldX
      var newY = oldY
      if moveRoll < 72:
        var medX = oldX
        var medY = oldY
        discard computeMedian(nodeIdx, medX, medY)
        let span = if isDenseSmall: 3 else: 5
        newX = medX + randInt(span) - (span shr 1)
        newY = medY + randInt(span) - (span shr 1)
      elif moveRoll < 88 and adjDeg[nodeIdx] > 0:
        let nbr = adjNode[nodeIdx][randInt(adjDeg[nodeIdx])]
        let pickCap = min(allowedCount, 4)
        let lenChoice = allowedLengths[randInt(pickCap)]
        pickDiamondPoint(curX[nbr], curY[nbr], lenChoice, newX, newY)
      else:
        if parityLocked:
          const parityDX: array[8, int] = [1, 1, -1, -1, 2, -2, 0, 0]
          const parityDY: array[8, int] = [1, -1, 1, -1, 0, 0, 2, -2]
          let dir = randInt(8)
          newX = oldX + parityDX[dir]
          newY = oldY + parityDY[dir]
        else:
          const stepDX: array[8, int] = [1, -1, 0, 0, 1, 1, -1, -1]
          const stepDY: array[8, int] = [0, 0, 1, -1, 1, -1, 1, -1]
          let dir = randInt(8)
          newX = oldX + stepDX[dir]
          newY = oldY + stepDY[dir]
      if not inBounds(newX, newY) or gridOwner[cellIndex(newX, newY)] != -1:
        continue
      var oldLen = 0
      var newLen = 0
      discard vertexPlacedLenFeasible(nodeIdx, oldX, oldY, oldLen)
      if vertexPlacedLenFeasible(nodeIdx, newX, newY, newLen):
        let deltaLen = newLen - oldLen
        if deltaLen <= 0 or (float64(deltaLen) < temp * 10.0 and float64(deltaLen) < -temp * ln(float64(nextRand() + 1'u64) / 18446744073709551616.0)):
          gridOwner[cellIndex(oldX, oldY)] = -1
          gridOwner[cellIndex(newX, newY)] = nodeIdx
          curX[nodeIdx] = newX
          curY[nodeIdx] = newY
          curLen += deltaLen
          if curLen < bestLen:
            bestLen = curLen
            saveBestComponent()
  restoreBestComponent()
  greedyTightenComponent(if totalTestCount >= 200: 1 else: 2, tightBox)
  computeComponentTotals(curViol, curLen, curCost)
  if curViol == 0 and curLen < bestLen:
    bestLen = curLen
    saveBestComponent()

proc backtrackDfs(depth: int): bool =
  if depth == compSize:
    return true
  if btNodesLeft <= 0 or caseOpsLeft <= 0:
    return false
  dec btNodesLeft
  caseOpsLeft -= 4
  var chosen = -1
  var bestPlaced = -1
  var bestDeg = -1
  for i in 0 ..< compSize:
    let nodeIdx = compNodes[i]
    if btPlaced[nodeIdx]:
      continue
    var placedNbrs = 0
    for k in 0 ..< adjDeg[nodeIdx]:
      if btPlaced[adjNode[nodeIdx][k]]:
        inc placedNbrs
    if placedNbrs > bestPlaced or (placedNbrs == bestPlaced and adjDeg[nodeIdx] > bestDeg):
      bestPlaced = placedNbrs
      bestDeg = adjDeg[nodeIdx]
      chosen = nodeIdx
  var firstNbr = -1
  var secondNbr = -1
  for k in 0 ..< adjDeg[chosen]:
    let nbr = adjNode[chosen][k]
    if btPlaced[nbr]:
      if firstNbr == -1:
        firstNbr = nbr
      elif secondNbr == -1:
        secondNbr = nbr
        break
  var localX: array[512, int]
  var localY: array[512, int]
  var candCount = 0
  if secondNbr != -1:
    let tryLens = min(allowedCount, 24)
    for ia in 0 ..< tryLens:
      let lenA = allowedLengths[ia]
      for ib in 0 ..< tryLens:
        if candCount >= 480:
          break
        let lenB = allowedLengths[ib]
        var tempCount = 0
        collectDiamondIntersections(btX[firstNbr], btY[firstNbr], lenA, btX[secondNbr], btY[secondNbr], lenB, tempCount)
        for ci in 0 ..< tempCount:
          if candCount < 512:
            localX[candCount] = candBufX[ci]
            localY[candCount] = candBufY[ci]
            inc candCount
  else:
    let tryLens = min(allowedCount, 12)
    for ia in 0 ..< tryLens:
      let radius = allowedLengths[ia]
      if radius <= 20:
        for step in 0 ..< radius:
          if candCount + 4 > 512:
            break
          localX[candCount] = btX[firstNbr] + radius - step
          localY[candCount] = btY[firstNbr] + step
          inc candCount
          localX[candCount] = btX[firstNbr] - step
          localY[candCount] = btY[firstNbr] + radius - step
          inc candCount
          localX[candCount] = btX[firstNbr] - radius + step
          localY[candCount] = btY[firstNbr] - step
          inc candCount
          localX[candCount] = btX[firstNbr] + step
          localY[candCount] = btY[firstNbr] - radius + step
          inc candCount
      else:
        for sampleIdx in 0 ..< 16:
          if candCount >= 512:
            break
          var px = 0
          var py = 0
          pickDiamondPoint(btX[firstNbr], btY[firstNbr], radius, px, py)
          localX[candCount] = px
          localY[candCount] = py
          inc candCount
  for ci in 0 ..< candCount:
    if btNodesLeft <= 0 or caseOpsLeft <= 0:
      break
    let px = localX[ci]
    let py = localY[ci]
    if not inBounds(px, py) or gridOwner[cellIndex(px, py)] != -1:
      continue
    var ok = true
    for k in 0 ..< adjDeg[chosen]:
      let nbr = adjNode[chosen][k]
      if btPlaced[nbr]:
        dec caseOpsLeft
        if not isAllowed[manhattan(px, py, btX[nbr], btY[nbr])]:
          ok = false
          break
    if not ok:
      continue
    btX[chosen] = px
    btY[chosen] = py
    btPlaced[chosen] = true
    gridOwner[cellIndex(px, py)] = chosen
    if backtrackDfs(depth + 1):
      return true
    gridOwner[cellIndex(px, py)] = -1
    btPlaced[chosen] = false
  false

proc runBacktrackComponent(nodeBudget: int): bool =
  clearCompGrid()
  for i in 0 ..< compSize:
    btPlaced[compNodes[i]] = false
  var startNode = compNodes[0]
  var bestDeg = adjDeg[startNode]
  for i in 1 ..< compSize:
    let nodeIdx = compNodes[i]
    if adjDeg[nodeIdx] > bestDeg:
      bestDeg = adjDeg[nodeIdx]
      startNode = nodeIdx
  var sx = 50
  var sy = 50
  if not findFreeNear(50, 50, sx, sy):
    return false
  btX[startNode] = sx
  btY[startNode] = sy
  btPlaced[startNode] = true
  gridOwner[cellIndex(sx, sy)] = startNode
  btNodesLeft = nodeBudget
  if backtrackDfs(1):
    for i in 0 ..< compSize:
      let nodeIdx = compNodes[i]
      bestX[nodeIdx] = btX[nodeIdx]
      bestY[nodeIdx] = btY[nodeIdx]
      curX[nodeIdx] = btX[nodeIdx]
      curY[nodeIdx] = btY[nodeIdx]
      nodePlaced[nodeIdx] = true
    return true
  for i in 0 ..< compSize:
    let nodeIdx = compNodes[i]
    if btPlaced[nodeIdx]:
      gridOwner[cellIndex(btX[nodeIdx], btY[nodeIdx])] = -1
      btPlaced[nodeIdx] = false
  false

proc solveComponent(compBudget: int, anchorX, anchorY: int): bool =
  if compSize == 2:
    let firstNode = compNodes[0]
    let secondNode = compNodes[1]
    var ax = anchorX
    var ay = anchorY
    if not findFreeNear(anchorX, anchorY, ax, ay):
      return false
    gridOwner[cellIndex(ax, ay)] = firstNode
    let lenVal = allowedLengths[0]
    var bx = -1
    var by = -1
    for step in 0 ..< lenVal:
      let triesX: array[4, int] = [ax + lenVal - step, ax - step, ax - lenVal + step, ax + step]
      let triesY: array[4, int] = [ay + step, ay + lenVal - step, ay - step, ay - lenVal + step]
      for side in 0 .. 3:
        if inBounds(triesX[side], triesY[side]) and gridOwner[cellIndex(triesX[side], triesY[side])] == -1:
          bx = triesX[side]
          by = triesY[side]
          break
      if bx != -1:
        break
    if bx == -1:
      gridOwner[cellIndex(ax, ay)] = -1
      return false
    gridOwner[cellIndex(bx, by)] = secondNode
    bestX[firstNode] = ax
    bestY[firstNode] = ay
    bestX[secondNode] = bx
    bestY[secondNode] = by
    finalX[firstNode] = ax
    finalY[firstNode] = ay
    finalX[secondNode] = bx
    finalY[secondNode] = by
    placedGlobalNodes[globalPlacedCount] = firstNode
    inc globalPlacedCount
    placedGlobalNodes[globalPlacedCount] = secondNode
    inc globalPlacedCount
    return true

  if allOdd and not checkParityBipartite(compNodes[0]):
    return false

  var maxDegNode = compNodes[0]
  var maxDeg = adjDeg[maxDegNode]
  for i in 1 ..< compSize:
    let nodeIdx = compNodes[i]
    if adjDeg[nodeIdx] > maxDeg:
      maxDeg = adjDeg[nodeIdx]
      maxDegNode = nodeIdx

  var bestViol = high(int)
  var bestLen = high(int)
  var feasible = false
  buildGreedyComponent(maxDegNode, anchorX, anchorY, false)
  var initViol = 0
  var initLen = 0
  var initCost = 0'i64
  computeComponentTotals(initViol, initLen, initCost)
  if initViol == 0:
    feasible = true
    bestViol = 0
    bestLen = initLen
    saveBestComponent()
  else:
    bestViol = initViol
    bestLen = initLen
    saveBestComponent()
    let repairBudget = max(0, max((compBudget * 6) div 10, int(caseOpsLeft div 4)))
    if caseOpsLeft > 0:
      feasible = repairFeasibilitySA(repairBudget, bestViol, bestLen)
    if not feasible and caseOpsLeft > 0:
      let restarts = 3
      for restartIdx in 0 ..< restarts:
        if caseOpsLeft <= 0:
          break
        let startPick = compNodes[randInt(compSize)]
        buildGreedyComponent(startPick, anchorX, anchorY, true)
        if caseOpsLeft > 0 and repairFeasibilitySA(max(0, repairBudget div 2), bestViol, bestLen):
          feasible = true
          break
    if not feasible and compSize <= 25 and caseOpsLeft > 0:
      feasible = runBacktrackComponent(min(maxBacktrackNodes, int(caseOpsLeft div 12)))

  if not feasible:
    clearCompGrid()
    return false

  restoreBestComponent()
  if not isSingleLen and caseOpsLeft > 0:
    let optBudget = max(0, if initViol == 0: compBudget else: compBudget div 3)
    optimizeFeasible(optBudget, bestLen)
    restoreBestComponent()

  for i in 0 ..< compSize:
    let nodeIdx = compNodes[i]
    finalX[nodeIdx] = bestX[nodeIdx]
    finalY[nodeIdx] = bestY[nodeIdx]
    placedGlobalNodes[globalPlacedCount] = nodeIdx
    inc globalPlacedCount
    nodePlaced[nodeIdx] = false
  true

proc solveCase(caseIdx: int) =
  inc caseStamp
  buildAllowedTables()
  nodeCount = nextInt()
  edgeCount = nextInt()
  for i in 0 ..< nodeCount:
    adjDeg[i] = 0
    visitedComp[i] = false
    nodePlaced[i] = false
  var hasSelfLoop = false
  for i in 0 ..< edgeCount:
    let firstNode = nextInt() - 1
    let secondNode = nextInt() - 1
    if firstNode == secondNode:
      hasSelfLoop = true
    else:
      addUndirectedEdge(firstNode, secondNode)
  if hasSelfLoop or allowedCount == 0:
    outputBuffer.add "city "
    outputBuffer.add $caseIdx
    outputBuffer.add " N\n"
    maybeFlush()
    dec remainingCases
    return

  rngState = uint64(0x9E3779B97F4A7C15'u64) xor (uint64(caseIdx) * 0xBF58476D1CE4E5B9'u64)
  if rngState == 0:
    rngState = 1
  globalPlacedCount = 0

  let fairShare = globalOpsLeft div int64(max(remainingCases, 1))
  let grantedOps = min(globalOpsLeft, min(maxPerCaseOps, fairShare))
  caseOpsLeft = grantedOps
  var activeEdgeNodes = 0
  var activeDegreeSum = 0
  for i in 0 ..< nodeCount:
    if adjDeg[i] > 0:
      inc activeEdgeNodes
      activeDegreeSum += adjDeg[i]
  let avgDeg = if activeEdgeNodes > 0: max(1, activeDegreeSum div activeEdgeNodes) else: 1
  var caseBudget = int(grantedOps div int64(max(avgDeg * 3, 6)))
  if activeEdgeNodes <= 6:
    caseBudget = min(caseBudget, 2_000)
  elif activeEdgeNodes <= 18:
    caseBudget = min(caseBudget, 6_000)
  if edgeCount == 0:
    caseBudget = 0

  var solvedAll = true

  var compAnchorX = 50
  var compAnchorY = 50
  var compCount = 0
  for startNode in 0 ..< nodeCount:
    if visitedComp[startNode] or adjDeg[startNode] == 0:
      continue
    var head = 0
    var tail = 0
    visitedComp[startNode] = true
    compQueue[tail] = startNode
    inc tail
    while head < tail:
      let cur = compQueue[head]
      inc head
      for k in 0 ..< adjDeg[cur]:
        let nbr = adjNode[cur][k]
        if not visitedComp[nbr]:
          visitedComp[nbr] = true
          compQueue[tail] = nbr
          inc tail
    compSize = tail
    for i in 0 ..< compSize:
      compNodes[i] = compQueue[i]
    let compBudget = max(200, (caseBudget * compSize) div max(activeEdgeNodes, 1))
    if compCount > 0:
      let gridCol = compCount mod 4
      let gridRow = compCount div 4
      compAnchorX = 15 + gridCol * 24
      compAnchorY = 15 + (gridRow mod 4) * 24
    if not solveComponent(compBudget, compAnchorX, compAnchorY):
      solvedAll = false
      break
    inc compCount

  if solvedAll:
    var freeX = 0
    var freeY = 0
    for i in 0 ..< nodeCount:
      if adjDeg[i] == 0:
        while gridOwner[cellIndex(freeX, freeY)] != -1:
          inc freeY
          if freeY >= gridSide:
            freeY = 0
            inc freeX
        finalX[i] = freeX
        finalY[i] = freeY
        gridOwner[cellIndex(freeX, freeY)] = i
        placedGlobalNodes[globalPlacedCount] = i
        inc globalPlacedCount
    outputBuffer.add "city "
    outputBuffer.add $caseIdx
    outputBuffer.add " Y\n"
    for i in 0 ..< nodeCount:
      outputBuffer.add $finalX[i]
      outputBuffer.add ' '
      outputBuffer.add $finalY[i]
      outputBuffer.add '\n'
  else:
    outputBuffer.add "city "
    outputBuffer.add $caseIdx
    outputBuffer.add " N\n"
  clearGlobalGrid()
  maybeFlush()
  let spentOps = grantedOps - caseOpsLeft
  if spentOps > 0:
    globalOpsLeft = max(0'i64, globalOpsLeft - spentOps)
  dec remainingCases

for i in 0 ..< gridArea:
  gridOwner[i] = -1

readAllInput()
let testCount = nextInt()
totalTestCount = testCount
globalOpsLeft = totalEdgeBudget
remainingCases = testCount
for caseIdx in 1 .. testCount:
  solveCase(caseIdx)
flushOutput()
