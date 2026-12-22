{.push checks: off.}
{.passC: "-O3".}

const maxDigits = 260
const infValue = 1_000_000_000
const checkpointStride = 8
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const modFilters = [2, 3, 4, 5, 7, 8, 9, 11, 13, 16, 27, 32, 64]

type
  SliceMeta = object
    pos: int
    loWord: int
    hiWord: int
    offset: int

  BitStore = object
    words: seq[uint64]
    metas: seq[SliceMeta]

  Solver = object
    digits: array[maxDigits, int]
    weights: array[maxDigits, array[6, int]]
    maxSuffix: array[maxDigits + 1, int]
    minSuffix: array[maxDigits + 1, int]
    sufMin: array[maxDigits + 1, array[maxDigits + 1, int32]]
    sufMax: array[maxDigits + 1, array[maxDigits + 1, int32]]
    prefMin: array[maxDigits + 1, array[maxDigits + 1, int32]]
    prefMax: array[maxDigits + 1, array[maxDigits + 1, int32]]
    dp: array[maxDigits + 1, seq[uint64]]
    loWord: array[maxDigits + 1, int]
    hiWord: array[maxDigits + 1, int]
    reachBuf: array[maxDigits + 1, seq[uint64]]
    reachLo: array[maxDigits + 1, int]
    reachHi: array[maxDigits + 1, int]
    chunkLens: array[maxDigits, int]
    allocWords: int
    checkpointStore: BitStore
    localStore: BitStore

proc computeGcd(firstVal: int, secondVal: int): int =
  var x = if firstVal < 0: -firstVal else: firstVal
  var y = if secondVal < 0: -secondVal else: secondVal
  while y != 0:
    let rem = x mod y
    x = y
    y = rem
  result = x

proc rotateMask(mask: uint64, shift: int, modulus: int, fullMask: uint64): uint64 =
  let r = shift mod modulus
  if r == 0:
    result = mask
  elif modulus == 64:
    result = (mask shl r) or (mask shr (64 - r))
  else:
    result = ((mask shl r) or (mask shr (modulus - r))) and fullMask

proc passesModFilter(solver: var Solver, length: int, target: int, modulus: int): bool =
  var fullMask = 0'u64
  if modulus == 64:
    fullMask = not 0'u64
  else:
    fullMask = (1'u64 shl modulus) - 1'u64
  var suffixMasks: array[maxDigits + 1, uint64]
  suffixMasks[length] = 1'u64
  for pos in countdown(length - 1, 0):
    if solver.digits[pos] == 0 or solver.maxSuffix[pos] < 0:
      continue
    var combined = 0'u64
    for chunkLen in 1 .. 5:
      let nextPos = pos + chunkLen
      if nextPos <= length and suffixMasks[nextPos] != 0'u64:
        combined = combined or rotateMask(suffixMasks[nextPos], solver.weights[pos][chunkLen], modulus, fullMask)
    suffixMasks[pos] = combined
  result = (suffixMasks[0] and (1'u64 shl (target mod modulus))) != 0'u64

proc ensureDpCapacity(solver: var Solver, length: int, neededWords: int) =
  if neededWords > solver.allocWords:
    solver.allocWords = neededWords
    for pos in 0 .. maxDigits:
      solver.dp[pos].setLen(neededWords)
      solver.reachBuf[pos].setLen(neededWords)
  else:
    if solver.dp[length].len < neededWords:
      for pos in 0 .. length:
        solver.dp[pos].setLen(neededWords)

proc computeCountBounds(solver: var Solver, length: int) =
  let inf32 = int32(infValue)
  for pos in 0 .. length:
    for cnt in 0 .. length:
      solver.sufMin[pos][cnt] = inf32
      solver.sufMax[pos][cnt] = -1'i32
      solver.prefMin[pos][cnt] = inf32
      solver.prefMax[pos][cnt] = -1'i32
  solver.sufMin[length][0] = 0'i32
  solver.sufMax[length][0] = 0'i32
  for pos in countdown(length - 1, 0):
    if solver.digits[pos] == 0 or solver.maxSuffix[pos] < 0:
      continue
    let maxCntLimit = length - pos
    for chunkLen in 1 .. 5:
      let nextPos = pos + chunkLen
      if nextPos > length or solver.maxSuffix[nextPos] < 0:
        continue
      let weight = int32(solver.weights[pos][chunkLen])
      let nextLimit = length - nextPos
      for cnt in 0 .. nextLimit:
        if solver.sufMax[nextPos][cnt] >= 0'i32 and cnt + 1 <= maxCntLimit:
          let candMin = solver.sufMin[nextPos][cnt] + weight
          let candMax = solver.sufMax[nextPos][cnt] + weight
          if candMin < solver.sufMin[pos][cnt + 1]:
            solver.sufMin[pos][cnt + 1] = candMin
          if candMax > solver.sufMax[pos][cnt + 1]:
            solver.sufMax[pos][cnt + 1] = candMax
  solver.prefMin[0][0] = 0'i32
  solver.prefMax[0][0] = 0'i32
  for pos in 0 ..< length:
    if solver.digits[pos] == 0 or solver.maxSuffix[pos] < 0:
      continue
    for chunkLen in 1 .. 5:
      let nextPos = pos + chunkLen
      if nextPos > length or solver.maxSuffix[nextPos] < 0:
        continue
      let weight = int32(solver.weights[pos][chunkLen])
      for cnt in 0 .. pos:
        if solver.prefMax[pos][cnt] >= 0'i32:
          let candMin = solver.prefMin[pos][cnt] + weight
          let candMax = solver.prefMax[pos][cnt] + weight
          if candMin < solver.prefMin[nextPos][cnt + 1]:
            solver.prefMin[nextPos][cnt + 1] = candMin
          if candMax > solver.prefMax[nextPos][cnt + 1]:
            solver.prefMax[nextPos][cnt + 1] = candMax

proc isReachableAnyCount(solver: var Solver, length: int, target: int, neededWords: int): bool =
  var prefMinAll: array[maxDigits + 1, int]
  var prefMaxAll: array[maxDigits + 1, int]
  for pos in 0 .. length:
    prefMinAll[pos] = infValue
    prefMaxAll[pos] = -1
    solver.reachHi[pos] = -1
  prefMinAll[0] = 0
  prefMaxAll[0] = 0
  for pos in 0 ..< length:
    if prefMaxAll[pos] < 0 or solver.digits[pos] == 0 or solver.maxSuffix[pos] < 0:
      continue
    for chunkLen in 1 .. 5:
      let nextPos = pos + chunkLen
      if nextPos > length or solver.maxSuffix[nextPos] < 0:
        continue
      let weight = solver.weights[pos][chunkLen]
      if prefMinAll[pos] + weight < prefMinAll[nextPos]:
        prefMinAll[nextPos] = prefMinAll[pos] + weight
      if prefMaxAll[pos] + weight > prefMaxAll[nextPos]:
        prefMaxAll[nextPos] = prefMaxAll[pos] + weight
  solver.reachBuf[0][0] = 1'u64
  solver.reachLo[0] = 0
  solver.reachHi[0] = 0
  for pos in 0 ..< length:
    if solver.reachHi[pos] < 0 or solver.digits[pos] == 0 or solver.maxSuffix[pos] < 0:
      continue
    let loBound = max(prefMinAll[pos], if target > solver.maxSuffix[pos]: target - solver.maxSuffix[pos] else: 0)
    let hiBound = min(prefMaxAll[pos], if target >= solver.minSuffix[pos]: target - solver.minSuffix[pos] else: -1)
    if loBound > hiBound:
      continue
    let srcLo = max(solver.reachLo[pos], loBound shr 6)
    let srcHi = min(solver.reachHi[pos], hiBound shr 6)
    if srcLo > srcHi:
      continue
    let srcPtr = cast[ptr UncheckedArray[uint64]](addr solver.reachBuf[pos][0])
    for chunkLen in 1 .. 5:
      let nextPos = pos + chunkLen
      if nextPos > length or solver.maxSuffix[nextPos] < 0:
        continue
      let shift = solver.weights[pos][chunkLen]
      if shift > target:
        continue
      let nMin = max(prefMinAll[nextPos], if target > solver.maxSuffix[nextPos]: target - solver.maxSuffix[nextPos] else: 0)
      let nMax = min(prefMaxAll[nextPos], if target >= solver.minSuffix[nextPos]: target - solver.minSuffix[nextPos] else: -1)
      if nMin > nMax:
        continue
      let wordShift = shift shr 6
      let bitShift = shift and 63
      let loLim = nMin shr 6
      let hiLim = min(neededWords - 1, nMax shr 6)
      let maxSrc = min(srcHi, hiLim - wordShift)
      let minSrc = max(srcLo, loLim - wordShift - (if bitShift == 0: 0 else: 1))
      if minSrc > maxSrc:
        continue
      let nLo = max(loLim, minSrc + wordShift)
      let nHi = min(hiLim, maxSrc + wordShift + (if bitShift == 0: 0 else: 1))
      let dstPtr = cast[ptr UncheckedArray[uint64]](addr solver.reachBuf[nextPos][0])
      if solver.reachHi[nextPos] < 0:
        zeroMem(addr dstPtr[nLo], (nHi - nLo + 1) * 8)
        solver.reachLo[nextPos] = nLo
        solver.reachHi[nextPos] = nHi
      else:
        if nLo < solver.reachLo[nextPos]:
          zeroMem(addr dstPtr[nLo], (solver.reachLo[nextPos] - nLo) * 8)
          solver.reachLo[nextPos] = nLo
        if nHi > solver.reachHi[nextPos]:
          zeroMem(addr dstPtr[solver.reachHi[nextPos] + 1], (nHi - solver.reachHi[nextPos]) * 8)
          solver.reachHi[nextPos] = nHi
      if bitShift == 0:
        for wi in minSrc .. maxSrc:
          dstPtr[wi + wordShift] = dstPtr[wi + wordShift] or srcPtr[wi]
      else:
        let rightShift = 64 - bitShift
        for wi in minSrc .. maxSrc:
          let val = srcPtr[wi]
          if val != 0'u64:
            let dstIdx = wi + wordShift
            if dstIdx >= loLim:
              dstPtr[dstIdx] = dstPtr[dstIdx] or (val shl bitShift)
            if dstIdx + 1 <= hiLim:
              dstPtr[dstIdx + 1] = dstPtr[dstIdx + 1] or (val shr rightShift)
  let targetWord = target shr 6
  let targetBit = target and 63
  result = solver.reachHi[length] >= targetWord and
    solver.reachLo[length] <= targetWord and
    ((solver.reachBuf[length][targetWord] and (1'u64 shl targetBit)) != 0'u64)

proc advanceOneStep(solver: var Solver, length: int, target: int, neededWords: int,
                    totalChunks: int, step: int) =
  let remAfter = totalChunks - step
  let remBefore = remAfter + 1
  let minPos = max(step - 1, length - 5 * remBefore)
  let maxPos = min(length - 1, 5 * (step - 1))
  for pos in 0 ..< minPos:
    solver.hiWord[pos] = -1
  for pos in (maxPos + 1) .. length:
    solver.hiWord[pos] = -1
  for pos in countdown(maxPos, minPos):
    if solver.hiWord[pos] >= 0 and solver.digits[pos] != 0 and solver.maxSuffix[pos] >= 0:
      let sLo = max(int(solver.prefMin[pos][step - 1]),
        if solver.sufMax[pos][remBefore] >= 0'i32: target - int(solver.sufMax[pos][remBefore]) else: infValue)
      let sHi = min(int(solver.prefMax[pos][step - 1]),
        if int(solver.sufMin[pos][remBefore]) <= target: target - int(solver.sufMin[pos][remBefore]) else: -1)
      if sLo <= sHi:
        let srcLo = max(solver.loWord[pos], sLo shr 6)
        let srcHi = min(solver.hiWord[pos], sHi shr 6)
        if srcLo <= srcHi:
          let srcPtr = cast[ptr UncheckedArray[uint64]](addr solver.dp[pos][0])
          for chunkLen in 1 .. 5:
            let nextPos = pos + chunkLen
            if nextPos > length or solver.sufMax[nextPos][remAfter] < 0'i32:
              continue
            let shift = solver.weights[pos][chunkLen]
            if shift > target:
              continue
            let nMin = max(int(solver.prefMin[nextPos][step]),
              if solver.sufMax[nextPos][remAfter] >= 0'i32: target - int(solver.sufMax[nextPos][remAfter]) else: infValue)
            let nMax = min(int(solver.prefMax[nextPos][step]),
              if int(solver.sufMin[nextPos][remAfter]) <= target: target - int(solver.sufMin[nextPos][remAfter]) else: -1)
            if nMin > nMax:
              continue
            let wordShift = shift shr 6
            let bitShift = shift and 63
            let loLim = nMin shr 6
            let hiLim = min(neededWords - 1, nMax shr 6)
            let maxSrc = min(srcHi, hiLim - wordShift)
            let minSrc = max(srcLo, loLim - wordShift - (if bitShift == 0: 0 else: 1))
            if minSrc > maxSrc:
              continue
            let nLo = max(loLim, minSrc + wordShift)
            let nHi = min(hiLim, maxSrc + wordShift + (if bitShift == 0: 0 else: 1))
            let dstPtr = cast[ptr UncheckedArray[uint64]](addr solver.dp[nextPos][0])
            if solver.hiWord[nextPos] < 0:
              zeroMem(addr dstPtr[nLo], (nHi - nLo + 1) * 8)
              solver.loWord[nextPos] = nLo
              solver.hiWord[nextPos] = nHi
            else:
              if nLo < solver.loWord[nextPos]:
                zeroMem(addr dstPtr[nLo], (solver.loWord[nextPos] - nLo) * 8)
                solver.loWord[nextPos] = nLo
              if nHi > solver.hiWord[nextPos]:
                zeroMem(addr dstPtr[solver.hiWord[nextPos] + 1], (nHi - solver.hiWord[nextPos]) * 8)
                solver.hiWord[nextPos] = nHi
            if bitShift == 0:
              for wi in minSrc .. maxSrc:
                dstPtr[wi + wordShift] = dstPtr[wi + wordShift] or srcPtr[wi]
            else:
              let rightShift = 64 - bitShift
              let firstVal = srcPtr[minSrc]
              if firstVal != 0'u64:
                let firstDst = minSrc + wordShift
                if firstDst >= loLim:
                  dstPtr[firstDst] = dstPtr[firstDst] or (firstVal shl bitShift)
                if firstDst + 1 <= hiLim:
                  dstPtr[firstDst + 1] = dstPtr[firstDst + 1] or (firstVal shr rightShift)
              if maxSrc > minSrc:
                let midEnd = maxSrc - 1
                for wi in (minSrc + 1) .. midEnd:
                  let val = srcPtr[wi]
                  let dstIdx = wi + wordShift
                  dstPtr[dstIdx] = dstPtr[dstIdx] or (val shl bitShift)
                  dstPtr[dstIdx + 1] = dstPtr[dstIdx + 1] or (val shr rightShift)
                let lastVal = srcPtr[maxSrc]
                if lastVal != 0'u64:
                  let lastDst = maxSrc + wordShift
                  if lastDst >= loLim:
                    dstPtr[lastDst] = dstPtr[lastDst] or (lastVal shl bitShift)
                  if lastDst + 1 <= hiLim:
                    dstPtr[lastDst + 1] = dstPtr[lastDst + 1] or (lastVal shr rightShift)
    solver.hiWord[pos] = -1

proc checkExactCount(solver: var Solver, length: int, target: int,
                     neededWords: int, totalChunks: int): bool =
  for pos in 0 .. length:
    solver.hiWord[pos] = -1
  solver.dp[0][0] = 1'u64
  solver.loWord[0] = 0
  solver.hiWord[0] = 0
  for step in 1 .. totalChunks:
    solver.advanceOneStep(length, target, neededWords, totalChunks, step)
  let targetWord = target shr 6
  let targetBit = target and 63
  result = solver.hiWord[length] >= targetWord and
    solver.loWord[length] <= targetWord and
    ((solver.dp[length][targetWord] and (1'u64 shl targetBit)) != 0'u64)

proc captureLayer(solver: var Solver, length: int, store: var BitStore,
                  startMeta: var int, endMeta: var int) =
  startMeta = store.metas.len
  for pos in 0 .. length:
    if solver.hiWord[pos] >= 0:
      let loW = solver.loWord[pos]
      let hiW = solver.hiWord[pos]
      let count = hiW - loW + 1
      let baseOff = store.words.len
      store.words.setLen(baseOff + count)
      copyMem(addr store.words[baseOff], addr solver.dp[pos][loW], count * 8)
      store.metas.add(SliceMeta(pos: pos, loWord: loW, hiWord: hiW, offset: baseOff))
  endMeta = store.metas.len

proc restoreLayer(solver: var Solver, length: int, store: var BitStore,
                  startMeta: int, endMeta: int) =
  for pos in 0 .. length:
    solver.hiWord[pos] = -1
  for idx in startMeta ..< endMeta:
    let meta = store.metas[idx]
    let count = meta.hiWord - meta.loWord + 1
    copyMem(addr solver.dp[meta.pos][meta.loWord], addr store.words[meta.offset], count * 8)
    solver.loWord[meta.pos] = meta.loWord
    solver.hiWord[meta.pos] = meta.hiWord

proc hasBitInSnapshot(store: var BitStore, startMeta: int, endMeta: int,
                      pos: int, bitIndex: int): bool =
  let wordIdx = bitIndex shr 6
  let bitPos = bitIndex and 63
  for idx in startMeta ..< endMeta:
    let meta = store.metas[idx]
    if meta.pos == pos:
      if wordIdx >= meta.loWord and wordIdx <= meta.hiWord:
        let wordVal = store.words[meta.offset + (wordIdx - meta.loWord)]
        return (wordVal and (1'u64 shl bitPos)) != 0'u64
      return false
  result = false

proc reconstructPartition(solver: var Solver, length: int, target: int,
                          neededWords: int, totalChunks: int) =
  solver.checkpointStore.words.setLen(0)
  solver.checkpointStore.metas.setLen(0)
  var snapStart: array[maxDigits div checkpointStride + 2, int]
  var snapEnd: array[maxDigits div checkpointStride + 2, int]
  for pos in 0 .. length:
    solver.hiWord[pos] = -1
  solver.dp[0][0] = 1'u64
  solver.loWord[0] = 0
  solver.hiWord[0] = 0
  solver.captureLayer(length, solver.checkpointStore, snapStart[0], snapEnd[0])
  for step in 1 ..< totalChunks:
    solver.advanceOneStep(length, target, neededWords, totalChunks, step)
    if (step mod checkpointStride) == 0:
      let snapIdx = step div checkpointStride
      solver.captureLayer(length, solver.checkpointStore, snapStart[snapIdx], snapEnd[snapIdx])
  var localStart: array[checkpointStride, int]
  var localEnd: array[checkpointStride, int]
  var curPos = length
  var curSum = target
  var segEnd = totalChunks
  while segEnd > 0:
    let baseStep = ((segEnd - 1) div checkpointStride) * checkpointStride
    let snapIdx = baseStep div checkpointStride
    solver.localStore.words.setLen(0)
    solver.localStore.metas.setLen(0)
    solver.restoreLayer(length, solver.checkpointStore, snapStart[snapIdx], snapEnd[snapIdx])
    solver.captureLayer(length, solver.localStore, localStart[0], localEnd[0])
    for step in (baseStep + 1) ..< segEnd:
      solver.advanceOneStep(length, target, neededWords, totalChunks, step)
      let localIdx = step - baseStep
      solver.captureLayer(length, solver.localStore, localStart[localIdx], localEnd[localIdx])
    for step in countdown(segEnd, baseStep + 1):
      let prevIdx = step - 1 - baseStep
      var matchedLen = 0
      for chunkLen in 1 .. 5:
        let prevPos = curPos - chunkLen
        if prevPos >= 0 and solver.digits[prevPos] != 0 and solver.maxSuffix[prevPos] >= 0:
          let prevSum = curSum - solver.weights[prevPos][chunkLen]
          if prevSum >= 0 and hasBitInSnapshot(solver.localStore, localStart[prevIdx], localEnd[prevIdx], prevPos, prevSum):
            matchedLen = chunkLen
            curPos = prevPos
            curSum = prevSum
            break
      solver.chunkLens[step - 1] = matchedLen
    segEnd = baseStep

const equalWeight = [0, 0, 1, 12, 123, 1234]

proc minChunksEqualPrefix(plen: int, tUnits: int): int =
  if plen == 0:
    return if tUnits == 0: 0 else: -1
  if tUnits < 0:
    return -1
  var best = infValue
  let maxC5 = min(plen div 5, tUnits div 1234)
  for c5 in 0 .. maxC5:
    let lenAfter5 = plen - 5 * c5
    let tAfter5 = tUnits - 1234 * c5
    let maxC4 = min(lenAfter5 div 4, tAfter5 div 123)
    for c4 in 0 .. maxC4:
      let remLen = lenAfter5 - 4 * c4
      let remT = tAfter5 - 123 * c4
      let c3Min = if 2 * remT > remLen: (2 * remT - remLen + 20) div 21 else: 0
      let c3Max = min(remLen div 3, remT div 12)
      if c3Min <= c3Max:
        let total = c5 + c4 + remLen - remT + 10 * c3Min
        if total < best:
          best = total
  result = if best >= infValue: -1 else: best

proc hasEqualPrefixExact(plen: int, tUnits: int, k: int): bool =
  if plen == 0:
    return tUnits == 0 and k == 0
  if k <= 0 or tUnits < 0 or plen < k or plen > 5 * k:
    return false
  let extra = plen - k
  let diff = tUnits - extra
  if diff < 0 or (diff mod 10) != 0:
    return false
  let q = diff div 10
  let maxC5 = min(k, q div 123)
  for c5 in 0 .. maxC5:
    let e4 = extra - 4 * c5
    if e4 < 0:
      break
    let q4 = q - 123 * c5
    let k4 = k - c5
    let maxC4 = min(k4, q4 div 12)
    for c4 in 0 .. maxC4:
      let c3 = q4 - 12 * c4
      let c2 = e4 - 3 * c4 - 2 * c3
      if c2 >= 0 and (k4 - c4 - c3 - c2) >= 0:
        return true
  result = false

proc canEqualPrefixTail(solver: var Solver, limitPos: int, splitPos: int,
                        repeatDigit: int, remK: int, remRawSum: int): bool =
  if remK < 0 or remRawSum < 0:
    return false
  if limitPos <= splitPos:
    let baseRem = remRawSum - repeatDigit * limitPos
    let stepMod = 9 * repeatDigit
    if baseRem < 0 or (baseRem mod stepMod) != 0:
      return false
    return hasEqualPrefixExact(limitPos, baseRem div stepMod, remK)
  if remK == 0:
    return false
  for chunkLen in 1 .. 5:
    let prevPos = limitPos - chunkLen
    if prevPos < 0 or solver.digits[prevPos] == 0:
      continue
    var chunkVal = 0
    for offset in 0 ..< chunkLen:
      chunkVal = chunkVal * 10 + solver.digits[prevPos + offset]
    if solver.canEqualPrefixTail(prevPos, splitPos, repeatDigit, remK - 1, remRawSum - chunkVal):
      return true
  result = false

proc findMinEqualPrefixTail(solver: var Solver, limitPos: int, splitPos: int,
                            repeatDigit: int, usedK: int, remRawSum: int,
                            bestK: var int) =
  if usedK >= bestK or remRawSum < 0:
    return
  if limitPos <= splitPos:
    let baseRem = remRawSum - repeatDigit * limitPos
    let stepMod = 9 * repeatDigit
    if baseRem >= 0 and (baseRem mod stepMod) == 0:
      let pk = minChunksEqualPrefix(limitPos, baseRem div stepMod)
      if pk >= 0 and usedK + pk < bestK:
        bestK = usedK + pk
    return
  for chunkLen in 1 .. 5:
    let prevPos = limitPos - chunkLen
    if prevPos < 0 or solver.digits[prevPos] == 0:
      continue
    var chunkVal = 0
    for offset in 0 ..< chunkLen:
      chunkVal = chunkVal * 10 + solver.digits[prevPos + offset]
    solver.findMinEqualPrefixTail(prevPos, splitPos, repeatDigit, usedK + 1, remRawSum - chunkVal, bestK)

proc trySolveEqualPrefix(solver: var Solver, lhs: string, rhs: string,
                         targetRaw: int, found: var bool): string =
  found = false
  let length = lhs.len
  let repeatDigit = solver.digits[0]
  if repeatDigit == 0:
    return ""
  var splitPos = 1
  while splitPos < length and solver.digits[splitPos] == repeatDigit:
    splitPos += 1
  if splitPos < 10 or length - splitPos > 12:
    return ""
  found = true
  var bestK = infValue
  solver.findMinEqualPrefixTail(length, splitPos, repeatDigit, 0, targetRaw, bestK)
  if bestK >= infValue:
    return "IMPOSSIBLE"
  var curPos = length
  var remK = bestK
  var remRawSum = targetRaw
  let stepMod = 9 * repeatDigit
  while curPos > splitPos:
    var matchedLen = 0
    var matchedVal = 0
    for chunkLen in 1 .. 5:
      let prevPos = curPos - chunkLen
      if prevPos >= 0 and solver.digits[prevPos] != 0:
        var chunkVal = 0
        for offset in 0 ..< chunkLen:
          chunkVal = chunkVal * 10 + solver.digits[prevPos + offset]
        if solver.canEqualPrefixTail(prevPos, splitPos, repeatDigit, remK - 1, remRawSum - chunkVal):
          matchedLen = chunkLen
          matchedVal = chunkVal
          break
    solver.chunkLens[remK - 1] = matchedLen
    curPos -= matchedLen
    remRawSum -= matchedVal
    remK -= 1
  var remUnits = (remRawSum - repeatDigit * curPos) div stepMod
  while remK > 0:
    var matchedLen = 0
    for chunkLen in 1 .. 5:
      let prevPos = curPos - chunkLen
      if prevPos >= 0 and hasEqualPrefixExact(prevPos, remUnits - equalWeight[chunkLen], remK - 1):
        matchedLen = chunkLen
        remUnits -= equalWeight[chunkLen]
        curPos = prevPos
        break
    solver.chunkLens[remK - 1] = matchedLen
    remK -= 1
  var formatted = newStringOfCap(length + bestK + rhs.len + 2)
  var cursor = 0
  for idx in 0 ..< bestK:
    if idx > 0:
      formatted.add('+')
    let chunkLen = solver.chunkLens[idx]
    for offset in 0 ..< chunkLen:
      formatted.add(lhs[cursor + offset])
    cursor += chunkLen
  formatted.add('=')
  formatted.add(rhs)
  result = formatted

proc solveCase(solver: var Solver, lhs: string, rhs: string): string =
  let length = lhs.len
  if length == 0 or length >= maxDigits or lhs[0] == '0':
    return "IMPOSSIBLE"
  if rhs.len == 0 or rhs[0] == '0':
    return "IMPOSSIBLE"
  var digitSum = 0
  for idx in 0 ..< length:
    let ch = lhs[idx]
    if ch < '0' or ch > '9':
      return "IMPOSSIBLE"
    let digitVal = ord(ch) - ord('0')
    solver.digits[idx] = digitVal
    digitSum += digitVal
  let maxPossibleSum = ((length + 4) div 5) * 99999
  if rhs.len > 7:
    return "IMPOSSIBLE"
  var targetRaw = 0
  for idx in 0 ..< rhs.len:
    let ch = rhs[idx]
    if ch < '0' or ch > '9':
      return "IMPOSSIBLE"
    targetRaw = targetRaw * 10 + (ord(ch) - ord('0'))
  if targetRaw <= 0 or targetRaw > maxPossibleSum:
    return "IMPOSSIBLE"
  if targetRaw < digitSum or ((targetRaw - digitSum) mod 9) != 0:
    return "IMPOSSIBLE"
  var fastFound = false
  let fastAns = solver.trySolveEqualPrefix(lhs, rhs, targetRaw, fastFound)
  if fastFound:
    return fastAns
  var target = (targetRaw - digitSum) div 9
  var globalGcd = 0
  for pos in 0 ..< length:
    if solver.digits[pos] == 0:
      continue
    var chunkVal = 0
    var chunkDigitSum = 0
    for chunkLen in 1 .. 5:
      if pos + chunkLen > length:
        break
      let digitVal = solver.digits[pos + chunkLen - 1]
      chunkVal = chunkVal * 10 + digitVal
      chunkDigitSum += digitVal
      let adjWeight = (chunkVal - chunkDigitSum) div 9
      solver.weights[pos][chunkLen] = adjWeight
      if adjWeight > 0:
        globalGcd = computeGcd(globalGcd, adjWeight)
  if globalGcd == 0:
    if target == 0 and length == 1:
      return lhs & "=" & rhs
    return "IMPOSSIBLE"
  if (target mod globalGcd) != 0:
    return "IMPOSSIBLE"
  target = target div globalGcd
  for pos in 0 ..< length:
    if solver.digits[pos] == 0:
      continue
    for chunkLen in 1 .. 5:
      if pos + chunkLen <= length:
        solver.weights[pos][chunkLen] = solver.weights[pos][chunkLen] div globalGcd
  for pos in 0 .. length:
    solver.maxSuffix[pos] = -1
    solver.minSuffix[pos] = infValue
  solver.maxSuffix[length] = 0
  solver.minSuffix[length] = 0
  for pos in countdown(length - 1, 0):
    if solver.digits[pos] == 0:
      continue
    for chunkLen in 1 .. 5:
      let nextPos = pos + chunkLen
      if nextPos <= length and solver.maxSuffix[nextPos] >= 0:
        let candMax = solver.maxSuffix[nextPos] + solver.weights[pos][chunkLen]
        let candMin = solver.minSuffix[nextPos] + solver.weights[pos][chunkLen]
        if candMax > solver.maxSuffix[pos]:
          solver.maxSuffix[pos] = candMax
        if candMin < solver.minSuffix[pos]:
          solver.minSuffix[pos] = candMin
  if solver.maxSuffix[0] < 0 or target < solver.minSuffix[0] or target > solver.maxSuffix[0]:
    return "IMPOSSIBLE"
  if target * 2 > solver.maxSuffix[0]:
    target = solver.maxSuffix[0] - target
    for pos in 0 ..< length:
      if solver.digits[pos] == 0 or solver.maxSuffix[pos] < 0:
        continue
      for chunkLen in 1 .. 5:
        let nextPos = pos + chunkLen
        if nextPos <= length and solver.maxSuffix[nextPos] >= 0:
          solver.weights[pos][chunkLen] =
            solver.maxSuffix[pos] - (solver.weights[pos][chunkLen] + solver.maxSuffix[nextPos])
    for pos in 0 .. length:
      if solver.maxSuffix[pos] >= 0:
        let span = solver.maxSuffix[pos] - solver.minSuffix[pos]
        solver.minSuffix[pos] = 0
        solver.maxSuffix[pos] = span
  for modulus in modFilters:
    if not solver.passesModFilter(length, target, modulus):
      return "IMPOSSIBLE"
  solver.computeCountBounds(length)
  let neededWords = (target shr 6) + 1
  solver.ensureDpCapacity(length, neededWords)
  var winner = -1
  var failedChecks = 0
  var reachChecked = false
  for totalChunks in 1 .. length:
    if solver.sufMax[0][totalChunks] < 0'i32:
      continue
    if target < int(solver.sufMin[0][totalChunks]) or target > int(solver.sufMax[0][totalChunks]):
      continue
    if not reachChecked and failedChecks >= 2:
      reachChecked = true
      if not solver.isReachableAnyCount(length, target, neededWords):
        return "IMPOSSIBLE"
    if solver.checkExactCount(length, target, neededWords, totalChunks):
      winner = totalChunks
      break
    failedChecks += 1
  if winner < 0:
    return "IMPOSSIBLE"
  solver.reconstructPartition(length, target, neededWords, winner)
  var formatted = newStringOfCap(length + winner + rhs.len + 2)
  var cursor = 0
  for idx in 0 ..< winner:
    if idx > 0:
      formatted.add('+')
    let chunkLen = solver.chunkLens[idx]
    for offset in 0 ..< chunkLen:
      formatted.add(lhs[cursor + offset])
    cursor += chunkLen
  formatted.add('=')
  formatted.add(rhs)
  result = formatted

proc readStdinBulk(): string =
  var buffer = newStringOfCap(readChunkBytes)
  var chunk: array[readChunkBytes, char]
  while true:
    let got = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if got <= 0:
      break
    let prevLen = buffer.len
    buffer.setLen(prevLen + got)
    copyMem(addr buffer[prevLen], addr chunk[0], got)
  result = buffer

proc nextTokenInt(inputData: string, cursor: var int): int =
  let totalLen = inputData.len
  while cursor < totalLen:
    let ch = inputData[cursor]
    if ch >= '0' and ch <= '9':
      break
    cursor += 1
  var value = 0
  while cursor < totalLen:
    let ch = inputData[cursor]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (ord(ch) - ord('0'))
    cursor += 1
  result = value

proc nextCleanLine(inputData: string, cursor: var int): string =
  let totalLen = inputData.len
  var cleaned = ""
  while cursor < totalLen:
    var lineStart = cursor
    while cursor < totalLen and inputData[cursor] != '\n':
      cursor += 1
    let lineEnd = cursor
    if cursor < totalLen and inputData[cursor] == '\n':
      cursor += 1
    cleaned.setLen(0)
    for idx in lineStart ..< lineEnd:
      let ch = inputData[idx]
      if ch != ' ' and ch != '\t' and ch != '\r':
        cleaned.add(ch)
    if cleaned.len > 0:
      return cleaned
  result = ""

proc splitEquation(line: string, lhs: var string, rhs: var string): bool =
  var eqPos = -1
  for idx in 0 ..< line.len:
    if line[idx] == '=':
      if eqPos >= 0:
        return false
      eqPos = idx
  if eqPos <= 0 or eqPos + 1 >= line.len:
    return false
  lhs = line[0 ..< eqPos]
  rhs = line[eqPos + 1 ..< line.len]
  result = true

var globalSolver: Solver

proc main() =
  let inputData = readStdinBulk()
  var cursor = 0
  let caseCount = nextTokenInt(inputData, cursor)
  while cursor < inputData.len and inputData[cursor] != '\n':
    cursor += 1
  if cursor < inputData.len and inputData[cursor] == '\n':
    cursor += 1
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var lhs = ""
  var rhs = ""
  for caseIdx in 0 ..< caseCount:
    let line = nextCleanLine(inputData, cursor)
    if line.len == 0:
      break
    if splitEquation(line, lhs, rhs):
      outputBuffer.add(globalSolver.solveCase(lhs, rhs))
    else:
      outputBuffer.add("IMPOSSIBLE")
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
