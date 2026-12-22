{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxElements = 40
const maxBits = 64
const deBruijn64 = 0x03F79D71B4CB0A89'u64
const deBruijnTable: array[64, int] = [
  0, 1, 48, 2, 57, 49, 28, 3,
  61, 58, 50, 42, 38, 29, 17, 4,
  62, 55, 59, 36, 53, 51, 43, 22,
  45, 39, 33, 30, 24, 18, 12, 5,
  63, 47, 56, 27, 60, 41, 37, 16,
  54, 35, 52, 21, 44, 32, 23, 11,
  46, 26, 40, 15, 34, 20, 31, 10,
  25, 14, 19, 9, 13, 8, 7, 6
]

proc countBits(value: int64): int {.inline.} =
  var bits = uint64(value)
  bits = bits - ((bits shr 1) and 0x5555555555555555'u64)
  bits = (bits and 0x3333333333333333'u64) + ((bits shr 2) and 0x3333333333333333'u64)
  bits = (bits + (bits shr 4)) and 0x0F0F0F0F0F0F0F0F'u64
  result = int((bits * 0x0101010101010101'u64) shr 56)

proc firstSetBit(value: int64): int {.inline.} =
  let lowBit = uint64(value and (-value))
  result = deBruijnTable[int((lowBit * deBruijn64) shr 58)]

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  result = value

proc nextInt64(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10'i64 + int64(ord(data[pos]) - firstDigitValue)
    pos += 1
  result = value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var zeroMasks: array[maxElements, int64]
var bitOwners: array[maxBits, int64]
var prunedCount = 0
var witnessMask = 0'i64

proc greedyCover(needStart: int64, candStart: int64, limit: int, chosen: var int64): bool =
  var need = needStart
  var cand = candStart
  var steps = 0
  chosen = 0'i64
  while need != 0'i64 and steps < limit:
    var bestIdx = -1
    var bestGain = 0
    var iter = cand
    while iter != 0'i64:
      let idx = firstSetBit(iter)
      iter = iter and (iter - 1'i64)
      let gain = countBits(zeroMasks[idx] and need)
      if gain > bestGain:
        bestGain = gain
        bestIdx = idx
    if bestGain == 0:
      return false
    chosen = chosen or (1'i64 shl bestIdx)
    cand = cand xor (1'i64 shl bestIdx)
    need = need and (not zeroMasks[bestIdx])
    steps += 1
  result = need == 0'i64

proc solveSetCover(needStart: int64, candStart: int64, remStart: int): bool =
  var need = needStart
  var cand = candStart
  var rem = remStart
  var forced = 0'i64

  while true:
    if need == 0'i64:
      witnessMask = forced
      return true
    if rem <= 0:
      return false

    var changed = false
    var activeBitsList: array[maxBits, int]
    var activeBitCands: array[maxBits, int64]
    var activeBitDeg: array[maxBits, int]
    var bitCount = 0

    var iterBits = need
    while iterBits != 0'i64:
      let bitPos = firstSetBit(iterBits)
      iterBits = iterBits and (iterBits - 1'i64)
      let owners = bitOwners[bitPos] and cand
      let deg = countBits(owners)
      if deg == 0:
        return false
      if deg == 1:
        let onlyIdx = firstSetBit(owners)
        forced = forced or owners
        cand = cand xor owners
        need = need and (not zeroMasks[onlyIdx])
        rem -= 1
        changed = true
        break
      activeBitsList[bitCount] = bitPos
      activeBitCands[bitCount] = owners
      activeBitDeg[bitCount] = deg
      bitCount += 1

    if changed:
      continue

    var bitDropped: array[maxBits, bool]
    for i in 0..<bitCount:
      if bitDropped[i]:
        continue
      let ci = activeBitCands[i]
      for j in (i + 1)..<bitCount:
        if bitDropped[j]:
          continue
        let cj = activeBitCands[j]
        let common = ci and cj
        if common == ci:
          bitDropped[j] = true
          need = need xor (1'i64 shl activeBitsList[j])
          changed = true
        elif common == cj:
          bitDropped[i] = true
          need = need xor (1'i64 shl activeBitsList[i])
          changed = true
          break

    var candIdx: array[maxElements, int]
    var candEff: array[maxElements, int64]
    var candPop: array[maxElements, int]
    var candCount = 0
    var iterCand = cand
    while iterCand != 0'i64:
      let idx = firstSetBit(iterCand)
      iterCand = iterCand and (iterCand - 1'i64)
      let eff = zeroMasks[idx] and need
      if eff == 0'i64:
        cand = cand xor (1'i64 shl idx)
        changed = true
      else:
        candIdx[candCount] = idx
        candEff[candCount] = eff
        candPop[candCount] = countBits(eff)
        candCount += 1

    if candCount == 0:
      return false

    var elemDropped: array[maxElements, bool]
    for i in 0..<candCount:
      if elemDropped[i]:
        continue
      let ei = candEff[i]
      for j in (i + 1)..<candCount:
        if elemDropped[j]:
          continue
        let ej = candEff[j]
        let common = ei and ej
        if common == ei:
          elemDropped[i] = true
          cand = cand xor (1'i64 shl candIdx[i])
          changed = true
          break
        elif common == ej:
          elemDropped[j] = true
          cand = cand xor (1'i64 shl candIdx[j])
          changed = true

    if changed:
      continue

    if rem >= candCount:
      witnessMask = forced or cand
      return true

    var needCount = countBits(need)
    var bestBitIdx = 0
    var bestDeg = activeBitDeg[0]
    for i in 1..<bitCount:
      if activeBitDeg[i] < bestDeg:
        bestDeg = activeBitDeg[i]
        bestBitIdx = i

    if bestDeg > candCount - rem:
      var picked = 0'i64
      var left = rem
      var fillIter = cand
      while left > 0:
        let bitMask = fillIter and (-fillIter)
        picked = picked or bitMask
        fillIter = fillIter xor bitMask
        left -= 1
      witnessMask = forced or picked
      return true

    if rem == 1:
      for i in 0..<candCount:
        if candEff[i] == need:
          witnessMask = forced or (1'i64 shl candIdx[i])
          return true
      return false

    var popBuckets: array[maxBits + 1, int]
    for i in 0..<candCount:
      popBuckets[candPop[i]] += 1
    var topSum = 0
    var leftTake = rem
    var maxPop = needCount
    while maxPop >= 1 and leftTake > 0:
      let avail = popBuckets[maxPop]
      if avail > 0:
        let take = if avail < leftTake: avail else: leftTake
        topSum += take * maxPop
        leftTake -= take
      maxPop -= 1
    if topSum < needCount:
      return false

    if rem == 2:
      for i in 0..<candCount:
        let pi = candPop[i]
        for j in (i + 1)..<candCount:
          if pi + candPop[j] >= needCount and (candEff[i] or candEff[j]) == need:
            witnessMask = forced or (1'i64 shl candIdx[i]) or (1'i64 shl candIdx[j])
            return true
      return false

    var orderBits: array[maxBits, int]
    for i in 0..<bitCount:
      orderBits[i] = i
    for i in 1..<bitCount:
      let keyIdx = orderBits[i]
      let keyDeg = activeBitDeg[keyIdx]
      var pos = i - 1
      while pos >= 0 and activeBitDeg[orderBits[pos]] > keyDeg:
        orderBits[pos + 1] = orderBits[pos]
        pos -= 1
      orderBits[pos + 1] = keyIdx
    var usedOwners = 0'i64
    var disjointCount = 0
    for i in 0..<bitCount:
      let owners = activeBitCands[orderBits[i]]
      if (owners and usedOwners) == 0'i64:
        disjointCount += 1
        usedOwners = usedOwners or owners
        if disjointCount > rem:
          return false

    var greedyChoice = 0'i64
    if greedyCover(need, cand, rem, greedyChoice):
      witnessMask = forced or greedyChoice
      return true

    var branchMask = activeBitCands[bestBitIdx]
    var branchIdx: array[maxElements, int]
    var branchGain: array[maxElements, int]
    var branchLen = 0
    while branchMask != 0'i64:
      let idx = firstSetBit(branchMask)
      branchMask = branchMask and (branchMask - 1'i64)
      branchIdx[branchLen] = idx
      branchGain[branchLen] = countBits(zeroMasks[idx] and need)
      branchLen += 1

    for i in 1..<branchLen:
      let keyIdx = branchIdx[i]
      let keyGain = branchGain[i]
      var pos = i - 1
      while pos >= 0 and branchGain[pos] < keyGain:
        branchIdx[pos + 1] = branchIdx[pos]
        branchGain[pos + 1] = branchGain[pos]
        pos -= 1
      branchIdx[pos + 1] = keyIdx
      branchGain[pos + 1] = keyGain

    var nextCand = cand
    for i in 0..<branchLen:
      let pick = branchIdx[i]
      let pickBit = 1'i64 shl pick
      nextCand = nextCand xor pickBit
      if solveSetCover(need and (not zeroMasks[pick]), nextCand, rem - 1):
        witnessMask = witnessMask or forced or pickBit
        return true
    return false

proc solveCase(values: var array[maxElements, int64], n: int, k: int): int64 =
  var base = values[0]
  var allOr = values[0]
  for i in 1..<n:
    base = base and values[i]
    allOr = allOr or values[i]

  if k == n or base == allOr:
    return base

  if k == 1:
    var best = values[0]
    for i in 1..<n:
      if values[i] < best:
        best = values[i]
    return best

  if k == 2:
    var best = values[0] and values[1]
    for i in 0..<n:
      for j in (i + 1)..<n:
        let cur = values[i] and values[j]
        if cur < best:
          best = cur
          if best == base:
            return base
    return best

  let activeBits = allOr xor base
  var rawZeros: array[maxElements, int64]
  var rawPop: array[maxElements, int]
  for i in 0..<n:
    let z = activeBits xor (values[i] xor base)
    if z == activeBits:
      return base
    rawZeros[i] = z
    rawPop[i] = countBits(z)

  for i in 1..<n:
    let keyZ = rawZeros[i]
    let keyP = rawPop[i]
    var pos = i - 1
    while pos >= 0 and rawPop[pos] < keyP:
      rawZeros[pos + 1] = rawZeros[pos]
      rawPop[pos + 1] = rawPop[pos]
      pos -= 1
    rawZeros[pos + 1] = keyZ
    rawPop[pos + 1] = keyP

  prunedCount = 0
  for i in 0..<n:
    let z = rawZeros[i]
    if z == 0'i64:
      continue
    var dominated = false
    for j in 0..<prunedCount:
      if (z and zeroMasks[j]) == z:
        dominated = true
        break
    if not dominated:
      zeroMasks[prunedCount] = z
      prunedCount += 1

  if prunedCount <= k:
    return base

  let allCand = (1'i64 shl prunedCount) - 1'i64
  var quickCover = 0'i64
  if greedyCover(activeBits, allCand, k, quickCover):
    return base

  var iter = activeBits
  while iter != 0'i64:
    let bitPos = firstSetBit(iter)
    iter = iter and (iter - 1'i64)
    let bitVal = 1'i64 shl bitPos
    var owners = 0'i64
    for i in 0..<prunedCount:
      if (zeroMasks[i] and bitVal) != 0'i64:
        owners = owners or (1'i64 shl i)
    bitOwners[bitPos] = owners

  var orderedBits: array[maxBits, int]
  var totalBits = 0
  iter = activeBits
  while iter != 0'i64:
    let bitPos = firstSetBit(iter)
    iter = iter and (iter - 1'i64)
    orderedBits[totalBits] = bitPos
    totalBits += 1

  var mustZero = 0'i64
  var lastCover = 0'i64
  var lastCount = 0
  var lastCoveredBits = 0'i64

  for i in countdown(totalBits - 1, 0):
    let bitPos = orderedBits[i]
    let bitVal = 1'i64 shl bitPos
    if (lastCoveredBits and bitVal) != 0'i64:
      mustZero = mustZero or bitVal
      continue
    if lastCount < k:
      let pickIdx = firstSetBit(bitOwners[bitPos])
      lastCover = lastCover or (1'i64 shl pickIdx)
      lastCoveredBits = lastCoveredBits or zeroMasks[pickIdx]
      lastCount += 1
      mustZero = mustZero or bitVal
      continue

    let target = mustZero or bitVal
    var coverToUse = 0'i64
    var feasible = greedyCover(target, allCand, k, coverToUse)
    if not feasible:
      feasible = solveSetCover(target, allCand, k)
      if feasible:
        coverToUse = witnessMask
    if feasible:
      mustZero = target
      lastCover = coverToUse
      lastCount = countBits(coverToUse)
      lastCoveredBits = 0'i64
      var cIter = coverToUse
      while cIter != 0'i64:
        let idx = firstSetBit(cIter)
        cIter = cIter and (cIter - 1'i64)
        lastCoveredBits = lastCoveredBits or zeroMasks[idx]

  result = base or (activeBits xor mustZero)

let caseCount = nextInt(inputData, scanPos)
var values: array[maxElements, int64]

for caseIdx in 1..caseCount:
  let n = nextInt(inputData, scanPos)
  let k = nextInt(inputData, scanPos)
  for i in 0..<n:
    values[i] = nextInt64(inputData, scanPos)
  let answer = solveCase(values, n, k)
  appendOutput("Case #")
  appendOutput($caseIdx)
  appendOutput(": ")
  appendOutput($answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
