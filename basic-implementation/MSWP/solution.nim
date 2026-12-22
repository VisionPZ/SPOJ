{.push checks: off.}
{.passC: "-O3".}

const
  maxGridDim = 50
  maxCells = maxGridDim * maxGridDim
  maxClueEdges = maxCells * 8
  flushBlockBytes = 1 shl 18
  chunkReadBytes = 65536
  stateUnknown = -1'i8
  stateSafe = 0'i8
  stateMine = 1'i8
  modeAny = 0
  modeMinMines = 1
  modeMaxMines = 2
  totalDfsBudget = 6000000
  maxSingleDfsBudget = 200000
  totalProbeBudget = 6000000
  maxSingleProbeBudget = 250000
  totalLocalFlipsBudget = 16000000
  maxSingleLocalFlips = 300000

const
  deltaRow: array[8, int] = [-1, -1, -1, 0, 0, 1, 1, 1]
  deltaCol: array[8, int] = [-1, 0, 1, -1, 1, -1, 0, 1]

var
  inputData: string
  scanPos: int
  outputBuffer: string
  gridHeight: int
  gridWidth: int
  mineTarget: int
  cellCount: int
  gridChars: array[maxCells, char]
  gridToDot: array[maxCells, int]
  dotCount: int
  dotToGrid: array[maxCells, int]
  dotClueStart: array[maxCells, int]
  dotClueLen: array[maxCells, int]
  dotClues: array[maxClueEdges, int]
  clueCount: int
  clueGridPos: array[maxCells, int]
  clueNeedOrig: array[maxCells, int]
  clueDotStart: array[maxCells, int]
  clueDotLen: array[maxCells, int]
  clueDots: array[maxClueEdges, int]
  dotState: array[maxCells, int8]
  clueRemNeed: array[maxCells, int]
  clueRemUnk: array[maxCells, int]
  trail: array[maxCells, int]
  trailTop: int
  currentMines: int
  currentSafe: int
  dirtyQueue: array[maxCells, int]
  inDirtyQueue: array[maxCells, int]
  dirtyStamp: int
  pairStampArr: array[maxCells, int]
  pairStampVal: int
  memberStampA: array[maxCells, int]
  memberStampB: array[maxCells, int]
  memberStampVal: int
  scopeDotList: array[maxCells, int]
  scopeDotLen: int
  scopeMinMines: int
  scopeMaxMines: int
  useScopeBound: bool
  scopeClueList: array[maxCells, int]
  scopeClueLen: int
  probeMineVal: array[maxCells, int8]
  probeMineStamp: array[maxCells, int]
  probeCurStamp: int
  probeCommonDots: array[maxCells, int]
  probeCommonVals: array[maxCells, int8]
  workUsed: int
  remDfsPool: int
  remProbePool: int
  remLocalPool: int
  localSeed: uint64
  bestPlacement: array[maxCells, int8]
  bestSatisfied: int
  bestViolated: int
  bestHasSolution: bool
  workingPlacement: array[maxCells, int8]
  freeDotList: array[maxCells, int]
  freeDotCount: int
  frontierDotList: array[maxCells, int]
  frontierDotCount: int
  compMarkDot: array[maxCells, int]
  compMarkClue: array[maxCells, int]
  compBfsQueue: array[maxCells, int]
  dfsBestCount: int
  dfsFoundAny: bool
  dfsBestAssign: array[maxCells, int8]
  dfsActiveDots: array[maxCells, int]
  dfsActiveLen: int
  dfsActiveClues: array[maxCells, int]
  dfsActiveClueLen: int
  dfsExactLow: int
  dfsExactHigh: int
  dfsMode: int
  dfsNodeCount: int
  dfsNodeLimit: int
  dfsRestartBias: int
  collectHasCount: array[maxCells + 1, int]
  collectStamp: int
  collectWitnesses: array[maxCells + 1, seq[int8]]
  collectCountFound: int
  collectGoalMax: int
  localDotState: array[maxCells, int8]
  localClueCur: array[maxCells, int]
  localViolatedList: array[maxCells, int]
  localViolatedPos: array[maxCells, int]
  localViolatedCount: int
  localAbsError: int
  localVarList: array[maxCells, int]
  localVarCount: int
  localFreeList: array[maxCells, int]
  localFreeCount: int
  localIsFixed: array[maxCells, int]
  localStamp: int

proc readAllInput() =
  inputData = newString(0)
  var chunkBuffer = newString(chunkReadBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], chunkReadBytes)
    if bytesRead <= 0: break
    let prevLen = inputData.len
    inputData.setLen(prevLen + bytesRead)
    copyMem(addr inputData[prevLen], addr chunkBuffer[0], bytesRead)
  scanPos = 0

proc flushOutput(forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc readNextInt(): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc(scanPos)
  result = value

proc readNextGridChar(): char =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc(scanPos)
  if scanPos >= totalLen: return '.'
  result = inputData[scanPos]
  inc(scanPos)

proc nextRandom(): uint64 =
  var mixed = localSeed
  mixed = mixed xor (mixed shl 13)
  mixed = mixed xor (mixed shr 7)
  mixed = mixed xor (mixed shl 17)
  localSeed = mixed
  result = mixed

proc assignDot(dotIdx: int, val: int8, qHead: var int, qTail: var int): bool =
  let cur = dotState[dotIdx]
  if cur != stateUnknown: return cur == val
  dotState[dotIdx] = val
  trail[trailTop] = dotIdx
  inc(trailTop)
  if val == stateMine: inc(currentMines) else: inc(currentSafe)
  let eStart = dotClueStart[dotIdx]
  for eIdx in eStart ..< eStart + dotClueLen[dotIdx]:
    let clueIdx = dotClues[eIdx]
    dec(clueRemUnk[clueIdx])
    if val == stateMine: dec(clueRemNeed[clueIdx])
    if clueRemNeed[clueIdx] < 0 or clueRemNeed[clueIdx] > clueRemUnk[clueIdx]:
      return false
    if inDirtyQueue[clueIdx] != dirtyStamp:
      inDirtyQueue[clueIdx] = dirtyStamp
      dirtyQueue[qTail] = clueIdx
      inc(qTail)
  result = true

proc undoTrail(savedTop: int) =
  while trailTop > savedTop:
    dec(trailTop)
    let dotIdx = trail[trailTop]
    let val = dotState[dotIdx]
    dotState[dotIdx] = stateUnknown
    if val == stateMine: dec(currentMines) else: dec(currentSafe)
    let eStart = dotClueStart[dotIdx]
    for eIdx in eStart ..< eStart + dotClueLen[dotIdx]:
      let clueIdx = dotClues[eIdx]
      inc(clueRemUnk[clueIdx])
      if val == stateMine: inc(clueRemNeed[clueIdx])

proc enqueueScopeClues(qTail: var int) =
  inc(dirtyStamp)
  qTail = 0
  for pos in 0 ..< scopeClueLen:
    let clueIdx = scopeClueList[pos]
    if inDirtyQueue[clueIdx] != dirtyStamp:
      inDirtyQueue[clueIdx] = dirtyStamp
      dirtyQueue[qTail] = clueIdx
      inc(qTail)

proc propagateQueue(startTail: int): bool =
  var qHead = 0
  var qTail = startTail
  var adjA: array[8, int]
  var onlyB: array[8, int]
  while true:
    while qHead < qTail:
      let clueIdx = dirtyQueue[qHead]
      inc(qHead)
      inDirtyQueue[clueIdx] = 0
      inc(workUsed)
      let needMines = clueRemNeed[clueIdx]
      let unkCount = clueRemUnk[clueIdx]
      if needMines < 0 or needMines > unkCount: return false
      if unkCount == 0: continue
      let eStart = clueDotStart[clueIdx]
      let eEnd = eStart + clueDotLen[clueIdx]
      if needMines == 0 or needMines == unkCount:
        let forceVal = if needMines == 0: stateSafe else: stateMine
        for eIdx in eStart ..< eEnd:
          let dotIdx = clueDots[eIdx]
          if dotState[dotIdx] == stateUnknown:
            if not assignDot(dotIdx, forceVal, qHead, qTail): return false
        continue
      var lenA = 0
      inc(memberStampVal)
      let stampA = memberStampVal
      for eIdx in eStart ..< eEnd:
        let dotIdx = clueDots[eIdx]
        if dotState[dotIdx] == stateUnknown:
          adjA[lenA] = dotIdx
          memberStampA[dotIdx] = stampA
          inc(lenA)
      inc(pairStampVal)
      let pStamp = pairStampVal
      pairStampArr[clueIdx] = pStamp
      for idxA in 0 ..< lenA:
        let sharedDot = adjA[idxA]
        let cStart = dotClueStart[sharedDot]
        for cEdge in cStart ..< cStart + dotClueLen[sharedDot]:
          let other = dotClues[cEdge]
          if pairStampArr[other] != pStamp and clueRemUnk[other] > 0:
            pairStampArr[other] = pStamp
            inc(workUsed)
            inc(memberStampVal)
            let stampB = memberStampVal
            var sharedCount = 0
            var lenOnlyB = 0
            let oStart = clueDotStart[other]
            for oEdge in oStart ..< oStart + clueDotLen[other]:
              let oDot = clueDots[oEdge]
              if dotState[oDot] == stateUnknown:
                memberStampB[oDot] = stampB
                if memberStampA[oDot] == stampA: inc(sharedCount)
                else:
                  onlyB[lenOnlyB] = oDot
                  inc(lenOnlyB)
            let lenOnlyA = lenA - sharedCount
            let diff = clueRemNeed[clueIdx] - clueRemNeed[other]
            if diff > lenOnlyA or diff < -lenOnlyB: return false
            if (diff == lenOnlyA or diff == -lenOnlyB) and (lenOnlyA > 0 or lenOnlyB > 0):
              let valA = if diff == lenOnlyA: stateMine else: stateSafe
              let valB = 1'i8 - valA
              for pushIdx in 0 ..< lenA:
                let dotA = adjA[pushIdx]
                if memberStampB[dotA] != stampB and dotState[dotA] == stateUnknown:
                  if not assignDot(dotA, valA, qHead, qTail): return false
              for pushIdx in 0 ..< lenOnlyB:
                let dotB = onlyB[pushIdx]
                if dotState[dotB] == stateUnknown:
                  if not assignDot(dotB, valB, qHead, qTail): return false
              if clueRemUnk[clueIdx] == 0: break
        if clueRemUnk[clueIdx] == 0: break
    if not useScopeBound: return true
    var scopeMines = 0
    var scopeUnk = 0
    for pos in 0 ..< scopeDotLen:
      let st = dotState[scopeDotList[pos]]
      if st == stateMine: inc(scopeMines)
      elif st == stateUnknown: inc(scopeUnk)
    if scopeMines > scopeMaxMines or scopeMines + scopeUnk < scopeMinMines: return false
    var added = false
    if scopeUnk > 0 and (scopeMines == scopeMaxMines or scopeMines + scopeUnk == scopeMinMines):
      let forceVal = if scopeMines == scopeMaxMines: stateSafe else: stateMine
      for pos in 0 ..< scopeDotLen:
        let dotIdx = scopeDotList[pos]
        if dotState[dotIdx] == stateUnknown:
          if not assignDot(dotIdx, forceVal, qHead, qTail): return false
          added = true
    if not added: return true

proc assignSingleAndPropagate(dotIdx: int, val: int8): bool =
  inc(dirtyStamp)
  var qHead = 0
  var qTail = 0
  if not assignDot(dotIdx, val, qHead, qTail): return false
  result = propagateQueue(qTail)

proc considerCandidate(candidate: array[maxCells, int8]) =
  var minesCount = 0
  for dotIdx in 0 ..< dotCount:
    if candidate[dotIdx] == stateMine: inc(minesCount)
  if minesCount != mineTarget: return
  var satCount = 0
  var vioCount = 0
  for clueIdx in 0 ..< clueCount:
    var neighborMines = 0
    let eStart = clueDotStart[clueIdx]
    for eIdx in eStart ..< eStart + clueDotLen[clueIdx]:
      if candidate[clueDots[eIdx]] == stateMine: inc(neighborMines)
    if neighborMines == clueNeedOrig[clueIdx]: inc(satCount) else: inc(vioCount)
  if not bestHasSolution or satCount - vioCount > bestSatisfied - bestViolated or (vioCount == 0 and bestViolated > 0):
    bestHasSolution = true
    bestSatisfied = satCount
    bestViolated = vioCount
    for dotIdx in 0 ..< dotCount:
      bestPlacement[dotIdx] = candidate[dotIdx]

proc buildCandidateFromCurrent(target: var array[maxCells, int8]): bool =
  var placed = 0
  for dotIdx in 0 ..< dotCount:
    if dotState[dotIdx] == stateMine:
      target[dotIdx] = stateMine
      inc(placed)
    else:
      target[dotIdx] = stateSafe
  if placed > mineTarget: return false
  var needed = mineTarget - placed
  for dotIdx in 0 ..< dotCount:
    if needed == 0: break
    if dotState[dotIdx] == stateUnknown and dotClueLen[dotIdx] == 0:
      target[dotIdx] = stateMine
      dec(needed)
  for dotIdx in 0 ..< dotCount:
    if needed == 0: break
    if dotState[dotIdx] == stateUnknown and dotClueLen[dotIdx] > 0:
      target[dotIdx] = stateMine
      dec(needed)
  result = needed == 0

proc finalizeComponentPlacement() =
  var placed = 0
  for dotIdx in 0 ..< dotCount:
    if dotState[dotIdx] == stateMine:
      workingPlacement[dotIdx] = stateMine
      inc(placed)
    elif dotState[dotIdx] == stateUnknown and compMarkDot[dotIdx] != 0:
      if workingPlacement[dotIdx] == stateMine: inc(placed)
    else:
      workingPlacement[dotIdx] = stateSafe
  var needFree = mineTarget - placed
  for dotIdx in 0 ..< dotCount:
    if needFree == 0: break
    if dotState[dotIdx] == stateUnknown and dotClueLen[dotIdx] == 0:
      workingPlacement[dotIdx] = stateMine
      dec(needFree)
  considerCandidate(workingPlacement)

proc activeDegreeOf(dotIdx: int): int =
  let cStart = dotClueStart[dotIdx]
  for cEdge in cStart ..< cStart + dotClueLen[dotIdx]:
    if clueRemUnk[dotClues[cEdge]] > 0: inc(result)

proc runProbing(probeBudget: int): bool =
  let startWork = workUsed
  var order: array[maxCells, int]
  var scores: array[maxCells, int]
  var progressed = true
  while progressed and workUsed - startWork < probeBudget:
    progressed = false
    var orderLen = 0
    for dotIdx in 0 ..< dotCount:
      if dotState[dotIdx] == stateUnknown and dotClueLen[dotIdx] > 0:
        let deg = activeDegreeOf(dotIdx)
        if deg > 0:
          order[orderLen] = dotIdx
          scores[dotIdx] = deg
          inc(orderLen)
    for sortIdx in 1 ..< orderLen:
      let curDot = order[sortIdx]
      let curScore = scores[curDot]
      var insertIdx = sortIdx
      while insertIdx > 0 and scores[order[insertIdx - 1]] < curScore:
        order[insertIdx] = order[insertIdx - 1]
        dec(insertIdx)
      order[insertIdx] = curDot
    for pos in 0 ..< orderLen:
      if workUsed - startWork >= probeBudget: break
      let dotIdx = order[pos]
      if dotState[dotIdx] != stateUnknown: continue
      let baseTop = trailTop
      let okMine = assignSingleAndPropagate(dotIdx, stateMine)
      inc(probeCurStamp)
      let markStamp = probeCurStamp
      if okMine:
        for trailIdx in baseTop ..< trailTop:
          let changed = trail[trailIdx]
          probeMineStamp[changed] = markStamp
          probeMineVal[changed] = dotState[changed]
      undoTrail(baseTop)
      let okSafe = assignSingleAndPropagate(dotIdx, stateSafe)
      var commonCount = 0
      if okMine and okSafe:
        for trailIdx in baseTop ..< trailTop:
          let changed = trail[trailIdx]
          if probeMineStamp[changed] == markStamp and probeMineVal[changed] == dotState[changed]:
            probeCommonDots[commonCount] = changed
            probeCommonVals[commonCount] = dotState[changed]
            inc(commonCount)
      undoTrail(baseTop)
      if not okMine and not okSafe: return false
      if not okMine:
        if not assignSingleAndPropagate(dotIdx, stateSafe): return false
        progressed = true
      elif not okSafe:
        if not assignSingleAndPropagate(dotIdx, stateMine): return false
        progressed = true
      elif commonCount > 0:
        inc(dirtyStamp)
        var qHead = 0
        var qTail = 0
        for cIdx in 0 ..< commonCount:
          if not assignDot(probeCommonDots[cIdx], probeCommonVals[cIdx], qHead, qTail): return false
        if not propagateQueue(qTail): return false
        progressed = true
  result = true

proc loadDfsComponent(compDots: seq[int], compClues: seq[int]) =
  dfsActiveLen = compDots.len
  for pos in 0 ..< dfsActiveLen: dfsActiveDots[pos] = compDots[pos]
  dfsActiveClueLen = compClues.len
  for pos in 0 ..< dfsActiveClueLen: dfsActiveClues[pos] = compClues[pos]

proc pickBranchDot(branchVal: var int8): int =
  var bestClue = -1
  var bestUnk = 100000
  var bestSlack = 100000
  for pos in 0 ..< dfsActiveClueLen:
    let clueIdx = dfsActiveClues[pos]
    let unkCount = clueRemUnk[clueIdx]
    if unkCount > 0:
      let needMines = clueRemNeed[clueIdx]
      let slack = min(needMines, unkCount - needMines)
      if unkCount < bestUnk or (unkCount == bestUnk and slack < bestSlack):
        bestUnk = unkCount
        bestSlack = slack
        bestClue = clueIdx
  if bestClue == -1:
    for pos in 0 ..< dfsActiveLen:
      let dotIdx = dfsActiveDots[pos]
      if dotState[dotIdx] == stateUnknown:
        branchVal = if dfsMode == modeMaxMines: stateMine else: stateSafe
        return dotIdx
    return -1
  var bestDot = -1
  var bestDeg = -1
  var bestHash = 0'u64
  let eStart = clueDotStart[bestClue]
  for eIdx in eStart ..< eStart + clueDotLen[bestClue]:
    let dotIdx = clueDots[eIdx]
    if dotState[dotIdx] == stateUnknown:
      let deg = activeDegreeOf(dotIdx)
      let tieHash = if dfsRestartBias > 0: nextRandom() else: uint64(dotIdx)
      if deg > bestDeg or (deg == bestDeg and tieHash < bestHash):
        bestDeg = deg
        bestHash = tieHash
        bestDot = dotIdx
  if dfsMode == modeMinMines: branchVal = stateSafe
  elif dfsMode == modeMaxMines: branchVal = stateMine
  else:
    branchVal = if clueRemNeed[bestClue] * 2 >= clueRemUnk[bestClue]: stateMine else: stateSafe
    if (dfsRestartBias and 1) == 1: branchVal = 1'i8 - branchVal
  result = bestDot

proc activeScopeCount(activeMines: var int, activeUnk: var int) =
  activeMines = 0
  activeUnk = 0
  for pos in 0 ..< dfsActiveLen:
    let st = dotState[dfsActiveDots[pos]]
    if st == stateMine: inc(activeMines)
    elif st == stateUnknown: inc(activeUnk)

proc saveActiveAssign() =
  for pos in 0 ..< dfsActiveLen:
    dfsBestAssign[pos] = dotState[dfsActiveDots[pos]]

proc allActiveCluesSatisfied(): bool =
  for pos in 0 ..< dfsActiveClueLen:
    if clueRemNeed[dfsActiveClues[pos]] != 0: return false
  result = true

proc dfsSearchSingle(): bool =
  inc(dfsNodeCount)
  if dfsNodeCount > dfsNodeLimit: return false
  var activeMines = 0
  var activeUnk = 0
  activeScopeCount(activeMines, activeUnk)
  if dfsMode == modeAny:
    if activeMines > dfsExactHigh or activeMines + activeUnk < dfsExactLow: return false
  elif dfsMode == modeMinMines:
    if dfsFoundAny and activeMines >= dfsBestCount: return false
  elif dfsFoundAny and activeMines + activeUnk <= dfsBestCount:
    return false
  var firstVal = stateSafe
  let chosenDot = pickBranchDot(firstVal)
  if chosenDot == -1:
    if not allActiveCluesSatisfied(): return false
    if dfsMode == modeAny:
      if activeMines >= dfsExactLow and activeMines <= dfsExactHigh:
        dfsFoundAny = true
        dfsBestCount = activeMines
        saveActiveAssign()
        return true
      return false
    let better = (not dfsFoundAny) or
      (dfsMode == modeMinMines and activeMines < dfsBestCount) or
      (dfsMode == modeMaxMines and activeMines > dfsBestCount)
    if better:
      dfsFoundAny = true
      dfsBestCount = activeMines
      saveActiveAssign()
    return false
  let baseTop = trailTop
  if assignSingleAndPropagate(chosenDot, firstVal):
    if dfsSearchSingle():
      undoTrail(baseTop)
      return true
  undoTrail(baseTop)
  if dfsNodeCount > dfsNodeLimit: return false
  if assignSingleAndPropagate(chosenDot, 1'i8 - firstVal):
    if dfsSearchSingle():
      undoTrail(baseTop)
      return true
  undoTrail(baseTop)
  result = false

proc dfsCollectCounts() =
  inc(dfsNodeCount)
  if dfsNodeCount > dfsNodeLimit or collectCountFound >= collectGoalMax: return
  var activeMines = 0
  var activeUnk = 0
  activeScopeCount(activeMines, activeUnk)
  if activeMines > dfsExactHigh or activeMines + activeUnk < dfsExactLow: return
  var firstVal = stateSafe
  let chosenDot = pickBranchDot(firstVal)
  if chosenDot == -1:
    if not allActiveCluesSatisfied(): return
    if activeMines >= dfsExactLow and activeMines <= dfsExactHigh and collectHasCount[activeMines] != collectStamp:
      collectHasCount[activeMines] = collectStamp
      collectWitnesses[activeMines].setLen(dfsActiveLen)
      for pos in 0 ..< dfsActiveLen:
        collectWitnesses[activeMines][pos] = dotState[dfsActiveDots[pos]]
      inc(collectCountFound)
    return
  let baseTop = trailTop
  if assignSingleAndPropagate(chosenDot, firstVal):
    dfsCollectCounts()
  undoTrail(baseTop)
  if dfsNodeCount > dfsNodeLimit or collectCountFound >= collectGoalMax: return
  if assignSingleAndPropagate(chosenDot, 1'i8 - firstVal):
    dfsCollectCounts()
  undoTrail(baseTop)

proc localUpdateViolation(clueIdx: int, oldCur: int, newCur: int) =
  let need = clueNeedOrig[clueIdx]
  let oldDiff = abs(oldCur - need)
  let newDiff = abs(newCur - need)
  localAbsError += newDiff - oldDiff
  if oldDiff == 0 and newDiff > 0:
    localViolatedPos[clueIdx] = localViolatedCount
    localViolatedList[localViolatedCount] = clueIdx
    inc(localViolatedCount)
  elif oldDiff > 0 and newDiff == 0:
    let rmPos = localViolatedPos[clueIdx]
    dec(localViolatedCount)
    let moved = localViolatedList[localViolatedCount]
    localViolatedList[rmPos] = moved
    localViolatedPos[moved] = rmPos
    localViolatedPos[clueIdx] = -1

proc localFlipDot(dotIdx: int) =
  let newState = 1'i8 - localDotState[dotIdx]
  localDotState[dotIdx] = newState
  let delta = if newState == stateMine: 1 else: -1
  let eStart = dotClueStart[dotIdx]
  for eIdx in eStart ..< eStart + dotClueLen[dotIdx]:
    let clueIdx = dotClues[eIdx]
    let oldCur = localClueCur[clueIdx]
    localClueCur[clueIdx] = oldCur + delta
    localUpdateViolation(clueIdx, oldCur, oldCur + delta)

proc localDeltaEnergy(dotIdx: int): int =
  let delta = if localDotState[dotIdx] == stateSafe: 1 else: -1
  let eStart = dotClueStart[dotIdx]
  for eIdx in eStart ..< eStart + dotClueLen[dotIdx]:
    let clueIdx = dotClues[eIdx]
    let need = clueNeedOrig[clueIdx]
    let oldDiff = abs(localClueCur[clueIdx] - need)
    let newDiff = abs(localClueCur[clueIdx] + delta - need)
    let oldVio = if oldDiff > 0: 1 else: 0
    let newVio = if newDiff > 0: 1 else: 0
    result += (newVio - oldVio) * 10 + (newDiff - oldDiff)

proc localSaveBest(frontierMines: int) =
  let satCount = clueCount - localViolatedCount
  let vioCount = localViolatedCount
  if bestHasSolution and vioCount > 0 and satCount - vioCount <= bestSatisfied - bestViolated: return
  if bestHasSolution and vioCount == 0 and bestViolated == 0 and satCount <= bestSatisfied: return
  let needFree = mineTarget - frontierMines
  if needFree < 0 or needFree > localFreeCount: return
  for dotIdx in 0 ..< dotCount: bestPlacement[dotIdx] = localDotState[dotIdx]
  for freeIdx in 0 ..< localFreeCount:
    bestPlacement[localFreeList[freeIdx]] = if freeIdx < needFree: stateMine else: stateSafe
  bestHasSolution = true
  bestSatisfied = satCount
  bestViolated = vioCount

proc runLocalSearch(fixPropagated: bool, flipBudget: int): int =
  if dotCount == 0 or mineTarget < 0 or mineTarget > dotCount or flipBudget <= 0: return 0
  inc(localStamp)
  localVarCount = 0
  localFreeCount = 0
  var fixedMines = 0
  for dotIdx in 0 ..< dotCount:
    if fixPropagated and dotState[dotIdx] != stateUnknown:
      localIsFixed[dotIdx] = localStamp
      localDotState[dotIdx] = dotState[dotIdx]
      if dotState[dotIdx] == stateMine: inc(fixedMines)
    else:
      localIsFixed[dotIdx] = 0
      localDotState[dotIdx] = stateSafe
      if dotClueLen[dotIdx] > 0:
        localVarList[localVarCount] = dotIdx
        inc(localVarCount)
      else:
        localFreeList[localFreeCount] = dotIdx
        inc(localFreeCount)
  let remMines = mineTarget - fixedMines
  if remMines < 0 or remMines > localVarCount + localFreeCount or localVarCount == 0: return 0
  let minVarMines = max(0, remMines - localFreeCount)
  let maxVarMines = min(localVarCount, remMines)
  if minVarMines > maxVarMines: return 0
  var curVarMines = 0
  for initIdx in 0 ..< localVarCount:
    let chosenDot = localVarList[initIdx]
    var wantMine = curVarMines < minVarMines
    if (not wantMine) and curVarMines < maxVarMines:
      var sumRatio = 0.0
      let cStart = dotClueStart[chosenDot]
      let cLen = dotClueLen[chosenDot]
      for cEdge in cStart ..< cStart + cLen:
        let clueIdx = dotClues[cEdge]
        if clueDotLen[clueIdx] > 0: sumRatio += float(clueNeedOrig[clueIdx]) / float(clueDotLen[clueIdx])
      let avgRatio = if cLen > 0: sumRatio / float(cLen) else: 0.0
      wantMine = float(nextRandom() mod 1000'u64) < avgRatio * 1000.0
    if wantMine:
      localDotState[chosenDot] = stateMine
      inc(curVarMines)
  for initIdx in 0 ..< localVarCount:
    if curVarMines >= minVarMines: break
    let chosenDot = localVarList[initIdx]
    if localDotState[chosenDot] == stateSafe:
      localDotState[chosenDot] = stateMine
      inc(curVarMines)
  localViolatedCount = 0
  localAbsError = 0
  for clueIdx in 0 ..< clueCount:
    var neighborMines = 0
    let eStart = clueDotStart[clueIdx]
    for eIdx in eStart ..< eStart + clueDotLen[clueIdx]:
      if localDotState[clueDots[eIdx]] == stateMine: inc(neighborMines)
    localClueCur[clueIdx] = neighborMines
    let diff = abs(neighborMines - clueNeedOrig[clueIdx])
    if diff > 0:
      localAbsError += diff
      localViolatedPos[clueIdx] = localViolatedCount
      localViolatedList[localViolatedCount] = clueIdx
      inc(localViolatedCount)
    else:
      localViolatedPos[clueIdx] = -1
  var curFrontierMines = fixedMines + curVarMines
  localSaveBest(curFrontierMines)
  if localViolatedCount == 0: return 0
  var bestEnergy = localViolatedCount * 10 + localAbsError
  var stagnateSteps = 0
  var candDots: array[8, int]
  var usedFlips = 0
  for step in 1 .. flipBudget:
    if localViolatedCount == 0: break
    usedFlips = step
    let pickClue = localViolatedList[int(nextRandom() mod uint64(localViolatedCount))]
    let needMore = localClueCur[pickClue] < clueNeedOrig[pickClue]
    let wantOld = if needMore: stateSafe else: stateMine
    var candCount = 0
    let eStart = clueDotStart[pickClue]
    for eIdx in eStart ..< eStart + clueDotLen[pickClue]:
      let cand = clueDots[eIdx]
      if localIsFixed[cand] != localStamp and localDotState[cand] == wantOld:
        candDots[candCount] = cand
        inc(candCount)
    if candCount == 0: continue
    let acceptNoise = 5 + (flipBudget - step) * 80 div flipBudget
    let canFlip = (needMore and curVarMines < maxVarMines) or ((not needMore) and curVarMines > minVarMines)
    if canFlip:
      var chosen = candDots[int(nextRandom() mod uint64(candCount))]
      if int(nextRandom() mod 100'u64) < 75:
        var bestDelta = 1000000
        for cIdx in 0 ..< candCount:
          let cand = candDots[cIdx]
          let deltaE = localDeltaEnergy(cand)
          if deltaE < bestDelta or (deltaE == bestDelta and (nextRandom() and 1'u64) == 0'u64):
            bestDelta = deltaE
            chosen = cand
      if localDeltaEnergy(chosen) <= 0 or int(nextRandom() mod 1000'u64) < acceptNoise:
        localFlipDot(chosen)
        if needMore:
          inc(curVarMines)
          inc(curFrontierMines)
        else:
          dec(curVarMines)
          dec(curFrontierMines)
    else:
      let firstDot = candDots[int(nextRandom() mod uint64(candCount))]
      let otherOld = 1'i8 - wantOld
      var secondDot = -1
      for tryIdx in 0 ..< 4:
        let rClue = localViolatedList[int(nextRandom() mod uint64(localViolatedCount))]
        if rClue != pickClue:
          let rStart = clueDotStart[rClue]
          for rEdge in rStart ..< rStart + clueDotLen[rClue]:
            let cand = clueDots[rEdge]
            if cand != firstDot and localIsFixed[cand] != localStamp and localDotState[cand] == otherOld:
              secondDot = cand
              break
        if secondDot != -1: break
      if secondDot == -1:
        for tryIdx in 0 ..< 8:
          let cand = localVarList[int(nextRandom() mod uint64(localVarCount))]
          if cand != firstDot and localDotState[cand] == otherOld:
            secondDot = cand
            break
      if secondDot == -1: continue
      let oldEnergy = localViolatedCount * 10 + localAbsError
      localFlipDot(firstDot)
      localFlipDot(secondDot)
      let newEnergy = localViolatedCount * 10 + localAbsError
      if newEnergy > oldEnergy and int(nextRandom() mod 1000'u64) >= acceptNoise:
        localFlipDot(firstDot)
        localFlipDot(secondDot)
    let curEnergy = localViolatedCount * 10 + localAbsError
    if curEnergy < bestEnergy:
      bestEnergy = curEnergy
      stagnateSteps = 0
      localSaveBest(curFrontierMines)
    else:
      inc(stagnateSteps)
      if localViolatedCount == 0:
        localSaveBest(curFrontierMines)
        return usedFlips
      if stagnateSteps > 20000: break
  result = usedFlips

proc runSubsetDp(compDotLists: seq[seq[int]], allCountsList: seq[seq[int]], allAssignList: seq[seq[seq[int8]]], targetLo: int, targetHi: int): bool =
  let compCount = compDotLists.len
  let stride = min(dotCount, targetHi) + 1
  var reach = newSeq[int8](stride)
  var nextReach = newSeq[int8](stride)
  var prevSum = newSeq[int]((compCount + 1) * stride)
  var choice = newSeq[int]((compCount + 1) * stride)
  reach[0] = 1
  var runMax = 0
  for compIdx in 0 ..< compCount:
    let rowOff = (compIdx + 1) * stride
    for s in 0 .. runMax: nextReach[s] = 0
    var newMax = runMax
    let counts = allCountsList[compIdx]
    for s in 0 .. runMax:
      if reach[s] != 0:
        for chIdx in 0 ..< counts.len:
          let nextSum = s + counts[chIdx]
          if nextSum < stride and nextReach[nextSum] == 0:
            nextReach[nextSum] = 1
            prevSum[rowOff + nextSum] = s
            choice[rowOff + nextSum] = chIdx
            if nextSum > newMax: newMax = nextSum
    for s in 0 .. newMax:
      reach[s] = nextReach[s]
      nextReach[s] = 0
    runMax = newMax
  var chosenTotal = -1
  for scanSum in targetLo .. min(targetHi, stride - 1):
    if reach[scanSum] != 0:
      chosenTotal = scanSum
      break
  if chosenTotal == -1: return false
  var curSum = chosenTotal
  var compIdx = compCount - 1
  while compIdx >= 0:
    let rowOff = (compIdx + 1) * stride
    let chIdx = choice[rowOff + curSum]
    let cDots = compDotLists[compIdx]
    let asgn = allAssignList[compIdx][chIdx]
    for pos in 0 ..< cDots.len:
      workingPlacement[cDots[pos]] = asgn[pos]
    curSum = prevSum[rowOff + curSum]
    dec(compIdx)
  finalizeComponentPlacement()
  result = true

proc solveComponents(targetLo: int, targetHi: int, caseDfsLimit: int): bool =
  var compDotLists: seq[seq[int]] = @[]
  var compClueLists: seq[seq[int]] = @[]
  for dotIdx in 0 ..< dotCount: compMarkDot[dotIdx] = 0
  for clueIdx in 0 ..< clueCount: compMarkClue[clueIdx] = 0
  for dotIdx in 0 ..< dotCount:
    if dotState[dotIdx] == stateUnknown and activeDegreeOf(dotIdx) > 0 and compMarkDot[dotIdx] == 0:
      var cDots: seq[int] = @[]
      var cClues: seq[int] = @[]
      var bfsHead = 0
      var bfsTail = 1
      compMarkDot[dotIdx] = 1
      compBfsQueue[0] = dotIdx
      while bfsHead < bfsTail:
        let curDot = compBfsQueue[bfsHead]
        inc(bfsHead)
        cDots.add(curDot)
        let eStart = dotClueStart[curDot]
        for eIdx in eStart ..< eStart + dotClueLen[curDot]:
          let adjClue = dotClues[eIdx]
          if clueRemUnk[adjClue] > 0 and compMarkClue[adjClue] == 0:
            compMarkClue[adjClue] = 1
            cClues.add(adjClue)
            let dStart = clueDotStart[adjClue]
            for dIdx in dStart ..< dStart + clueDotLen[adjClue]:
              let adjDot = clueDots[dIdx]
              if dotState[adjDot] == stateUnknown and compMarkDot[adjDot] == 0:
                compMarkDot[adjDot] = 1
                compBfsQueue[bfsTail] = adjDot
                inc(bfsTail)
      compDotLists.add(cDots)
      compClueLists.add(cClues)
  let compCount = compDotLists.len
  if compCount == 0: return buildCandidateFromCurrent(workingPlacement)
  var compOrder = newSeq[int](compCount)
  for idx in 0 ..< compCount: compOrder[idx] = idx
  for sortIdx in 1 ..< compCount:
    let curId = compOrder[sortIdx]
    let curSize = compDotLists[curId].len
    var insertIdx = sortIdx
    while insertIdx > 0 and compDotLists[compOrder[insertIdx - 1]].len > curSize:
      compOrder[insertIdx] = compOrder[insertIdx - 1]
      dec(insertIdx)
    compOrder[insertIdx] = curId
  let minRestartCaps: array[6, int] = [400, 600, 1000, 1800, 3200, 6000]
  if compCount == 1:
    loadDfsComponent(compDotLists[0], compClueLists[0])
    scopeDotLen = dfsActiveLen
    for pos in 0 ..< dfsActiveLen: scopeDotList[pos] = dfsActiveDots[pos]
    scopeClueLen = dfsActiveClueLen
    for pos in 0 ..< dfsActiveClueLen: scopeClueList[pos] = dfsActiveClues[pos]
    useScopeBound = true
    scopeMinMines = targetLo
    scopeMaxMines = targetHi
    dfsExactLow = targetLo
    dfsExactHigh = targetHi
    dfsMode = modeAny
    var spentTotal = 0
    for restartIdx in 0 ..< 6:
      if spentTotal >= caseDfsLimit: break
      dfsFoundAny = false
      dfsNodeCount = 0
      var cap = if restartIdx == 5: caseDfsLimit - spentTotal else: min(minRestartCaps[restartIdx], caseDfsLimit - spentTotal)
      if cap < 200: cap = caseDfsLimit - spentTotal
      dfsNodeLimit = cap
      dfsRestartBias = restartIdx
      let baseTop = trailTop
      var qTail = 0
      enqueueScopeClues(qTail)
      let found = propagateQueue(qTail) and dfsSearchSingle()
      undoTrail(baseTop)
      spentTotal += min(dfsNodeCount, cap)
      if found:
        remDfsPool -= spentTotal
        for pos in 0 ..< dfsActiveLen: workingPlacement[dfsActiveDots[pos]] = dfsBestAssign[pos]
        useScopeBound = false
        finalizeComponentPlacement()
        return true
    remDfsPool -= spentTotal
    useScopeBound = false
    return false
  var compMinVal = newSeq[int](compCount)
  var compMaxVal = newSeq[int](compCount)
  var compPickAssign = newSeq[seq[int8]](compCount)
  var allCountsList = newSeq[seq[int]](compCount)
  var allAssignList = newSeq[seq[seq[int8]]](compCount)
  var compBudgetLeft = caseDfsLimit
  useScopeBound = false
  var minSum = 0
  var maxSum = 0
  for ordIdx in 0 ..< compCount:
    let compId = compOrder[ordIdx]
    let compsLeft = compCount - ordIdx
    var curBudget = max(250, compBudgetLeft div max(1, compsLeft))
    loadDfsComponent(compDotLists[compId], compClueLists[compId])
    dfsMode = modeAny
    dfsExactLow = 0
    dfsExactHigh = dfsActiveLen
    var ok = false
    var usedNodes = 0
    for restartIdx in 0 ..< 4:
      if usedNodes >= curBudget: break
      let subCap = if restartIdx == 3: curBudget - usedNodes else: min(minRestartCaps[restartIdx], curBudget - usedNodes)
      dfsFoundAny = false
      dfsNodeCount = 0
      dfsNodeLimit = max(100, subCap)
      dfsRestartBias = restartIdx
      let baseTop = trailTop
      ok = dfsSearchSingle()
      undoTrail(baseTop)
      usedNodes += min(dfsNodeCount, dfsNodeLimit)
      if ok: break
    compBudgetLeft -= usedNodes
    remDfsPool -= usedNodes
    if not ok: return false
    let firstCount = dfsBestCount
    var firstAssign = newSeq[int8](dfsActiveLen)
    for pos in 0 ..< dfsActiveLen: firstAssign[pos] = dfsBestAssign[pos]
    compMinVal[compId] = firstCount
    compMaxVal[compId] = firstCount
    compPickAssign[compId] = firstAssign
    allCountsList[compId] = @[firstCount]
    allAssignList[compId] = @[firstAssign]
    minSum += firstCount
    maxSum += firstCount
  if minSum >= targetLo and minSum <= targetHi:
    for compId in 0 ..< compCount:
      let cDots = compDotLists[compId]
      let asgn = compPickAssign[compId]
      for pos in 0 ..< cDots.len: workingPlacement[cDots[pos]] = asgn[pos]
    finalizeComponentPlacement()
    return true
  let perExtraBudget = max(200, max(0, compBudgetLeft) div max(1, compCount))
  let needMore = minSum < targetLo
  var greedySum = minSum
  for ordIdx in 0 ..< compCount:
    let compId = compOrder[ordIdx]
    loadDfsComponent(compDotLists[compId], compClueLists[compId])
    dfsMode = if needMore: modeMaxMines else: modeMinMines
    dfsFoundAny = true
    dfsBestCount = if needMore: compMaxVal[compId] else: compMinVal[compId]
    for pos in 0 ..< dfsActiveLen: dfsBestAssign[pos] = compPickAssign[compId][pos]
    dfsNodeCount = 0
    dfsNodeLimit = perExtraBudget
    dfsRestartBias = 0
    let baseTop = trailTop
    discard dfsSearchSingle()
    undoTrail(baseTop)
    remDfsPool -= min(dfsNodeCount, dfsNodeLimit)
    let newVal = dfsBestCount
    if newVal != allCountsList[compId][0]:
      var newAssign = newSeq[int8](dfsActiveLen)
      for pos in 0 ..< dfsActiveLen: newAssign[pos] = dfsBestAssign[pos]
      allCountsList[compId].add(newVal)
      allAssignList[compId].add(newAssign)
      if newVal < compMinVal[compId]:
        minSum -= compMinVal[compId] - newVal
        compMinVal[compId] = newVal
      if newVal > compMaxVal[compId]:
        maxSum += newVal - compMaxVal[compId]
        compMaxVal[compId] = newVal
      let stepDelta = newVal - allCountsList[compId][0]
      if (needMore and greedySum + stepDelta <= targetHi) or ((not needMore) and greedySum + stepDelta >= targetLo):
        greedySum += stepDelta
        compPickAssign[compId] = newAssign
        if greedySum >= targetLo and greedySum <= targetHi:
          for ci in 0 ..< compCount:
            let cDots = compDotLists[ci]
            let asgn = compPickAssign[ci]
            for pos in 0 ..< cDots.len: workingPlacement[cDots[pos]] = asgn[pos]
          finalizeComponentPlacement()
          return true
  if minSum > targetHi or maxSum < targetLo: return false
  if runSubsetDp(compDotLists, allCountsList, allAssignList, targetLo, targetHi): return true
  for ordIdx in 0 ..< compCount:
    let compId = compOrder[ordIdx]
    if compDotLists[compId].len > 120: continue
    loadDfsComponent(compDotLists[compId], compClueLists[compId])
    inc(collectStamp)
    for existing in allCountsList[compId]: collectHasCount[existing] = collectStamp
    collectCountFound = allCountsList[compId].len
    collectGoalMax = min(dfsActiveLen + 1, 32)
    dfsExactLow = 0
    dfsExactHigh = dfsActiveLen
    dfsNodeCount = 0
    dfsNodeLimit = perExtraBudget
    dfsRestartBias = 0
    let baseTop = trailTop
    dfsCollectCounts()
    undoTrail(baseTop)
    remDfsPool -= min(dfsNodeCount, dfsNodeLimit)
    for val in 0 .. dfsActiveLen:
      if collectHasCount[val] == collectStamp:
        var seen = false
        for existing in allCountsList[compId]:
          if existing == val:
            seen = true
            break
        if not seen:
          allCountsList[compId].add(val)
          allAssignList[compId].add(collectWitnesses[val])
  result = runSubsetDp(compDotLists, allCountsList, allAssignList, targetLo, targetHi)

proc emitSolvedCase(useYes: bool) =
  if not useYes:
    outputBuffer.add("N\n")
    flushOutput(false)
    return
  outputBuffer.add("Y\n")
  var cellIdx = 0
  for rowIdx in 0 ..< gridHeight:
    for colIdx in 0 ..< gridWidth:
      let dotIdx = gridToDot[cellIdx]
      if dotIdx >= 0:
        outputBuffer.add(if bestPlacement[dotIdx] == stateMine: 'X' else: '.')
      else:
        outputBuffer.add(gridChars[cellIdx])
      inc(cellIdx)
    outputBuffer.add('\n')
  flushOutput(false)

proc solveSingleCase(caseNumber: int, remCases: int) =
  gridHeight = readNextInt()
  gridWidth = readNextInt()
  mineTarget = readNextInt()
  cellCount = gridHeight * gridWidth
  dotCount = 0
  clueCount = 0
  for cellIdx in 0 ..< cellCount:
    let ch = readNextGridChar()
    gridChars[cellIdx] = ch
    if ch == '.':
      gridToDot[cellIdx] = dotCount
      dotToGrid[dotCount] = cellIdx
      dotClueLen[dotCount] = 0
      dotState[dotCount] = stateUnknown
      inc(dotCount)
    else:
      gridToDot[cellIdx] = -1
      clueGridPos[clueCount] = cellIdx
      clueNeedOrig[clueCount] = int(ch) - 48
      clueDotLen[clueCount] = 0
      inc(clueCount)
  if mineTarget < 0 or mineTarget > dotCount:
    emitSolvedCase(false)
    return
  if clueCount == 0:
    for dotIdx in 0 ..< dotCount:
      bestPlacement[dotIdx] = if dotIdx < mineTarget: stateMine else: stateSafe
    emitSolvedCase(true)
    return
  var totalClueEdges = 0
  for clueIdx in 0 ..< clueCount:
    let pos = clueGridPos[clueIdx]
    let row = pos div gridWidth
    let col = pos mod gridWidth
    clueDotStart[clueIdx] = totalClueEdges
    for dirIdx in 0 ..< 8:
      let nr = row + deltaRow[dirIdx]
      let nc = col + deltaCol[dirIdx]
      if nr >= 0 and nr < gridHeight and nc >= 0 and nc < gridWidth:
        let dotIdx = gridToDot[nr * gridWidth + nc]
        if dotIdx >= 0:
          clueDots[totalClueEdges] = dotIdx
          inc(totalClueEdges)
          inc(clueDotLen[clueIdx])
    clueRemNeed[clueIdx] = clueNeedOrig[clueIdx]
    clueRemUnk[clueIdx] = clueDotLen[clueIdx]
  var totalDotEdges = 0
  for dotIdx in 0 ..< dotCount:
    dotClueStart[dotIdx] = totalDotEdges
    let pos = dotToGrid[dotIdx]
    let row = pos div gridWidth
    let col = pos mod gridWidth
    var deg = 0
    for dirIdx in 0 ..< 8:
      let nr = row + deltaRow[dirIdx]
      let nc = col + deltaCol[dirIdx]
      if nr >= 0 and nr < gridHeight and nc >= 0 and nc < gridWidth:
        if gridToDot[nr * gridWidth + nc] == -1: inc(deg)
    totalDotEdges += deg
  for clueIdx in 0 ..< clueCount:
    let eStart = clueDotStart[clueIdx]
    for eIdx in eStart ..< eStart + clueDotLen[clueIdx]:
      let dotIdx = clueDots[eIdx]
      dotClues[dotClueStart[dotIdx] + dotClueLen[dotIdx]] = clueIdx
      inc(dotClueLen[dotIdx])
  trailTop = 0
  currentMines = 0
  currentSafe = 0
  workUsed = 0
  let caseProbeLimit = min(maxSingleProbeBudget, max(0, remProbePool) div max(1, remCases))
  let caseDfsLimit = min(maxSingleDfsBudget, max(500, max(0, remDfsPool) div max(1, remCases)))
  let caseFlipLimit = min(maxSingleLocalFlips, max(2000, max(0, remLocalPool) div max(1, remCases)))
  bestHasSolution = false
  bestSatisfied = -1
  bestViolated = clueCount + 1
  localSeed = 0x9E3779B97F4A7C15'u64 xor uint64(caseNumber * 2654435761 + mineTarget * 97 + gridHeight * 131 + gridWidth * 31)
  if localSeed == 0'u64: localSeed = 1'u64
  freeDotCount = 0
  frontierDotCount = 0
  for dotIdx in 0 ..< dotCount:
    if dotClueLen[dotIdx] == 0:
      freeDotList[freeDotCount] = dotIdx
      inc(freeDotCount)
    else:
      frontierDotList[frontierDotCount] = dotIdx
      inc(frontierDotCount)
  scopeDotLen = dotCount
  for pos in 0 ..< dotCount: scopeDotList[pos] = pos
  scopeClueLen = clueCount
  for pos in 0 ..< clueCount: scopeClueList[pos] = pos
  useScopeBound = true
  scopeMinMines = mineTarget
  scopeMaxMines = mineTarget
  var qTail = 0
  enqueueScopeClues(qTail)
  var consistent = propagateQueue(qTail)
  if consistent and currentMines + currentSafe < dotCount:
    let beforeProbe = workUsed
    consistent = runProbing(caseProbeLimit)
    remProbePool -= (workUsed - beforeProbe)
  useScopeBound = false
  if consistent:
    if buildCandidateFromCurrent(workingPlacement):
      considerCandidate(workingPlacement)
    if bestViolated > 0:
      let remMines = mineTarget - currentMines
      var remFree = 0
      for freeIdx in 0 ..< freeDotCount:
        if dotState[freeDotList[freeIdx]] == stateUnknown: inc(remFree)
      var remFront = 0
      for frontIdx in 0 ..< frontierDotCount:
        if dotState[frontierDotList[frontIdx]] == stateUnknown: inc(remFront)
      let targetLo = max(0, remMines - remFree)
      let targetHi = min(remFront, remMines)
      if targetLo <= targetHi:
        discard solveComponents(targetLo, targetHi, caseDfsLimit)
    if bestViolated > 0:
      remLocalPool -= runLocalSearch(true, caseFlipLimit)
  if not bestHasSolution or bestViolated > 0:
    remLocalPool -= runLocalSearch(false, caseFlipLimit)
  emitSolvedCase(bestHasSolution and (bestViolated == 0 or bestSatisfied > bestViolated))

readAllInput()
outputBuffer = newString(0)
let testCount = readNextInt()
remDfsPool = totalDfsBudget
remProbePool = totalProbeBudget
remLocalPool = totalLocalFlipsBudget
for caseIndex in 0 ..< testCount:
  solveSingleCase(caseIndex, testCount - caseIndex)
flushOutput(true)
