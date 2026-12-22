{.push checks: off.}
{.passC: "-O3".}

const modValue: int64 = 1000000007
const modValue32: int32 = 1000000007
const phiMod: int64 = 1000000006
const invTwo: int64 = 500000004
const maxSmall = 200
const maxDegreeK = maxSmall * 2
const maxDegreeQ = maxSmall * 2 - 4
const maxPrecomputeN = maxSmall * 3 - 4
const tableShift = 15
const tableSize = 1 shl tableShift
const tableMask = tableSize - 1
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57

var dpGrid: array[maxPrecomputeN + 1, array[maxPrecomputeN + 1, int32]]
var fkValues: array[maxSmall + 1, array[maxPrecomputeN + 1, int32]]
var cnFolded: array[maxSmall + 1, array[maxDegreeK + 1, int32]]
var pkFolded: array[maxSmall + 1, array[maxSmall, int32]]
var qkFolded: array[maxSmall + 1, array[maxDegreeQ + 1, int32]]
var invValue: array[maxDegreeK + 2, int32]
var invFact: array[maxDegreeK + 2, int32]
var invPowTwo: array[maxDegreeQ + 1, int32]
var powTwoLow: array[tableSize, int32]
var powTwoHigh: array[tableSize + 1, int32]

var workDiff: array[maxPrecomputeN + 1, int32]
var workQ: array[maxDegreeQ + 1, int32]
var workEval: array[maxDegreeQ + 1, int32]
var workP: array[maxSmall, int32]

proc addMod32(leftVal, rightVal: int32): int32 {.inline.} =
  var sumVal = leftVal + rightVal
  if sumVal >= modValue32:
    sumVal -= modValue32
  result = sumVal

proc subMod32(leftVal, rightVal: int32): int32 {.inline.} =
  var diffVal = leftVal - rightVal
  if diffVal < 0:
    diffVal += modValue32
  result = diffVal

proc initMathTables() =
  invValue[1] = 1
  for idx in 2 .. maxDegreeK + 1:
    let q = modValue div int64(idx)
    let r = int(modValue mod int64(idx))
    invValue[idx] = int32((modValue - (q * int64(invValue[r])) mod modValue) mod modValue)
  invFact[0] = 1
  for idx in 1 .. maxDegreeK + 1:
    invFact[idx] = int32((int64(invFact[idx - 1]) * int64(invValue[idx])) mod modValue)
  var invCur: int64 = 1
  for idx in 0 .. maxDegreeQ:
    invPowTwo[idx] = int32(invCur)
    invCur = (invCur * invTwo) mod modValue
  var cur: int64 = 1
  for step in 0 ..< tableSize:
    powTwoLow[step] = int32(cur)
    cur += cur
    if cur >= modValue:
      cur -= modValue
  let stepMultiplier = cur
  var blockVal: int64 = 1
  for blockIdx in 0 .. tableSize:
    powTwoHigh[blockIdx] = int32(blockVal)
    blockVal = (blockVal * stepMultiplier) mod modValue

proc powTwoMod(exponent: int64): int64 {.inline.} =
  var reduced = exponent
  if reduced >= phiMod:
    reduced = reduced mod phiMod
  let lowPart = int64(powTwoLow[int(reduced and tableMask)])
  let highPart = int64(powTwoHigh[int(reduced shr tableShift)])
  result = (lowPart * highPart) mod modValue

proc advanceDpLayer(limitN: int) =
  for upperIdx in 0 .. limitN:
    for lowerIdx in 1 .. upperIdx:
      dpGrid[upperIdx][lowerIdx] = addMod32(dpGrid[upperIdx][lowerIdx], dpGrid[upperIdx][lowerIdx - 1])
    if upperIdx < limitN:
      dpGrid[upperIdx + 1][upperIdx + 1] = addMod32(dpGrid[upperIdx + 1][upperIdx + 1], dpGrid[upperIdx][upperIdx])
  for upperIdx in 0 ..< limitN:
    for lowerIdx in 0 .. upperIdx:
      let baseVal = dpGrid[upperIdx][lowerIdx]
      let doubled = addMod32(baseVal, baseVal)
      dpGrid[upperIdx + 1][lowerIdx] = addMod32(dpGrid[upperIdx + 1][lowerIdx], doubled)

proc buildFoldedNewton(values: var array[maxDegreeK + 1, int32], degree: int) =
  for order in 1 .. degree:
    var idx = degree
    while idx >= order:
      values[idx] = subMod32(values[idx], values[idx - 1])
      dec idx
  for order in 0 .. degree:
    values[order] = int32((int64(values[order]) * int64(invFact[order])) mod modValue)

proc initPairTables() =
  dpGrid[0][0] = 1
  for valueCount in 1 .. maxSmall:
    advanceDpLayer(maxPrecomputeN)
    let rawNeed = if valueCount == 1: 0 else: valueCount * 3 - 4
    let needN = if rawNeed > maxSmall: rawNeed else: maxSmall
    for seqLen in 0 .. needN:
      fkValues[valueCount][seqLen] = dpGrid[seqLen][seqLen]
    for seqLen in 1 .. maxSmall:
      if valueCount <= seqLen * 2:
        cnFolded[seqLen][valueCount] = dpGrid[seqLen][seqLen]
  for valueCount in maxSmall + 1 .. maxDegreeK:
    advanceDpLayer(maxSmall)
    for seqLen in 1 .. maxSmall:
      if valueCount <= seqLen * 2:
        cnFolded[seqLen][valueCount] = dpGrid[seqLen][seqLen]
  for seqLen in 1 .. maxSmall:
    cnFolded[seqLen][0] = 0
    buildFoldedNewton(cnFolded[seqLen], seqLen * 2)
  pkFolded[1][0] = 1
  for valueCount in 2 .. maxSmall:
    let degP = valueCount - 1
    let degQ = valueCount * 2 - 4
    let spanLen = degP + degQ + 2
    for idx in 0 ..< spanLen:
      workDiff[idx] = fkValues[valueCount][idx]
    for step in 1 .. valueCount:
      let lastIdx = spanLen - step - 1
      for idx in 0 .. lastIdx:
        workDiff[idx] = subMod32(workDiff[idx + 1], workDiff[idx])
    for idx in 0 .. degQ:
      workQ[idx] = int32((int64(workDiff[idx]) * int64(invPowTwo[idx])) mod modValue)
    for order in 1 .. degQ:
      var idx = degQ
      while idx >= order:
        workQ[idx] = subMod32(workQ[idx], workQ[idx - 1])
        dec idx
    for step in 1 .. valueCount:
      var idx = degQ - 1
      while idx >= 0:
        let doubled = addMod32(workQ[idx + 1], workQ[idx + 1])
        workQ[idx] = subMod32(workQ[idx], doubled)
        dec idx
    for idx in 0 .. degQ:
      workEval[idx] = workQ[idx]
    for seqLen in 0 .. degP:
      let qTerm = (int64(powTwoLow[seqLen]) * int64(workEval[0])) mod modValue
      workP[seqLen] = subMod32(fkValues[valueCount][seqLen], int32(qTerm))
      for idx in 0 ..< degQ:
        workEval[idx] = addMod32(workEval[idx], workEval[idx + 1])
    for order in 1 .. degP:
      var idx = degP
      while idx >= order:
        workP[idx] = subMod32(workP[idx], workP[idx - 1])
        dec idx
    for idx in 0 .. degP:
      pkFolded[valueCount][idx] = int32((int64(workP[idx]) * int64(invFact[idx])) mod modValue)
    for idx in 0 .. degQ:
      qkFolded[valueCount][idx] = int32((int64(workQ[idx]) * int64(invFact[idx])) mod modValue)

proc evalSmallK(valueCount, degree: int, xMod: int64): int64 {.inline.} =
  var falling: int64 = 1
  var total: int64 = 0
  for idx in 0 .. degree:
    total = (total + int64(cnFolded[valueCount][idx]) * falling) mod modValue
    if idx < degree:
      var factor = xMod - int64(idx)
      if factor < 0:
        factor += modValue
      falling = (falling * factor) mod modValue
  result = total

proc evalPolyP(valueCount, degree: int, xMod: int64): int64 {.inline.} =
  var falling: int64 = 1
  var total: int64 = 0
  for idx in 0 .. degree:
    total = (total + int64(pkFolded[valueCount][idx]) * falling) mod modValue
    if idx < degree:
      var factor = xMod - int64(idx)
      if factor < 0:
        factor += modValue
      falling = (falling * factor) mod modValue
  result = total

proc evalPolyQ(valueCount, degree: int, xMod: int64): int64 {.inline.} =
  var falling: int64 = 1
  var total: int64 = 0
  for idx in 0 .. degree:
    total = (total + int64(qkFolded[valueCount][idx]) * falling) mod modValue
    if idx < degree:
      var factor = xMod - int64(idx)
      if factor < 0:
        factor += modValue
      falling = (falling * factor) mod modValue
  result = total

proc evalPair(seqLength, valueCount: int64): int64 {.inline.} =
  if seqLength <= maxSmall and valueCount <= maxSmall:
    return int64(fkValues[int(valueCount)][int(seqLength)])
  if seqLength <= maxSmall:
    let kMod = valueCount mod modValue
    let nIdx = int(seqLength)
    return evalSmallK(nIdx, nIdx * 2, kMod)
  if valueCount == 1:
    return 1
  let kIdx = int(valueCount)
  let nMod = seqLength mod modValue
  let pPart = evalPolyP(kIdx, kIdx - 1, nMod)
  let qPart = evalPolyQ(kIdx, kIdx * 2 - 4, nMod)
  result = (pPart + powTwoMod(seqLength) * qPart) mod modValue

proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int64): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator: int64 = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + int64(byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true

proc main() =
  initMathTables()
  initPairTables()
  let inputData = readAllInput()
  var scanPos = 0
  var caseCount: int64 = 0
  if not readNextInt(inputData, scanPos, caseCount):
    return
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  var seqLength: int64 = 0
  var valueCount: int64 = 0
  for caseIndex in 0 ..< caseCount:
    if not readNextInt(inputData, scanPos, seqLength):
      break
    if not readNextInt(inputData, scanPos, valueCount):
      break
    outputBuffer.add $evalPair(seqLength, valueCount)
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
