{.push checks: off.}
{.passC: "-O3".}

const modValue: uint64 = 1000000007'u64
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const maxGenes = 100
const maxCells = maxGenes * maxGenes
const reduceBatchCount = 16

proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(chunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(chunk[0]), bytesRead)
  result = inputData

proc readNextInt64(inputData: string, scanPos: var int): int64 =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  var parsedValue: int64 = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    parsedValue = parsedValue * 10'i64 + int64(byteValue - firstDigitValue)
    inc scanPos
  result = parsedValue

proc multiplySquare(
  leftMat: seq[uint64],
  rightMat: seq[uint64],
  destMat: var seq[uint64],
  geneCount: int
) =
  let cellCount = geneCount * geneCount
  for cellIdx in 0 ..< cellCount:
    destMat[cellIdx] = 0'u64
  for rowIdx in 0 ..< geneCount:
    let rowBase = rowIdx * geneCount
    var addedCount = 0
    for midIdx in 0 ..< geneCount:
      let factor = leftMat[rowBase + midIdx]
      if factor == 0'u64:
        continue
      let midBase = midIdx * geneCount
      for colIdx in 0 ..< geneCount:
        destMat[rowBase + colIdx] += factor * rightMat[midBase + colIdx]
      inc addedCount
      if addedCount == reduceBatchCount:
        for colIdx in 0 ..< geneCount:
          destMat[rowBase + colIdx] = destMat[rowBase + colIdx] mod modValue
        addedCount = 0
    if addedCount > 0:
      for colIdx in 0 ..< geneCount:
        destMat[rowBase + colIdx] = destMat[rowBase + colIdx] mod modValue

proc multiplyMatrixVector(
  matrixData: seq[uint64],
  vectorData: seq[uint64],
  destVector: var seq[uint64],
  geneCount: int
) =
  for rowIdx in 0 ..< geneCount:
    let rowBase = rowIdx * geneCount
    var sumValue: uint64 = 0'u64
    var addedCount = 0
    for colIdx in 0 ..< geneCount:
      let factor = matrixData[rowBase + colIdx]
      if factor == 0'u64:
        continue
      sumValue += factor * vectorData[colIdx]
      inc addedCount
      if addedCount == reduceBatchCount:
        sumValue = sumValue mod modValue
        addedCount = 0
    if addedCount > 0:
      sumValue = sumValue mod modValue
    destVector[rowIdx] = sumValue

proc advanceGenes(
  generationsInit: int64,
  geneCount: int,
  powerMat: var seq[uint64],
  scratchMat: var seq[uint64],
  stateVec: var seq[uint64],
  nextVec: var seq[uint64]
) =
  var remainingGenerations = generationsInit
  while remainingGenerations > 0'i64:
    if (remainingGenerations and 1'i64) == 1'i64:
      multiplyMatrixVector(powerMat, stateVec, nextVec, geneCount)
      swap(stateVec, nextVec)
    remainingGenerations = remainingGenerations shr 1
    if remainingGenerations > 0'i64:
      multiplySquare(powerMat, powerMat, scratchMat, geneCount)
      swap(powerMat, scratchMat)

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = int(readNextInt64(inputData, scanPos))
  var powerMat = newSeq[uint64](maxCells)
  var scratchMat = newSeq[uint64](maxCells)
  var stateVec = newSeq[uint64](maxGenes)
  var nextVec = newSeq[uint64](maxGenes)
  var outputBuffer = newStringOfCap(flushBlockBytes + 2048)

  for caseIdx in 1 .. testCount:
    let generations = readNextInt64(inputData, scanPos)
    let geneCount = int(readNextInt64(inputData, scanPos))
    for geneIdx in 0 ..< geneCount:
      stateVec[geneIdx] = uint64(readNextInt64(inputData, scanPos)) mod modValue
    let cellCount = geneCount * geneCount
    for cellIdx in 0 ..< cellCount:
      powerMat[cellIdx] = 0'u64
    for rowIdx in 0 ..< geneCount:
      let rowBase = rowIdx * geneCount
      let depCount = int(readNextInt64(inputData, scanPos))
      for depIdx in 0 ..< depCount:
        let sourceGene = int(readNextInt64(inputData, scanPos))
        let cellPos = rowBase + sourceGene
        var updated = powerMat[cellPos] + 1'u64
        if updated >= modValue:
          updated -= modValue
        powerMat[cellPos] = updated

    advanceGenes(generations, geneCount, powerMat, scratchMat, stateVec, nextVec)

    outputBuffer.add $caseIdx
    outputBuffer.add ". "
    for geneIdx in 0 ..< geneCount:
      if geneIdx > 0:
        outputBuffer.add ' '
      outputBuffer.add $stateVec[geneIdx]
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
