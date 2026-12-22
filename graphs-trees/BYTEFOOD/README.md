## Problem

Johnny starts at home `(p, q)` on a Manhattan grid and must return within `m` minutes.
There are `n` shops, each at `(x_i, y_i)` with food `max(0, a_i - b_i * time)`.
Inside shop `i`, he can stay `1` to `c_i` minutes and buy at most `b_i` units per minute.

He can visit each shop at most once.
Each test case ends with `0 0`, and the goal is the largest total food sum.

## Idea

For arrival time `t` and stay `k`, shop `i` gives `min(b_i * k, max(0, a_i - b_i * t))`.
Any shop with zero slope, zero stock, or too little time left is dropped before search starts.
Each case receives a fixed operation budget derived from `t` with no clock calls.

When at most `10` shops remain, a branch-and-bound search explores permutations with an additive upper bound.
For larger cases, greedy starts score candidates by food per minute, total food, density, and decay urgency.
When budget allows, best-insertion builds a route by marginal gain per added minute.

Local search then polishes the best route with dwell tuning, 2-opt reverses, relocations, inserts, replacements, swaps, and drops.
Extra budget runs deterministic ruin-and-recreate rounds to escape weak local maxima.

## Why It Works

Profit never grows as arrival gets later, so shorter travel helps whenever a shop is near empty.
Trimming a slow shop's stay only helps when a later decaying shop gains more than the trimmed minute loses.
A suffix sum checks that condition in linear time before testing shorter stays.

Dropping unreachable shops shrinks small cases into exact search, where the direct-arrival bound is always safe.
The first greedy pass always finishes, guaranteeing a complete route even on full `1000`-shop tests.
The final sanitizer rechecks uniqueness, stay bounds, deadline, and positive gain before printing.

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  MaxN = 1005
  OutBufSize = 1 shl 18
  InChunkSize = 1 shl 18
  TotalOpsBudget = 450_000_000'i64
  MinCaseBudget = 200_000'i64
  MaxCaseBudget = 8_000_000'i64

var
  inData: string = ""
  inPos: int = 0
  outBuf: array[OutBufSize, char]
  outPos: int = 0

  px, py: int32
  mLimit: int64
  rawX, rawY, rawC, rawDh, rawOrig: array[MaxN, int32]
  rawA, rawB, rawExp: array[MaxN, int64]
  cnt: int

  bestTour, bestDur: array[MaxN, int32]
  bestLen: int
  bestScore: int64

  curTour, curDur: array[MaxN, int32]
  candTour, candDur: array[MaxN, int32]
  arrBuf, gainBuf, sufFree, sufFixed: array[MaxN, int64]
  inCur: array[MaxN, bool]
  unvisList: array[MaxN, int32]

  bbTour, bbDur: array[MaxN, int32]
  bbVis: array[MaxN, bool]
  bbNodes: int64
  bbCap: int64
  bbExhausted: bool

  opsLeft: int64
  rngState: uint64

proc loadAllInput() =
  var chunks: seq[string] = @[]
  var total = 0
  while true:
    var buf = newString(InChunkSize)
    let got = stdin.readBuffer(addr buf[0], InChunkSize)
    if got <= 0:
      break
    if got < InChunkSize:
      buf.setLen(got)
    chunks.add(buf)
    total += got
  inData = newString(total)
  var pos = 0
  for i in 0 ..< chunks.len:
    let cl = chunks[i].len
    copyMem(addr inData[pos], unsafeAddr chunks[i][0], cl)
    pos += cl
  inPos = 0

proc nextInt64(): int64 =
  let n = inData.len
  while inPos < n and ord(inData[inPos]) <= 32:
    inc inPos
  var neg = false
  if inPos < n and inData[inPos] == '-':
    neg = true
    inc inPos
  elif inPos < n and inData[inPos] == '+':
    inc inPos
  var v: int64 = 0
  while inPos < n:
    let ch = inData[inPos]
    if ch >= '0' and ch <= '9':
      v = v * 10 + int64(ord(ch) - ord('0'))
      inc inPos
    else:
      break
  if neg: -v else: v

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc putChar(ch: char) {.inline.} =
  if outPos >= OutBufSize:
    flushOut()
  outBuf[outPos] = ch
  inc outPos

proc putInt(x: int64) {.inline.} =
  if outPos + 32 >= OutBufSize:
    flushOut()
  if x == 0:
    outBuf[outPos] = '0'
    inc outPos
    return
  var v = x
  if v < 0:
    outBuf[outPos] = '-'
    inc outPos
    v = -v
  var tmp: array[24, char]
  var k = 0
  while v > 0:
    tmp[k] = char(ord('0') + int(v - (v div 10) * 10))
    v = v div 10
    inc k
  while k > 0:
    dec k
    outBuf[outPos] = tmp[k]
    inc outPos

proc putPair(a, b: int64) {.inline.} =
  putInt(a)
  putChar(' ')
  putInt(b)
  putChar('\n')

proc xorshift(): uint64 {.inline.} =
  var x = rngState
  x = x xor (x shl 13)
  x = x xor (x shr 7)
  x = x xor (x shl 17)
  rngState = x
  x

proc mdist(u, v: int32): int64 {.inline.} =
  let dx = rawX[u] - rawX[v]
  let dy = rawY[u] - rawY[v]
  int64((if dx < 0: -dx else: dx) + (if dy < 0: -dy else: dy))

proc hdist(u: int32): int64 {.inline.} =
  int64(rawDh[u])

proc maxGainAt(u: int32, t: int64): int64 {.inline.} =
  if t >= rawExp[u]:
    return 0
  let rem = rawA[u] - rawB[u] * t
  let cap = rawB[u] * int64(rawC[u])
  if rem < cap: rem else: cap

proc bestKAt(u: int32, t: int64): int32 {.inline.} =
  if t >= rawExp[u]:
    return 0
  let rem = rawA[u] - rawB[u] * t
  let b = rawB[u]
  let need = (rem + b - 1) div b
  if need < int64(rawC[u]): int32(need) else: rawC[u]

proc gainForK(u: int32, t: int64, k: int32): int64 {.inline.} =
  if t >= rawExp[u] or k <= 0:
    return 0
  let rem = rawA[u] - rawB[u] * t
  let cap = rawB[u] * int64(k)
  if rem < cap: rem else: cap

proc computeTravel(seqArr: var array[MaxN, int32], length: int): int64 {.inline.} =
  if length == 0:
    return 0
  var total = hdist(seqArr[0])
  for i in 1 ..< length:
    total += mdist(seqArr[i - 1], seqArr[i])
  total += hdist(seqArr[length - 1])
  total

proc evalCore(
  seqArr: var array[MaxN, int32],
  length: int,
  durOut: var array[MaxN, int32],
  allowTune: bool,
  scoreOut: var int64
): int =
  if length == 0:
    scoreOut = 0
    return 0
  var curT: int64 = hdist(seqArr[0])
  var totalDur: int64 = 0
  var anyUrgent = false
  for i in 0 ..< length:
    let u = seqArr[i]
    if i > 0:
      curT += mdist(seqArr[i - 1], u)
    arrBuf[i] = curT
    let bk = bestKAt(u, curT)
    if bk <= 0:
      return -1
    durOut[i] = bk
    totalDur += int64(bk)
    let g = gainForK(u, curT, bk)
    gainBuf[i] = g
    if curT > 0 and g < rawB[u] * int64(rawC[u]):
      anyUrgent = true
    curT += int64(bk)
  curT += hdist(seqArr[length - 1])
  let travel = curT - totalDur
  if travel + int64(length) > mLimit:
    return -1
  var excess = curT - mLimit
  if excess > 0:
    if not anyUrgent:
      while excess > 0:
        var bestIdx = -1
        var bestLoss: int64 = 9_000_000_000_000_000_000'i64
        var bestCan: int64 = 0
        for i in 0 ..< length:
          if durOut[i] > 1:
            let u = seqArr[i]
            let gNow = gainBuf[i]
            let gPrev = gainForK(u, arrBuf[i], durOut[i] - 1)
            let loss = gNow - gPrev
            if loss < bestLoss:
              bestLoss = loss
              bestIdx = i
              if loss < rawB[u]:
                bestCan = 1
              else:
                let rem = rawA[u] - rawB[u] * arrBuf[i]
                let fullK = rem div rawB[u]
                if int64(durOut[i]) <= fullK:
                  bestCan = int64(durOut[i] - 1)
                else:
                  let canDrop = int64(durOut[i]) - fullK
                  if canDrop >= 1 and canDrop < int64(durOut[i] - 1):
                    bestCan = canDrop
                  else:
                    bestCan = 1
        if bestIdx < 0:
          return -1
        var take = excess
        if bestCan < take:
          take = bestCan
        durOut[bestIdx] -= int32(take)
        let u = seqArr[bestIdx]
        gainBuf[bestIdx] = gainForK(u, arrBuf[bestIdx], durOut[bestIdx])
        excess -= take
      curT = mLimit
    else:
      while excess > 0 and opsLeft > 0:
        opsLeft -= int64(length)
        var sShift: int64 = 0
        for i in countdown(length - 1, 0):
          sufFixed[i] = sShift
          if arrBuf[i] > 0:
            let u = seqArr[i]
            let gEarly = gainForK(u, arrBuf[i] - 1, durOut[i])
            let d = gEarly - gainBuf[i]
            if d > 0:
              sShift += d
        var bestIdx = -1
        var bestNet: int64 = -9_000_000_000_000_000_000'i64
        for i in 0 ..< length:
          if durOut[i] > 1:
            let u = seqArr[i]
            let gPrev = gainForK(u, arrBuf[i], durOut[i] - 1)
            let loss = gainBuf[i] - gPrev
            let net = sufFixed[i] - loss
            if net > bestNet:
              bestNet = net
              bestIdx = i
        if bestIdx < 0:
          return -1
        dec durOut[bestIdx]
        gainBuf[bestIdx] = gainForK(seqArr[bestIdx], arrBuf[bestIdx], durOut[bestIdx])
        for i in bestIdx + 1 ..< length:
          dec arrBuf[i]
          gainBuf[i] = gainForK(seqArr[i], arrBuf[i], durOut[i])
        dec excess
      if excess > 0:
        return -1
      curT = mLimit
  else:
    if allowTune and anyUrgent:
      var pass = 0
      while pass < 8 and opsLeft > 0:
        inc pass
        opsLeft -= int64(length)
        var sFree: int64 = 0
        var candidate = -1
        var bestDelta: int64 = 0
        for i in countdown(length - 1, 0):
          sufFree[i] = sFree
          let u = seqArr[i]
          if durOut[i] > 1:
            let gPrev = gainForK(u, arrBuf[i], durOut[i] - 1)
            let loss = gainBuf[i] - gPrev
            if sFree > loss and sFree - loss > bestDelta:
              bestDelta = sFree - loss
              candidate = i
          if arrBuf[i] > 0:
            let mg = maxGainAt(u, arrBuf[i] - 1)
            let d = mg - gainBuf[i]
            if d > 0:
              sFree += d
        if candidate < 0:
          break
        var improved = false
        let oldScore = block:
          var s: int64 = 0
          for i in 0 ..< length: s += gainBuf[i]
          s
        var tryIdx = candidate
        var tryBestScore = oldScore
        var tryBestK = durOut[tryIdx]
        let minK: int32 = 1
        var kTest = durOut[tryIdx] - 1
        while kTest >= minK and opsLeft > 0:
          let shift = int64(durOut[tryIdx] - kTest)
          opsLeft -= int64(length - tryIdx)
          var ns: int64 = 0
          for i in 0 ..< tryIdx:
            ns += gainBuf[i]
          ns += gainForK(seqArr[tryIdx], arrBuf[tryIdx], kTest)
          var ct = arrBuf[tryIdx] + int64(kTest)
          var used = ct
          for i in tryIdx + 1 ..< length:
            let u = seqArr[i]
            ct += mdist(seqArr[i - 1], u)
            let bk = bestKAt(u, ct)
            if bk > 0:
              ns += gainForK(u, ct, bk)
              ct += int64(bk)
            else:
              ct += 1
          used = ct + hdist(seqArr[length - 1])
          if used <= mLimit and ns > tryBestScore:
            tryBestScore = ns
            tryBestK = kTest
            improved = true
          if shift >= 10:
            break
          dec kTest
        if not improved:
          break
        durOut[tryIdx] = tryBestK
        var ct = arrBuf[tryIdx] + int64(tryBestK)
        gainBuf[tryIdx] = gainForK(seqArr[tryIdx], arrBuf[tryIdx], tryBestK)
        for i in tryIdx + 1 ..< length:
          let u = seqArr[i]
          ct += mdist(seqArr[i - 1], u)
          arrBuf[i] = ct
          var bk = bestKAt(u, ct)
          if bk <= 0:
            bk = 1
          durOut[i] = bk
          gainBuf[i] = gainForK(u, ct, bk)
          ct += int64(bk)
        curT = ct + hdist(seqArr[length - 1])
        if curT > mLimit:
          var ex = curT - mLimit
          while ex > 0:
            var bi = -1
            var bl: int64 = 9_000_000_000_000_000_000'i64
            for i in tryIdx + 1 ..< length:
              if durOut[i] > 1:
                let l = gainBuf[i] - gainForK(seqArr[i], arrBuf[i], durOut[i] - 1)
                if l < bl:
                  bl = l
                  bi = i
            if bi < 0:
              break
            dec durOut[bi]
            gainBuf[bi] = gainForK(seqArr[bi], arrBuf[bi], durOut[bi])
            for i in bi + 1 ..< length:
              dec arrBuf[i]
              gainBuf[i] = gainForK(seqArr[i], arrBuf[i], durOut[i])
            dec ex
          curT = mLimit
  var totalScore: int64 = 0
  for i in 0 ..< length:
    let g = gainForK(seqArr[i], arrBuf[i], durOut[i])
    gainBuf[i] = g
    totalScore += g
  scoreOut = totalScore
  length

proc sanitizeAndCommit(seqArr: var array[MaxN, int32], length: int) =
  if length <= 0:
    return
  var tmpSeq: array[MaxN, int32]
  var tmpLen = 0
  var used: array[MaxN, bool]
  for i in 0 ..< length:
    let u = seqArr[i]
    if u >= 0 and u < cnt and not used[u]:
      used[u] = true
      tmpSeq[tmpLen] = u
      inc tmpLen
  var dTmp: array[MaxN, int32]
  var sc: int64 = 0
  var rl = evalCore(tmpSeq, tmpLen, dTmp, true, sc)
  while rl < 0 and tmpLen > 0:
    var worstIdx = tmpLen - 1
    var ct: int64 = hdist(tmpSeq[0])
    for i in 0 ..< tmpLen:
      if i > 0:
        ct += mdist(tmpSeq[i - 1], tmpSeq[i])
      if ct >= rawExp[tmpSeq[i]]:
        worstIdx = i
        break
      ct += 1
    for i in worstIdx ..< tmpLen - 1:
      tmpSeq[i] = tmpSeq[i + 1]
    dec tmpLen
    rl = evalCore(tmpSeq, tmpLen, dTmp, true, sc)
  if rl > 0:
    var ct: int64 = hdist(tmpSeq[0])
    var ok = true
    var cleanSeq: array[MaxN, int32]
    var cleanDur: array[MaxN, int32]
    var cleanLen = 0
    var tot: int64 = 0
    for i in 0 ..< tmpLen:
      let u = tmpSeq[i]
      if i > 0:
        ct += mdist(tmpSeq[i - 1], u)
      let k = dTmp[i]
      if k < 1 or k > rawC[u]:
        ok = false
        break
      let g = gainForK(u, ct, k)
      if g > 0:
        cleanSeq[cleanLen] = u
        cleanDur[cleanLen] = k
        inc cleanLen
        tot += g
      ct += int64(k)
    ct += hdist(tmpSeq[tmpLen - 1])
    if ok and ct <= mLimit and tot > bestScore:
      bestScore = tot
      bestLen = cleanLen
      for i in 0 ..< cleanLen:
        bestTour[i] = cleanSeq[i]
        bestDur[i] = cleanDur[i]

proc bbDfs(curIdx: int32, curT: int64, curScore: int64, depth: int) =
  inc bbNodes
  if bbNodes > bbCap:
    bbExhausted = false
    return
  let retTime = if depth == 0: 0'i64 else: hdist(curIdx)
  if curT + retTime <= mLimit and curScore > bestScore:
    bestScore = curScore
    bestLen = depth
    for i in 0 ..< depth:
      bestTour[i] = bbTour[i]
      bestDur[i] = bbDur[i]
  if depth == cnt:
    return
  var ub: int64 = 0
  for u in 0 ..< cnt:
    if not bbVis[u]:
      let du = if depth == 0: hdist(int32(u)) else: mdist(curIdx, int32(u))
      let arr = curT + du
      if arr + 1 + hdist(int32(u)) <= mLimit and arr < rawExp[u]:
        let mg = maxGainAt(int32(u), arr)
        if mg > 0:
          ub += mg
  if curScore + ub <= bestScore:
    return
  var ordList: array[16, int32]
  var ordKey: array[16, int64]
  var oc = 0
  for u in 0 ..< cnt:
    if not bbVis[u]:
      let du = if depth == 0: hdist(int32(u)) else: mdist(curIdx, int32(u))
      let arr = curT + du
      if arr + 1 + hdist(int32(u)) <= mLimit and arr < rawExp[u]:
        let bk = bestKAt(int32(u), arr)
        let maxAllow = mLimit - arr - hdist(int32(u))
        let kTop = if int64(bk) < maxAllow: bk else: int32(maxAllow)
        if kTop >= 1:
          let g = gainForK(int32(u), arr, kTop)
          let key = (g * 100) div (du + int64(kTop))
          var pos = oc
          while pos > 0 and ordKey[pos - 1] < key:
            ordList[pos] = ordList[pos - 1]
            ordKey[pos] = ordKey[pos - 1]
            dec pos
          ordList[pos] = int32(u)
          ordKey[pos] = key
          inc oc
  for p in 0 ..< oc:
    let u = ordList[p]
    let du = if depth == 0: hdist(u) else: mdist(curIdx, u)
    let arr = curT + du
    let bk = bestKAt(u, arr)
    let maxAllow = mLimit - arr - hdist(u)
    let kTop = if int64(bk) < maxAllow: bk else: int32(maxAllow)
    var branchAll = false
    if cnt <= 6:
      var needAlt = false
      let departFull = arr + int64(kTop)
      for v in 0 ..< cnt:
        if not bbVis[v] and int32(v) != u:
          let dv = mdist(u, int32(v))
          let av = departFull + dv
          if av + 1 + hdist(int32(v)) > mLimit:
            needAlt = true
            break
          if av < rawExp[v] and maxGainAt(int32(v), av) < rawB[v] * int64(rawC[v]):
            needAlt = true
            break
      branchAll = needAlt
    bbVis[u] = true
    bbTour[depth] = u
    if branchAll:
      var k = kTop
      while k >= 1:
        let g = gainForK(u, arr, k)
        bbDur[depth] = k
        bbDfs(u, arr + int64(k), curScore + g, depth + 1)
        if bbNodes > bbCap:
          bbVis[u] = false
          return
        dec k
    else:
      let g = gainForK(u, arr, kTop)
      bbDur[depth] = kTop
      bbDfs(u, arr + int64(kTop), curScore + g, depth + 1)
      if bbNodes > bbCap:
        bbVis[u] = false
        return
    bbVis[u] = false

proc runGreedy(mode: int, outLen: var int): int64 =
  var uCount = cnt
  for i in 0 ..< cnt:
    unvisList[i] = int32(i)
  var curT: int64 = 0
  var curPos: int32 = -1
  var length = 0
  var total: int64 = 0
  while uCount > 0 and (mode == 0 or opsLeft > 0):
    opsLeft -= int64(uCount)
    var pickIdx = -1
    var pickKey: int64 = -1
    var pick2Idx = -1
    var pick2Key: int64 = -1
    var i = 0
    while i < uCount:
      let u = unvisList[i]
      let du = if curPos < 0: hdist(u) else: mdist(curPos, u)
      let arr = curT + du
      if arr >= rawExp[u] or arr + 1 + hdist(u) > mLimit:
        dec uCount
        unvisList[i] = unvisList[uCount]
        continue
      var k = bestKAt(u, arr)
      let maxAllow = mLimit - arr - hdist(u)
      if int64(k) > maxAllow:
        k = int32(maxAllow)
      let g = gainForK(u, arr, k)
      if g <= 0:
        dec uCount
        unvisList[i] = unvisList[uCount]
        continue
      let cost = du + int64(k)
      var key: int64
      if mode == 0:
        key = (g shl 12) div cost
      elif mode == 1:
        key = g
      elif mode == 2:
        key = (g shl 18) div (cost * cost)
      elif mode == 3:
        let fullRem = rawA[u] - rawB[u] * int64(rawC[u])
        let fullEnd = if fullRem >= 0: fullRem div rawB[u] else: 0'i64
        var slack = fullEnd - arr
        if slack < 1: slack = 1
        let urg = (rawB[u] * 64) div (slack + 1)
        key = ((g + urg) shl 10) div cost
      elif mode == 4:
        var life = rawExp[u] - arr
        if life < 1: life = 1
        key = ((g * (1'i64 + rawB[u])) shl 6) div (cost * life)
      elif mode == 5:
        key = (g shl 12) div (cost + 2)
      else:
        key = (g shl 12) div cost
      if key > pickKey:
        pick2Idx = pickIdx
        pick2Key = pickKey
        pickIdx = i
        pickKey = key
      elif key > pick2Key:
        pick2Idx = i
        pick2Key = key
      inc i
    if pickIdx < 0:
      break
    var chosenPos = pickIdx
    if mode >= 6 and pick2Idx >= 0 and (xorshift() mod 3'u64) == 0'u64:
      chosenPos = pick2Idx
    let u = unvisList[chosenPos]
    dec uCount
    unvisList[chosenPos] = unvisList[uCount]
    let du = if curPos < 0: hdist(u) else: mdist(curPos, u)
    let arr = curT + du
    var k = bestKAt(u, arr)
    let maxAllow = mLimit - arr - hdist(u)
    if int64(k) > maxAllow:
      k = int32(maxAllow)
    let g = gainForK(u, arr, k)
    curTour[length] = u
    curDur[length] = k
    inc length
    curT = arr + int64(k)
    curPos = u
    total += g
  outLen = length
  total

proc runBestInsert(maxAdds: int, outLen: var int): int64 =
  var length = 0
  var curScore: int64 = 0
  var used: array[MaxN, bool]
  var adds = 0
  while adds < maxAdds and opsLeft > 0:
    var bestU = -1
    var bestPos = -1
    var bestNewScore = curScore
    var bestRatio: int64 = -1
    var curTravel = computeTravel(curTour, length)
    var step = 0
    for u in 0 ..< cnt:
      if used[u]:
        continue
      if opsLeft <= 0:
        break
      inc step
      let h = hdist(int32(u))
      if h >= rawExp[u] or 2 * h + 1 > mLimit:
        continue
      var pos = 0
      while pos <= length and opsLeft > 0:
        let prevD = if pos == 0: h else: mdist(curTour[pos - 1], int32(u))
        let nextD = if pos == length: h else: mdist(int32(u), curTour[pos])
        let oldEdge = if length == 0: 0'i64
                      elif pos == 0: hdist(curTour[0])
                      elif pos == length: hdist(curTour[length - 1])
                      else: mdist(curTour[pos - 1], curTour[pos])
        let newTravel = curTravel + prevD + nextD - oldEdge
        if newTravel + int64(length + 1) <= mLimit:
          opsLeft -= int64(length + 1)
          for k in 0 ..< pos:
            candTour[k] = curTour[k]
          candTour[pos] = int32(u)
          for k in pos ..< length:
            candTour[k + 1] = curTour[k]
          var ns: int64 = 0
          let rl = evalCore(candTour, length + 1, candDur, false, ns)
          if rl > 0 and ns > curScore:
            let added = prevD + nextD - oldEdge + 1
            let ratio = ((ns - curScore) shl 10) div (if added > 0: added else: 1'i64)
            if ratio > bestRatio or (ratio == bestRatio and ns > bestNewScore):
              bestRatio = ratio
              bestNewScore = ns
              bestU = u
              bestPos = pos
        inc pos
    if bestU < 0:
      break
    for k in countdown(length, bestPos + 1):
      curTour[k] = curTour[k - 1]
    curTour[bestPos] = int32(bestU)
    inc length
    used[bestU] = true
    var ns: int64 = 0
    let rl = evalCore(curTour, length, curDur, true, ns)
    if rl > 0:
      curScore = ns
    inc adds
  outLen = length
  curScore

proc polishTour(length: var int, score: var int64) =
  if length == 0:
    return
  var ns: int64 = 0
  let rl0 = evalCore(curTour, length, curDur, true, ns)
  if rl0 <= 0:
    return
  score = ns
  for i in 0 ..< cnt:
    inCur[i] = false
  for i in 0 ..< length:
    inCur[curTour[i]] = true
  var improved = true
  var rounds = 0
  while improved and rounds < 40 and opsLeft > 0:
    improved = false
    inc rounds
    var travel = computeTravel(curTour, length)
    if length >= 2:
      var i = 0
      while i < length - 1 and opsLeft > 0:
        var j = i + 1
        while j < length and opsLeft > 0:
          let a = curTour[i]
          let b = curTour[j]
          let oldE = (if i == 0: hdist(a) else: mdist(curTour[i - 1], a)) +
                     (if j == length - 1: hdist(b) else: mdist(b, curTour[j + 1]))
          let newE = (if i == 0: hdist(b) else: mdist(curTour[i - 1], b)) +
                     (if j == length - 1: hdist(a) else: mdist(a, curTour[j + 1]))
          let nt = travel - oldE + newE
          if nt + int64(length) <= mLimit and (newE <= oldE or (j - i <= 12 and opsLeft > 100000)):
            opsLeft -= int64(length)
            for k in 0 ..< i: candTour[k] = curTour[k]
            for k in i .. j: candTour[k] = curTour[i + j - k]
            for k in j + 1 ..< length: candTour[k] = curTour[k]
            var ts: int64 = 0
            let tr = evalCore(candTour, length, candDur, false, ts)
            if tr > 0 and ts > score:
              score = ts
              for k in 0 ..< length:
                curTour[k] = candTour[k]
                curDur[k] = candDur[k]
              travel = nt
              improved = true
              break
          inc j
        if improved:
          break
        inc i
    if improved:
      continue
    if length >= 2 and opsLeft > 0:
      var i = 0
      while i < length and opsLeft > 0:
        let u = curTour[i]
        let remOld = (if i == 0: hdist(u) else: mdist(curTour[i - 1], u)) +
                     (if i == length - 1: hdist(u) else: mdist(u, curTour[i + 1]))
        var remNew: int64
        if i == 0:
          remNew = hdist(curTour[1])
        elif i == length - 1:
          remNew = hdist(curTour[length - 2])
        else:
          remNew = mdist(curTour[i - 1], curTour[i + 1])
        let baseT = travel - remOld + remNew
        var j = 0
        while j < length and opsLeft > 0:
          if j != i:
            var oldE: int64
            var newE: int64
            if j < i:
              let p = curTour[j]
              oldE = if j == 0: hdist(p) else: mdist(curTour[j - 1], p)
              newE = (if j == 0: hdist(u) else: mdist(curTour[j - 1], u)) + mdist(u, p)
            else:
              let p = curTour[j]
              oldE = if j == length - 1: hdist(p) else: mdist(p, curTour[j + 1])
              newE = mdist(p, u) + (if j == length - 1: hdist(u) else: mdist(u, curTour[j + 1]))
            let nt = baseT - oldE + newE
            if nt + int64(length) <= mLimit:
              opsLeft -= int64(length)
              var idx = 0
              for k in 0 ..< length:
                if k == i: continue
                if j < i and k == j:
                  candTour[idx] = u
                  inc idx
                candTour[idx] = curTour[k]
                inc idx
                if j > i and k == j:
                  candTour[idx] = u
                  inc idx
              var ts: int64 = 0
              let tr = evalCore(candTour, length, candDur, false, ts)
              if tr > 0 and ts > score:
                score = ts
                for k in 0 ..< length:
                  curTour[k] = candTour[k]
                  curDur[k] = candDur[k]
                travel = nt
                improved = true
                break
          inc j
        if improved:
          break
        inc i
    if improved:
      continue
    if length < cnt and opsLeft > 0:
      var bestU = -1
      var bestPos = -1
      var bestTs = score
      var u = 0
      while u < cnt and opsLeft > 0:
        if not inCur[u]:
          let hu = hdist(int32(u))
          if hu < rawExp[u] and 2 * hu + 1 <= mLimit:
            var pos = 0
            while pos <= length and opsLeft > 0:
              let prevD = if pos == 0: hu else: mdist(curTour[pos - 1], int32(u))
              let nextD = if pos == length: hu else: mdist(int32(u), curTour[pos])
              let oldEdge = if pos == 0: hdist(curTour[0])
                            elif pos == length: hdist(curTour[length - 1])
                            else: mdist(curTour[pos - 1], curTour[pos])
              let nt = travel + prevD + nextD - oldEdge
              if nt + int64(length + 1) <= mLimit:
                opsLeft -= int64(length + 1)
                for k in 0 ..< pos: candTour[k] = curTour[k]
                candTour[pos] = int32(u)
                for k in pos ..< length: candTour[k + 1] = curTour[k]
                var ts: int64 = 0
                let tr = evalCore(candTour, length + 1, candDur, false, ts)
                if tr > 0 and ts > bestTs:
                  bestTs = ts
                  bestU = u
                  bestPos = pos
              inc pos
        inc u
      if bestU >= 0:
        for k in countdown(length, bestPos + 1):
          curTour[k] = curTour[k - 1]
        curTour[bestPos] = int32(bestU)
        inc length
        inCur[bestU] = true
        var ts: int64 = 0
        let tr = evalCore(curTour, length, curDur, true, ts)
        if tr > 0:
          score = ts
        improved = true
    if improved:
      continue
    if length < cnt and opsLeft > 0:
      var bestI = -1
      var bestU = -1
      var bestTs = score
      var i = 0
      while i < length and opsLeft > 0:
        let curU = curTour[i]
        let oldE = (if i == 0: hdist(curU) else: mdist(curTour[i - 1], curU)) +
                   (if i == length - 1: hdist(curU) else: mdist(curU, curTour[i + 1]))
        var u = 0
        while u < cnt and opsLeft > 0:
          if not inCur[u] and rawB[u] * int64(rawC[u]) > 0:
            let newE = (if i == 0: hdist(int32(u)) else: mdist(curTour[i - 1], int32(u))) +
                       (if i == length - 1: hdist(int32(u)) else: mdist(int32(u), curTour[i + 1]))
            let nt = travel - oldE + newE
            if nt + int64(length) <= mLimit:
              opsLeft -= int64(length)
              for k in 0 ..< length: candTour[k] = curTour[k]
              candTour[i] = int32(u)
              var ts: int64 = 0
              let tr = evalCore(candTour, length, candDur, false, ts)
              if tr > 0 and ts > bestTs:
                bestTs = ts
                bestI = i
                bestU = u
          inc u
        inc i
      if bestI >= 0:
        inCur[curTour[bestI]] = false
        curTour[bestI] = int32(bestU)
        inCur[bestU] = true
        var ts: int64 = 0
        let tr = evalCore(curTour, length, curDur, true, ts)
        if tr > 0:
          score = ts
        improved = true
    if improved:
      continue
    if length >= 2 and opsLeft > 0:
      var i = 0
      while i < length - 1 and opsLeft > 0:
        var j = i + 1
        while j < length and opsLeft > 0:
          let a = curTour[i]
          let b = curTour[j]
          var oldE: int64
          var newE: int64
          if j == i + 1:
            oldE = (if i == 0: hdist(a) else: mdist(curTour[i - 1], a)) +
                   (if j == length - 1: hdist(b) else: mdist(b, curTour[j + 1]))
            newE = (if i == 0: hdist(b) else: mdist(curTour[i - 1], b)) +
                   (if j == length - 1: hdist(a) else: mdist(a, curTour[j + 1]))
          else:
            oldE = (if i == 0: hdist(a) else: mdist(curTour[i - 1], a)) +
                   mdist(a, curTour[i + 1]) +
                   mdist(curTour[j - 1], b) +
                   (if j == length - 1: hdist(b) else: mdist(b, curTour[j + 1]))
            newE = (if i == 0: hdist(b) else: mdist(curTour[i - 1], b)) +
                   mdist(b, curTour[i + 1]) +
                   mdist(curTour[j - 1], a) +
                   (if j == length - 1: hdist(a) else: mdist(a, curTour[j + 1]))
          let nt = travel - oldE + newE
          if nt + int64(length) <= mLimit:
            opsLeft -= int64(length)
            for k in 0 ..< length: candTour[k] = curTour[k]
            candTour[i] = b
            candTour[j] = a
            var ts: int64 = 0
            let tr = evalCore(candTour, length, candDur, false, ts)
            if tr > 0 and ts > score:
              score = ts
              for k in 0 ..< length:
                curTour[k] = candTour[k]
                curDur[k] = candDur[k]
              travel = nt
              improved = true
              break
          inc j
        if improved:
          break
        inc i
    if improved:
      continue
    if length >= 1 and opsLeft > 0:
      var bestDrop = -1
      var bestTs = score
      for i in 0 ..< length:
        if opsLeft <= 0:
          break
        opsLeft -= int64(length)
        var idx = 0
        for k in 0 ..< length:
          if k != i:
            candTour[idx] = curTour[k]
            inc idx
        var ts: int64 = 0
        let tr = evalCore(candTour, length - 1, candDur, false, ts)
        if tr >= 0 and ts > bestTs:
          bestTs = ts
          bestDrop = i
      if bestDrop >= 0:
        inCur[curTour[bestDrop]] = false
        for k in bestDrop ..< length - 1:
          curTour[k] = curTour[k + 1]
        dec length
        var ts: int64 = 0
        let tr = evalCore(curTour, length, curDur, true, ts)
        if tr >= 0:
          score = ts
        improved = true
  var fs: int64 = 0
  let fr = evalCore(curTour, length, curDur, true, fs)
  if fr >= 0:
    score = fs

proc solveCase(caseIdx: int, caseBudget: int64) =
  let n = int(nextInt64())
  mLimit = nextInt64()
  var tx, ty, tc: array[MaxN, int32]
  var ta, tb: array[MaxN, int64]
  for i in 0 ..< n:
    tx[i] = int32(nextInt64())
    ty[i] = int32(nextInt64())
    ta[i] = nextInt64()
    tb[i] = nextInt64()
    tc[i] = int32(nextInt64())
  px = int32(nextInt64())
  py = int32(nextInt64())

  cnt = 0
  for i in 0 ..< n:
    let b = tb[i]
    let a = ta[i]
    if b <= 0 or a <= 0:
      continue
    let dx = tx[i] - px
    let dy = ty[i] - py
    let dh = (if dx < 0: -dx else: dx) + (if dy < 0: -dy else: dy)
    if 2 * int64(dh) + 1 > mLimit:
      continue
    if a <= b * int64(dh):
      continue
    rawX[cnt] = tx[i]
    rawY[cnt] = ty[i]
    rawA[cnt] = a
    rawB[cnt] = b
    rawC[cnt] = tc[i]
    rawDh[cnt] = dh
    rawOrig[cnt] = int32(i + 1)
    rawExp[cnt] = (a + b - 1) div b
    inc cnt

  bestLen = 0
  bestScore = 0
  opsLeft = caseBudget
  rngState = uint64(20261222'i64 + int64(caseIdx) * 1000003'i64) xor uint64(n * 131 + int(mLimit))
  if rngState == 0'u64:
    rngState = 88172645463325252'u64

  if cnt == 0:
    putInt(int64(caseIdx))
    putChar('\n')
    putPair(0, 0)
    return

  if cnt == 1:
    var k = bestKAt(0, hdist(0))
    let maxAllow = mLimit - 2 * hdist(0)
    if int64(k) > maxAllow:
      k = int32(maxAllow)
    let g = gainForK(0, hdist(0), k)
    putInt(int64(caseIdx))
    putChar('\n')
    if k >= 1 and g > 0:
      putPair(int64(rawOrig[0]), int64(k))
    putPair(0, 0)
    return

  if cnt <= 10:
    bbNodes = 0
    bbCap = if opsLeft < 150_000: opsLeft else: 150_000
    bbExhausted = true
    for i in 0 ..< cnt:
      bbVis[i] = false
    bbDfs(-1, 0, 0, 0)
    opsLeft -= bbNodes
    if bbExhausted:
      putInt(int64(caseIdx))
      putChar('\n')
      for i in 0 ..< bestLen:
        putPair(int64(rawOrig[bestTour[i]]), int64(bestDur[i]))
      putPair(0, 0)
      return

  let maxStrategies = if cnt >= 600 and caseBudget <= 600_000: 3
                      elif caseBudget <= 1_500_000: 6
                      else: 10
  for mode in 0 ..< maxStrategies:
    if mode != 0 and opsLeft <= 0:
      break
    var cl = 0
    discard runGreedy(mode, cl)
    if cl > 0:
      sanitizeAndCommit(curTour, cl)

  if cnt <= 120 and opsLeft > 200_000:
    var cl = 0
    discard runBestInsert(min(cnt, 60), cl)
    if cl > 0:
      sanitizeAndCommit(curTour, cl)

  if bestLen > 0 and opsLeft > 0:
    var pl = bestLen
    var ps = bestScore
    for i in 0 ..< bestLen:
      curTour[i] = bestTour[i]
      curDur[i] = bestDur[i]
    polishTour(pl, ps)
    if pl > 0:
      sanitizeAndCommit(curTour, pl)

  var ilsRound = 0
  while opsLeft > 150_000 and ilsRound < 6 and bestLen >= 2:
    inc ilsRound
    var pl = bestLen
    for i in 0 ..< bestLen:
      curTour[i] = bestTour[i]
    let drops = 1 + int(xorshift() mod uint64(if bestLen >= 4: 3 else: 2))
    var d = 0
    while d < drops and pl >= 2:
      let pos = int(xorshift() mod uint64(pl))
      for k in pos ..< pl - 1:
        curTour[k] = curTour[k + 1]
      dec pl
      inc d
    var ps: int64 = 0
    polishTour(pl, ps)
    if pl > 0:
      sanitizeAndCommit(curTour, pl)

  putInt(int64(caseIdx))
  putChar('\n')
  for i in 0 ..< bestLen:
    putPair(int64(rawOrig[bestTour[i]]), int64(bestDur[i]))
  putPair(0, 0)

proc main() =
  loadAllInput()
  let t = int(nextInt64())
  var caseBudget = TotalOpsBudget div int64(if t > 0: t else: 1)
  if caseBudget < MinCaseBudget:
    caseBudget = MinCaseBudget
  if caseBudget > MaxCaseBudget:
    caseBudget = MaxCaseBudget
  for tc in 1 .. t:
    solveCase(tc, caseBudget)
  flushOut()

main()
{.pop.}
```

## Complexity

Input parsing and output buffering are linear in input and output size.
On a single case with `r` active shops, greedy selection runs in `O(r * L)` for route length `L`.
Each evaluation pass takes `O(L)` time, and local search stays within the deterministic per-case operation cap.

Memory usage is `O(n)` with fixed arrays sized to `1005` entries per test case, plus the buffered input string.
