{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxGridDim = 50
  maxStride = 52
  maxPadCells = maxStride * maxStride
  maxBombs = 250
  maxDinicNodes = 2 * maxPadCells + 2
  maxDinicEdges = 50000
  waveInf = 10000
  flowInf = 1000000
  terrainWater = 0'u8
  terrainGrass = 1'u8
  terrainBuilding = 2'u8
  terrainFire = 3'u8
  savedScoreWeight = 1000000000'i64
  buildingDelayWeight = 1000'i64
  maxCandPool = 48
  totalBudgetWeight = 420000000'i64
  maxEvalPerCity = 4000
  minEvalPerCity = 180

var
  inputData: string
  scanPos: int
  outputBuffer: string

  cityDim: int
  bombLimit: int
  horizonMins: int
  startCol: int
  startRow: int
  startCell: int
  gridStride: int
  padCellCount: int
  maxWave: int
  totalBuildings: int
  freeBuildings: int
  activeCellCount: int
  fireCellCount: int

  cellRow: array[maxPadCells, int16]
  cellCol: array[maxPadCells, int16]
  terrain: array[maxPadCells, uint8]
  baseWave: array[maxPadCells, int16]
  startDist: array[maxPadCells, int16]
  bombWave: array[maxPadCells, int16]
  isBombed: array[maxPadCells, uint8]
  isReachable: array[maxPadCells, uint8]
  burnWaveArr: array[maxPadCells, int16]
  visitStamp: array[maxPadCells, int32]
  markStamp: array[maxPadCells, int32]
  curVisitStamp: int32
  curMarkStamp: int32

  fireList: array[maxPadCells, int16]
  queueBuf: array[maxPadCells, int16]
  candidateBuf: array[maxPadCells, int16]
  candidateScore: array[maxPadCells, int32]
  dirOffset: array[4, int]
  diagOffset: array[4, int]

  rngState: uint64
  evalUsed: int
  evalBudget: int

  bestPlan: array[maxBombs, int16]
  bestPlanLen: int
  bestSaved: int
  bestFitness: int64

  workPlan: array[maxBombs, int16]
  workPlanLen: int
  trialPlan: array[maxBombs, int16]
  trialPlanLen: int
  seedPlan: array[maxBombs, int16]
  seedPlanLen: int
  leakCells: array[maxPadCells, int16]
  leakCount: int

  dinicHead: array[maxDinicNodes, int32]
  dinicTo: array[maxDinicEdges, int16]
  dinicCap: array[maxDinicEdges, int16]
  dinicNext: array[maxDinicEdges, int32]
  dinicLevel: array[maxDinicNodes, int16]
  dinicIter: array[maxDinicNodes, int32]
  dinicQueue: array[maxDinicNodes, int16]
  dinicEdgeCount: int
  dinicNodeCount: int
  dinicSource: int
  dinicSink: int
  cutBuf: array[maxBombs, int16]
  cutLen: int

  evalSaved: int
  evalFitness: int64
  evalEndTime: int

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendText(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc appendChar(ch: char) =
  outputBuffer.add ch
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc appendInt(value: int) =
  outputBuffer.add $value
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc readAllInput() =
  var lineBuf = ""
  while readLine(stdin, lineBuf):
    inputData.add lineBuf
    inputData.add '\n'

proc skipSpaces() =
  let dataLen = inputData.len
  while scanPos < dataLen and ord(inputData[scanPos]) <= 32:
    inc scanPos

proc nextInt(): int =
  skipSpaces()
  let dataLen = inputData.len
  var signVal = 1
  if scanPos < dataLen and inputData[scanPos] == '-':
    signVal = -1
    inc scanPos
  var resultVal = 0
  while scanPos < dataLen:
    let digitVal = ord(inputData[scanPos]) - firstDigitValue
    if digitVal < 0 or digitVal > 9:
      break
    resultVal = resultVal * 10 + digitVal
    inc scanPos
  result = resultVal * signVal

proc nextChar(): char =
  skipSpaces()
  if scanPos < inputData.len:
    result = inputData[scanPos]
    inc scanPos
  else:
    result = 'w'

proc nextRand(): uint64 =
  var state = rngState
  state = state xor (state shl 13)
  state = state xor (state shr 7)
  state = state xor (state shl 17)
  rngState = state
  result = state

proc randBound(limitVal: int): int =
  if limitVal <= 1:
    return 0
  result = int(nextRand() mod uint64(limitVal))

proc cellDist(cellA: int, cellB: int): int =
  result = abs(int(cellRow[cellA]) - int(cellRow[cellB])) + abs(int(cellCol[cellA]) - int(cellCol[cellB]))

proc bumpVisitStamp() =
  inc curVisitStamp
  if curVisitStamp >= 2000000000'i32:
    for i in 0 ..< maxPadCells:
      visitStamp[i] = 0
    curVisitStamp = 1

proc bumpMarkStamp() =
  inc curMarkStamp
  if curMarkStamp >= 2000000000'i32:
    for i in 0 ..< maxPadCells:
      markStamp[i] = 0
    curMarkStamp = 1

proc waterOrthCount(cellIdx: int): int =
  var count = 0
  for i in 0 ..< 4:
    if terrain[cellIdx + dirOffset[i]] == terrainWater:
      inc count
  result = count

proc waterDiagCount(cellIdx: int): int =
  var count = 0
  for i in 0 ..< 4:
    if terrain[cellIdx + diagOffset[i]] == terrainWater:
      inc count
  result = count

proc canPassFire(cellIdx: int): bool =
  if terrain[cellIdx] == terrainWater:
    return false
  if baseWave[cellIdx] >= maxWave:
    return false
  var nonFireNeighbor = 0
  for i in 0 ..< 4:
    let nb = cellIdx + dirOffset[i]
    if terrain[nb] != terrainWater and terrain[nb] != terrainFire:
      inc nonFireNeighbor
  result = nonFireNeighbor > 0

proc loadCity(cityIdx: int) =
  cityDim = nextInt()
  bombLimit = nextInt()
  horizonMins = nextInt()
  startCol = nextInt()
  startRow = nextInt()
  gridStride = cityDim + 2
  padCellCount = gridStride * gridStride
  dirOffset[0] = -gridStride
  dirOffset[1] = gridStride
  dirOffset[2] = -1
  dirOffset[3] = 1
  diagOffset[0] = -gridStride - 1
  diagOffset[1] = -gridStride + 1
  diagOffset[2] = gridStride - 1
  diagOffset[3] = gridStride + 1
  if horizonMins <= 0:
    maxWave = 0
  else:
    maxWave = (horizonMins - 1) div 2
  for i in 0 ..< padCellCount:
    terrain[i] = terrainWater
    baseWave[i] = waveInf
    bombWave[i] = waveInf
    isBombed[i] = 0
    isReachable[i] = 0
  totalBuildings = 0
  fireCellCount = 0
  for row in 1 .. cityDim:
    let rowBase = row * gridStride
    for col in 1 .. cityDim:
      let cellIdx = rowBase + col
      cellRow[cellIdx] = int16(row)
      cellCol[cellIdx] = int16(col)
      let ch = nextChar()
      if ch == 'b':
        terrain[cellIdx] = terrainBuilding
        inc totalBuildings
      elif ch == 'g':
        terrain[cellIdx] = terrainGrass
      elif ch == 'f':
        terrain[cellIdx] = terrainFire
        fireList[fireCellCount] = int16(cellIdx)
        inc fireCellCount
      else:
        terrain[cellIdx] = terrainWater
  startCell = startRow * gridStride + startCol
  var qHead = 0
  var qTail = 0
  for i in 0 ..< fireCellCount:
    let fCell = int(fireList[i])
    baseWave[fCell] = 0
    queueBuf[qTail] = int16(fCell)
    inc qTail
  while qHead < qTail:
    let cur = int(queueBuf[qHead])
    inc qHead
    let curWave = int(baseWave[cur])
    if curWave >= maxWave:
      continue
    let nxtWave = curWave + 1
    for i in 0 ..< 4:
      let nb = cur + dirOffset[i]
      if terrain[nb] != terrainWater and baseWave[nb] == waveInf:
        baseWave[nb] = int16(nxtWave)
        queueBuf[qTail] = int16(nb)
        inc qTail
  freeBuildings = 0
  activeCellCount = 0
  for row in 1 .. cityDim:
    let rowBase = row * gridStride
    for col in 1 .. cityDim:
      let cellIdx = rowBase + col
      let distFromStart = abs(row - startRow) + abs(col - startCol)
      startDist[cellIdx] = int16(distFromStart)
      if terrain[cellIdx] == terrainBuilding and baseWave[cellIdx] > maxWave:
        inc freeBuildings
      if terrain[cellIdx] != terrainWater and baseWave[cellIdx] < maxWave and distFromStart + 1 <= horizonMins:
        if (distFromStart + 2) div 2 <= maxWave and canPassFire(cellIdx):
          isReachable[cellIdx] = 1
          inc activeCellCount
  rngState = 0x9E3779B97F4A7C15'u64 xor (uint64(cityIdx) * 0xBF58476D1CE4E5B9'u64) xor (uint64(cityDim) * 0x94D049BB133111EB'u64)
  if rngState == 0'u64:
    rngState = 0xD1B54A32D192ED03'u64

proc evaluateSequence(planArr: openArray[int16], planLen: int, horizonWave: int, collectLeaks: bool) =
  inc evalUsed
  var curPos = startCell
  var curTime = 0
  var bombedBuildings = 0
  var appliedLen = 0
  for i in 0 ..< planLen:
    let target = int(planArr[i])
    if isBombed[target] != 0:
      continue
    let arriveTime = curTime + cellDist(curPos, target) + 1
    if arriveTime > horizonMins:
      break
    curTime = arriveTime
    curPos = target
    isBombed[target] = 1
    let bWave = (arriveTime + 1) div 2
    bombWave[target] = int16(bWave)
    if terrain[target] == terrainBuilding:
      inc bombedBuildings
    candidateBuf[appliedLen] = int16(target)
    inc appliedLen
  bumpVisitStamp()
  let stamp = curVisitStamp
  var qHead = 0
  var qTail = 0
  for i in 0 ..< fireCellCount:
    let fCell = int(fireList[i])
    visitStamp[fCell] = stamp
    burnWaveArr[fCell] = 0
    queueBuf[qTail] = int16(fCell)
    inc qTail
  var burnedBuildings = 0
  var buildingDelaySum = 0'i64
  var grassDelaySum = 0'i64
  if collectLeaks:
    leakCount = 0
  while qHead < qTail:
    let cur = int(queueBuf[qHead])
    inc qHead
    let curWave = int(burnWaveArr[cur])
    if curWave >= horizonWave:
      continue
    let nxtWave = curWave + 1
    if nxtWave >= int(bombWave[cur]):
      continue
    for i in 0 ..< 4:
      let nb = cur + dirOffset[i]
      if terrain[nb] == terrainWater:
        continue
      if visitStamp[nb] == stamp:
        continue
      if nxtWave >= int(bombWave[nb]):
        continue
      visitStamp[nb] = stamp
      burnWaveArr[nb] = int16(nxtWave)
      queueBuf[qTail] = int16(nb)
      inc qTail
      if isBombed[nb] == 0:
        if terrain[nb] == terrainBuilding:
          inc burnedBuildings
          let baseVal = min(int(baseWave[nb]), horizonWave + 1)
          buildingDelaySum += int64(nxtWave - baseVal)
        else:
          let baseVal = min(int(baseWave[nb]), horizonWave + 1)
          grassDelaySum += int64(nxtWave - baseVal)
  let savedCount = totalBuildings - bombedBuildings - burnedBuildings
  if collectLeaks:
    let capWave = horizonWave + 1
    for i in 0 ..< qTail:
      let cur = int(queueBuf[i])
      if isReachable[cur] != 0 and isBombed[cur] == 0:
        let curW = int(burnWaveArr[cur])
        if curW < horizonWave:
          var leaksToBuilding = false
          var leaksForward = false
          for d in 0 ..< 4:
            let nb = cur + dirOffset[d]
            if terrain[nb] != terrainWater and visitStamp[nb] == stamp and int(burnWaveArr[nb]) > curW:
              leaksForward = true
              if terrain[nb] == terrainBuilding:
                leaksToBuilding = true
          if leaksToBuilding or leaksForward:
            leakCells[leakCount] = int16(cur)
            inc leakCount
    discard capWave
  for i in 0 ..< appliedLen:
    let target = int(candidateBuf[i])
    isBombed[target] = 0
    bombWave[target] = waveInf
  let bonusDelay = int64(totalBuildings - bombedBuildings - burnedBuildings) * int64(horizonWave + 2)
  evalSaved = savedCount
  evalEndTime = curTime
  evalFitness = int64(savedCount) * savedScoreWeight + (buildingDelaySum + bonusDelay) * buildingDelayWeight + grassDelaySum

proc computePlanEndTime(planArr: openArray[int16], planLen: int): int =
  var curPos = startCell
  var curTime = 0
  for i in 0 ..< planLen:
    let target = int(planArr[i])
    curTime += cellDist(curPos, target) + 1
    curPos = target
  result = curTime

proc isPlanFeasible(planArr: openArray[int16], planLen: int): bool =
  if planLen > bombLimit:
    return false
  result = computePlanEndTime(planArr, planLen) <= horizonMins

proc copyPlan(dstArr: var array[maxBombs, int16], dstLen: var int, srcArr: openArray[int16], srcLen: int) =
  dstLen = srcLen
  for i in 0 ..< srcLen:
    dstArr[i] = srcArr[i]

proc updateBest(planArr: openArray[int16], planLen: int) =
  var cleanLen = 0
  var curPos = startCell
  var curTime = 0
  bumpMarkStamp()
  let stamp = curMarkStamp
  for i in 0 ..< planLen:
    if cleanLen >= bombLimit:
      break
    let target = int(planArr[i])
    if markStamp[target] == stamp:
      continue
    let arriveTime = curTime + cellDist(curPos, target) + 1
    if arriveTime > horizonMins:
      continue
    markStamp[target] = stamp
    trialPlan[cleanLen] = int16(target)
    inc cleanLen
    curTime = arriveTime
    curPos = target
  evaluateSequence(trialPlan, cleanLen, maxWave, false)
  if evalSaved > bestSaved or (evalSaved == bestSaved and (cleanLen < bestPlanLen or (cleanLen == bestPlanLen and evalFitness > bestFitness))):
    bestSaved = evalSaved
    bestFitness = evalFitness
    copyPlan(bestPlan, bestPlanLen, trialPlan, cleanLen)

proc dinicAddEdge(srcNode: int, dstNode: int, capVal: int) =
  dinicTo[dinicEdgeCount] = int16(dstNode)
  dinicCap[dinicEdgeCount] = int16(capVal)
  dinicNext[dinicEdgeCount] = dinicHead[srcNode]
  dinicHead[srcNode] = int32(dinicEdgeCount)
  inc dinicEdgeCount
  dinicTo[dinicEdgeCount] = int16(srcNode)
  dinicCap[dinicEdgeCount] = 0
  dinicNext[dinicEdgeCount] = dinicHead[dstNode]
  dinicHead[dstNode] = int32(dinicEdgeCount)
  inc dinicEdgeCount

proc dinicBfs(): bool =
  for i in 0 ..< dinicNodeCount:
    dinicLevel[i] = -1
  var qHead = 0
  var qTail = 0
  dinicLevel[dinicSource] = 0
  dinicQueue[qTail] = int16(dinicSource)
  inc qTail
  while qHead < qTail:
    let cur = int(dinicQueue[qHead])
    inc qHead
    var edgeIdx = dinicHead[cur]
    while edgeIdx != -1:
      if dinicCap[edgeIdx] > 0:
        let nxt = int(dinicTo[edgeIdx])
        if dinicLevel[nxt] == -1:
          dinicLevel[nxt] = dinicLevel[cur] + 1
          if nxt == dinicSink:
            return true
          dinicQueue[qTail] = int16(nxt)
          inc qTail
      edgeIdx = dinicNext[edgeIdx]
  result = dinicLevel[dinicSink] != -1

proc dinicDfs(cur: int, pushedCap: int): int =
  if cur == dinicSink:
    return pushedCap
  var edgeIdx = dinicIter[cur]
  while edgeIdx != -1:
    dinicIter[cur] = edgeIdx
    let nxt = int(dinicTo[edgeIdx])
    if dinicCap[edgeIdx] > 0 and dinicLevel[nxt] == dinicLevel[cur] + 1:
      let subPush = min(pushedCap, int(dinicCap[edgeIdx]))
      let sent = dinicDfs(nxt, subPush)
      if sent > 0:
        dinicCap[edgeIdx] = int16(int(dinicCap[edgeIdx]) - sent)
        let revIdx = edgeIdx xor 1
        dinicCap[revIdx] = int16(int(dinicCap[revIdx]) + sent)
        return sent
    edgeIdx = dinicNext[edgeIdx]
  result = 0

proc runCutStrategy(targetMinWave: int, targetMode: int) =
  if bombLimit <= 0 or activeCellCount == 0:
    return
  let strideSq = padCellCount
  dinicSource = 2 * strideSq
  dinicSink = 2 * strideSq + 1
  dinicNodeCount = 2 * strideSq + 2
  dinicEdgeCount = 0
  for i in 0 ..< dinicNodeCount:
    dinicHead[i] = -1
  var targetCount = 0
  var bestRow = 0
  var bestCol = 0
  if targetMode == 2:
    var sumRow = 0
    var sumCol = 0
    for i in 0 ..< fireCellCount:
      let fCell = int(fireList[i])
      sumRow += int(cellRow[fCell])
      sumCol += int(cellCol[fCell])
    let fireCenterRow = sumRow div max(fireCellCount, 1)
    let fireCenterCol = sumCol div max(fireCellCount, 1)
    bestRow = if fireCenterRow * 2 <= cityDim: cityDim else: 1
    bestCol = if fireCenterCol * 2 <= cityDim: cityDim else: 1
  for row in 1 .. cityDim:
    let rowBase = row * gridStride
    for col in 1 .. cityDim:
      let cellIdx = rowBase + col
      if terrain[cellIdx] == terrainWater or baseWave[cellIdx] > maxWave:
        continue
      let inNode = cellIdx
      let outNode = strideSq + cellIdx
      let earliestWave = (int(startDist[cellIdx]) + 2) div 2
      let vCap = if isReachable[cellIdx] != 0 and earliestWave <= int(baseWave[cellIdx]) + 1: 1 else: flowInf
      dinicAddEdge(inNode, outNode, vCap)
      if terrain[cellIdx] == terrainFire:
        dinicAddEdge(dinicSource, inNode, flowInf)
      var isTarget = false
      if terrain[cellIdx] == terrainBuilding and int(baseWave[cellIdx]) >= targetMinWave:
        if targetMode == 0:
          isTarget = true
        elif targetMode == 1:
          isTarget = true
        else:
          let distCorner = abs(row - bestRow) + abs(col - bestCol)
          if distCorner <= cityDim:
            isTarget = true
      if isTarget:
        dinicAddEdge(outNode, dinicSink, flowInf)
        inc targetCount
  if targetCount == 0:
    return
  for row in 1 .. cityDim:
    let rowBase = row * gridStride
    for col in 1 .. cityDim:
      let cellIdx = rowBase + col
      if terrain[cellIdx] == terrainWater or baseWave[cellIdx] > maxWave:
        continue
      let outNode = strideSq + cellIdx
      for d in 0 ..< 4:
        let nb = cellIdx + dirOffset[d]
        if terrain[nb] != terrainWater and baseWave[nb] <= maxWave:
          dinicAddEdge(outNode, nb, flowInf)
  var totalFlow = 0
  let flowCap = min(bombLimit, maxBombs)
  while totalFlow <= flowCap and dinicBfs():
    for i in 0 ..< dinicNodeCount:
      dinicIter[i] = dinicHead[i]
    while totalFlow <= flowCap:
      let pushed = dinicDfs(dinicSource, flowCap + 1 - totalFlow)
      if pushed == 0:
        break
      totalFlow += pushed
  if totalFlow == 0 or totalFlow > flowCap:
    return
  cutLen = 0
  for row in 1 .. cityDim:
    let rowBase = row * gridStride
    for col in 1 .. cityDim:
      let cellIdx = rowBase + col
      if isReachable[cellIdx] != 0 and dinicLevel[cellIdx] != -1 and dinicLevel[strideSq + cellIdx] == -1:
        if cutLen < bombLimit:
          cutBuf[cutLen] = int16(cellIdx)
          inc cutLen
  if cutLen == 0:
    return
  var usedCut: array[maxBombs, uint8]
  for i in 0 ..< cutLen:
    usedCut[i] = 0
  var curPos = startCell
  var curTime = 0
  seedPlanLen = 0
  for step in 0 ..< cutLen:
    var pickIdx = -1
    var bestMetric = 1000000000
    for i in 0 ..< cutLen:
      if usedCut[i] != 0:
        continue
      let target = int(cutBuf[i])
      let moveDist = cellDist(curPos, target)
      let arriveTime = curTime + moveDist + 1
      if arriveTime > horizonMins:
        continue
      let bWave = (arriveTime + 1) div 2
      let latePenalty = if bWave > int(baseWave[target]) + 1: 100000 else: 0
      let metric = latePenalty + int(baseWave[target]) * 6 + moveDist * 2 - waterDiagCount(target)
      if metric < bestMetric:
        bestMetric = metric
        pickIdx = i
    if pickIdx == -1:
      break
    usedCut[pickIdx] = 1
    let target = int(cutBuf[pickIdx])
    curTime += cellDist(curPos, target) + 1
    curPos = target
    seedPlan[seedPlanLen] = int16(target)
    inc seedPlanLen
  updateBest(seedPlan, seedPlanLen)

proc runGreedyStrategy(modeVal: int, virtualMaxWave: int, stepLimit: int) =
  workPlanLen = 0
  var curPos = startCell
  var curTime = 0
  let poolCap = max(8, min(maxCandPool, stepLimit))
  var stepBudget = min(bombLimit, maxBombs)
  for step in 0 ..< stepBudget:
    if evalUsed >= evalBudget:
      break
    evaluateSequence(workPlan, workPlanLen, virtualMaxWave, true)
    let curFit = evalFitness
    let curSaved = evalSaved
    var poolLen = 0
    for i in 0 ..< leakCount:
      let cellIdx = int(leakCells[i])
      let moveDist = cellDist(curPos, cellIdx)
      let arriveTime = curTime + moveDist + 1
      if arriveTime > horizonMins:
        continue
      let bWave = (arriveTime + 1) div 2
      if bWave > maxWave:
        continue
      let wOrth = waterOrthCount(cellIdx)
      if wOrth >= 3:
        continue
      let wDiag = waterDiagCount(cellIdx)
      let bPenalty = if terrain[cellIdx] == terrainBuilding: 18 else: 0
      let slack = int(baseWave[cellIdx]) * 2 + 1 - arriveTime
      var prio = 0
      if modeVal == 0:
        prio = wDiag * 45 + wOrth * 30 - moveDist * 16 - bPenalty - int(baseWave[cellIdx]) * 8
        if slack >= 0:
          prio += 35
      elif modeVal == 1:
        prio = wDiag * 90 + wOrth * 60 - moveDist * 10 - bPenalty
        if slack >= 0:
          prio += 20
      else:
        prio = -moveDist * 28 + wDiag * 30 + wOrth * 25 - bPenalty - int(burnWaveArr[cellIdx]) * 6
        if workPlanLen > 0 and cellDist(int(workPlan[workPlanLen - 1]), cellIdx) <= 2:
          prio += 65
        if slack >= 0:
          prio += 40
      var insertPos = poolLen
      if poolLen < poolCap:
        inc poolLen
      elif prio <= int(candidateScore[poolCap - 1]):
        continue
      else:
        insertPos = poolCap - 1
      while insertPos > 0 and prio > int(candidateScore[insertPos - 1]):
        candidateBuf[insertPos] = candidateBuf[insertPos - 1]
        candidateScore[insertPos] = candidateScore[insertPos - 1]
        dec insertPos
      candidateBuf[insertPos] = int16(cellIdx)
      candidateScore[insertPos] = int32(prio)
    if poolLen == 0:
      break
    var bestCand = -1
    var bestCandRatio = -1000000000000'i64
    var bestCandFit = curFit
    var bestCandSaved = curSaved
    for i in 0 ..< poolLen:
      if evalUsed >= evalBudget:
        break
      let cellIdx = int(candidateBuf[i])
      let moveDist = cellDist(curPos, cellIdx) + 1
      workPlan[workPlanLen] = int16(cellIdx)
      evaluateSequence(workPlan, workPlanLen + 1, virtualMaxWave, false)
      let deltaFit = evalFitness - curFit
      let deltaSaved = evalSaved - curSaved
      var ratio = deltaFit div int64(moveDist + (if modeVal == 1: 2 else: 1))
      if modeVal == 1:
        ratio += int64(waterDiagCount(cellIdx) + waterOrthCount(cellIdx)) * 200'i64
      if deltaFit > 0 and (bestCand == -1 or deltaSaved > bestCandSaved - curSaved + 1 or ratio > bestCandRatio):
        bestCand = cellIdx
        bestCandRatio = ratio
        bestCandFit = evalFitness
        bestCandSaved = evalSaved
    if bestCand == -1:
      let fallback = int(candidateBuf[0])
      if step < 4 and curTime + cellDist(curPos, fallback) + 1 <= horizonMins:
        bestCand = fallback
      else:
        break
    workPlan[workPlanLen] = int16(bestCand)
    inc workPlanLen
    curTime += cellDist(curPos, bestCand) + 1
    curPos = bestCand
    discard bestCandFit
    updateBest(workPlan, workPlanLen)

proc runFrontChaseStrategy(preferDiag: bool) =
  workPlanLen = 0
  var curPos = startCell
  var curTime = 0
  let stepBudget = min(bombLimit, maxBombs)
  for step in 0 ..< stepBudget:
    if evalUsed >= evalBudget:
      break
    evaluateSequence(workPlan, workPlanLen, maxWave, true)
    if leakCount == 0:
      break
    var pickCell = -1
    var bestScore = -1000000000
    for i in 0 ..< leakCount:
      let cellIdx = int(leakCells[i])
      let moveDist = cellDist(curPos, cellIdx)
      let arriveTime = curTime + moveDist + 1
      if arriveTime > horizonMins:
        continue
      let bWave = (arriveTime + 1) div 2
      let curBurn = int(burnWaveArr[cellIdx])
      if bWave > curBurn + 1:
        continue
      let wOrth = waterOrthCount(cellIdx)
      if wOrth >= 3:
        continue
      let wDiag = waterDiagCount(cellIdx)
      var adjBomb = 0
      if workPlanLen > 0:
        let prevDist = cellDist(int(workPlan[workPlanLen - 1]), cellIdx)
        if prevDist == 1:
          adjBomb = 3
        elif prevDist == 2:
          adjBomb = 5
      var metric = adjBomb * 25 - moveDist * 18 - curBurn * 12
      if preferDiag:
        metric += wDiag * 70 + wOrth * 55
      else:
        metric += wOrth * 50 + wDiag * 30
      if terrain[cellIdx] == terrainGrass:
        metric += 20
      if metric > bestScore:
        bestScore = metric
        pickCell = cellIdx
    if pickCell == -1:
      break
    workPlan[workPlanLen] = int16(pickCell)
    inc workPlanLen
    curTime += cellDist(curPos, pickCell) + 1
    curPos = pickCell
    updateBest(workPlan, workPlanLen)

proc runDiamondRingStrategy() =
  if fireCellCount > 8 or bombLimit < 4:
    return
  var minRow = cityDim + 1
  var maxRow = 0
  var minCol = cityDim + 1
  var maxCol = 0
  for i in 0 ..< fireCellCount:
    let fCell = int(fireList[i])
    let row = int(cellRow[fCell])
    let col = int(cellCol[fCell])
    if row < minRow: minRow = row
    if row > maxRow: maxRow = row
    if col < minCol: minCol = col
    if col > maxCol: maxCol = col
  let maxRadius = min(maxWave - 1, bombLimit div 2 + 2)
  for radius in 1 .. maxRadius:
    if evalUsed >= evalBudget:
      break
    var ringLen = 0
    for row in 1 .. cityDim:
      let rowBase = row * gridStride
      for col in 1 .. cityDim:
        let cellIdx = rowBase + col
        if isReachable[cellIdx] == 0:
          continue
        if int(baseWave[cellIdx]) != radius:
          continue
        var hasHigher = false
        for d in 0 ..< 4:
          let nb = cellIdx + dirOffset[d]
          if terrain[nb] != terrainWater and int(baseWave[nb]) > radius:
            hasHigher = true
        if hasHigher and ringLen < bombLimit:
          cutBuf[ringLen] = int16(cellIdx)
          inc ringLen
    if ringLen == 0 or ringLen > bombLimit:
      continue
    var usedFlag: array[maxBombs, uint8]
    for i in 0 ..< ringLen:
      usedFlag[i] = 0
    var curPos = startCell
    var curTime = 0
    seedPlanLen = 0
    var feasible = true
    for step in 0 ..< ringLen:
      var pickIdx = -1
      var bestDist = 1000000
      for i in 0 ..< ringLen:
        if usedFlag[i] != 0:
          continue
        let target = int(cutBuf[i])
        let moveDist = cellDist(curPos, target)
        if moveDist < bestDist:
          bestDist = moveDist
          pickIdx = i
      if pickIdx == -1:
        feasible = false
        break
      let target = int(cutBuf[pickIdx])
      let arriveTime = curTime + bestDist + 1
      if arriveTime > horizonMins or (arriveTime + 1) div 2 > radius + 1:
        feasible = false
        break
      usedFlag[pickIdx] = 1
      curTime = arriveTime
      curPos = target
      seedPlan[seedPlanLen] = int16(target)
      inc seedPlanLen
    if feasible and seedPlanLen > 0:
      updateBest(seedPlan, seedPlanLen)

proc optimizeOrderAndTrim(planArr: var array[maxBombs, int16], planLen: var int) =
  if planLen == 0:
    return
  evaluateSequence(planArr, planLen, maxWave, false)
  var curSaved = evalSaved
  var curFit = evalFitness
  var improved = true
  while improved and evalUsed < evalBudget:
    improved = false
    var removeIdx = planLen - 1
    while removeIdx >= 0 and evalUsed < evalBudget:
      var tmpLen = 0
      for i in 0 ..< planLen:
        if i != removeIdx:
          trialPlan[tmpLen] = planArr[i]
          inc tmpLen
      evaluateSequence(trialPlan, tmpLen, maxWave, false)
      if evalSaved > curSaved or (evalSaved == curSaved and (tmpLen < planLen or evalFitness > curFit)):
        copyPlan(planArr, planLen, trialPlan, tmpLen)
        curSaved = evalSaved
        curFit = evalFitness
        improved = true
        break
      dec removeIdx
  var curTime = computePlanEndTime(planArr, planLen)
  var swapPass = 0
  while swapPass < 2 and planLen >= 2 and evalUsed < evalBudget:
    inc swapPass
    var didSwap = false
    for i in 0 ..< planLen:
      for j in i + 1 ..< planLen:
        if evalUsed >= evalBudget:
          break
        swap(planArr[i], planArr[j])
        let newTime = computePlanEndTime(planArr, planLen)
        if newTime <= horizonMins:
          evaluateSequence(planArr, planLen, maxWave, false)
          if evalSaved > curSaved or (evalSaved == curSaved and (evalFitness > curFit or (evalFitness == curFit and newTime < curTime))):
            curSaved = evalSaved
            curFit = evalFitness
            curTime = newTime
            didSwap = true
          else:
            swap(planArr[i], planArr[j])
        else:
          swap(planArr[i], planArr[j])
    if not didSwap:
      break
  updateBest(planArr, planLen)

proc runLocalSearch() =
  copyPlan(workPlan, workPlanLen, bestPlan, bestPlanLen)
  if workPlanLen == 0 and bombLimit == 0:
    return
  optimizeOrderAndTrim(workPlan, workPlanLen)
  var curSaved = bestSaved
  var curFit = bestFitness
  var stallCount = 0
  while evalUsed < evalBudget and stallCount < 160:
    copyPlan(trialPlan, trialPlanLen, bestPlan, bestPlanLen)
    let moveType = randBound(100)
    if moveType < 32 and trialPlanLen < bombLimit:
      evaluateSequence(trialPlan, trialPlanLen, maxWave, true)
      if leakCount == 0:
        inc stallCount
        continue
      let newCell = int(leakCells[randBound(leakCount)])
      var dupFound = false
      for i in 0 ..< trialPlanLen:
        if int(trialPlan[i]) == newCell:
          dupFound = true
          break
      if dupFound:
        inc stallCount
        continue
      let pos = randBound(trialPlanLen + 1)
      var i = trialPlanLen
      while i > pos:
        trialPlan[i] = trialPlan[i - 1]
        dec i
      trialPlan[pos] = int16(newCell)
      inc trialPlanLen
    elif moveType < 68 and trialPlanLen > 0:
      let pos = randBound(trialPlanLen)
      let oldCell = int(trialPlan[pos])
      var newCell = oldCell
      if randBound(2) == 0:
        let offIdx = randBound(8)
        if offIdx < 4:
          newCell = oldCell + dirOffset[offIdx]
        else:
          newCell = oldCell + diagOffset[offIdx - 4]
      else:
        evaluateSequence(trialPlan, trialPlanLen, maxWave, true)
        if leakCount > 0:
          newCell = int(leakCells[randBound(leakCount)])
      if newCell < 0 or newCell >= padCellCount or isReachable[newCell] == 0:
        inc stallCount
        continue
      var dupFound = false
      for i in 0 ..< trialPlanLen:
        if i != pos and int(trialPlan[i]) == newCell:
          dupFound = true
          break
      if dupFound:
        inc stallCount
        continue
      trialPlan[pos] = int16(newCell)
    elif moveType < 88 and trialPlanLen >= 2:
      let posA = randBound(trialPlanLen)
      let posB = randBound(trialPlanLen)
      if posA == posB:
        inc stallCount
        continue
      if randBound(2) == 0:
        swap(trialPlan[posA], trialPlan[posB])
      else:
        var leftIdx = min(posA, posB)
        var rightIdx = max(posA, posB)
        while leftIdx < rightIdx:
          swap(trialPlan[leftIdx], trialPlan[rightIdx])
          inc leftIdx
          dec rightIdx
    else:
      if trialPlanLen > 0:
        let pos = randBound(trialPlanLen)
        for i in pos ..< trialPlanLen - 1:
          trialPlan[i] = trialPlan[i + 1]
        dec trialPlanLen
    if not isPlanFeasible(trialPlan, trialPlanLen):
      inc stallCount
      continue
    evaluateSequence(trialPlan, trialPlanLen, maxWave, false)
    if evalSaved > curSaved or (evalSaved == curSaved and (trialPlanLen < bestPlanLen or (trialPlanLen == bestPlanLen and evalFitness > curFit))):
      curSaved = evalSaved
      curFit = evalFitness
      bestSaved = evalSaved
      bestFitness = evalFitness
      copyPlan(bestPlan, bestPlanLen, trialPlan, trialPlanLen)
      stallCount = 0
    else:
      inc stallCount
  copyPlan(workPlan, workPlanLen, bestPlan, bestPlanLen)
  optimizeOrderAndTrim(workPlan, workPlanLen)

proc emitCityOutput(cityIdx: int) =
  if bestSaved <= 0:
    appendText "city "
    appendInt cityIdx
    appendText " N\n"
    return
  appendText "city "
  appendInt cityIdx
  appendText " Y\n"
  var curRow = startRow
  var curCol = startCol
  var written = 0
  for i in 0 ..< bestPlanLen:
    let target = int(bestPlan[i])
    let tgtRow = int(cellRow[target])
    let tgtCol = int(cellCol[target])
    while curRow > tgtRow:
      appendChar 'N'
      dec curRow
      inc written
    while curRow < tgtRow:
      appendChar 'S'
      inc curRow
      inc written
    while curCol > tgtCol:
      appendChar 'W'
      dec curCol
      inc written
    while curCol < tgtCol:
      appendChar 'E'
      inc curCol
      inc written
    appendChar '+'
    inc written
  while written < horizonMins:
    appendChar '-'
    inc written
  appendChar '\n'

proc runWallLineAndDiagonalStrategy() =
  if bombLimit < 2 or cityDim < 3:
    return
  var bestLineEst = -1
  var bestDiagEst = -1
  var bestLinePlan: array[maxBombs, int16]
  var bestLineLen = 0
  var bestDiagPlan: array[maxBombs, int16]
  var bestDiagLen = 0
  var rowBuildings: array[maxStride, int]
  var colBuildings: array[maxStride, int]
  var rowPrefix: array[maxStride, int]
  var colPrefix: array[maxStride, int]
  var fireMinRow = cityDim + 1
  var fireMaxRow = 0
  var fireMinCol = cityDim + 1
  var fireMaxCol = 0
  for i in 0 ..< fireCellCount:
    let fCell = int(fireList[i])
    let r = int(cellRow[fCell])
    let c = int(cellCol[fCell])
    if r < fireMinRow: fireMinRow = r
    if r > fireMaxRow: fireMaxRow = r
    if c < fireMinCol: fireMinCol = c
    if c > fireMaxCol: fireMaxCol = c
  for r in 1 .. cityDim:
    var cnt = 0
    for c in 1 .. cityDim:
      if terrain[r * gridStride + c] == terrainBuilding:
        inc cnt
    rowBuildings[r] = cnt
    rowPrefix[r] = rowPrefix[r - 1] + cnt
  for c in 1 .. cityDim:
    var cnt = 0
    for r in 1 .. cityDim:
      if terrain[r * gridStride + c] == terrainBuilding:
        inc cnt
    colBuildings[c] = cnt
    colPrefix[c] = colPrefix[c - 1] + cnt
  for r in 1 .. cityDim:
    var sideB = 0
    if r < fireMinRow:
      sideB = rowPrefix[r - 1]
    elif r > fireMaxRow:
      sideB = rowPrefix[cityDim] - rowPrefix[r]
    if sideB <= bestLineEst or sideB <= bestSaved:
      continue
    for rev in 0 .. 1:
      var curPos = startCell
      var curTime = 0
      var pLen = 0
      var ok = true
      var c = if rev == 0: 1 else: cityDim
      let stepC = if rev == 0: 1 else: -1
      while c >= 1 and c <= cityDim:
        let cellIdx = r * gridStride + c
        if terrain[cellIdx] != terrainWater and baseWave[cellIdx] < maxWave:
          let arriveTime = curTime + cellDist(curPos, cellIdx) + 1
          if pLen >= bombLimit or arriveTime > horizonMins or (arriveTime + 1) div 2 > int(baseWave[cellIdx]) + 1:
            ok = false
            break
          cutBuf[pLen] = int16(cellIdx)
          inc pLen
          curTime = arriveTime
          curPos = cellIdx
        c += stepC
      if ok and pLen > 0:
        if sideB > bestLineEst:
          bestLineEst = sideB
          bestLineLen = pLen
          for i in 0 ..< pLen:
            bestLinePlan[i] = cutBuf[i]
  for c in 1 .. cityDim:
    var sideB = 0
    if c < fireMinCol:
      sideB = colPrefix[c - 1]
    elif c > fireMaxCol:
      sideB = colPrefix[cityDim] - colPrefix[c]
    if sideB <= bestLineEst or sideB <= bestSaved:
      continue
    for rev in 0 .. 1:
      var curPos = startCell
      var curTime = 0
      var pLen = 0
      var ok = true
      var r = if rev == 0: 1 else: cityDim
      let stepR = if rev == 0: 1 else: -1
      while r >= 1 and r <= cityDim:
        let cellIdx = r * gridStride + c
        if terrain[cellIdx] != terrainWater and baseWave[cellIdx] < maxWave:
          let arriveTime = curTime + cellDist(curPos, cellIdx) + 1
          if pLen >= bombLimit or arriveTime > horizonMins or (arriveTime + 1) div 2 > int(baseWave[cellIdx]) + 1:
            ok = false
            break
          cutBuf[pLen] = int16(cellIdx)
          inc pLen
          curTime = arriveTime
          curPos = cellIdx
        r += stepR
      if ok and pLen > 0:
        if sideB > bestLineEst:
          bestLineEst = sideB
          bestLineLen = pLen
          for i in 0 ..< pLen:
            bestLinePlan[i] = cutBuf[i]
  if bestLineLen > 0:
    updateBest(bestLinePlan, bestLineLen)
  var fireMinSum = 10000
  var fireMaxSum = -10000
  var fireMinDiff = 10000
  var fireMaxDiff = -10000
  for i in 0 ..< fireCellCount:
    let fCell = int(fireList[i])
    let r = int(cellRow[fCell])
    let c = int(cellCol[fCell])
    let sVal = r + c
    let dVal = r - c
    if sVal < fireMinSum: fireMinSum = sVal
    if sVal > fireMaxSum: fireMaxSum = sVal
    if dVal < fireMinDiff: fireMinDiff = dVal
    if dVal > fireMaxDiff: fireMaxDiff = dVal
  var sumPref: array[2 * maxStride, int]
  var diffPref: array[2 * maxStride, int]
  for r in 1 .. cityDim:
    for c in 1 .. cityDim:
      if terrain[r * gridStride + c] == terrainBuilding:
        inc sumPref[r + c]
        inc diffPref[r - c + maxStride]
  for k in 1 .. 2 * cityDim:
    sumPref[k] += sumPref[k - 1]
  for k in 1 ..< 2 * maxStride:
    diffPref[k] += diffPref[k - 1]
  for sVal in 3 .. 2 * cityDim - 1:
    var sideB = 0
    if sVal < fireMinSum:
      sideB = sumPref[sVal - 1]
    elif sVal > fireMaxSum:
      sideB = sumPref[2 * cityDim] - sumPref[sVal]
    if sideB <= bestDiagEst or sideB <= bestSaved:
      continue
    let rStart = max(1, sVal - cityDim)
    let rEnd = min(cityDim, sVal - 1)
    for rev in 0 .. 1:
      var curPos = startCell
      var curTime = 0
      var pLen = 0
      var ok = true
      var r = if rev == 0: rStart else: rEnd
      let stepR = if rev == 0: 1 else: -1
      while r >= rStart and r <= rEnd:
        let c = sVal - r
        let cellIdx = r * gridStride + c
        if terrain[cellIdx] != terrainWater and baseWave[cellIdx] < maxWave:
          let arriveTime = curTime + cellDist(curPos, cellIdx) + 1
          if pLen >= bombLimit or arriveTime > horizonMins or (arriveTime + 1) div 2 > int(baseWave[cellIdx]) + 1:
            ok = false
            break
          cutBuf[pLen] = int16(cellIdx)
          inc pLen
          curTime = arriveTime
          curPos = cellIdx
        r += stepR
      if ok and pLen > 0 and sideB > bestDiagEst:
        bestDiagEst = sideB
        bestDiagLen = pLen
        for i in 0 ..< pLen:
          bestDiagPlan[i] = cutBuf[i]
  for dVal in -(cityDim - 2) .. (cityDim - 2):
    var sideB = 0
    if dVal < fireMinDiff:
      sideB = diffPref[dVal + maxStride - 1]
    elif dVal > fireMaxDiff:
      sideB = diffPref[2 * maxStride - 1] - diffPref[dVal + maxStride]
    if sideB <= bestDiagEst or sideB <= bestSaved:
      continue
    let rStart = max(1, 1 + dVal)
    let rEnd = min(cityDim, cityDim + dVal)
    for rev in 0 .. 1:
      var curPos = startCell
      var curTime = 0
      var pLen = 0
      var ok = true
      var r = if rev == 0: rStart else: rEnd
      let stepR = if rev == 0: 1 else: -1
      while r >= rStart and r <= rEnd:
        let c = r - dVal
        let cellIdx = r * gridStride + c
        if terrain[cellIdx] != terrainWater and baseWave[cellIdx] < maxWave:
          let arriveTime = curTime + cellDist(curPos, cellIdx) + 1
          if pLen >= bombLimit or arriveTime > horizonMins or (arriveTime + 1) div 2 > int(baseWave[cellIdx]) + 1:
            ok = false
            break
          cutBuf[pLen] = int16(cellIdx)
          inc pLen
          curTime = arriveTime
          curPos = cellIdx
        r += stepR
      if ok and pLen > 0 and sideB > bestDiagEst:
        bestDiagEst = sideB
        bestDiagLen = pLen
        for i in 0 ..< pLen:
          bestDiagPlan[i] = cutBuf[i]
  if bestDiagLen > 0:
    updateBest(bestDiagPlan, bestDiagLen)

proc runSpiralWrapStrategy() =
  if fireCellCount == 0 or bombLimit < 3:
    return
  var sumRow = 0
  var sumCol = 0
  for i in 0 ..< fireCellCount:
    let fCell = int(fireList[i])
    sumRow += int(cellRow[fCell])
    sumCol += int(cellCol[fCell])
  let fireCenterRow = sumRow div fireCellCount
  let fireCenterCol = sumCol div fireCellCount
  var startOffset = 0
  while startOffset <= 4:
    var anchor = -1
    var bestAnchorDist = 1000000
    for row in 1 .. cityDim:
      let rowBase = row * gridStride
      for col in 1 .. cityDim:
        let cellIdx = rowBase + col
        if isReachable[cellIdx] == 0:
          continue
        let md = int(startDist[cellIdx])
        let bWave = int(baseWave[cellIdx])
        if bWave >= (md + 1) div 2 + startOffset and bWave <= (md + 1) div 2 + startOffset + 2:
          if md < bestAnchorDist:
            bestAnchorDist = md
            anchor = cellIdx
    if anchor != -1:
      for dirSign in [-1, 1]:
        bumpMarkStamp()
        let stamp = curMarkStamp
        var curPos = anchor
        var curTime = cellDist(startCell, anchor) + 1
        if curTime <= horizonMins:
          markStamp[anchor] = stamp
          seedPlan[0] = int16(anchor)
          seedPlanLen = 1
          let startR = int(cellRow[anchor])
          let startC = int(cellCol[anchor])
          while seedPlanLen < bombLimit:
            let pRow = int(cellRow[curPos])
            let pCol = int(cellCol[curPos])
            let vecR = pRow - fireCenterRow
            let vecC = pCol - fireCenterCol
            var nextCell = -1
            var bestPrio = -1000000000
            for dr in -1 .. 1:
              for dc in -1 .. 1:
                if dr == 0 and dc == 0:
                  continue
                let nRow = pRow + dr
                let nCol = pCol + dc
                if nRow < 1 or nRow > cityDim or nCol < 1 or nCol > cityDim:
                  continue
                let nb = nRow * gridStride + nCol
                if terrain[nb] == terrainWater or markStamp[nb] == stamp:
                  continue
                if baseWave[nb] >= maxWave:
                  continue
                let stepCost = abs(dr) + abs(dc)
                let arriveTime = curTime + stepCost + 1
                if arriveTime > horizonMins:
                  continue
                let arrWave = (arriveTime + 1) div 2
                if arrWave > int(baseWave[nb]) + 1:
                  continue
                let cross = dirSign * (vecR * (nCol - fireCenterCol) - vecC * (nRow - fireCenterRow))
                if cross < 0 and seedPlanLen > 1:
                  continue
                if cross == 0 and int(baseWave[nb]) <= int(baseWave[curPos]):
                  continue
                let dotDist = abs(int(baseWave[nb]) - arrWave)
                var prio = 120 - dotDist * 22 - stepCost * 8 + (if cross > 0: 35 else: 0)
                if abs(nRow - startR) <= 1 and abs(nCol - startC) <= 1 and seedPlanLen >= 4:
                  prio += 240
                if waterOrthCount(nb) > 0 or waterDiagCount(nb) > 0:
                  prio += 40
                if prio > bestPrio:
                  bestPrio = prio
                  nextCell = nb
            if nextCell == -1:
              break
            let arriveTime = curTime + cellDist(curPos, nextCell) + 1
            curTime = arriveTime
            curPos = nextCell
            markStamp[nextCell] = stamp
            seedPlan[seedPlanLen] = int16(nextCell)
            inc seedPlanLen
            if seedPlanLen >= 4 and abs(int(cellRow[nextCell]) - startR) <= 1 and abs(int(cellCol[nextCell]) - startC) <= 1:
              break
          if seedPlanLen >= 1:
            updateBest(seedPlan, seedPlanLen)
    inc startOffset

proc solveCity(cityIdx: int, cityCount: int) =
  loadCity(cityIdx)
  bestPlanLen = 0
  bestSaved = freeBuildings
  bestFitness = int64(freeBuildings) * savedScoreWeight
  if totalBuildings == 0:
    bestSaved = 0
    emitCityOutput(cityIdx)
    return
  if fireCellCount == 0 or maxWave == 0 or freeBuildings == totalBuildings or bombLimit == 0 or activeCellCount == 0:
    emitCityOutput(cityIdx)
    return
  let perCityWork = max(120'i64, int64(activeCellCount))
  var computedBudget = int(totalBudgetWeight div (int64(max(cityCount, 1)) * perCityWork))
  if computedBudget < minEvalPerCity:
    computedBudget = minEvalPerCity
  if computedBudget > maxEvalPerCity:
    computedBudget = maxEvalPerCity
  evalBudget = computedBudget
  evalUsed = 0
  evaluateSequence(bestPlan, 0, maxWave, false)
  bestSaved = evalSaved
  bestFitness = evalFitness
  runCutStrategy(1, 0)
  let halfWave = max(1, maxWave div 2)
  if halfWave > 1:
    runCutStrategy(halfWave, 1)
  runCutStrategy(1, 2)
  runWallLineAndDiagonalStrategy()
  runSpiralWrapStrategy()
  runDiamondRingStrategy()
  let savedTotalBudget = evalBudget
  evalBudget = (savedTotalBudget * 55) div 100
  let poolStep = if cityCount >= 250: 10 elif cityCount >= 100: 16 else: 28
  runGreedyStrategy(0, maxWave, poolStep)
  runGreedyStrategy(1, maxWave, poolStep)
  if maxWave >= 3:
    runGreedyStrategy(2, max(2, (maxWave * 2) div 3), poolStep)
  runFrontChaseStrategy(true)
  runFrontChaseStrategy(false)
  evalBudget = savedTotalBudget
  runLocalSearch()
  emitCityOutput(cityIdx)

proc main() =
  readAllInput()
  let cityCount = nextInt()
  for cityIdx in 1 .. cityCount:
    solveCity(cityIdx, cityCount)
  flushOutput()

main()
