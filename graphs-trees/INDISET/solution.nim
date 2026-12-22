{.push checks: off.}
{.passC: "-O3".}

proc ctz64(val: uint64): cint {.importc: "__builtin_ctzll", nodecl.}
proc popcnt64(val: uint64): cint {.importc: "__builtin_popcountll", nodecl.}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  stateUndecided = 0'i8
  stateIncluded = 1'i8
  stateExcluded = 2'i8
  foldMergeDeg2 = 1'i8
  maxDominationWork = 2_500_000'i64
  maxSearchWork = 24_000_000'i64
  maxSearchIterations = 8000

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let ch = ord(inputData[scanPos])
    if ch >= firstDigitValue and ch <= lastDigitValue:
      break
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let ch = ord(inputData[scanPos])
    if ch < firstDigitValue or ch > lastDigitValue:
      break
    value = value * 10 + (ch - firstDigitValue)
    inc scanPos
  result = value

proc nextRand(rngState: var uint64): uint64 =
  var xVal = rngState
  xVal = xVal xor (xVal shl 13)
  xVal = xVal xor (xVal shr 7)
  xVal = xVal xor (xVal shl 17)
  rngState = xVal
  result = xVal

proc solve() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add(' ')
  if inputData.len == 0:
    return

  var scanPos = 0
  let nodeCount = nextInt(inputData, scanPos)
  let edgeCount = nextInt(inputData, scanPos)
  if nodeCount <= 0:
    return

  let wordCount = (nodeCount + 63) shr 6
  var adjBits = newSeq[uint64](nodeCount * wordCount)
  var activeDegree = newSeq[int](nodeCount)
  var vertexState = newSeq[int8](nodeCount)
  var selfLoopFlags = newSeq[bool](nodeCount)

  for e in 0 ..< edgeCount:
    let nodeU = nextInt(inputData, scanPos) - 1
    let nodeV = nextInt(inputData, scanPos) - 1
    if nodeU < 0 or nodeU >= nodeCount or nodeV < 0 or nodeV >= nodeCount:
      continue
    if nodeU == nodeV:
      selfLoopFlags[nodeU] = true
      continue
    let wordU = nodeU shr 6
    let bitU = 1'u64 shl (nodeU and 63)
    let wordV = nodeV shr 6
    let bitV = 1'u64 shl (nodeV and 63)
    let rowU = nodeU * wordCount
    if (adjBits[rowU + wordV] and bitV) == 0'u64:
      adjBits[rowU + wordV] = adjBits[rowU + wordV] or bitV
      adjBits[nodeV * wordCount + wordU] = adjBits[nodeV * wordCount + wordU] or bitU
      inc activeDegree[nodeU]
      inc activeDegree[nodeV]

  var lowQueue = newSeq[int](0)
  var inLowQueue = newSeq[bool](nodeCount)
  var lowHead = 0

  proc pushLow(nodeId: int) =
    if vertexState[nodeId] == stateUndecided and activeDegree[nodeId] <= 2 and not inLowQueue[nodeId]:
      inLowQueue[nodeId] = true
      lowQueue.add(nodeId)

  proc removeActiveVertex(target: int) =
    if vertexState[target] != stateUndecided:
      return
    vertexState[target] = stateExcluded
    activeDegree[target] = 0
    let targetWord = target shr 6
    let targetClear = not (1'u64 shl (target and 63))
    let targetRow = target * wordCount
    for w in 0 ..< wordCount:
      var mask = adjBits[targetRow + w]
      adjBits[targetRow + w] = 0'u64
      while mask != 0'u64:
        let bitIdx = int(ctz64(mask))
        mask = mask and (mask - 1'u64)
        let neighbor = (w shl 6) or bitIdx
        let nbOffset = neighbor * wordCount + targetWord
        if (adjBits[nbOffset] and (not targetClear)) != 0'u64:
          adjBits[nbOffset] = adjBits[nbOffset] and targetClear
          dec activeDegree[neighbor]
          if activeDegree[neighbor] <= 2:
            pushLow(neighbor)

  for nodeId in 0 ..< nodeCount:
    if selfLoopFlags[nodeId]:
      removeActiveVertex(nodeId)

  var foldKind = newSeq[int8](0)
  var foldPivot = newSeq[int](0)
  var foldLeft = newSeq[int](0)
  var foldRight = newSeq[int](0)

  proc findTwoNeighbors(pivot: int, leftNode: var int, rightNode: var int): int =
    var found = 0
    let pivotRow = pivot * wordCount
    for w in 0 ..< wordCount:
      var mask = adjBits[pivotRow + w]
      while mask != 0'u64:
        let bitIdx = int(ctz64(mask))
        mask = mask and (mask - 1'u64)
        let neighbor = (w shl 6) or bitIdx
        if found == 0:
          leftNode = neighbor
        elif found == 1:
          rightNode = neighbor
        inc found
        if found >= 2:
          return found
    result = found

  proc drainLowQueue() =
    while lowHead < lowQueue.len:
      let pivot = lowQueue[lowHead]
      inc lowHead
      inLowQueue[pivot] = false
      if vertexState[pivot] != stateUndecided:
        continue
      let deg = activeDegree[pivot]
      if deg == 0:
        vertexState[pivot] = stateIncluded
      elif deg == 1:
        var leftNode = 0
        var rightNode = 0
        let found = findTwoNeighbors(pivot, leftNode, rightNode)
        if found == 1:
          removeActiveVertex(leftNode)
          vertexState[pivot] = stateIncluded
      elif deg == 2:
        var leftNode = 0
        var rightNode = 0
        let found = findTwoNeighbors(pivot, leftNode, rightNode)
        if found < 2:
          continue
        let leftRow = leftNode * wordCount
        let rightWord = rightNode shr 6
        let rightBit = 1'u64 shl (rightNode and 63)
        if (adjBits[leftRow + rightWord] and rightBit) != 0'u64:
          removeActiveVertex(leftNode)
          removeActiveVertex(rightNode)
          vertexState[pivot] = stateIncluded
        else:
          removeActiveVertex(pivot)
          let rightRow = rightNode * wordCount
          let leftWord = leftNode shr 6
          let leftBit = 1'u64 shl (leftNode and 63)
          let rightClear = not rightBit
          for w in 0 ..< wordCount:
            var mask = adjBits[rightRow + w]
            adjBits[rightRow + w] = 0'u64
            while mask != 0'u64:
              let bitIdx = int(ctz64(mask))
              mask = mask and (mask - 1'u64)
              let neighbor = (w shl 6) or bitIdx
              if neighbor == leftNode or neighbor == pivot:
                continue
              let nbRow = neighbor * wordCount
              adjBits[nbRow + rightWord] = adjBits[nbRow + rightWord] and rightClear
              if (adjBits[leftRow + w] and (1'u64 shl bitIdx)) == 0'u64:
                adjBits[leftRow + w] = adjBits[leftRow + w] or (1'u64 shl bitIdx)
                adjBits[nbRow + leftWord] = adjBits[nbRow + leftWord] or leftBit
              else:
                dec activeDegree[neighbor]
                if activeDegree[neighbor] <= 2:
                  pushLow(neighbor)
          vertexState[rightNode] = stateExcluded
          activeDegree[rightNode] = 0
          var newDeg = 0
          for w in 0 ..< wordCount:
            newDeg = newDeg + int(popcnt64(adjBits[leftRow + w]))
          activeDegree[leftNode] = newDeg
          if newDeg <= 2:
            pushLow(leftNode)
          foldKind.add(foldMergeDeg2)
          foldPivot.add(pivot)
          foldLeft.add(leftNode)
          foldRight.add(rightNode)

  for nodeId in 0 ..< nodeCount:
    if vertexState[nodeId] == stateUndecided and activeDegree[nodeId] <= 2:
      pushLow(nodeId)
  drainLowQueue()

  var domWork = 0'i64
  var domChanged = true
  while domChanged and domWork < maxDominationWork:
    domChanged = false
    for nodeU in 0 ..< nodeCount:
      if domWork >= maxDominationWork:
        break
      if vertexState[nodeU] != stateUndecided:
        continue
      let degU = activeDegree[nodeU]
      let rowU = nodeU * wordCount
      for w in 0 ..< wordCount:
        var mask = adjBits[rowU + w]
        while mask != 0'u64:
          let bitIdx = int(ctz64(mask))
          mask = mask and (mask - 1'u64)
          let nodeV = (w shl 6) or bitIdx
          if vertexState[nodeV] != stateUndecided:
            continue
          if (adjBits[rowU + (nodeV shr 6)] and (1'u64 shl (nodeV and 63))) == 0'u64:
            continue
          if degU > activeDegree[nodeV]:
            continue
          let rowV = nodeV * wordCount
          let wordV = nodeV shr 6
          let bitV = 1'u64 shl (nodeV and 63)
          var dominated = true
          for kw in 0 ..< wordCount:
            let diffBits = adjBits[rowU + kw] and (not adjBits[rowV + kw])
            let expected = if kw == wordV: bitV else: 0'u64
            if diffBits != expected:
              dominated = false
              break
          domWork = domWork + int64(wordCount)
          if dominated:
            removeActiveVertex(nodeV)
            domChanged = true
            if lowHead < lowQueue.len:
              drainLowQueue()
            if vertexState[nodeU] != stateUndecided:
              break
        if vertexState[nodeU] != stateUndecided or domWork >= maxDominationWork:
          break

  var origOfRem = newSeq[int](0)
  var remOfOrig = newSeq[int](nodeCount)
  for nodeId in 0 ..< nodeCount:
    if vertexState[nodeId] == stateUndecided:
      remOfOrig[nodeId] = origOfRem.len
      origOfRem.add(nodeId)
    else:
      remOfOrig[nodeId] = -1

  let remCount = origOfRem.len
  var finalInSet = newSeq[bool](nodeCount)
  for nodeId in 0 ..< nodeCount:
    if vertexState[nodeId] == stateIncluded:
      finalInSet[nodeId] = true

  if remCount > 0:
    let remWords = (remCount + 63) shr 6
    var remBits = newSeq[uint64](remCount * remWords)
    var remHead = newSeq[int](remCount + 1)
    var remDeg = newSeq[int](remCount)
    var totalAdj = 0
    for uIdx in 0 ..< remCount:
      let origU = origOfRem[uIdx]
      remHead[uIdx] = totalAdj
      let rowOrig = origU * wordCount
      var deg = 0
      for w in 0 ..< wordCount:
        var mask = adjBits[rowOrig + w]
        while mask != 0'u64:
          let bitIdx = int(ctz64(mask))
          mask = mask and (mask - 1'u64)
          let origV = (w shl 6) or bitIdx
          if vertexState[origV] == stateUndecided:
            inc deg
      remDeg[uIdx] = deg
      totalAdj = totalAdj + deg
    remHead[remCount] = totalAdj
    var remNbrs = newSeq[int](totalAdj)
    for uIdx in 0 ..< remCount:
      let origU = origOfRem[uIdx]
      let rowOrig = origU * wordCount
      let rowRem = uIdx * remWords
      var pos = remHead[uIdx]
      for w in 0 ..< wordCount:
        var mask = adjBits[rowOrig + w]
        while mask != 0'u64:
          let bitIdx = int(ctz64(mask))
          mask = mask and (mask - 1'u64)
          let origV = (w shl 6) or bitIdx
          if vertexState[origV] == stateUndecided:
            let vIdx = remOfOrig[origV]
            remNbrs[pos] = vIdx
            inc pos
            remBits[rowRem + (vIdx shr 6)] = remBits[rowRem + (vIdx shr 6)] or (1'u64 shl (vIdx and 63))

    var inSet = newSeq[bool](remCount)
    var tightness = newSeq[int](remCount)
    var tightXor = newSeq[int](remCount)
    var currentSize = 0
    var freeStack = newSeq[int](0)
    var inFreeStack = newSeq[bool](remCount)
    var dirtyQueue = newSeq[int](0)
    var inDirty = newSeq[bool](remCount)
    var dirtyHead = 0
    var candList = newSeq[int](0)
    var bestSet = newSeq[bool](remCount)
    var bestSize = -1
    var savedSet = newSeq[bool](remCount)
    var savedSize = 0
    var dynDeg = newSeq[int](remCount)
    var alive = newSeq[bool](remCount)
    var order = newSeq[int](remCount)
    var workUsed = 0'i64
    var rngState = uint64(0x9E3779B97F4A7C15'u64) xor (uint64(nodeCount) * 1315423911'u64) xor uint64(edgeCount)
    if rngState == 0'u64:
      rngState = 1'u64

    proc addToSet(nodeId: int) =
      inSet[nodeId] = true
      inc currentSize
      let startPos = remHead[nodeId]
      let endPos = remHead[nodeId + 1]
      workUsed = workUsed + int64(endPos - startPos)
      for pos in startPos ..< endPos:
        let neighbor = remNbrs[pos]
        let nextTight = tightness[neighbor] + 1
        tightness[neighbor] = nextTight
        tightXor[neighbor] = tightXor[neighbor] xor nodeId
        if nextTight == 1:
          if not inDirty[nodeId]:
            inDirty[nodeId] = true
            dirtyQueue.add(nodeId)

    proc removeFromSet(nodeId: int) =
      inSet[nodeId] = false
      dec currentSize
      let startPos = remHead[nodeId]
      let endPos = remHead[nodeId + 1]
      workUsed = workUsed + int64(endPos - startPos)
      for pos in startPos ..< endPos:
        let neighbor = remNbrs[pos]
        let nextTight = tightness[neighbor] - 1
        tightness[neighbor] = nextTight
        tightXor[neighbor] = tightXor[neighbor] xor nodeId
        if nextTight == 0:
          if not inSet[neighbor] and not inFreeStack[neighbor]:
            inFreeStack[neighbor] = true
            freeStack.add(neighbor)
        elif nextTight == 1:
          let owner = tightXor[neighbor]
          if inSet[owner] and not inDirty[owner]:
            inDirty[owner] = true
            dirtyQueue.add(owner)

    proc resetState() =
      for i in 0 ..< remCount:
        inSet[i] = false
        tightness[i] = 0
        tightXor[i] = 0
        inFreeStack[i] = false
        inDirty[i] = false
      currentSize = 0
      freeStack.setLen(0)
      dirtyQueue.setLen(0)
      dirtyHead = 0

    proc saveBestIfBetter() =
      if currentSize > bestSize:
        bestSize = currentSize
        for i in 0 ..< remCount:
          bestSet[i] = inSet[i]

    proc maximizeFromFreeStack() =
      while freeStack.len > 0:
        let nodeId = freeStack[freeStack.len - 1]
        freeStack.setLen(freeStack.len - 1)
        inFreeStack[nodeId] = false
        if not inSet[nodeId] and tightness[nodeId] == 0:
          addToSet(nodeId)

    proc localSearch12() =
      while dirtyHead < dirtyQueue.len and workUsed < maxSearchWork:
        maximizeFromFreeStack()
        let owner = dirtyQueue[dirtyHead]
        inc dirtyHead
        inDirty[owner] = false
        if not inSet[owner]:
          continue
        candList.setLen(0)
        let startPos = remHead[owner]
        let endPos = remHead[owner + 1]
        workUsed = workUsed + int64(endPos - startPos)
        for pos in startPos ..< endPos:
          let neighbor = remNbrs[pos]
          if not inSet[neighbor] and tightness[neighbor] == 1:
            candList.add(neighbor)
        let candCount = candList.len
        if candCount < 2:
          continue
        var swapped = false
        for firstIdx in 0 ..< candCount:
          let nodeA = candList[firstIdx]
          let rowA = nodeA * remWords
          for secondIdx in (firstIdx + 1) ..< candCount:
            inc workUsed
            let nodeB = candList[secondIdx]
            if (remBits[rowA + (nodeB shr 6)] and (1'u64 shl (nodeB and 63))) == 0'u64:
              removeFromSet(owner)
              addToSet(nodeA)
              addToSet(nodeB)
              maximizeFromFreeStack()
              swapped = true
              break
          if swapped or workUsed >= maxSearchWork:
            break
      if dirtyHead == dirtyQueue.len:
        dirtyQueue.setLen(0)
        dirtyHead = 0
      maximizeFromFreeStack()

    proc buildMinDegGreedy() =
      resetState()
      for i in 0 ..< remCount:
        dynDeg[i] = remDeg[i]
        alive[i] = true
      var aliveCount = remCount
      while aliveCount > 0 and workUsed < maxSearchWork:
        workUsed = workUsed + int64(remCount)
        var pick = -1
        var pickDeg = remCount + 1
        var pickTie = -1
        for i in 0 ..< remCount:
          if not alive[i]:
            continue
          if dynDeg[i] < pickDeg:
            pick = i
            pickDeg = dynDeg[i]
            pickTie = int(nextRand(rngState) and 0x7FFF'u64)
          elif dynDeg[i] == pickDeg:
            let tieVal = int(nextRand(rngState) and 0x7FFF'u64)
            if tieVal > pickTie:
              pick = i
              pickTie = tieVal
        if pick < 0:
          break
        addToSet(pick)
        alive[pick] = false
        dec aliveCount
        let pStart = remHead[pick]
        let pEnd = remHead[pick + 1]
        for pos in pStart ..< pEnd:
          let nb = remNbrs[pos]
          if alive[nb]:
            alive[nb] = false
            dec aliveCount
            let nStart = remHead[nb]
            let nEnd = remHead[nb + 1]
            for np in nStart ..< nEnd:
              let nb2 = remNbrs[np]
              if alive[nb2]:
                dec dynDeg[nb2]
      maximizeFromFreeStack()

    proc buildDeterministicMinDeg() =
      resetState()
      for i in 0 ..< remCount:
        dynDeg[i] = remDeg[i]
        alive[i] = true
      var aliveCount = remCount
      while aliveCount > 0:
        var pick = -1
        var pickDeg = remCount + 1
        for i in 0 ..< remCount:
          if alive[i] and dynDeg[i] < pickDeg:
            pick = i
            pickDeg = dynDeg[i]
        if pick < 0:
          break
        addToSet(pick)
        alive[pick] = false
        dec aliveCount
        let pStart = remHead[pick]
        let pEnd = remHead[pick + 1]
        for pos in pStart ..< pEnd:
          let nb = remNbrs[pos]
          if alive[nb]:
            alive[nb] = false
            dec aliveCount
            let nStart = remHead[nb]
            let nEnd = remHead[nb + 1]
            for np in nStart ..< nEnd:
              let nb2 = remNbrs[np]
              if alive[nb2]:
                dec dynDeg[nb2]
      workUsed = workUsed + int64(totalAdj)

    proc buildShuffledGreedy() =
      resetState()
      for i in 0 ..< remCount:
        order[i] = i
      for i in countdown(remCount - 1, 1):
        let swapIdx = int(nextRand(rngState) mod uint64(i + 1))
        let holdVal = order[i]
        order[i] = order[swapIdx]
        order[swapIdx] = holdVal
      for i in 0 ..< remCount:
        let nodeId = order[i]
        if tightness[nodeId] == 0:
          addToSet(nodeId)

    buildDeterministicMinDeg()
    localSearch12()
    saveBestIfBetter()

    var removeBuf = newSeq[int](0)
    var stagnant = 0
    var iterCount = 0
    while workUsed < maxSearchWork and iterCount < maxSearchIterations:
      inc iterCount
      if iterCount <= 3 and workUsed * 2 < maxSearchWork:
        buildMinDegGreedy()
        localSearch12()
        saveBestIfBetter()
      elif stagnant >= 80:
        stagnant = 0
        if (iterCount and 3) == 0:
          buildShuffledGreedy()
        else:
          buildMinDegGreedy()
        localSearch12()
        if currentSize > bestSize:
          saveBestIfBetter()
      else:
        savedSize = currentSize
        for i in 0 ..< remCount:
          savedSet[i] = inSet[i]
        var forceCount = 1
        if (nextRand(rngState) and 7'u64) == 0'u64:
          forceCount = 2
        for step in 0 ..< forceCount:
          var bestCand = -1
          var bestCandTight = remCount + 1
          let sampleCount = if remCount < 16: remCount else: 16
          for sp in 0 ..< sampleCount:
            let cand = int(nextRand(rngState) mod uint64(remCount))
            if not inSet[cand]:
              let candTight = tightness[cand]
              if candTight < bestCandTight:
                bestCandTight = candTight
                bestCand = cand
                if candTight <= 1:
                  break
          if bestCand < 0:
            break
          removeBuf.setLen(0)
          let startPos = remHead[bestCand]
          let endPos = remHead[bestCand + 1]
          for pos in startPos ..< endPos:
            let neighbor = remNbrs[pos]
            if inSet[neighbor]:
              removeBuf.add(neighbor)
          for ri in 0 ..< removeBuf.len:
            removeFromSet(removeBuf[ri])
          addToSet(bestCand)
        maximizeFromFreeStack()
        localSearch12()
        if currentSize > bestSize:
          saveBestIfBetter()
          stagnant = 0
        elif currentSize >= savedSize - 1:
          inc stagnant
        else:
          resetState()
          for i in 0 ..< remCount:
            if savedSet[i]:
              addToSet(i)
          dirtyQueue.setLen(0)
          dirtyHead = 0
          for i in 0 ..< remCount:
            inDirty[i] = false
          inc stagnant
          if savedSize == 0:
            break

    for uIdx in 0 ..< remCount:
      if bestSet[uIdx]:
        finalInSet[origOfRem[uIdx]] = true

  var stackPos = foldKind.len - 1
  while stackPos >= 0:
    let pivot = foldPivot[stackPos]
    let leftNode = foldLeft[stackPos]
    let rightNode = foldRight[stackPos]
    if finalInSet[leftNode]:
      finalInSet[rightNode] = true
      finalInSet[pivot] = false
    else:
      finalInSet[rightNode] = false
      finalInSet[pivot] = true
    dec stackPos

  var outputBuffer = ""
  var firstOut = true
  for nodeId in 0 ..< nodeCount:
    if finalInSet[nodeId]:
      if not firstOut:
        outputBuffer.add(' ')
      firstOut = false
      outputBuffer.add($(nodeId + 1))
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)
  outputBuffer.add('\n')
  stdout.write(outputBuffer)

solve()
