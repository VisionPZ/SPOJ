{.push checks: off.}
{.passC: "-O3".}

const
  MaxPlayers = 500
  WordCount = 8
  FlushLimit = 65536
  MaxStoredShots = MaxPlayers * MaxPlayers

type
  Bitset = array[WordCount, uint64]
  Scenario = object
    length: int
    roundCount: array[MaxPlayers, int16]
    roundOffset: array[MaxPlayers, int32]
    shots: array[MaxStoredShots, int16]

proc ctz64(x: uint64): cint {.importc: "__builtin_ctzll", nodecl.}
proc popcnt64(x: uint64): cint {.importc: "__builtin_popcountll", nodecl.}

var
  inputBuf: string = ""
  inputPos: int = 0
  outputBuf: string = ""
  numBuf: array[32, char]

  nPlayers: int
  wordLimit: int
  totalEdges: int
  outAdj: array[MaxPlayers, Bitset]
  inAdj: array[MaxPlayers, Bitset]
  initOutDeg: array[MaxPlayers, int]
  initInDeg: array[MaxPlayers, int]
  initAlive: Bitset
  initActive: Bitset

  bestMax: Scenario
  bestMin: Scenario
  curScenario: Scenario

  curAlive: Bitset
  curActive: Bitset
  curOutDeg: array[MaxPlayers, int]
  curInDeg: array[MaxPlayers, int]

  targetSet: Bitset
  uncoveredSet: Bitset
  shotArr: array[MaxPlayers, int16]
  activeList: array[MaxPlayers, int16]
  hitMask: Bitset

  matchShooter: array[MaxPlayers, int16]
  matchTarget: array[MaxPlayers, int16]
  unvisLeft: Bitset
  assignedMask: Bitset
  remActive: Bitset
  remTargets: Bitset
  coverMask: Bitset
  indepRem: Bitset
  orderArr: array[MaxPlayers, int16]
  scoreArr: array[MaxPlayers, int]
  degCopy: array[MaxPlayers, int]
  kuhnWork: int
  workBudget: int
  maxWorkLimit: int

  rngState: uint64

proc nextRand(): uint64 {.inline.} =
  var x = rngState
  x = x xor (x shl 13)
  x = x xor (x shr 7)
  x = x xor (x shl 17)
  rngState = x
  result = x

proc randMod(m: int): int {.inline.} =
  result = int(nextRand() mod uint64(m))

proc bsClear(b: var Bitset) {.inline.} =
  for w in 0..<wordLimit:
    b[w] = 0'u64

proc bsSet(b: var Bitset, idx: int) {.inline.} =
  b[idx shr 6] = b[idx shr 6] or (1'u64 shl (idx and 63))

proc bsReset(b: var Bitset, idx: int) {.inline.} =
  b[idx shr 6] = b[idx shr 6] and not (1'u64 shl (idx and 63))

proc bsTest(b: Bitset, idx: int): bool {.inline.} =
  result = (b[idx shr 6] and (1'u64 shl (idx and 63))) != 0'u64

proc bsEmpty(b: Bitset): bool {.inline.} =
  for w in 0..<wordLimit:
    if b[w] != 0'u64:
      return false
  result = true

proc bsFirst(b: Bitset): int {.inline.} =
  for w in 0..<wordLimit:
    if b[w] != 0'u64:
      return (w shl 6) + int(ctz64(b[w]))
  result = -1

proc bsIntersectNonEmpty(a, b: Bitset): bool {.inline.} =
  for w in 0..<wordLimit:
    if (a[w] and b[w]) != 0'u64:
      return true
  result = false

proc bsIntersectPop(a, b: Bitset): int {.inline.} =
  var s = 0
  for w in 0..<wordLimit:
    let x = a[w] and b[w]
    if x != 0'u64:
      s += int(popcnt64(x))
  result = s

proc bsSubsetOf(a, b: Bitset): bool {.inline.} =
  for w in 0..<wordLimit:
    if (a[w] and not b[w]) != 0'u64:
      return false
  result = true

proc bsAndNotEq(a: var Bitset, b: Bitset) {.inline.} =
  for w in 0..<wordLimit:
    a[w] = a[w] and not b[w]

proc bsFirstAnd(a, b: Bitset): int {.inline.} =
  for w in 0..<wordLimit:
    let x = a[w] and b[w]
    if x != 0'u64:
      return (w shl 6) + int(ctz64(x))
  result = -1

proc bsUniqueAnd(a, b: Bitset): int {.inline.} =
  var found = -1
  for w in 0..<wordLimit:
    var x = a[w] and b[w]
    if x != 0'u64:
      if found != -1:
        return -1
      let bit = int(ctz64(x))
      found = (w shl 6) + bit
      x = x and (x - 1'u64)
      if x != 0'u64:
        return -1
  result = found

proc flushOutput() =
  if outputBuf.len > 0:
    stdout.write(outputBuf)
    outputBuf.setLen(0)

proc appendCharRaw(c: char) {.inline.} =
  outputBuf.add(c)

proc appendStr(s: string) {.inline.} =
  outputBuf.add(s)
  if outputBuf.len >= FlushLimit:
    flushOutput()

proc appendIntRaw(val: int) {.inline.} =
  var x = val
  if x == 0:
    outputBuf.add('0')
    return
  var pos = 0
  while x > 0:
    let q = x div 10
    numBuf[pos] = char(48 + (x - q * 10))
    inc pos
    x = q
  while pos > 0:
    dec pos
    outputBuf.add(numBuf[pos])

proc loadInput() =
  var line = ""
  while readLine(stdin, line):
    inputBuf.add(line)
    inputBuf.add(' ')

proc nextInt(val: var int): bool {.inline.} =
  let lenBuf = inputBuf.len
  while inputPos < lenBuf and inputBuf[inputPos] <= ' ':
    inc inputPos
  if inputPos >= lenBuf:
    return false
  var acc = 0
  while inputPos < lenBuf and inputBuf[inputPos] > ' ':
    acc = acc * 10 + (ord(inputBuf[inputPos]) - 48)
    inc inputPos
  val = acc
  result = true

proc initState() =
  curAlive = initAlive
  curActive = initActive
  for i in 0..<nPlayers:
    curOutDeg[i] = initOutDeg[i]
    curInDeg[i] = initInDeg[i]

proc killVertex(v: int) {.inline.} =
  if not bsTest(curAlive, v):
    return
  bsReset(curAlive, v)
  let wasActive = bsTest(curActive, v)
  if wasActive:
    bsReset(curActive, v)
    for w in 0..<wordLimit:
      var x = outAdj[v][w] and curAlive[w]
      while x != 0'u64:
        let u = (w shl 6) + int(ctz64(x))
        x = x and (x - 1'u64)
        dec curInDeg[u]
  for w in 0..<wordLimit:
    var x = inAdj[v][w] and curActive[w]
    while x != 0'u64:
      let u = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      dec curOutDeg[u]
      if curOutDeg[u] == 0:
        bsReset(curActive, u)
        for ww in 0..<wordLimit:
          var y = outAdj[u][ww] and curAlive[ww]
          while y != 0'u64:
            let z = (ww shl 6) + int(ctz64(y))
            y = y and (y - 1'u64)
            dec curInDeg[z]

proc copyScenario(dst: var Scenario, src: Scenario) =
  dst.length = src.length
  let total = if src.length > 0: int(src.roundOffset[src.length - 1]) + int(src.roundCount[src.length - 1]) else: 0
  for r in 0..<src.length:
    dst.roundCount[r] = src.roundCount[r]
    dst.roundOffset[r] = src.roundOffset[r]
  for i in 0..<total:
    dst.shots[i] = src.shots[i]

proc appendRoundFromShots(sc: var Scenario, activeSnapshot: Bitset, shotList: array[MaxPlayers, int16]) =
  let r = sc.length
  let offset = if r == 0: 0 else: int(sc.roundOffset[r - 1]) + int(sc.roundCount[r - 1])
  sc.roundOffset[r] = int32(offset)
  var cnt = 0
  for w in 0..<wordLimit:
    var x = activeSnapshot[w]
    while x != 0'u64:
      let u = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      sc.shots[offset + cnt] = shotList[u]
      inc cnt
  sc.roundCount[r] = int16(cnt)
  inc sc.length

proc pickSinkCoveringAll(): int =
  for w in 0..<wordLimit:
    var x = curAlive[w] and not curActive[w]
    while x != 0'u64:
      let v = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      inc workBudget
      if curInDeg[v] > 0 and bsSubsetOf(curActive, inAdj[v]):
        return v
  result = -1

proc chooseMaxTarget(mode: int): int =
  var bestV = -1
  var bestPrimary = -1000000000
  var bestSec = -1000000000
  var bestTer = -1000000000
  var bestRatio = -1.0
  var topGain = 0
  var rclCount = 0
  var rclVerts: array[8, int16]

  if mode == 7:
    var mrvU = -1
    var mrvDeg = 1000000
    for w in 0..<wordLimit:
      var x = uncoveredSet[w]
      while x != 0'u64:
        let u = (w shl 6) + int(ctz64(x))
        x = x and (x - 1'u64)
        let d = curOutDeg[u]
        if d < mrvDeg or (d == mrvDeg and randMod(2) == 0):
          mrvDeg = d
          mrvU = u
    if mrvU != -1:
      for w in 0..<wordLimit:
        var x = outAdj[mrvU][w] and curAlive[w]
        while x != 0'u64:
          let v = (w shl 6) + int(ctz64(x))
          x = x and (x - 1'u64)
          if bsTest(targetSet, v):
            continue
          inc workBudget
          let gain = bsIntersectPop(inAdj[v], uncoveredSet)
          let isInact = if curOutDeg[v] == 0: 1 else: 0
          let primary = gain
          let sec = isInact * 1000 - curOutDeg[v]
          let ter = -curInDeg[v]
          if primary > bestPrimary or (primary == bestPrimary and (sec > bestSec or (sec == bestSec and ter > bestTer))):
            bestPrimary = primary
            bestSec = sec
            bestTer = ter
            bestV = v
      return bestV

  for w in 0..<wordLimit:
    var x = curAlive[w] and not targetSet[w]
    while x != 0'u64:
      let v = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      if curInDeg[v] == 0:
        continue
      inc workBudget
      let gain = bsIntersectPop(inAdj[v], uncoveredSet)
      if gain == 0:
        continue
      let outD = curOutDeg[v]
      let inD = curInDeg[v]
      let isInact = if outD == 0: 1 else: 0
      if mode == 0:
        let primary = gain
        let sec = isInact * 10000 - outD
        let ter = -inD
        if primary > bestPrimary or (primary == bestPrimary and (sec > bestSec or (sec == bestSec and ter > bestTer))):
          bestPrimary = primary
          bestSec = sec
          bestTer = ter
          bestV = v
      elif mode == 1:
        let primary = gain
        let sec = isInact * 10000 - outD
        let ter = inD
        if primary > bestPrimary or (primary == bestPrimary and (sec > bestSec or (sec == bestSec and ter > bestTer))):
          bestPrimary = primary
          bestSec = sec
          bestTer = ter
          bestV = v
      elif mode == 2:
        let primary = isInact
        let sec = gain
        let ter = -outD * 1000 - inD
        if primary > bestPrimary or (primary == bestPrimary and (sec > bestSec or (sec == bestSec and ter > bestTer))):
          bestPrimary = primary
          bestSec = sec
          bestTer = ter
          bestV = v
      elif mode == 3:
        let cost = float(if isInact == 1: 1 else: 2 + outD)
        let ratio = float(gain) / cost
        if ratio > bestRatio or (ratio == bestRatio and gain > topGain):
          bestRatio = ratio
          bestV = v
          topGain = gain
      elif mode == 4:
        let cost = float(if isInact == 1: 1 else: 4 + outD * 2)
        let ratio = float(gain) / cost
        if ratio > bestRatio or (ratio == bestRatio and gain > topGain):
          bestRatio = ratio
          bestV = v
          topGain = gain
      elif mode == 5:
        let score = gain * 10 + isInact * 15 - outD
        let tie = randMod(1024)
        if score > bestPrimary or (score == bestPrimary and tie > bestSec):
          bestPrimary = score
          bestSec = tie
          bestV = v
      elif mode == 6:
        let score = gain * 8 + isInact * 6 - outD + randMod(7)
        if score > bestPrimary:
          bestPrimary = score
          bestV = v
      else:
        let score = gain * 4 + isInact * 5 - (if outD > 0: 1 else: 0)
        if score > topGain:
          topGain = score
          rclCount = 0
        if score >= topGain - 2 and rclCount < 8:
          rclVerts[rclCount] = int16(v)
          inc rclCount
  if mode >= 8 and rclCount > 0:
    return int(rclVerts[randMod(rclCount)])
  result = bestV

proc runMaxFromCurrent(mode: int, startLength: int): bool =
  curScenario.length = startLength
  var hadNonTrivial = (startLength > 0)
  while not bsEmpty(curActive):
    let freeSink = pickSinkCoveringAll()
    if freeSink != -1:
      for w in 0..<wordLimit:
        var x = curActive[w]
        while x != 0'u64:
          let u = (w shl 6) + int(ctz64(x))
          x = x and (x - 1'u64)
          shotArr[u] = int16(freeSink)
      appendRoundFromShots(curScenario, curActive, shotArr)
      killVertex(freeSink)
      continue

    bsClear(targetSet)
    uncoveredSet = curActive
    for w in 0..<wordLimit:
      var x = curActive[w]
      while x != 0'u64:
        let u = (w shl 6) + int(ctz64(x))
        x = x and (x - 1'u64)
        if curOutDeg[u] == 1:
          let forcedV = bsFirstAnd(outAdj[u], curAlive)
          if forcedV != -1 and not bsTest(targetSet, forcedV):
            bsSet(targetSet, forcedV)
            bsAndNotEq(uncoveredSet, inAdj[forcedV])

    while not bsEmpty(uncoveredSet):
      let pickV = chooseMaxTarget(mode)
      if pickV == -1:
        let fallbackU = bsFirst(uncoveredSet)
        let fallbackV = bsFirstAnd(outAdj[fallbackU], curAlive)
        bsSet(targetSet, fallbackV)
        bsAndNotEq(uncoveredSet, inAdj[fallbackV])
      else:
        bsSet(targetSet, pickV)
        bsAndNotEq(uncoveredSet, inAdj[pickV])

    bsClear(hitMask)
    var actCnt = 0
    for w in 0..<wordLimit:
      var x = curActive[w]
      while x != 0'u64:
        let u = (w shl 6) + int(ctz64(x))
        x = x and (x - 1'u64)
        let uniqueT = bsUniqueAnd(outAdj[u], targetSet)
        if uniqueT != -1:
          shotArr[u] = int16(uniqueT)
          bsSet(hitMask, uniqueT)
        else:
          shotArr[u] = -1'i16
          activeList[actCnt] = int16(u)
          inc actCnt

    for i in 0..<actCnt:
      let u = int(activeList[i])
      var chosen = bsFirstAnd(outAdj[u], hitMask)
      if chosen == -1:
        var bestOut = 1000000
        for w in 0..<wordLimit:
          var x = outAdj[u][w] and targetSet[w]
          while x != 0'u64:
            let v = (w shl 6) + int(ctz64(x))
            x = x and (x - 1'u64)
            if curOutDeg[v] < bestOut:
              bestOut = curOutDeg[v]
              chosen = v
        bsSet(hitMask, chosen)
      shotArr[u] = int16(chosen)

    var killedCnt = 0
    appendRoundFromShots(curScenario, curActive, shotArr)
    for w in 0..<wordLimit:
      var x = hitMask[w]
      while x != 0'u64:
        let v = (w shl 6) + int(ctz64(x))
        x = x and (x - 1'u64)
        inc killedCnt
        killVertex(v)
    if killedCnt > 1:
      hadNonTrivial = true

  if curScenario.length > bestMax.length:
    copyScenario(bestMax, curScenario)
  result = (not hadNonTrivial)

proc replayPrefixTo(sc: Scenario, stopRound: int) =
  initState()
  for r in 0..<stopRound:
    let off = int(sc.roundOffset[r])
    let cnt = int(sc.roundCount[r])
    bsClear(hitMask)
    for i in 0..<cnt:
      bsSet(hitMask, int(sc.shots[off + i]))
    for w in 0..<wordLimit:
      var x = hitMask[w]
      while x != 0'u64:
        let v = (w shl 6) + int(ctz64(x))
        x = x and (x - 1'u64)
        killVertex(v)

proc solveMax() =
  bestMax.length = -1
  workBudget = 0
  let deterministicModes = [0, 1, 2, 3, 4, 7]
  for m in deterministicModes:
    initState()
    let provablyMax = runMaxFromCurrent(m, 0)
    if provablyMax or bestMax.length == nPlayers - 1:
      return
    if totalEdges == nPlayers * (nPlayers - 1):
      return
    if workBudget >= maxWorkLimit:
      return
  var restarts = 0
  let maxRestarts = if nPlayers <= 80: 32 elif nPlayers <= 200: 18 else: 8
  while restarts < maxRestarts and workBudget < maxWorkLimit:
    let mode = if restarts mod 3 == 0: 5 elif restarts mod 3 == 1: 6 else: 8
    initState()
    discard runMaxFromCurrent(mode, 0)
    if bestMax.length == nPlayers - 1:
      return
    inc restarts
  if bestMax.length >= 4 and workBudget < maxWorkLimit:
    var branchTries = 0
    while branchTries < 16 and workBudget < maxWorkLimit:
      let cut = 1 + randMod(bestMax.length - 1)
      copyScenario(curScenario, bestMax)
      replayPrefixTo(bestMax, cut)
      let mode = if branchTries mod 2 == 0: 6 else: 8
      discard runMaxFromCurrent(mode, cut)
      inc branchTries

proc tryAugment(v: int): bool =
  inc kuhnWork
  for w in 0..<wordLimit:
    var x = inAdj[v][w] and unvisLeft[w]
    if x != 0'u64:
      let u = (w shl 6) + int(ctz64(x))
      if matchShooter[u] == -1:
        unvisLeft[w] = unvisLeft[w] and not (1'u64 shl (u and 63))
        matchShooter[u] = int16(v)
        matchTarget[v] = int16(u)
        return true
  for w in 0..<wordLimit:
    var x = inAdj[v][w] and unvisLeft[w]
    while x != 0'u64:
      let u = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      if not bsTest(unvisLeft, u):
        continue
      bsReset(unvisLeft, u)
      let prevT = int(matchShooter[u])
      if prevT == -1 or tryAugment(prevT):
        matchShooter[u] = int16(v)
        matchTarget[v] = int16(u)
        return true
  result = false

proc sortOrderByScore(cnt: int) =
  for i in 1..<cnt:
    let v = orderArr[i]
    let sc = scoreArr[int(v)]
    var j = i - 1
    while j >= 0 and scoreArr[int(orderArr[j])] < sc:
      orderArr[j + 1] = orderArr[j]
      dec j
    orderArr[j + 1] = v

proc buildVertexCoverFromMIS(randomized: bool) =
  bsClear(coverMask)
  indepRem = curAlive
  for i in 0..<nPlayers:
    degCopy[i] = 0
  for w in 0..<wordLimit:
    var x = curAlive[w]
    while x != 0'u64:
      let v = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      inc kuhnWork
      var deg = 0
      for ww in 0..<wordLimit:
        let both = (outAdj[v][ww] or inAdj[v][ww]) and curAlive[ww]
        if both != 0'u64:
          deg += int(popcnt64(both))
      degCopy[v] = deg
  while not bsEmpty(indepRem):
    var bestV = -1
    var bestD = 1000000
    for w in 0..<wordLimit:
      var x = indepRem[w]
      while x != 0'u64:
        let v = (w shl 6) + int(ctz64(x))
        x = x and (x - 1'u64)
        inc kuhnWork
        var d = degCopy[v]
        if randomized:
          d = d * 4 + randMod(5)
        if d < bestD:
          bestD = d
          bestV = v
    bsReset(indepRem, bestV)
    for w in 0..<wordLimit:
      var nb = (outAdj[bestV][w] or inAdj[bestV][w]) and indepRem[w]
      while nb != 0'u64:
        let u = (w shl 6) + int(ctz64(nb))
        nb = nb and (nb - 1'u64)
        bsReset(indepRem, u)
        bsSet(coverMask, u)
        for ww in 0..<wordLimit:
          var nb2 = (outAdj[u][ww] or inAdj[u][ww]) and indepRem[ww]
          while nb2 != 0'u64:
            let z = (ww shl 6) + int(ctz64(nb2))
            nb2 = nb2 and (nb2 - 1'u64)
            dec degCopy[z]

proc buildVertexCoverGreedy(randomized: bool) =
  bsClear(coverMask)
  indepRem = curAlive
  for w in 0..<wordLimit:
    var x = curAlive[w]
    while x != 0'u64:
      let v = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      inc kuhnWork
      var deg = 0
      for ww in 0..<wordLimit:
        let both = (outAdj[v][ww] or inAdj[v][ww]) and curAlive[ww]
        if both != 0'u64:
          deg += int(popcnt64(both))
      degCopy[v] = deg
  while true:
    var bestV = -1
    var bestD = 0
    for w in 0..<wordLimit:
      var x = indepRem[w]
      while x != 0'u64:
        let v = (w shl 6) + int(ctz64(x))
        x = x and (x - 1'u64)
        inc kuhnWork
        var d = degCopy[v]
        if d == 0:
          continue
        if randomized:
          d = d * 4 + randMod(5)
        if d > bestD:
          bestD = d
          bestV = v
    if bestV == -1:
      break
    bsReset(indepRem, bestV)
    bsSet(coverMask, bestV)
    for w in 0..<wordLimit:
      var nb = (outAdj[bestV][w] or inAdj[bestV][w]) and indepRem[w]
      while nb != 0'u64:
        let u = (w shl 6) + int(ctz64(nb))
        nb = nb and (nb - 1'u64)
        dec degCopy[u]

proc finalizeMinShots() =
  for w in 0..<wordLimit:
    var x = remActive[w]
    while x != 0'u64:
      let u = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      if matchShooter[u] != -1:
        let v = int(matchShooter[u])
        shotArr[u] = int16(v)
        bsSet(hitMask, v)
  for w in 0..<wordLimit:
    var x = remActive[w]
    while x != 0'u64:
      let u = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      if matchShooter[u] == -1:
        var pick = bsFirstAnd(outAdj[u], hitMask)
        if pick == -1:
          pick = bsFirstAnd(outAdj[u], curAlive)
          bsSet(hitMask, pick)
        shotArr[u] = int16(pick)

proc assignMinRound(mode: int): bool =
  bsClear(hitMask)
  bsClear(assignedMask)
  for i in 0..<nPlayers:
    shotArr[i] = -1'i16
    matchShooter[i] = -1'i16
    matchTarget[i] = -1'i16

  for w in 0..<wordLimit:
    var x = curActive[w]
    while x != 0'u64:
      let u = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      if curOutDeg[u] == 1:
        let v = bsFirstAnd(outAdj[u], curAlive)
        shotArr[u] = int16(v)
        bsSet(assignedMask, u)
        bsSet(hitMask, v)

  for w in 0..<wordLimit:
    remActive[w] = curActive[w] and not assignedMask[w]
    remTargets[w] = curAlive[w] and not hitMask[w]

  if bsEmpty(remActive):
    return true

  let useCover = (mode == 5 or mode == 6 or mode == 7 or mode == 8)
  if useCover:
    if mode == 5:
      buildVertexCoverFromMIS(false)
    elif mode == 6:
      buildVertexCoverFromMIS(true)
    elif mode == 7:
      buildVertexCoverGreedy(false)
    else:
      buildVertexCoverGreedy(true)

  var orderCnt = 0
  for w in 0..<wordLimit:
    var x = remTargets[w]
    while x != 0'u64:
      let v = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      if not bsIntersectNonEmpty(inAdj[v], remActive):
        continue
      let outD = curOutDeg[v]
      let inD = curInDeg[v]
      let actBonus = if outD > 0: 100000 else: 0
      var sc = 0
      if mode == 0:
        sc = outD + inD
      elif mode == 1:
        sc = outD * 1000 + inD
      elif mode == 2:
        sc = actBonus + outD * 1000 + inD
      elif mode == 3:
        sc = actBonus + (outD + inD)
      elif mode == 4:
        sc = actBonus + outD * 1000 - inD
      elif useCover:
        let covBonus = if bsTest(coverMask, v): 10000000 else: 0
        sc = covBonus + actBonus + outD + inD
      else:
        sc = actBonus + (outD + inD) * 4 + randMod(200)
      scoreArr[v] = sc
      orderArr[orderCnt] = int16(v)
      inc orderCnt

  sortOrderByScore(orderCnt)

  for i in 0..<orderCnt:
    let v = int(orderArr[i])
    var directU = -1
    for w in 0..<wordLimit:
      var x = inAdj[v][w] and remActive[w]
      while x != 0'u64:
        let u = (w shl 6) + int(ctz64(x))
        x = x and (x - 1'u64)
        if matchShooter[u] == -1:
          directU = u
          break
      if directU != -1:
        break
    if directU != -1:
      matchShooter[directU] = int16(v)
      matchTarget[v] = int16(directU)
      continue
    unvisLeft = remActive
    discard tryAugment(v)

  finalizeMinShots()
  result = false

proc checkOneRoundCover(mode: int): bool =
  initState()
  bsClear(hitMask)
  bsClear(assignedMask)
  for i in 0..<nPlayers:
    shotArr[i] = -1'i16
    matchShooter[i] = -1'i16
    matchTarget[i] = -1'i16

  for w in 0..<wordLimit:
    var x = curActive[w]
    while x != 0'u64:
      let u = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      if curOutDeg[u] == 1:
        let v = bsFirstAnd(outAdj[u], curAlive)
        shotArr[u] = int16(v)
        bsSet(assignedMask, u)
        bsSet(hitMask, v)

  for w in 0..<wordLimit:
    remActive[w] = curActive[w] and not assignedMask[w]
    remTargets[w] = curAlive[w] and not hitMask[w]

  if mode == 0:
    buildVertexCoverFromMIS(false)
  elif mode == 1:
    buildVertexCoverFromMIS(true)
  elif mode == 2:
    buildVertexCoverGreedy(false)
  else:
    buildVertexCoverGreedy(true)

  var needCnt = 0
  for w in 0..<wordLimit:
    var x = coverMask[w] and remTargets[w]
    while x != 0'u64:
      let v = (w shl 6) + int(ctz64(x))
      x = x and (x - 1'u64)
      if not bsIntersectNonEmpty(inAdj[v], remActive):
        return false
      orderArr[needCnt] = int16(v)
      scoreArr[v] = curOutDeg[v] + curInDeg[v]
      inc needCnt
  sortOrderByScore(needCnt)

  for i in 0..<needCnt:
    let v = int(orderArr[i])
    unvisLeft = remActive
    if not tryAugment(v):
      return false

  finalizeMinShots()
  curScenario.length = 0
  appendRoundFromShots(curScenario, curActive, shotArr)
  copyScenario(bestMin, curScenario)
  result = true

proc runMinScenario(mode: int): bool =
  initState()
  curScenario.length = 0
  var allForced = true
  while not bsEmpty(curActive):
    if curScenario.length >= bestMin.length:
      return false
    if not assignMinRound(mode):
      allForced = false
    appendRoundFromShots(curScenario, curActive, shotArr)
    for w in 0..<wordLimit:
      var x = hitMask[w]
      while x != 0'u64:
        let v = (w shl 6) + int(ctz64(x))
        x = x and (x - 1'u64)
        killVertex(v)
  if curScenario.length < bestMin.length:
    copyScenario(bestMin, curScenario)
  result = allForced

proc solveMin() =
  if totalEdges == 0:
    bestMin.length = 0
    return
  bestMin.length = nPlayers + 5
  kuhnWork = 0

  let modes = [2, 3, 4, 5, 7, 1, 0]
  for m in modes:
    let provablyMin = runMinScenario(m)
    if provablyMin or bestMin.length == 1:
      return
    if kuhnWork >= maxWorkLimit:
      return

  if bestMin.length >= 2 and kuhnWork < maxWorkLimit:
    var oneTries = 0
    let maxOneTries = if nPlayers <= 80: 40 elif nPlayers <= 200: 18 else: 8
    while oneTries < maxOneTries and kuhnWork < maxWorkLimit:
      let m = if oneTries mod 2 == 0: 1 else: 3
      if checkOneRoundCover(m):
        return
      inc oneTries

  if bestMin.length >= 2 and kuhnWork < maxWorkLimit:
    var restarts = 0
    let maxRestarts = if nPlayers <= 80: 28 elif nPlayers <= 200: 12 else: 4
    while restarts < maxRestarts and kuhnWork < maxWorkLimit:
      let m = if restarts mod 3 == 0: 6 elif restarts mod 3 == 1: 8 else: 9
      discard runMinScenario(m)
      if bestMin.length == 1:
        return
      inc restarts

proc emitScenario(sc: Scenario) =
  appendIntRaw(sc.length)
  appendCharRaw('\n')
  if outputBuf.len >= FlushLimit:
    flushOutput()
  for r in 0..<sc.length:
    let off = int(sc.roundOffset[r])
    let cnt = int(sc.roundCount[r])
    for i in 0..<cnt:
      if i > 0:
        appendCharRaw(' ')
      appendIntRaw(int(sc.shots[off + i]) + 1)
    appendCharRaw('\n')
    if outputBuf.len >= FlushLimit:
      flushOutput()

proc main() =
  loadInput()
  var tCases = 0
  if not nextInt(tCases):
    return
  for caseIdx in 1..tCases:
    if not nextInt(nPlayers):
      break
    wordLimit = (nPlayers + 63) shr 6
    maxWorkLimit = if nPlayers <= 100: 400000 elif nPlayers <= 250: 250000 else: 150000
    totalEdges = 0
    bsClear(initAlive)
    bsClear(initActive)
    for i in 0..<nPlayers:
      bsSet(initAlive, i)
      bsClear(outAdj[i])
      bsClear(inAdj[i])
      initOutDeg[i] = 0
      initInDeg[i] = 0

    for i in 0..<nPlayers:
      var d = 0
      discard nextInt(d)
      for j in 0..<d:
        var target = 0
        discard nextInt(target)
        let v = target - 1
        if v >= 0 and v < nPlayers and v != i and not bsTest(outAdj[i], v):
          bsSet(outAdj[i], v)
          bsSet(inAdj[v], i)
          inc initOutDeg[i]
          inc initInDeg[v]
          inc totalEdges
      if initOutDeg[i] > 0:
        bsSet(initActive, i)

    if totalEdges == 0:
      appendStr("case ")
      appendIntRaw(caseIdx)
      appendStr(" N\n")
      continue

    rngState = uint64(caseIdx) * 0x9E3779B97F4A7C15'u64 + 0xBF58476D1CE4E5B9'u64
    solveMin()
    rngState = uint64(caseIdx) * 0xD1B54A32D192ED03'u64 + 0x94D049BB133111EB'u64
    solveMax()

    if bestMin.length <= 0 or bestMax.length <= 0:
      appendStr("case ")
      appendIntRaw(caseIdx)
      appendStr(" N\n")
      continue

    appendStr("case ")
    appendIntRaw(caseIdx)
    appendStr(" Y\n")
    if bestMax.length >= bestMin.length:
      emitScenario(bestMax)
      emitScenario(bestMin)
    else:
      emitScenario(bestMin)
      emitScenario(bestMax)
  flushOutput()

main()
