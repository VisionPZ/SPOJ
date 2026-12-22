{.push checks: off.}
{.passC: "-O3".}

const maxTowers = 100
const maxDisks = 100
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const infCost = 1_000_000_000_000_000'i64
const candidateMoveCap = 2_000_000
const bfsStateCap = 4096

type
  PegMask = object
    lowBits: uint64
    highBits: uint64

  SolverState = object
    towerCount: int
    targetTower: int
    diskCount: int
    maxDist: int
    towerDisks: array[maxTowers + 1, array[maxDisks + 1, int]]
    towerLen: array[maxTowers + 1, int]
    diskPeg: array[maxDisks + 1, int]
    moves: seq[int32]
    moveLimit: int
    aborted: bool

var fsCost: array[maxTowers + 1, array[maxDisks + 1, int64]]
var fsSplit: array[maxTowers + 1, array[maxDisks + 1, int]]
var lineCost: array[maxTowers + 1, array[maxDisks + 1, int64]]
var lineSplit: array[maxTowers + 1, array[maxDisks + 1, int]]
var lineAdjCost: array[maxTowers + 1, array[maxDisks + 1, int64]]

var inputData: string
var scanPos: int
var outputBuffer: string
var workState: SolverState
var altState: SolverState
var bfsStamp: int32
var bfsSeen: array[bfsStateCap, int32]
var bfsParent: array[bfsStateCap, int32]
var bfsMove: array[bfsStateCap, int32]
var bfsQueue: array[bfsStateCap, int32]

proc initTables() =
  for pegCount in 3..maxTowers:
    fsCost[pegCount][0] = 0
    fsCost[pegCount][1] = 1
    fsSplit[pegCount][1] = 0
    lineCost[pegCount][0] = 0
    lineCost[pegCount][1] = int64(pegCount - 1)
    lineSplit[pegCount][1] = 0
    lineAdjCost[pegCount][0] = 0
    lineAdjCost[pegCount][1] = 1

  for diskTotal in 2..maxDisks:
    if fsCost[3][diskTotal - 1] >= infCost div 2:
      fsCost[3][diskTotal] = infCost
    else:
      fsCost[3][diskTotal] = 2 * fsCost[3][diskTotal - 1] + 1
    fsSplit[3][diskTotal] = diskTotal - 1

    if lineCost[3][diskTotal - 1] >= infCost div 3:
      lineCost[3][diskTotal] = infCost
      lineAdjCost[3][diskTotal] = infCost
    else:
      lineCost[3][diskTotal] = 3 * lineCost[3][diskTotal - 1] + 2
      lineAdjCost[3][diskTotal] = lineCost[3][diskTotal] div 2
    lineSplit[3][diskTotal] = diskTotal - 1

  for pegCount in 4..maxTowers:
    for diskTotal in 2..maxDisks:
      var bestFs = infCost
      var bestFsCut = 1
      for cut in 1..diskTotal - 1:
        let firstPart = fsCost[pegCount][cut]
        let secondPart = fsCost[pegCount - 1][diskTotal - cut]
        if firstPart < infCost div 4 and secondPart < infCost div 2:
          let cand = 2 * firstPart + secondPart
          if cand < bestFs:
            bestFs = cand
            bestFsCut = cut
      fsCost[pegCount][diskTotal] = bestFs
      fsSplit[pegCount][diskTotal] = bestFsCut

      var bestLine = infCost
      var bestLineCut = diskTotal - 1
      for cut in 1..diskTotal - 1:
        let smallPart = lineCost[pegCount][cut]
        let bigCount = diskTotal - cut
        var bigCost = infCost
        if bigCount == 1:
          bigCost = int64(pegCount - 1)
        elif lineCost[pegCount - 1][bigCount] < infCost div 3:
          bigCost = lineCost[pegCount - 1][bigCount] + lineAdjCost[pegCount - 1][bigCount]
        if smallPart < infCost div 4 and bigCost < infCost div 2:
          let cand = 3 * smallPart + bigCost
          if cand < bestLine:
            bestLine = cand
            bestLineCut = cut
      if diskTotal <= pegCount - 1:
        var fanTotal = 0'i64
        for i in 2..diskTotal:
          fanTotal = fanTotal + int64(i)
        let fanCost = lineCost[pegCount][diskTotal - 1] + int64(pegCount - 2) + 2 * fanTotal + 1
        if fanCost < bestLine:
          bestLine = fanCost
          bestLineCut = diskTotal - 1
      lineCost[pegCount][diskTotal] = bestLine
      lineSplit[pegCount][diskTotal] = bestLineCut

      var bestAdj = bestLine
      if diskTotal == 1:
        bestAdj = 1
      else:
        for cut in 1..diskTotal - 1:
          let smallPart = lineCost[pegCount][cut]
          let bigPart = lineAdjCost[pegCount - 1][diskTotal - cut]
          if smallPart < infCost div 3 and bigPart < infCost div 2:
            let cand = 2 * smallPart + bigPart
            if cand < bestAdj:
              bestAdj = cand
      lineAdjCost[pegCount][diskTotal] = bestAdj

proc readAllInput() =
  var line = ""
  while readLine(stdin, line):
    inputData.add(line)
    inputData.add('\n')
  scanPos = 0

proc scanInt(): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendChar(ch: char) =
  outputBuffer.add(ch)
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc appendInt(val: int) =
  outputBuffer.add($val)
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc appendMove(src: int, dst: int) =
  outputBuffer.add($src)
  outputBuffer.add(' ')
  outputBuffer.add($dst)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc makeMask(pegCount: int): PegMask =
  var mask = PegMask(lowBits: 0'u64, highBits: 0'u64)
  if pegCount <= 64:
    if pegCount == 64:
      mask.lowBits = not 0'u64
    else:
      mask.lowBits = (1'u64 shl pegCount) - 1'u64
  else:
    mask.lowBits = not 0'u64
    let extra = pegCount - 64
    if extra == 64:
      mask.highBits = not 0'u64
    else:
      mask.highBits = (1'u64 shl extra) - 1'u64
  mask

proc hasPeg(mask: PegMask, peg: int): bool =
  let bitIndex = peg - 1
  if bitIndex < 64:
    (mask.lowBits and (1'u64 shl bitIndex)) != 0'u64
  else:
    (mask.highBits and (1'u64 shl (bitIndex - 64))) != 0'u64

proc withoutPeg(mask: PegMask, peg: int): PegMask =
  var nextMask = mask
  let bitIndex = peg - 1
  if bitIndex < 64:
    nextMask.lowBits = nextMask.lowBits and not (1'u64 shl bitIndex)
  else:
    nextMask.highBits = nextMask.highBits and not (1'u64 shl (bitIndex - 64))
  nextMask

proc minPeg(mask: PegMask, towerCount: int): int =
  for peg in 1..towerCount:
    if hasPeg(mask, peg):
      return peg
  0

proc maxPeg(mask: PegMask, towerCount: int): int =
  var peg = towerCount
  while peg >= 1:
    if hasPeg(mask, peg):
      return peg
    dec peg
  0

proc isMaskConnected(mask: PegMask, towerCount: int, maxDist: int): bool =
  var prevPeg = 0
  for peg in 1..towerCount:
    if hasPeg(mask, peg):
      if prevPeg != 0 and peg - prevPeg > maxDist:
        return false
      prevPeg = peg
  true

proc topDisk(state: SolverState, peg: int): int =
  let length = state.towerLen[peg]
  if length == 0:
    state.diskCount + 1
  else:
    state.towerDisks[peg][length - 1]

proc initState(
    state: var SolverState,
    towerCount: int,
    targetTower: int,
    diskCount: int,
    maxDist: int,
    initPegs: array[maxDisks + 1, int],
    moveLimit: int
) =
  state.towerCount = towerCount
  state.targetTower = targetTower
  state.diskCount = diskCount
  state.maxDist = maxDist
  state.moveLimit = moveLimit
  state.aborted = false
  state.moves.setLen(0)
  for peg in 1..towerCount:
    state.towerLen[peg] = 0
  var disk = diskCount
  while disk >= 1:
    let peg = initPegs[disk]
    let pos = state.towerLen[peg]
    state.towerDisks[peg][pos] = disk
    state.towerLen[peg] = pos + 1
    state.diskPeg[disk] = peg
    dec disk

proc recordMove(state: var SolverState, src: int, dst: int): bool =
  if state.aborted:
    return false
  if src == dst:
    return true
  if state.moves.len >= state.moveLimit:
    state.aborted = true
    return false
  let srcLen = state.towerLen[src]
  if srcLen == 0:
    state.aborted = true
    return false
  let movedDisk = state.towerDisks[src][srcLen - 1]
  let dstLen = state.towerLen[dst]
  if dstLen > 0 and state.towerDisks[dst][dstLen - 1] < movedDisk:
    state.aborted = true
    return false
  let dist = if src > dst: src - dst else: dst - src
  if dist > state.maxDist:
    state.aborted = true
    return false
  state.towerLen[src] = srcLen - 1
  state.towerDisks[dst][dstLen] = movedDisk
  state.towerLen[dst] = dstLen + 1
  state.diskPeg[movedDisk] = dst
  state.moves.add(int32((src shl 8) or dst))
  true

proc rollbackTo(state: var SolverState, savedLen: int) =
  var idx = state.moves.len - 1
  while idx >= savedLen:
    let packed = int(state.moves[idx])
    let src = packed shr 8
    let dst = packed and 255
    let dstLen = state.towerLen[dst] - 1
    let movedDisk = state.towerDisks[dst][dstLen]
    state.towerLen[dst] = dstLen
    let srcLen = state.towerLen[src]
    state.towerDisks[src][srcLen] = movedDisk
    state.towerLen[src] = srcLen + 1
    state.diskPeg[movedDisk] = src
    dec idx
  state.moves.setLen(savedLen)
  state.aborted = false

proc walkDiskInMask(state: var SolverState, disk: int, dst: int, allowed: PegMask): bool =
  if state.aborted:
    return false
  var curPeg = state.diskPeg[disk]
  if curPeg == dst:
    return true
  if topDisk(state, curPeg) != disk:
    return false
  var pathBuf: array[maxTowers + 1, int]
  var pathLen = 0
  let stepLimit = state.maxDist
  while curPeg != dst:
    var chosen = 0
    if curPeg < dst:
      let upper = if curPeg + stepLimit < dst: curPeg + stepLimit else: dst
      var nxt = upper
      while nxt > curPeg:
        if hasPeg(allowed, nxt) and topDisk(state, nxt) > disk:
          chosen = nxt
          break
        dec nxt
    else:
      let lower = if curPeg - stepLimit > dst: curPeg - stepLimit else: dst
      var nxt = lower
      while nxt < curPeg:
        if hasPeg(allowed, nxt) and topDisk(state, nxt) > disk:
          chosen = nxt
          break
        inc nxt
    if chosen == 0:
      return false
    pathBuf[pathLen] = chosen
    inc pathLen
    curPeg = chosen
  var prevPeg = state.diskPeg[disk]
  for i in 0..pathLen - 1:
    if not recordMove(state, prevPeg, pathBuf[i]):
      return false
    prevPeg = pathBuf[i]
  true

proc moveThreePegs(
    state: var SolverState,
    lowDisk: int,
    highDisk: int,
    target: int,
    pegA: int,
    pegB: int,
    pegC: int
) =
  var curHigh = highDisk
  while curHigh >= lowDisk and state.diskPeg[curHigh] == target:
    dec curHigh
  if curHigh < lowDisk or state.aborted:
    return
  let src = state.diskPeg[curHigh]
  let other = pegA + pegB + pegC - src - target
  let dist = if src > target: src - target else: target - src
  if dist <= state.maxDist:
    moveThreePegs(state, lowDisk, curHigh - 1, other, pegA, pegB, pegC)
    discard recordMove(state, src, target)
    moveThreePegs(state, lowDisk, curHigh - 1, target, pegA, pegB, pegC)
  else:
    moveThreePegs(state, lowDisk, curHigh - 1, target, pegA, pegB, pegC)
    discard recordMove(state, src, pegB)
    moveThreePegs(state, lowDisk, curHigh - 1, src, pegA, pegB, pegC)
    discard recordMove(state, pegB, target)
    moveThreePegs(state, lowDisk, curHigh - 1, target, pegA, pegB, pegC)

proc countRangeOnPeg(state: SolverState, peg: int, lowDisk: int, highDisk: int): int =
  var total = 0
  let length = state.towerLen[peg]
  for i in 0..length - 1:
    let disk = state.towerDisks[peg][i]
    if disk >= lowDisk and disk <= highDisk:
      inc total
  total

proc maxRangeOnPeg(state: SolverState, peg: int, lowDisk: int, highDisk: int): int =
  var highest = 0
  let length = state.towerLen[peg]
  for i in 0..length - 1:
    let disk = state.towerDisks[peg][i]
    if disk >= lowDisk and disk <= highDisk and disk > highest:
      highest = disk
  highest

proc allRangeOnOnePeg(state: SolverState, lowDisk: int, highDisk: int): int =
  let firstPeg = state.diskPeg[lowDisk]
  for disk in lowDisk + 1..highDisk:
    if state.diskPeg[disk] != firstPeg:
      return 0
  firstPeg

proc tryFanOutStep(
    state: var SolverState,
    lowDisk: int,
    highDisk: int,
    srcPeg: int,
    dstPeg: int,
    allowed: PegMask,
    avoidPeg: int
): bool =
  let smallCount = highDisk - lowDisk
  if smallCount <= 0:
    return walkDiskInMask(state, highDisk, dstPeg, allowed)
  var leftPegs: array[maxTowers + 1, int]
  var rightPegs: array[maxTowers + 1, int]
  var leftCount = 0
  var rightCount = 0
  let loPeg = if srcPeg < dstPeg: srcPeg else: dstPeg
  let hiPeg = if srcPeg > dstPeg: srcPeg else: dstPeg
  for peg in 1..state.towerCount:
    if hasPeg(allowed, peg) and peg != srcPeg and peg != dstPeg and peg != avoidPeg:
      if peg < loPeg:
        leftPegs[leftCount] = peg
        inc leftCount
      elif peg > hiPeg:
        rightPegs[rightCount] = peg
        inc rightCount
  var midPegs: array[maxTowers + 1, int]
  var midCount = 0
  if state.maxDist > 1 and hiPeg - loPeg <= state.maxDist:
    for peg in loPeg + 1..hiPeg - 1:
      if hasPeg(allowed, peg) and peg != avoidPeg:
        midPegs[midCount] = peg
        inc midCount
  if leftCount + rightCount + midCount < smallCount:
    return false
  var assigned: array[maxDisks + 1, int]
  var leftFront = 0
  var rightBack = rightCount - 1
  var midFront = 0
  var disk = lowDisk
  while disk < highDisk:
    if midFront < midCount:
      assigned[disk] = midPegs[midFront]
      inc midFront
    elif leftFront < leftCount and (rightBack < 0 or srcPeg - leftPegs[leftFront] >= rightPegs[rightBack] - srcPeg):
      assigned[disk] = leftPegs[leftFront]
      inc leftFront
    else:
      assigned[disk] = rightPegs[rightBack]
      dec rightBack
    inc disk
  var parkedCount = 0
  disk = lowDisk
  while disk < highDisk:
    if not walkDiskInMask(state, disk, assigned[disk], allowed):
      return false
    inc parkedCount
    inc disk
  if not walkDiskInMask(state, highDisk, dstPeg, allowed):
    return false
  disk = highDisk - 1
  while disk >= lowDisk:
    if not walkDiskInMask(state, disk, dstPeg, allowed):
      return false
    dec disk
  true

proc isDirectFanCandidate(state: SolverState, lowDisk: int, highDisk: int, stackPeg: int, targetPeg: int, allowed: PegMask): bool =
  let smallCount = highDisk - lowDisk
  if smallCount <= 0:
    return false
  var freeCount = 0
  let loPeg = if stackPeg < targetPeg: stackPeg else: targetPeg
  let hiPeg = if stackPeg > targetPeg: stackPeg else: targetPeg
  for peg in 1..state.towerCount:
    if hasPeg(allowed, peg) and peg != stackPeg and peg != targetPeg:
      if peg < loPeg or peg > hiPeg or (state.maxDist > 1 and hiPeg - loPeg <= state.maxDist):
        inc freeCount
  freeCount >= smallCount

proc tryTwoLegFanOut(
    state: var SolverState,
    lowDisk: int,
    highDisk: int,
    target: int,
    midPeg: int,
    allowed: PegMask
): bool =
  let smallCount = highDisk - lowDisk
  var sidePegs: array[maxTowers + 1, int]
  var sideCount = 0
  if midPeg < target:
    for peg in 1..midPeg - 1:
      if hasPeg(allowed, peg):
        sidePegs[sideCount] = peg
        inc sideCount
    if state.maxDist > 1:
      for peg in midPeg + 1..target - 1:
        if hasPeg(allowed, peg):
          sidePegs[sideCount] = peg
          inc sideCount
  else:
    var peg = state.towerCount
    while peg > midPeg:
      if hasPeg(allowed, peg):
        sidePegs[sideCount] = peg
        inc sideCount
      dec peg
    if state.maxDist > 1:
      var inner = target + 1
      while inner < midPeg:
        if hasPeg(allowed, inner):
          sidePegs[sideCount] = inner
          inc sideCount
        inc inner
  if sideCount < smallCount:
    return false
  var midExtra: array[maxTowers + 1, int]
  var midExtraCount = 0
  var pureSide: array[maxTowers + 1, int]
  var pureSideCount = 0
  for i in 0..sideCount - 1:
    let peg = sidePegs[i]
    if (midPeg < target and peg > midPeg) or (midPeg > target and peg < midPeg):
      midExtra[midExtraCount] = peg
      inc midExtraCount
    else:
      pureSide[pureSideCount] = peg
      inc pureSideCount
  var startOffset = pureSideCount - (smallCount - (if midExtraCount < smallCount: midExtraCount else: smallCount))
  if startOffset < 0:
    startOffset = 0
  var placed = 0
  var disk = lowDisk
  while disk < highDisk and placed < midExtraCount:
    if not walkDiskInMask(state, disk, midExtra[placed], allowed):
      return false
    inc placed
    inc disk
  var sideIdx = startOffset
  while disk < highDisk:
    if sideIdx >= pureSideCount:
      return false
    if not walkDiskInMask(state, disk, pureSide[sideIdx], allowed):
      return false
    inc sideIdx
    inc disk
  if not walkDiskInMask(state, highDisk, target, allowed):
    return false
  disk = highDisk - 1
  while disk >= lowDisk:
    if not walkDiskInMask(state, disk, target, allowed):
      return false
    dec disk
  true

proc solveRange(
    state: var SolverState,
    lowDisk: int,
    highDisk: int,
    target: int,
    allowed: PegMask,
    allowedCount: int,
    splitBias: int,
    preferFan: bool,
    splitMode: int
) =
  var curHigh = highDisk
  while curHigh >= lowDisk and state.diskPeg[curHigh] == target:
    dec curHigh
  if curHigh < lowDisk or state.aborted:
    return
  if curHigh == lowDisk:
    if not walkDiskInMask(state, curHigh, target, allowed):
      state.aborted = true
    return
  let leftEnd = minPeg(allowed, state.towerCount)
  let rightEnd = maxPeg(allowed, state.towerCount)
  if allowedCount == 3:
    var middlePeg = 0
    for peg in leftEnd + 1..rightEnd - 1:
      if hasPeg(allowed, peg):
        middlePeg = peg
        break
    moveThreePegs(state, lowDisk, curHigh, target, leftEnd, middlePeg, rightEnd)
    return

  let diskTotal = curHigh - lowDisk + 1
  let isClique = (rightEnd - leftEnd <= state.maxDist)
  let stackPeg = allRangeOnOnePeg(state, lowDisk, curHigh)

  if preferFan and not isClique and stackPeg != 0 and stackPeg != target:
    let srcDstDist = if stackPeg > target: stackPeg - target else: target - stackPeg
    if srcDstDist <= state.maxDist and isDirectFanCandidate(state, lowDisk, curHigh, stackPeg, target, allowed):
      let savedLen = state.moves.len
      if tryFanOutStep(state, lowDisk, curHigh, stackPeg, target, allowed, 0):
        return
      rollbackTo(state, savedLen)

  var baseSplit = if splitMode == 1:
    (if diskTotal >= 4: diskTotal div 4 else: 1)
  elif splitMode == 2:
    (if diskTotal >= 2: diskTotal div 2 else: 1)
  elif splitMode == 3:
    (if diskTotal >= 3: (diskTotal * 2) div 3 else: 1)
  elif isClique or state.maxDist > 1:
    fsSplit[allowedCount][diskTotal]
  else:
    lineSplit[allowedCount][diskTotal]
  baseSplit = baseSplit + splitBias
  if baseSplit < 1:
    baseSplit = 1
  if baseSplit >= diskTotal:
    baseSplit = diskTotal - 1
  let splitDisk = lowDisk + baseSplit - 1

  var chosenAux = 0
  var bestAuxScore = -1_000_000_000
  for peg in 1..state.towerCount:
    if not hasPeg(allowed, peg) or peg == target:
      continue
    if maxRangeOnPeg(state, peg, splitDisk + 1, curHigh) != 0:
      continue
    let reduced = withoutPeg(allowed, peg)
    if not isClique and not isMaskConnected(reduced, state.towerCount, state.maxDist):
      continue
    let isEndpoint = (peg == leftEnd or peg == rightEnd)
    let onPegSmall = countRangeOnPeg(state, peg, lowDisk, splitDisk)
    let distTarget = if peg > target: peg - target else: target - peg
    var score = onPegSmall * 100
    if isClique:
      if state.diskPeg[splitDisk] == peg:
        score = score + 50
      if state.towerLen[peg] == 0:
        score = score + 10
    else:
      if state.maxDist == 1:
        if isEndpoint:
          score = score + 10000
        score = score - distTarget * 3
      elif splitMode == 1:
        let distSrc = if peg > state.diskPeg[curHigh]: peg - state.diskPeg[curHigh] else: state.diskPeg[curHigh] - peg
        score = score - distSrc * 3 - distTarget
      else:
        score = score - distTarget * 2
      if state.diskPeg[splitDisk] == peg:
        score = score + 25
    if score > bestAuxScore:
      bestAuxScore = score
      chosenAux = peg

  if chosenAux != 0:
    let reduced = withoutPeg(allowed, chosenAux)
    solveRange(state, lowDisk, splitDisk, chosenAux, allowed, allowedCount, splitBias, preferFan, splitMode)
    solveRange(state, splitDisk + 1, curHigh, target, reduced, allowedCount - 1, splitBias, preferFan, splitMode)
    solveRange(state, lowDisk, splitDisk, target, allowed, allowedCount, splitBias, preferFan, splitMode)
    return

  var fallbackAux = 0
  var fallbackMax = curHigh
  var bestFallbackScore = -1_000_000_000
  for peg in 1..state.towerCount:
    if not hasPeg(allowed, peg) or peg == target:
      continue
    let blockedMax = maxRangeOnPeg(state, peg, lowDisk, curHigh)
    if blockedMax >= curHigh:
      continue
    let reduced = withoutPeg(allowed, peg)
    if not isClique and not isMaskConnected(reduced, state.towerCount, state.maxDist):
      continue
    let isEndpoint = (peg == leftEnd or peg == rightEnd)
    var score = -blockedMax * 1000
    if not isClique and isEndpoint:
      score = score + 500
    if score > bestFallbackScore:
      bestFallbackScore = score
      fallbackAux = peg
      fallbackMax = blockedMax

  if fallbackAux != 0:
    let reduced = withoutPeg(allowed, fallbackAux)
    if fallbackMax > lowDisk:
      solveRange(state, lowDisk, fallbackMax - 1, fallbackAux, allowed, allowedCount, splitBias, preferFan, splitMode)
    solveRange(state, fallbackMax + 1, curHigh, target, reduced, allowedCount - 1, splitBias, preferFan, splitMode)
    solveRange(state, lowDisk, fallbackMax, target, allowed, allowedCount, splitBias, preferFan, splitMode)
    return

  let srcPeg = state.diskPeg[curHigh]
  var evPeg = if target == rightEnd: leftEnd else: rightEnd
  if evPeg == target:
    evPeg = leftEnd
  var midPeg = 0
  if srcPeg < target:
    var candidate = target - 1
    while candidate > evPeg:
      if hasPeg(allowed, candidate) and target - candidate <= state.maxDist:
        midPeg = candidate
      dec candidate
  else:
    var candidate = target + 1
    while candidate < evPeg:
      if hasPeg(allowed, candidate) and candidate - target <= state.maxDist:
        midPeg = candidate
      inc candidate
  if midPeg == 0:
    if srcPeg < target:
      for peg in 1..target - 1:
        if hasPeg(allowed, peg) and target - peg <= state.maxDist:
          midPeg = peg
          break
    else:
      var peg = state.towerCount
      while peg > target:
        if hasPeg(allowed, peg) and peg - target <= state.maxDist:
          midPeg = peg
          break
        dec peg
  if midPeg == 0:
    state.aborted = true
    return

  let noTarget = withoutPeg(allowed, target)
  let noEv = withoutPeg(allowed, evPeg)
  let noTargetConn = isMaskConnected(noTarget, state.towerCount, state.maxDist)
  let noEvConn = isMaskConnected(noEv, state.towerCount, state.maxDist)

  if noTargetConn and noEvConn and midPeg != evPeg and midPeg != target:
    var twoLegSplit = lineSplit[allowedCount][diskTotal] + splitBias
    if twoLegSplit < 1:
      twoLegSplit = 1
    if twoLegSplit >= diskTotal:
      twoLegSplit = diskTotal - 1
    var twoLegDisk = lowDisk + twoLegSplit - 1
    let targetMax = maxRangeOnPeg(state, target, lowDisk, curHigh - 1)
    if targetMax > twoLegDisk:
      twoLegDisk = targetMax
    if preferFan and twoLegDisk == curHigh - 1:
      solveRange(state, lowDisk, curHigh - 1, target, allowed, allowedCount, splitBias, preferFan, splitMode)
      if not walkDiskInMask(state, curHigh, midPeg, allowed):
        state.aborted = true
        return
      let savedLen = state.moves.len
      if tryTwoLegFanOut(state, lowDisk, curHigh, target, midPeg, allowed):
        return
      rollbackTo(state, savedLen)
      solveRange(state, lowDisk, curHigh - 1, evPeg, allowed, allowedCount, splitBias, preferFan, splitMode)
      if not walkDiskInMask(state, curHigh, target, allowed):
        state.aborted = true
        return
      solveRange(state, lowDisk, curHigh - 1, target, allowed, allowedCount, splitBias, preferFan, splitMode)
      return

    solveRange(state, lowDisk, twoLegDisk, target, allowed, allowedCount, splitBias, preferFan, splitMode)
    solveRange(state, twoLegDisk + 1, curHigh, midPeg, noTarget, allowedCount - 1, splitBias, preferFan, splitMode)
    solveRange(state, lowDisk, twoLegDisk, evPeg, allowed, allowedCount, splitBias, preferFan, splitMode)
    solveRange(state, twoLegDisk + 1, curHigh, target, noEv, allowedCount - 1, splitBias, preferFan, splitMode)
    solveRange(state, lowDisk, twoLegDisk, target, allowed, allowedCount, splitBias, preferFan, splitMode)
    return

  solveRange(state, lowDisk, curHigh - 1, target, allowed, allowedCount, splitBias, preferFan, splitMode)
  if not walkDiskInMask(state, curHigh, midPeg, allowed):
    state.aborted = true
    return
  if preferFan:
    let savedLen = state.moves.len
    if tryTwoLegFanOut(state, lowDisk, curHigh, target, midPeg, allowed):
      return
    rollbackTo(state, savedLen)
  solveRange(state, lowDisk, curHigh - 1, evPeg, allowed, allowedCount, splitBias, preferFan, splitMode)
  if not walkDiskInMask(state, curHigh, target, allowed):
    state.aborted = true
    return
  solveRange(state, lowDisk, curHigh - 1, target, allowed, allowedCount, splitBias, preferFan, splitMode)

proc tryGreedyDirect(
    state: var SolverState,
    highDisk: int,
    target: int,
    allowed: PegMask
): bool =
  var curHigh = highDisk
  while curHigh >= 1:
    if state.aborted:
      return false
    if state.diskPeg[curHigh] == target:
      dec curHigh
      continue
    let src = state.diskPeg[curHigh]
    let loPeg = if src < target: src else: target
    let hiPeg = if src > target: src else: target
    var blockerCount = 0
    var blockers: array[maxDisks + 1, int]
    for peg in loPeg..hiPeg:
      if not hasPeg(allowed, peg):
        continue
      let length = state.towerLen[peg]
      var pos = length - 1
      while pos >= 0 and state.towerDisks[peg][pos] < curHigh:
        blockers[blockerCount] = state.towerDisks[peg][pos]
        inc blockerCount
        dec pos
    if blockerCount > 0 and state.maxDist > 1 and hiPeg - loPeg > state.maxDist:
      if topDisk(state, src) == curHigh and topDisk(state, target) > curHigh:
        if walkDiskInMask(state, curHigh, target, allowed):
          dec curHigh
          continue
    var remainingBlockers = blockerCount
    while remainingBlockers > 0:
      var pickedIdx = -1
      var pickedDisk = 0
      for i in 0..blockerCount - 1:
        let disk = blockers[i]
        if disk != 0 and topDisk(state, state.diskPeg[disk]) == disk:
          if disk < pickedDisk or pickedDisk == 0:
            pickedDisk = disk
            pickedIdx = i
      if pickedIdx < 0:
        return false
      let diskPegNow = state.diskPeg[pickedDisk]
      var bestPeg = 0
      var bestScore = 1_000_000_000
      for peg in 1..state.towerCount:
        if not hasPeg(allowed, peg):
          continue
        if peg >= loPeg and peg <= hiPeg:
          continue
        if topDisk(state, peg) <= pickedDisk:
          continue
        let moveDist = if diskPegNow > peg: diskPegNow - peg else: peg - diskPegNow
        let backDist = if peg > target: peg - target else: target - peg
        let emptyPenalty = if state.towerLen[peg] == 0: 0 elif topDisk(state, peg) > curHigh: 2 else: 50
        let score = moveDist + backDist + emptyPenalty
        if score < bestScore:
          bestScore = score
          bestPeg = peg
      if bestPeg == 0:
        return false
      if not walkDiskInMask(state, pickedDisk, bestPeg, allowed):
        return false
      blockers[pickedIdx] = 0
      dec remainingBlockers
    if not walkDiskInMask(state, curHigh, target, allowed):
      return false
    dec curHigh
  true

proc trySmallBfs(
    towerCount: int,
    targetTower: int,
    activeHigh: int,
    maxDist: int,
    initPegs: array[maxDisks + 1, int],
    resultMoves: var seq[int32]
): bool =
  if activeHigh <= 0 or activeHigh > 8 or towerCount > 12:
    return false
  var totalStates = 1
  for i in 1..activeHigh:
    if totalStates > bfsStateCap div towerCount:
      return false
    totalStates = totalStates * towerCount
  var powBase: array[10, int]
  powBase[0] = 1
  for i in 1..activeHigh - 1:
    powBase[i] = powBase[i - 1] * towerCount
  var startCode = 0
  var goalCode = 0
  for i in 0..activeHigh - 1:
    startCode = startCode + (initPegs[i + 1] - 1) * powBase[i]
    goalCode = goalCode + (targetTower - 1) * powBase[i]
  if startCode == goalCode:
    resultMoves.setLen(0)
    return true
  inc bfsStamp
  bfsSeen[startCode] = bfsStamp
  bfsParent[startCode] = -1
  var head = 0
  var tail = 0
  bfsQueue[tail] = int32(startCode)
  inc tail
  var found = false
  var tops: array[13, int]
  while head < tail:
    let code = int(bfsQueue[head])
    inc head
    for peg in 1..towerCount:
      tops[peg] = activeHigh + 1
    var rem = code
    for i in 0..activeHigh - 1:
      let peg = (rem mod towerCount) + 1
      rem = rem div towerCount
      if i + 1 < tops[peg]:
        tops[peg] = i + 1
    for src in 1..towerCount:
      let moved = tops[src]
      if moved > activeHigh:
        continue
      let movedIdx = moved - 1
      let loDst = if src - maxDist > 1: src - maxDist else: 1
      let hiDst = if src + maxDist < towerCount: src + maxDist else: towerCount
      for dst in loDst..hiDst:
        if dst == src or tops[dst] <= moved:
          continue
        let nextCode = code + (dst - src) * powBase[movedIdx]
        if bfsSeen[nextCode] == bfsStamp:
          continue
        bfsSeen[nextCode] = bfsStamp
        bfsParent[nextCode] = int32(code)
        bfsMove[nextCode] = int32((src shl 8) or dst)
        if nextCode == goalCode:
          found = true
          break
        bfsQueue[tail] = int32(nextCode)
        inc tail
      if found:
        break
    if found:
      break
  if not found:
    return false
  var revMoves: seq[int32] = @[]
  var cur = goalCode
  while cur != startCode:
    revMoves.add(bfsMove[cur])
    cur = int(bfsParent[cur])
  resultMoves.setLen(revMoves.len)
  for i in 0..revMoves.len - 1:
    resultMoves[i] = revMoves[revMoves.len - 1 - i]
  true

proc solveCase(caseIdx: int) =
  let towerCount = scanInt()
  let targetTower = scanInt()
  let diskCount = scanInt()
  let maxDist = scanInt()
  var initPegs: array[maxDisks + 1, int]
  for i in 1..diskCount:
    let tower = scanInt()
    let disk = scanInt()
    initPegs[disk] = tower

  appendInt(caseIdx)
  appendChar('\n')

  var activeHigh = diskCount
  while activeHigh >= 1 and initPegs[activeHigh] == targetTower:
    dec activeHigh
  if activeHigh == 0:
    appendChar('0')
    appendChar(' ')
    appendChar('0')
    appendChar('\n')
    return

  var lowerBound = 0
  for disk in 1..activeHigh:
    let peg = initPegs[disk]
    if peg != targetTower:
      let dist = if peg > targetTower: peg - targetTower else: targetTower - peg
      lowerBound = lowerBound + ((dist + maxDist - 1) div maxDist)

  let allPegs = makeMask(towerCount)
  var bestMoves: seq[int32] = @[]
  var haveBest = false

  var singleStack = true
  let firstStackPeg = initPegs[1]
  for disk in 2..activeHigh:
    if initPegs[disk] != firstStackPeg:
      singleStack = false
      break

  if towerCount == 3:
    initState(workState, towerCount, targetTower, diskCount, maxDist, initPegs, candidateMoveCap)
    moveThreePegs(workState, 1, activeHigh, targetTower, 1, 2, 3)
    if not workState.aborted:
      bestMoves = workState.moves
      haveBest = true
  elif maxDist < towerCount - 1 and trySmallBfs(towerCount, targetTower, activeHigh, maxDist, initPegs, bestMoves):
    haveBest = true
  else:
    var limitNow = candidateMoveCap
    initState(workState, towerCount, targetTower, diskCount, maxDist, initPegs, limitNow)
    solveRange(workState, 1, activeHigh, targetTower, allPegs, towerCount, 0, true, 0)
    if not workState.aborted:
      bestMoves = workState.moves
      haveBest = true
      limitNow = bestMoves.len

    let skipRedundant = (maxDist >= towerCount - 1 and singleStack and haveBest)

    if (not skipRedundant) and (not haveBest or bestMoves.len > lowerBound) and activeHigh <= 40:
      initState(altState, towerCount, targetTower, diskCount, maxDist, initPegs, limitNow)
      if tryGreedyDirect(altState, activeHigh, targetTower, allPegs) and not altState.aborted:
        bestMoves = altState.moves
        haveBest = true
        limitNow = bestMoves.len

    if (not skipRedundant) and (not haveBest or bestMoves.len > lowerBound):
      initState(altState, towerCount, targetTower, diskCount, maxDist, initPegs, limitNow)
      solveRange(altState, 1, activeHigh, targetTower, allPegs, towerCount, 0, false, 0)
      if not altState.aborted:
        bestMoves = altState.moves
        haveBest = true
        limitNow = bestMoves.len

    if (not skipRedundant) and maxDist < towerCount - 1:
      for mode in [1, 2, 3]:
        if haveBest and bestMoves.len <= lowerBound:
          break
        initState(altState, towerCount, targetTower, diskCount, maxDist, initPegs, limitNow)
        solveRange(altState, 1, activeHigh, targetTower, allPegs, towerCount, 0, false, mode)
        if not altState.aborted:
          bestMoves = altState.moves
          haveBest = true
          limitNow = bestMoves.len

    if (not skipRedundant) and (not haveBest or bestMoves.len > lowerBound) and (activeHigh <= 60 or maxDist < towerCount - 1):
      for bias in [-2, -1, 1, 2]:
        if haveBest and bestMoves.len <= lowerBound:
          break
        initState(altState, towerCount, targetTower, diskCount, maxDist, initPegs, limitNow)
        solveRange(altState, 1, activeHigh, targetTower, allPegs, towerCount, bias, true, 0)
        if not altState.aborted:
          bestMoves = altState.moves
          haveBest = true
          limitNow = bestMoves.len

    if not haveBest:
      initState(workState, towerCount, targetTower, diskCount, maxDist, initPegs, 5_000_000)
      solveRange(workState, 1, activeHigh, targetTower, allPegs, towerCount, 0, true, 0)
      if not workState.aborted:
        bestMoves = workState.moves
        haveBest = true

  if haveBest:
    for i in 0..bestMoves.len - 1:
      let packed = int(bestMoves[i])
      appendMove(packed shr 8, packed and 255)
  appendChar('0')
  appendChar(' ')
  appendChar('0')
  appendChar('\n')

initTables()
readAllInput()
let testCount = scanInt()
for caseIdx in 1..testCount:
  solveCase(caseIdx)
flushOutput()
