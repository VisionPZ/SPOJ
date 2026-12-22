{.push checks: off.}
{.passC: "-O3".}
import algorithm

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const wordCount = 4
const wordShift = 6
const wordMask = 63
const maxDim = 256
const maxExactKraftDepth = 60
const safeMarginDepth = 8
const pairScoreScale = 1000
const jaccardScale = 10000
const depthPenaltyScale = 500
const noOwner = -1'i32
const noSignal = -1'i32

type Vec256 = array[wordCount, uint64]

type Gate = object
  leftSig: int32
  rightSig: int32

type Circuit = object
  gates: seq[Gate]
  outSigs: seq[int32]
  gateCount: int

type Candidate = object
  numInputs: int
  targetRows: seq[Vec256]
  maxDepth: int
  bestCircuit: Circuit
  bestGateCount: int

proc popCount64(bits: uint64): int {.importc: "__builtin_popcountll", nodecl.}
proc countTrailingZeros64(bits: uint64): int {.importc: "__builtin_ctzll", nodecl.}

proc popCountVec(vec: Vec256): int {.inline.} =
  popCount64(vec[0]) + popCount64(vec[1]) + popCount64(vec[2]) + popCount64(vec[3])

proc andPopCountVec(firstVec, secondVec: Vec256): int {.inline.} =
  popCount64(firstVec[0] and secondVec[0]) +
    popCount64(firstVec[1] and secondVec[1]) +
    popCount64(firstVec[2] and secondVec[2]) +
    popCount64(firstVec[3] and secondVec[3])

proc xorPopCountVec(firstVec, secondVec: Vec256): int {.inline.} =
  popCount64(firstVec[0] xor secondVec[0]) +
    popCount64(firstVec[1] xor secondVec[1]) +
    popCount64(firstVec[2] xor secondVec[2]) +
    popCount64(firstVec[3] xor secondVec[3])

proc xorVec(firstVec, secondVec: Vec256): Vec256 {.inline.} =
  [firstVec[0] xor secondVec[0],
   firstVec[1] xor secondVec[1],
   firstVec[2] xor secondVec[2],
   firstVec[3] xor secondVec[3]]

proc equalVec(firstVec, secondVec: Vec256): bool {.inline.} =
  firstVec[0] == secondVec[0] and firstVec[1] == secondVec[1] and
    firstVec[2] == secondVec[2] and firstVec[3] == secondVec[3]

proc isZeroVec(vec: Vec256): bool {.inline.} =
  vec[0] == 0'u64 and vec[1] == 0'u64 and vec[2] == 0'u64 and vec[3] == 0'u64

proc setBitVec(vec: var Vec256, bitPos: int) {.inline.} =
  vec[bitPos shr wordShift] = vec[bitPos shr wordShift] or (1'u64 shl (bitPos and wordMask))

proc hasBitVec(vec: Vec256, bitPos: int): bool {.inline.} =
  ((vec[bitPos shr wordShift] shr (bitPos and wordMask)) and 1'u64) != 0'u64

proc firstSetBit(vec: Vec256): int {.inline.} =
  for wordIdx in 0 ..< wordCount:
    if vec[wordIdx] != 0'u64:
      return (wordIdx shl wordShift) + countTrailingZeros64(vec[wordIdx])
  -1

proc vecToBitList(vec: Vec256, bitList: var seq[int32]) =
  bitList.setLen(0)
  for wordIdx in 0 ..< wordCount:
    var bits = vec[wordIdx]
    while bits != 0'u64:
      bitList.add(int32((wordIdx shl wordShift) + countTrailingZeros64(bits)))
      bits = bits and (bits - 1'u64)

proc hashVec(vec: Vec256): uint64 {.inline.} =
  var mix = vec[0] * 0x9e3779b97f4a7c15'u64
  mix = mix xor (vec[1] * 0xbf58476d1ce4e5b9'u64)
  mix = mix xor (vec[2] * 0x94d049bb133111eb'u64)
  mix = mix xor (vec[3] * 0x517cc1b727220a95'u64)
  mix = mix xor (mix shr 30)
  mix * 0xbf58476d1ce4e5b9'u64

proc ceilLog2(value: int): int {.inline.} =
  if value <= 1:
    return 0
  var power = 1
  var exp = 0
  while power < value:
    power = power shl 1
    inc exp
  exp

proc readAllInput(): string =
  var buffer = newStringOfCap(1 shl 21)
  var line = ""
  while readLine(stdin, line):
    buffer.add(line)
    buffer.add('\n')
  buffer

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitValue or ord(inputData[scanPos]) > firstDigitValue + 9):
    inc scanPos
  var value = 0
  while scanPos < totalLen:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  value

proc nextRowBits(inputData: string, scanPos: var int, colCount: int): Vec256 =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] != '0' and inputData[scanPos] != '1':
    inc scanPos
  var rowVec: Vec256
  for colIndex in 0 ..< colCount:
    if scanPos < totalLen and inputData[scanPos] == '1':
      setBitVec(rowVec, colIndex)
    inc scanPos
  rowVec

proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendCircuitOutput(outputBuffer: var string, circuit: Circuit) =
  outputBuffer.add($circuit.gateCount)
  outputBuffer.add('\n')
  for gateIndex in 0 ..< circuit.gateCount:
    outputBuffer.add($circuit.gates[gateIndex].leftSig)
    outputBuffer.add(' ')
    outputBuffer.add($circuit.gates[gateIndex].rightSig)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      flushBuffer(outputBuffer, false)
  let rowCount = circuit.outSigs.len
  for rowIndex in 0 ..< rowCount:
    if rowIndex > 0:
      outputBuffer.add(' ')
    outputBuffer.add($circuit.outSigs[rowIndex])
  outputBuffer.add('\n')
  flushBuffer(outputBuffer, false)

proc mergeMinDepth(sigList: var seq[int32], sigDepths: var seq[int], gates: var seq[Gate], numInputs: int): int32 =
  var count = sigList.len
  if count == 0:
    return noSignal
  if count == 1:
    return sigList[0]
  while count > 1:
    var firstPos = 0
    var secondPos = 1
    if sigDepths[int(sigList[secondPos])] < sigDepths[int(sigList[firstPos])]:
      swap(firstPos, secondPos)
    for idx in 2 ..< count:
      let candDepth = sigDepths[int(sigList[idx])]
      if candDepth < sigDepths[int(sigList[firstPos])]:
        secondPos = firstPos
        firstPos = idx
      elif candDepth < sigDepths[int(sigList[secondPos])]:
        secondPos = idx
    let leftSig = sigList[firstPos]
    let rightSig = sigList[secondPos]
    let hiPos = max(firstPos, secondPos)
    let loPos = min(firstPos, secondPos)
    if leftSig == rightSig:
      sigList[hiPos] = sigList[count - 1]
      dec count
      sigList[loPos] = sigList[count - 1]
      dec count
      continue
    let newSigId = int32(numInputs + gates.len)
    let newDepth = max(sigDepths[int(leftSig)], sigDepths[int(rightSig)]) + 1
    gates.add(Gate(leftSig: leftSig, rightSig: rightSig))
    sigDepths.add(newDepth)
    sigList[loPos] = newSigId
    sigList[hiPos] = sigList[count - 1]
    dec count
  sigList[0]

proc finalizeAndKeep(cand: var Candidate, rawGates: seq[Gate], rawOutSigs: seq[int32]) =
  let rawCount = rawGates.len
  let numInputs = cand.numInputs
  let rowCount = cand.targetRows.len
  if rawOutSigs.len != rowCount:
    return
  let totalSigs = numInputs + rawCount
  var used = newSeq[bool](totalSigs)
  var stack = newSeqOfCap[int32](rowCount)
  for rowIndex in 0 ..< rowCount:
    let sigId = rawOutSigs[rowIndex]
    if sigId < 0 or int(sigId) >= totalSigs:
      return
    if not used[int(sigId)]:
      used[int(sigId)] = true
      if int(sigId) >= numInputs:
        stack.add(sigId)
  var stackPos = 0
  while stackPos < stack.len:
    let gateIdx = int(stack[stackPos]) - numInputs
    inc stackPos
    let leftSig = rawGates[gateIdx].leftSig
    let rightSig = rawGates[gateIdx].rightSig
    if leftSig == rightSig or leftSig < 0 or rightSig < 0:
      return
    if int(leftSig) >= numInputs + gateIdx or int(rightSig) >= numInputs + gateIdx:
      return
    if not used[int(leftSig)]:
      used[int(leftSig)] = true
      if int(leftSig) >= numInputs:
        stack.add(leftSig)
    if not used[int(rightSig)]:
      used[int(rightSig)] = true
      if int(rightSig) >= numInputs:
        stack.add(rightSig)
  var liveCount = 0
  for gateIdx in 0 ..< rawCount:
    if used[numInputs + gateIdx]:
      inc liveCount
  if liveCount >= cand.bestGateCount:
    return
  var remap = newSeq[int32](totalSigs)
  for inputIdx in 0 ..< numInputs:
    remap[inputIdx] = int32(inputIdx)
  var liveGates = newSeqOfCap[Gate](liveCount)
  var sigVals = newSeqOfCap[Vec256](numInputs + liveCount)
  var sigDepths = newSeqOfCap[int](numInputs + liveCount)
  for inputIdx in 0 ..< numInputs:
    var unitVec: Vec256
    setBitVec(unitVec, inputIdx)
    sigVals.add(unitVec)
    sigDepths.add(0)
  for gateIdx in 0 ..< rawCount:
    let oldId = numInputs + gateIdx
    if not used[oldId]:
      continue
    let leftSig = remap[int(rawGates[gateIdx].leftSig)]
    let rightSig = remap[int(rawGates[gateIdx].rightSig)]
    if leftSig == rightSig:
      return
    let newDepth = max(sigDepths[int(leftSig)], sigDepths[int(rightSig)]) + 1
    let newId = int32(numInputs + liveGates.len)
    remap[oldId] = newId
    liveGates.add(Gate(leftSig: leftSig, rightSig: rightSig))
    sigVals.add(xorVec(sigVals[int(leftSig)], sigVals[int(rightSig)]))
    sigDepths.add(newDepth)
  var liveOutSigs = newSeq[int32](rowCount)
  for rowIndex in 0 ..< rowCount:
    let mapped = remap[int(rawOutSigs[rowIndex])]
    if sigDepths[int(mapped)] > cand.maxDepth:
      return
    if not equalVec(sigVals[int(mapped)], cand.targetRows[rowIndex]):
      return
    liveOutSigs[rowIndex] = mapped
  cand.bestGateCount = liveGates.len
  cand.bestCircuit = Circuit(gates: liveGates, outSigs: liveOutSigs, gateCount: liveGates.len)

proc buildNaiveCircuit(numInputs: int, targetRows: seq[Vec256]): Circuit =
  var gates = newSeq[Gate]()
  var sigDepths = newSeq[int](numInputs)
  var outSigs = newSeq[int32](targetRows.len)
  var rowSigs = newSeqOfCap[int32](numInputs)
  for rowIndex in 0 ..< targetRows.len:
    vecToBitList(targetRows[rowIndex], rowSigs)
    outSigs[rowIndex] = mergeMinDepth(rowSigs, sigDepths, gates, numInputs)
  Circuit(gates: gates, outSigs: outSigs, gateCount: gates.len)

proc buildUniqueRows(targetRows: seq[Vec256], uniqueRows: var seq[Vec256], rowToUnique: var seq[int], singleBitSig: var seq[int32]) =
  let rowCount = targetRows.len
  uniqueRows.setLen(0)
  rowToUnique.setLen(rowCount)
  singleBitSig.setLen(rowCount)
  var hashCap = 1
  while hashCap < rowCount * 4 + 8:
    hashCap = hashCap shl 1
  let hashMask = hashCap - 1
  var table = newSeq[int32](hashCap)
  for slot in 0 ..< hashCap:
    table[slot] = noOwner
  for rowIndex in 0 ..< rowCount:
    if popCountVec(targetRows[rowIndex]) == 1:
      rowToUnique[rowIndex] = -1
      singleBitSig[rowIndex] = int32(firstSetBit(targetRows[rowIndex]))
      continue
    singleBitSig[rowIndex] = noSignal
    var slot = int(hashVec(targetRows[rowIndex]) and uint64(hashMask))
    var found = -1
    while table[slot] != noOwner:
      let existing = int(table[slot])
      if equalVec(uniqueRows[existing], targetRows[rowIndex]):
        found = existing
        break
      slot = (slot + 1) and hashMask
    if found == -1:
      found = uniqueRows.len
      uniqueRows.add(targetRows[rowIndex])
      table[slot] = int32(found)
    rowToUnique[rowIndex] = found

proc bucketSortActive(active: var seq[int], pops: seq[int], rowCount: int,
                      counts: var seq[int], offsets: var seq[int], sortedBuf: var seq[int]) =
  for val in 0 .. rowCount:
    counts[val] = 0
  let activeLen = active.len
  for idx in 0 ..< activeLen:
    inc counts[pops[active[idx]]]
  var pos = 0
  for val in countdown(rowCount, 0):
    offsets[val] = pos
    pos += counts[val]
  sortedBuf.setLen(activeLen)
  for idx in 0 ..< activeLen:
    let sigId = active[idx]
    let popVal = pops[sigId]
    sortedBuf[offsets[popVal]] = sigId
    inc offsets[popVal]
  swap(active, sortedBuf)

proc computeFeasibleMask(firstCol, secondCol: Vec256, useExactKraft: bool, deltaKraft: uint64,
                         kraftCap: uint64, rowKraft: seq[uint64], feasMask: var Vec256): int =
  var feasCount = 0
  if useExactKraft and deltaKraft != 0'u64:
    for wordIdx in 0 ..< wordCount:
      var bothBits = firstCol[wordIdx] and secondCol[wordIdx]
      var keepBits = 0'u64
      while bothBits != 0'u64:
        let bitPos = countTrailingZeros64(bothBits)
        let rowIdx = (wordIdx shl wordShift) + bitPos
        if deltaKraft <= kraftCap - rowKraft[rowIdx]:
          keepBits = keepBits or (1'u64 shl bitPos)
          inc feasCount
        bothBits = bothBits and (bothBits - 1'u64)
      feasMask[wordIdx] = keepBits
  else:
    for wordIdx in 0 ..< wordCount:
      feasMask[wordIdx] = firstCol[wordIdx] and secondCol[wordIdx]
    feasCount = popCountVec(feasMask)
  feasCount

proc synthesizePaar(numInputs: int, uniqueRows: seq[Vec256], initDepths: seq[int], maxDepth: int,
                    scoreMode: int, stopThreshold: int, equalDepthFirst: bool, useCancelPass: bool,
                    outUniqueSigs: var seq[int32], outGates: var seq[Gate], outDepths: var seq[int]): bool =
  let rowCount = uniqueRows.len
  outGates.setLen(0)
  outDepths = initDepths
  outUniqueSigs.setLen(rowCount)
  if rowCount == 0:
    return true
  if rowCount > maxDim:
    return false
  let useExactKraft = maxDepth <= maxExactKraftDepth
  let kraftCap = if useExactKraft: 1'u64 shl maxDepth else: 0'u64
  var sigKraft = newSeq[uint64](numInputs)
  var rowKraft = newSeq[uint64](rowCount)
  var depthCap = if maxDepth >= maxDim: maxDepth - 1 else: maxDepth - safeMarginDepth
  if depthCap < 0:
    depthCap = 0
  if useExactKraft:
    for sigIdx in 0 ..< numInputs:
      if initDepths[sigIdx] > maxDepth:
        return false
      sigKraft[sigIdx] = 1'u64 shl initDepths[sigIdx]
  var cols = newSeq[Vec256](numInputs)
  var pops = newSeq[int](numInputs)
  var sigVals = newSeq[Vec256](numInputs)
  if useCancelPass:
    for sigIdx in 0 ..< numInputs:
      setBitVec(sigVals[sigIdx], sigIdx)
  for rowIdx in 0 ..< rowCount:
    let rowVec = uniqueRows[rowIdx]
    for wordIdx in 0 ..< wordCount:
      var bits = rowVec[wordIdx]
      while bits != 0'u64:
        let colIdx = (wordIdx shl wordShift) + countTrailingZeros64(bits)
        setBitVec(cols[colIdx], rowIdx)
        inc pops[colIdx]
        if useExactKraft:
          let addKraft = sigKraft[colIdx]
          if addKraft > kraftCap - rowKraft[rowIdx]:
            return false
          rowKraft[rowIdx] = rowKraft[rowIdx] + addKraft
        bits = bits and (bits - 1'u64)
  var active = newSeqOfCap[int](numInputs * 4)
  for sigIdx in 0 ..< numInputs:
    if pops[sigIdx] >= 2:
      active.add(sigIdx)
  var counts = newSeq[int](rowCount + 1)
  var offsets = newSeq[int](rowCount + 1)
  var sortedBuf = newSeqOfCap[int](numInputs * 4)
  let decayNum = if stopThreshold >= 5: 3 else: 7
  let decayDen = if stopThreshold >= 5: 4 else: 8
  let phaseLimit = if equalDepthFirst and useExactKraft: 2 else: 1
  for phase in 0 ..< phaseLimit:
    let equalOnly = (phase == 0 and phaseLimit == 2)
    var maxPop = 2
    for sigIdx in active:
      if pops[sigIdx] > maxPop:
        maxPop = pops[sigIdx]
    var threshold = max(stopThreshold, (maxPop * decayNum) div decayDen)
    while threshold >= stopThreshold:
      var changed = true
      while changed:
        changed = false
        bucketSortActive(active, pops, rowCount, counts, offsets, sortedBuf)
        var firstPos = 0
        while firstPos < active.len:
          let firstSig = active[firstPos]
          if pops[firstSig] < threshold:
            break
          let firstDepth = outDepths[firstSig]
          let firstCol = cols[firstSig]
          let firstPop = pops[firstSig]
          var bestCount = threshold - 1
          var bestScore = -2000000000
          var bestSecond = -1
          var bestFeasMask: Vec256
          var bestDelta = 0'u64
          var bestNewDepth = 0
          for secondPos in firstPos + 1 ..< active.len:
            let secondSig = active[secondPos]
            let secondPop = pops[secondSig]
            if secondPop <= bestCount:
              break
            let secondDepth = outDepths[secondSig]
            if equalOnly and secondDepth != firstDepth:
              continue
            let newDepth = max(firstDepth, secondDepth) + 1
            if (useExactKraft and newDepth > maxDepth) or (not useExactKraft and newDepth > depthCap):
              continue
            if andPopCountVec(firstCol, cols[secondSig]) < threshold:
              continue
            let deltaKraft = if useExactKraft and firstDepth != secondDepth:
                               (1'u64 shl newDepth) - sigKraft[firstSig] - sigKraft[secondSig]
                             else: 0'u64
            var feasMask: Vec256
            let feasCount = computeFeasibleMask(firstCol, cols[secondSig], useExactKraft, deltaKraft, kraftCap, rowKraft, feasMask)
            if feasCount < threshold:
              continue
            var pairScore = feasCount * pairScoreScale
            if scoreMode == 1:
              pairScore -= min(firstPop - feasCount, secondPop - feasCount)
            elif scoreMode == 2:
              pairScore -= (firstPop + secondPop - 2 * feasCount)
            elif scoreMode == 3:
              pairScore = (feasCount * jaccardScale) div max(1, firstPop + secondPop - feasCount)
            elif scoreMode == 4:
              pairScore -= max(firstDepth, secondDepth) * depthPenaltyScale
            if pairScore > bestScore or (pairScore == bestScore and feasCount > bestCount):
              bestCount = feasCount
              bestScore = pairScore
              bestSecond = secondSig
              bestFeasMask = feasMask
              bestDelta = deltaKraft
              bestNewDepth = newDepth
          if bestSecond != -1:
            for wordIdx in 0 ..< wordCount:
              cols[firstSig][wordIdx] = cols[firstSig][wordIdx] xor bestFeasMask[wordIdx]
              cols[bestSecond][wordIdx] = cols[bestSecond][wordIdx] xor bestFeasMask[wordIdx]
            if bestDelta != 0'u64:
              for wordIdx in 0 ..< wordCount:
                var bits = bestFeasMask[wordIdx]
                while bits != 0'u64:
                  let rowIdx = (wordIdx shl wordShift) + countTrailingZeros64(bits)
                  rowKraft[rowIdx] = rowKraft[rowIdx] + bestDelta
                  bits = bits and (bits - 1'u64)
            pops[firstSig] -= bestCount
            pops[bestSecond] -= bestCount
            let newSigId = numInputs + outGates.len
            outGates.add(Gate(leftSig: int32(firstSig), rightSig: int32(bestSecond)))
            outDepths.add(bestNewDepth)
            cols.add(bestFeasMask)
            pops.add(bestCount)
            if useCancelPass:
              sigVals.add(xorVec(sigVals[firstSig], sigVals[bestSecond]))
            if useExactKraft:
              sigKraft.add(1'u64 shl bestNewDepth)
            if bestCount >= 2:
              active.add(newSigId)
            changed = true
            if pops[firstSig] < threshold:
              inc firstPos
          else:
            inc firstPos
        var writePos = 0
        for idx in 0 ..< active.len:
          if pops[active[idx]] >= 2:
            active[writePos] = active[idx]
            inc writePos
        active.setLen(writePos)
      if threshold == stopThreshold:
        break
      threshold = if threshold > 8: max(stopThreshold, (threshold * decayNum) div decayDen) else: threshold - 1
  if stopThreshold > 2:
    var pairOwner = newSeq[int32](maxDim * maxDim)
    for idx in 0 ..< pairOwner.len:
      pairOwner[idx] = noOwner
    var rowList = newSeqOfCap[int32](maxDim)
    var scanIdx = 0
    while scanIdx < active.len:
      let currSig = active[scanIdx]
      inc scanIdx
      if pops[currSig] < 2:
        continue
      let currDepth = outDepths[currSig]
      vecToBitList(cols[currSig], rowList)
      var merged = false
      for firstRowPos in 0 ..< rowList.len:
        let firstRow = int(rowList[firstRowPos])
        let baseOffset = firstRow shl 8
        for secondRowPos in firstRowPos + 1 ..< rowList.len:
          let secondRow = int(rowList[secondRowPos])
          let ownerSig = int(pairOwner[baseOffset + secondRow])
          if ownerSig == noOwner:
            pairOwner[baseOffset + secondRow] = int32(currSig)
          elif ownerSig != currSig and pops[ownerSig] >= 2 and
               hasBitVec(cols[ownerSig], firstRow) and hasBitVec(cols[ownerSig], secondRow):
            let ownerDepth = outDepths[ownerSig]
            let newDepth = max(currDepth, ownerDepth) + 1
            if (useExactKraft and newDepth > maxDepth) or (not useExactKraft and newDepth > depthCap):
              continue
            let deltaKraft = if useExactKraft and currDepth != ownerDepth:
                               (1'u64 shl newDepth) - sigKraft[currSig] - sigKraft[ownerSig]
                             else: 0'u64
            var feasMask: Vec256
            let feasCount = computeFeasibleMask(cols[currSig], cols[ownerSig], useExactKraft, deltaKraft, kraftCap, rowKraft, feasMask)
            if feasCount >= 2:
              for wordIdx in 0 ..< wordCount:
                cols[currSig][wordIdx] = cols[currSig][wordIdx] xor feasMask[wordIdx]
                cols[ownerSig][wordIdx] = cols[ownerSig][wordIdx] xor feasMask[wordIdx]
              if deltaKraft != 0'u64:
                for wordIdx in 0 ..< wordCount:
                  var bits = feasMask[wordIdx]
                  while bits != 0'u64:
                    let rowIdx = (wordIdx shl wordShift) + countTrailingZeros64(bits)
                    rowKraft[rowIdx] = rowKraft[rowIdx] + deltaKraft
                    bits = bits and (bits - 1'u64)
              pops[currSig] -= feasCount
              pops[ownerSig] -= feasCount
              let newSigId = numInputs + outGates.len
              outGates.add(Gate(leftSig: int32(currSig), rightSig: int32(ownerSig)))
              outDepths.add(newDepth)
              cols.add(feasMask)
              pops.add(feasCount)
              if useCancelPass:
                sigVals.add(xorVec(sigVals[currSig], sigVals[ownerSig]))
              if useExactKraft:
                sigKraft.add(1'u64 shl newDepth)
              if feasCount >= 2:
                active.add(newSigId)
              pairOwner[baseOffset + secondRow] = if hasBitVec(feasMask, firstRow) and hasBitVec(feasMask, secondRow):
                                                    int32(newSigId)
                                                  else: int32(currSig)
              merged = true
              break
          else:
            pairOwner[baseOffset + secondRow] = int32(currSig)
        if merged:
          break
      if merged and pops[currSig] >= 2:
        dec scanIdx
  var rowLists = newSeq[seq[int32]](rowCount)
  for sigIdx in 0 ..< cols.len:
    if pops[sigIdx] == 0:
      continue
    for wordIdx in 0 ..< wordCount:
      var bits = cols[sigIdx][wordIdx]
      while bits != 0'u64:
        rowLists[(wordIdx shl wordShift) + countTrailingZeros64(bits)].add(int32(sigIdx))
        bits = bits and (bits - 1'u64)
  if useCancelPass:
    let baseSigCount = sigVals.len
    var hashCap = 1
    while hashCap < (baseSigCount + rowCount) * 4:
      hashCap = hashCap shl 1
    let hashMask = hashCap - 1
    var table = newSeq[int32](hashCap)
    for slot in 0 ..< hashCap:
      table[slot] = noOwner
    for sigIdx in 0 ..< baseSigCount:
      var slot = int(hashVec(sigVals[sigIdx]) and uint64(hashMask))
      while table[slot] != noOwner:
        let existing = int(table[slot])
        if equalVec(sigVals[existing], sigVals[sigIdx]):
          if outDepths[sigIdx] < outDepths[existing]:
            table[slot] = int32(sigIdx)
          break
        slot = (slot + 1) and hashMask
      if table[slot] == noOwner:
        table[slot] = int32(sigIdx)
    var order = newSeq[int](rowCount)
    for rowIdx in 0 ..< rowCount:
      order[rowIdx] = rowIdx
    order.sort(proc (firstRow, secondRow: int): int = cmp(rowLists[firstRow].len, rowLists[secondRow].len))
    for rowIdx in order:
      let remLen = rowLists[rowIdx].len
      let tgtVec = uniqueRows[rowIdx]
      if remLen == 1:
        outUniqueSigs[rowIdx] = rowLists[rowIdx][0]
      elif remLen >= 2:
        var directSig = -1
        var slot = int(hashVec(tgtVec) and uint64(hashMask))
        while table[slot] != noOwner:
          let existing = int(table[slot])
          if equalVec(sigVals[existing], tgtVec) and outDepths[existing] <= maxDepth:
            directSig = existing
            break
          slot = (slot + 1) and hashMask
        if directSig != -1:
          outUniqueSigs[rowIdx] = int32(directSig)
          continue
        var foundLeft = -1
        var foundRight = -1
        if remLen >= 3:
          let curCount = sigVals.len
          for sigIdx in 0 ..< curCount:
            if outDepths[sigIdx] >= maxDepth:
              continue
            let needVec = xorVec(tgtVec, sigVals[sigIdx])
            var nSlot = int(hashVec(needVec) and uint64(hashMask))
            while table[nSlot] != noOwner:
              let partner = int(table[nSlot])
              if partner != sigIdx and equalVec(sigVals[partner], needVec):
                if outDepths[partner] < maxDepth:
                  foundLeft = sigIdx
                  foundRight = partner
                break
              nSlot = (nSlot + 1) and hashMask
            if foundLeft != -1:
              break
        if foundLeft != -1:
          let newSigId = int32(numInputs + outGates.len)
          let newDepth = max(outDepths[foundLeft], outDepths[foundRight]) + 1
          outGates.add(Gate(leftSig: int32(foundLeft), rightSig: int32(foundRight)))
          outDepths.add(newDepth)
          sigVals.add(tgtVec)
          outUniqueSigs[rowIdx] = newSigId
          var putSlot = int(hashVec(tgtVec) and uint64(hashMask))
          while table[putSlot] != noOwner:
            putSlot = (putSlot + 1) and hashMask
          table[putSlot] = newSigId
          continue
        outUniqueSigs[rowIdx] = mergeMinDepth(rowLists[rowIdx], outDepths, outGates, numInputs)
  else:
    for rowIdx in 0 ..< rowCount:
      outUniqueSigs[rowIdx] = mergeMinDepth(rowLists[rowIdx], outDepths, outGates, numInputs)
  true

proc expandUniqueSigs(rowCount: int, rowToUnique: seq[int], singleBitSig: seq[int32], uniqueSigs: seq[int32]): seq[int32] =
  result = newSeq[int32](rowCount)
  for rowIdx in 0 ..< rowCount:
    let uIdx = rowToUnique[rowIdx]
    result[rowIdx] = if uIdx < 0: singleBitSig[rowIdx] else: uniqueSigs[uIdx]

proc paarStopFor(onesCount: int): int {.inline.} =
  if onesCount > 24000: 5
  elif onesCount > 14000: 4
  else: 3

proc tryAllComplement(cand: var Candidate, uniqueRows: seq[Vec256], rowToUnique: seq[int], singleBitSig: seq[int32]) =
  let uCount = uniqueRows.len
  if uCount < 2:
    return
  var allMask: Vec256
  var totalOnes = 0
  for rowIdx in 0 ..< uCount:
    for wordIdx in 0 ..< wordCount:
      allMask[wordIdx] = allMask[wordIdx] or uniqueRows[rowIdx][wordIdx]
    totalOnes += popCountVec(uniqueRows[rowIdx])
  let allWeight = popCountVec(allMask)
  if allWeight < 2 or ceilLog2(allWeight) + 1 > cand.maxDepth:
    return
  var flipOnes = allWeight
  var compOnes = 0
  var flippedCount = 0
  var isFlipped = newSeq[bool](uCount)
  var compRows = newSeq[Vec256]()
  var compMap = newSeq[int](uCount)
  var compSingle = newSeq[int32](uCount)
  for rowIdx in 0 ..< uCount:
    let origWeight = popCountVec(uniqueRows[rowIdx])
    let compVec = xorVec(uniqueRows[rowIdx], allMask)
    let compWeight = allWeight - origWeight
    if compWeight + 1 < origWeight:
      isFlipped[rowIdx] = true
      inc flippedCount
      flipOnes += compWeight + 1
      if compWeight == 0:
        compMap[rowIdx] = -2
      elif compWeight == 1:
        compMap[rowIdx] = -1
        compSingle[rowIdx] = int32(firstSetBit(compVec))
      else:
        compMap[rowIdx] = compRows.len
        compRows.add(compVec)
        compOnes += compWeight
    else:
      flipOnes += origWeight
      compMap[rowIdx] = compRows.len
      compRows.add(uniqueRows[rowIdx])
      compOnes += origWeight
  if flippedCount == 0 or flipOnes * 20 >= totalOnes * 19:
    return
  let subDepthLimit = cand.maxDepth - 1
  if subDepthLimit < 1 and compRows.len > 0:
    return
  var initDepths = newSeq[int](cand.numInputs)
  var subGates = newSeq[Gate]()
  var subDepths = newSeq[int]()
  var subSigs = newSeq[int32]()
  if not synthesizePaar(cand.numInputs, compRows, initDepths, subDepthLimit, 1, paarStopFor(compOnes), false, false, subSigs, subGates, subDepths):
    return
  var allList = newSeqOfCap[int32](allWeight)
  vecToBitList(allMask, allList)
  let allSig = mergeMinDepth(allList, subDepths, subGates, cand.numInputs)
  var uSigs = newSeq[int32](uCount)
  for rowIdx in 0 ..< uCount:
    if not isFlipped[rowIdx]:
      uSigs[rowIdx] = subSigs[compMap[rowIdx]]
    elif compMap[rowIdx] == -2:
      uSigs[rowIdx] = allSig
    else:
      let otherSig = if compMap[rowIdx] == -1: compSingle[rowIdx] else: subSigs[compMap[rowIdx]]
      let newSig = int32(cand.numInputs + subGates.len)
      subGates.add(Gate(leftSig: allSig, rightSig: otherSig))
      subDepths.add(max(subDepths[int(allSig)], subDepths[int(otherSig)]) + 1)
      uSigs[rowIdx] = newSig
  finalizeAndKeep(cand, subGates, expandUniqueSigs(cand.targetRows.len, rowToUnique, singleBitSig, uSigs))

proc buildLeaveOneOut(bits: seq[int32], loPos, hiPos: int, numInputs: int,
                      gates: var seq[Gate], depths: var seq[int], leaveOut: var seq[int32]): int32 =
  let span = hiPos - loPos
  if span == 1:
    return bits[loPos]
  if span == 2:
    let leftSig = bits[loPos]
    let rightSig = bits[loPos + 1]
    leaveOut[loPos] = rightSig
    leaveOut[loPos + 1] = leftSig
    let allSig = int32(numInputs + gates.len)
    gates.add(Gate(leftSig: leftSig, rightSig: rightSig))
    depths.add(max(depths[int(leftSig)], depths[int(rightSig)]) + 1)
    return allSig
  let midPos = (loPos + hiPos) shr 1
  let leftAll = buildLeaveOneOut(bits, loPos, midPos, numInputs, gates, depths, leaveOut)
  let rightAll = buildLeaveOneOut(bits, midPos, hiPos, numInputs, gates, depths, leaveOut)
  for idx in loPos ..< midPos:
    if midPos - loPos == 1:
      leaveOut[idx] = rightAll
    else:
      let oldSig = leaveOut[idx]
      let newSig = int32(numInputs + gates.len)
      gates.add(Gate(leftSig: oldSig, rightSig: rightAll))
      depths.add(max(depths[int(oldSig)], depths[int(rightAll)]) + 1)
      leaveOut[idx] = newSig
  for idx in midPos ..< hiPos:
    if hiPos - midPos == 1:
      leaveOut[idx] = leftAll
    else:
      let oldSig = leaveOut[idx]
      let newSig = int32(numInputs + gates.len)
      gates.add(Gate(leftSig: leftAll, rightSig: oldSig))
      depths.add(max(depths[int(leftAll)], depths[int(oldSig)]) + 1)
      leaveOut[idx] = newSig
  let allSig = int32(numInputs + gates.len)
  gates.add(Gate(leftSig: leftAll, rightSig: rightAll))
  depths.add(max(depths[int(leftAll)], depths[int(rightAll)]) + 1)
  allSig

proc tryLeaveOneOut(cand: var Candidate, uniqueRows: seq[Vec256], rowToUnique: seq[int], singleBitSig: seq[int32]) =
  let uCount = uniqueRows.len
  if uCount < 4:
    return
  var allMask: Vec256
  for rowIdx in 0 ..< uCount:
    for wordIdx in 0 ..< wordCount:
      allMask[wordIdx] = allMask[wordIdx] or uniqueRows[rowIdx][wordIdx]
  let allWeight = popCountVec(allMask)
  if allWeight < 3:
    return
  var hitCount = 0
  for rowIdx in 0 ..< uCount:
    let weight = popCountVec(uniqueRows[rowIdx])
    if weight == allWeight or weight == allWeight - 1:
      inc hitCount
  if hitCount * 2 < allWeight:
    return
  var activeCols = newSeqOfCap[int32](allWeight)
  vecToBitList(allMask, activeCols)
  var colToPos = newSeq[int](cand.numInputs)
  for idx in 0 ..< allWeight:
    colToPos[int(activeCols[idx])] = idx
  var gates = newSeq[Gate]()
  var depths = newSeq[int](cand.numInputs)
  var leaveOut = newSeq[int32](allWeight)
  let allSig = buildLeaveOneOut(activeCols, 0, allWeight, cand.numInputs, gates, depths, leaveOut)
  var uSigs = newSeq[int32](uCount)
  var rowBits = newSeqOfCap[int32](cand.numInputs)
  for rowIdx in 0 ..< uCount:
    let diff = xorVec(uniqueRows[rowIdx], allMask)
    let diffW = popCountVec(diff)
    if diffW == 0:
      uSigs[rowIdx] = allSig
    elif diffW == 1:
      uSigs[rowIdx] = leaveOut[colToPos[firstSetBit(diff)]]
    else:
      vecToBitList(uniqueRows[rowIdx], rowBits)
      uSigs[rowIdx] = mergeMinDepth(rowBits, depths, gates, cand.numInputs)
  finalizeAndKeep(cand, gates, expandUniqueSigs(cand.targetRows.len, rowToUnique, singleBitSig, uSigs))

proc tryRowDiffMst(cand: var Candidate, uniqueRows: seq[Vec256], rowToUnique: seq[int], singleBitSig: seq[int32]) =
  let uCount = uniqueRows.len
  if uCount < 2 or uCount > maxDim:
    return
  var totalOnes = 0
  for rowIdx in 0 ..< uCount:
    totalOnes += popCountVec(uniqueRows[rowIdx])
  var inTree = newSeq[bool](uCount)
  var bestEdge = newSeq[int](uCount)
  var parent = newSeq[int](uCount)
  var nodeDepth = newSeq[int](uCount)
  for rowIdx in 0 ..< uCount:
    bestEdge[rowIdx] = popCountVec(uniqueRows[rowIdx])
    parent[rowIdx] = -1
    nodeDepth[rowIdx] = ceilLog2(bestEdge[rowIdx])
  var order = newSeqOfCap[int](uCount)
  var mstWeight = 0
  for step in 0 ..< uCount:
    var chosen = -1
    var chosenWeight = 1000000
    for rowIdx in 0 ..< uCount:
      if not inTree[rowIdx] and bestEdge[rowIdx] < chosenWeight:
        chosenWeight = bestEdge[rowIdx]
        chosen = rowIdx
    if chosen == -1:
      return
    inTree[chosen] = true
    order.add(chosen)
    mstWeight += chosenWeight
    let pIdx = parent[chosen]
    nodeDepth[chosen] = if pIdx == -1: ceilLog2(chosenWeight) else: max(nodeDepth[pIdx], ceilLog2(chosenWeight)) + 1
    if nodeDepth[chosen] > cand.maxDepth:
      return
    let chosenVec = uniqueRows[chosen]
    for otherIdx in 0 ..< uCount:
      if inTree[otherIdx]:
        continue
      let dist = xorPopCountVec(chosenVec, uniqueRows[otherIdx])
      if dist + 1 < bestEdge[otherIdx] and max(nodeDepth[chosen], ceilLog2(dist)) + 1 <= cand.maxDepth:
        bestEdge[otherIdx] = dist
        parent[otherIdx] = chosen
  if mstWeight * 10 >= totalOnes * 9:
    return
  var diffRows = newSeq[Vec256]()
  var diffMap = newSeq[int](uCount)
  var diffSingle = newSeq[int32](uCount)
  for rowIdx in order:
    let pIdx = parent[rowIdx]
    let diffVec = if pIdx == -1: uniqueRows[rowIdx] else: xorVec(uniqueRows[rowIdx], uniqueRows[pIdx])
    if popCountVec(diffVec) == 1:
      diffMap[rowIdx] = -1
      diffSingle[rowIdx] = int32(firstSetBit(diffVec))
    else:
      diffMap[rowIdx] = diffRows.len
      diffRows.add(diffVec)
  var initDepths = newSeq[int](cand.numInputs)
  var gates = newSeq[Gate]()
  var depths = newSeq[int]()
  var diffSigs = newSeq[int32]()
  var usePaar = cand.maxDepth >= maxDim
  if usePaar:
    let diffLimit = max(1, cand.maxDepth - uCount)
    usePaar = synthesizePaar(cand.numInputs, diffRows, initDepths, diffLimit, 1, paarStopFor(mstWeight), false, false, diffSigs, gates, depths)
  if not usePaar:
    gates.setLen(0)
    depths = initDepths
    diffSigs.setLen(diffRows.len)
    var bitList = newSeqOfCap[int32](cand.numInputs)
    for dIdx in 0 ..< diffRows.len:
      vecToBitList(diffRows[dIdx], bitList)
      diffSigs[dIdx] = mergeMinDepth(bitList, depths, gates, cand.numInputs)
  var uSigs = newSeq[int32](uCount)
  for rowIdx in order:
    let dSig = if diffMap[rowIdx] == -1: diffSingle[rowIdx] else: diffSigs[diffMap[rowIdx]]
    let pIdx = parent[rowIdx]
    if pIdx == -1:
      uSigs[rowIdx] = dSig
    else:
      let pSig = uSigs[pIdx]
      if pSig == dSig:
        return
      let newD = max(depths[int(pSig)], depths[int(dSig)]) + 1
      if newD > cand.maxDepth:
        return
      let newSig = int32(cand.numInputs + gates.len)
      gates.add(Gate(leftSig: pSig, rightSig: dSig))
      depths.add(newD)
      uSigs[rowIdx] = newSig
  finalizeAndKeep(cand, gates, expandUniqueSigs(cand.targetRows.len, rowToUnique, singleBitSig, uSigs))

proc tryLowRankFactor(cand: var Candidate, uniqueRows: seq[Vec256], rowToUnique: seq[int], singleBitSig: seq[int32]) =
  let uCount = uniqueRows.len
  if uCount < 4 or uCount > maxDim:
    return
  var totalOnes = 0
  var order = newSeq[int](uCount)
  for rowIdx in 0 ..< uCount:
    totalOnes += popCountVec(uniqueRows[rowIdx])
    order[rowIdx] = rowIdx
  order.sort(proc (firstRow, secondRow: int): int = cmp(popCountVec(uniqueRows[firstRow]), popCountVec(uniqueRows[secondRow])))
  var basisOrig = newSeq[Vec256]()
  var basisRowId = newSeq[int]()
  var pivVec = newSeq[Vec256]()
  var pivCoeff = newSeq[Vec256]()
  var pivBit = newSeq[int]()
  var rowCoeff = newSeq[Vec256](uCount)
  var isBasisRow = newSeq[bool](uCount)
  for rowIdx in order:
    var curVec = uniqueRows[rowIdx]
    var curCoeff: Vec256
    for pIdx in 0 ..< pivVec.len:
      if hasBitVec(curVec, pivBit[pIdx]):
        curVec = xorVec(curVec, pivVec[pIdx])
        curCoeff = xorVec(curCoeff, pivCoeff[pIdx])
    if isZeroVec(curVec):
      rowCoeff[rowIdx] = curCoeff
    else:
      let leadBit = firstSetBit(curVec)
      setBitVec(curCoeff, basisOrig.len)
      basisOrig.add(uniqueRows[rowIdx])
      basisRowId.add(rowIdx)
      pivVec.add(curVec)
      pivCoeff.add(curCoeff)
      pivBit.add(leadBit)
      isBasisRow[rowIdx] = true
  let rank = basisOrig.len
  if rank * 4 > uCount * 3 or rank < 1:
    return
  var basisOnes = 0
  for bIdx in 0 ..< rank:
    basisOnes += popCountVec(basisOrig[bIdx])
  var depRows = newSeq[Vec256]()
  var depOrigIdx = newSeq[int]()
  var coeffOnes = 0
  for rowIdx in 0 ..< uCount:
    if not isBasisRow[rowIdx]:
      coeffOnes += popCountVec(rowCoeff[rowIdx])
      depRows.add(rowCoeff[rowIdx])
      depOrigIdx.add(rowIdx)
  if basisOnes + coeffOnes >= totalOnes:
    return
  let basisDepthCap = cand.maxDepth - ceilLog2(rank)
  if basisDepthCap < 1:
    return
  var basisInitDepths = newSeq[int](cand.numInputs)
  var basisGates = newSeq[Gate]()
  var basisAllDepths = newSeq[int]()
  var basisSigs = newSeq[int32]()
  if not synthesizePaar(cand.numInputs, basisOrig, basisInitDepths, basisDepthCap, 1, paarStopFor(basisOnes), false, false, basisSigs, basisGates, basisAllDepths):
    return
  var coeffInitDepths = newSeq[int](rank)
  for bIdx in 0 ..< rank:
    coeffInitDepths[bIdx] = basisAllDepths[int(basisSigs[bIdx])]
  var coeffGates = newSeq[Gate]()
  var coeffDepths = newSeq[int]()
  var coeffSigs = newSeq[int32]()
  if not synthesizePaar(rank, depRows, coeffInitDepths, cand.maxDepth, 1, paarStopFor(coeffOnes), false, false, coeffSigs, coeffGates, coeffDepths):
    return
  let baseOffset = cand.numInputs + basisGates.len
  var combinedGates = basisGates
  for gateIdx in 0 ..< coeffGates.len:
    let rawLeft = int(coeffGates[gateIdx].leftSig)
    let rawRight = int(coeffGates[gateIdx].rightSig)
    let mapLeft = if rawLeft < rank: basisSigs[rawLeft] else: int32(baseOffset + (rawLeft - rank))
    let mapRight = if rawRight < rank: basisSigs[rawRight] else: int32(baseOffset + (rawRight - rank))
    combinedGates.add(Gate(leftSig: mapLeft, rightSig: mapRight))
  var uSigs = newSeq[int32](uCount)
  for bIdx in 0 ..< rank:
    uSigs[basisRowId[bIdx]] = basisSigs[bIdx]
  for dIdx in 0 ..< depOrigIdx.len:
    let rawSig = int(coeffSigs[dIdx])
    uSigs[depOrigIdx[dIdx]] = if rawSig < rank: basisSigs[rawSig] else: int32(baseOffset + (rawSig - rank))
  finalizeAndKeep(cand, combinedGates, expandUniqueSigs(cand.targetRows.len, rowToUnique, singleBitSig, uSigs))

proc tryTransposePaar(cand: var Candidate) =
  let numInputs = cand.numInputs
  let numOutputs = cand.targetRows.len
  if numInputs < 2 or numOutputs < 2:
    return
  var transRows = newSeq[Vec256](numInputs)
  for rowIdx in 0 ..< numOutputs:
    let rowVec = cand.targetRows[rowIdx]
    for wordIdx in 0 ..< wordCount:
      var bits = rowVec[wordIdx]
      while bits != 0'u64:
        setBitVec(transRows[(wordIdx shl wordShift) + countTrailingZeros64(bits)], rowIdx)
        bits = bits and (bits - 1'u64)
  var tZero = newSeq[bool](numInputs)
  var nonZeroRows = newSeq[Vec256]()
  var nzMap = newSeq[int](numInputs)
  for colIdx in 0 ..< numInputs:
    if isZeroVec(transRows[colIdx]):
      tZero[colIdx] = true
      nzMap[colIdx] = -1
    else:
      nzMap[colIdx] = nonZeroRows.len
      nonZeroRows.add(transRows[colIdx])
  var tUnique = newSeq[Vec256]()
  var tRowToUnique = newSeq[int]()
  var tSingle = newSeq[int32]()
  buildUniqueRows(nonZeroRows, tUnique, tRowToUnique, tSingle)
  var tOnes = 0
  for rowIdx in 0 ..< tUnique.len:
    tOnes += popCountVec(tUnique[rowIdx])
  var initDepths = newSeq[int](numOutputs)
  var tGates = newSeq[Gate]()
  var tDepths = newSeq[int]()
  var tUniqueSigs = newSeq[int32]()
  if not synthesizePaar(numOutputs, tUnique, initDepths, cand.maxDepth, 1, paarStopFor(tOnes), false, false, tUniqueSigs, tGates, tDepths):
    return
  let tOutSigs = expandUniqueSigs(nonZeroRows.len, tRowToUnique, tSingle, tUniqueSigs)
  var incoming = newSeq[seq[int32]](numOutputs + tGates.len)
  for colIdx in 0 ..< numInputs:
    if not tZero[colIdx]:
      incoming[int(tOutSigs[nzMap[colIdx]])].add(int32(colIdx))
  var outGates = newSeq[Gate]()
  var outDepths = newSeq[int](numInputs)
  for gateIdx in countdown(tGates.len - 1, 0):
    let nodeId = numOutputs + gateIdx
    if incoming[nodeId].len == 0:
      continue
    let mergedSig = mergeMinDepth(incoming[nodeId], outDepths, outGates, numInputs)
    if mergedSig != noSignal:
      incoming[int(tGates[gateIdx].leftSig)].add(mergedSig)
      incoming[int(tGates[gateIdx].rightSig)].add(mergedSig)
  var outSigs = newSeq[int32](numOutputs)
  for rowIdx in 0 ..< numOutputs:
    if incoming[rowIdx].len == 0:
      return
    outSigs[rowIdx] = mergeMinDepth(incoming[rowIdx], outDepths, outGates, numInputs)
  finalizeAndKeep(cand, outGates, outSigs)

proc solveCase(numInputs: int, targetRows: seq[Vec256], maxDepth: int): Circuit =
  var naiveBound = 0
  for rowIdx in 0 ..< targetRows.len:
    let weight = popCountVec(targetRows[rowIdx])
    if weight > 1:
      naiveBound += weight - 1
  var cand = Candidate(numInputs: numInputs, targetRows: targetRows, maxDepth: maxDepth, bestGateCount: naiveBound + 1)
  let naiveCirc = buildNaiveCircuit(numInputs, targetRows)
  finalizeAndKeep(cand, naiveCirc.gates, naiveCirc.outSigs)
  var uniqueRows = newSeq[Vec256]()
  var rowToUnique = newSeq[int]()
  var singleBitSig = newSeq[int32]()
  buildUniqueRows(targetRows, uniqueRows, rowToUnique, singleBitSig)
  if uniqueRows.len == 0:
    return cand.bestCircuit
  var totalOnes = 0
  for rowIdx in 0 ..< uniqueRows.len:
    totalOnes += popCountVec(uniqueRows[rowIdx])
  var initDepths = newSeq[int](numInputs)
  var tmpGates = newSeq[Gate]()
  var tmpDepths = newSeq[int]()
  var tmpSigs = newSeq[int32]()
  let fastStop = paarStopFor(totalOnes)
  if synthesizePaar(numInputs, uniqueRows, initDepths, maxDepth, 1, fastStop, false, false, tmpSigs, tmpGates, tmpDepths):
    finalizeAndKeep(cand, tmpGates, expandUniqueSigs(targetRows.len, rowToUnique, singleBitSig, tmpSigs))
  if maxDepth <= 16:
    if synthesizePaar(numInputs, uniqueRows, initDepths, maxDepth, 1, fastStop, true, false, tmpSigs, tmpGates, tmpDepths):
      finalizeAndKeep(cand, tmpGates, expandUniqueSigs(targetRows.len, rowToUnique, singleBitSig, tmpSigs))
  if totalOnes <= 14000:
    if synthesizePaar(numInputs, uniqueRows, initDepths, maxDepth, 2, 3, false, false, tmpSigs, tmpGates, tmpDepths):
      finalizeAndKeep(cand, tmpGates, expandUniqueSigs(targetRows.len, rowToUnique, singleBitSig, tmpSigs))
    if synthesizePaar(numInputs, uniqueRows, initDepths, maxDepth, 4, 3, false, false, tmpSigs, tmpGates, tmpDepths):
      finalizeAndKeep(cand, tmpGates, expandUniqueSigs(targetRows.len, rowToUnique, singleBitSig, tmpSigs))
  if totalOnes <= 5000:
    if synthesizePaar(numInputs, uniqueRows, initDepths, maxDepth, 3, 3, false, true, tmpSigs, tmpGates, tmpDepths):
      finalizeAndKeep(cand, tmpGates, expandUniqueSigs(targetRows.len, rowToUnique, singleBitSig, tmpSigs))
    if synthesizePaar(numInputs, uniqueRows, initDepths, maxDepth, 1, 3, false, true, tmpSigs, tmpGates, tmpDepths):
      finalizeAndKeep(cand, tmpGates, expandUniqueSigs(targetRows.len, rowToUnique, singleBitSig, tmpSigs))
    if synthesizePaar(numInputs, uniqueRows, initDepths, maxDepth, 0, 3, false, true, tmpSigs, tmpGates, tmpDepths):
      finalizeAndKeep(cand, tmpGates, expandUniqueSigs(targetRows.len, rowToUnique, singleBitSig, tmpSigs))
  tryAllComplement(cand, uniqueRows, rowToUnique, singleBitSig)
  tryLeaveOneOut(cand, uniqueRows, rowToUnique, singleBitSig)
  tryRowDiffMst(cand, uniqueRows, rowToUnique, singleBitSig)
  tryLowRankFactor(cand, uniqueRows, rowToUnique, singleBitSig)
  if totalOnes <= 12000 or targetRows.len != numInputs:
    tryTransposePaar(cand)
  cand.bestCircuit

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes * 2)
  for caseIndex in 0 ..< caseCount:
    let numInputs = nextInt(inputData, scanPos)
    let numOutputs = nextInt(inputData, scanPos)
    let maxDepth = nextInt(inputData, scanPos)
    var targetRows = newSeq[Vec256](numOutputs)
    for rowIndex in 0 ..< numOutputs:
      targetRows[rowIndex] = nextRowBits(inputData, scanPos, numInputs)
    let bestCircuit = solveCase(numInputs, targetRows, maxDepth)
    appendCircuitOutput(outputBuffer, bestCircuit)
  flushBuffer(outputBuffer, true)

main()
