{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const runLengthMask = 0xFFFF
const runOffsetShift = 16

var rowTables = 0
var colTables = 0
var pairStride = 0
var segmentCount = 0
var treeBase = 1
var treePriv: seq[int16]
var treeAny: seq[int16]
var segTouched: seq[uint8]
var leftNeighborOcc: seq[bool]
var rightNeighborOcc: seq[bool]
var segmentRuns: seq[seq[int32]]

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

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true

proc packRun(startOffset, runLen: int): int32 {.inline.} =
  result = int32((startOffset shl runOffsetShift) or runLen)

proc unpackStart(packed: int32): int {.inline.} =
  result = int(packed shr runOffsetShift)

proc unpackLen(packed: int32): int {.inline.} =
  result = int(packed and runLengthMask)

proc segmentLength(segIndex: int): int {.inline.} =
  if (segIndex and 1) == 0:
    result = rowTables
  else:
    result = colTables

proc segmentGlobalStart(segIndex: int): int {.inline.} =
  let pairIndex = segIndex shr 1
  if (segIndex and 1) == 0:
    result = 1 + pairIndex * pairStride
  else:
    result = 1 + pairIndex * pairStride + rowTables - 1

proc ensureInitialized(segIndex: int) {.inline.} =
  if segTouched[segIndex] == 0'u8:
    segTouched[segIndex] = 1'u8
    segmentRuns[segIndex] = @[packRun(0, segmentLength(segIndex))]

proc updateTreeLeaf(segIndex, bestPriv, bestAny: int) =
  var nodeIndex = treeBase + segIndex
  let privVal = int16(bestPriv)
  let anyVal = int16(bestAny)
  if treePriv[nodeIndex] == privVal and treeAny[nodeIndex] == anyVal:
    return
  treePriv[nodeIndex] = privVal
  treeAny[nodeIndex] = anyVal
  nodeIndex = nodeIndex shr 1
  while nodeIndex > 0:
    let leftChild = nodeIndex shl 1
    let rightChild = leftChild or 1
    let leftPriv = treePriv[leftChild]
    let rightPriv = treePriv[rightChild]
    let nextPriv = if leftPriv >= rightPriv: leftPriv else: rightPriv
    let leftAny = treeAny[leftChild]
    let rightAny = treeAny[rightChild]
    let nextAny = if leftAny >= rightAny: leftAny else: rightAny
    if treePriv[nodeIndex] == nextPriv and treeAny[nodeIndex] == nextAny:
      break
    treePriv[nodeIndex] = nextPriv
    treeAny[nodeIndex] = nextAny
    nodeIndex = nodeIndex shr 1

proc recomputeSegment(segIndex: int) =
  let lengthVal = segmentLength(segIndex)
  let leftBlocked = leftNeighborOcc[segIndex]
  let rightBlocked = rightNeighborOcc[segIndex]
  if segTouched[segIndex] == 0'u8:
    let leftPad = if leftBlocked: 1 else: 0
    let rightPad = if rightBlocked: 1 else: 0
    updateTreeLeaf(segIndex, lengthVal - leftPad - rightPad, lengthVal)
    return
  var bestAny = 0
  var bestPriv = 0
  let runCount = segmentRuns[segIndex].len
  for runIndex in 0 ..< runCount:
    let packed = segmentRuns[segIndex][runIndex]
    let startOffset = unpackStart(packed)
    let runLen = unpackLen(packed)
    if runLen > bestAny:
      bestAny = runLen
    let leftPad = if startOffset == 0: (if leftBlocked: 1 else: 0) else: 1
    let rightPad = if startOffset + runLen == lengthVal: (if rightBlocked: 1 else: 0) else: 1
    let privLen = runLen - leftPad - rightPad
    if privLen > bestPriv:
      bestPriv = privLen
  updateTreeLeaf(segIndex, bestPriv, bestAny)

proc deleteRun(segIndex, runIndex: int) =
  let newCount = segmentRuns[segIndex].len - 1
  for shiftIndex in runIndex ..< newCount:
    segmentRuns[segIndex][shiftIndex] = segmentRuns[segIndex][shiftIndex + 1]
  segmentRuns[segIndex].setLen(newCount)

proc insertRun(segIndex, insertIndex: int, packed: int32) =
  let oldCount = segmentRuns[segIndex].len
  segmentRuns[segIndex].setLen(oldCount + 1)
  var shiftIndex = oldCount
  while shiftIndex > insertIndex:
    segmentRuns[segIndex][shiftIndex] = segmentRuns[segIndex][shiftIndex - 1]
    dec shiftIndex
  segmentRuns[segIndex][insertIndex] = packed

proc markFirstTable(segIndex: int) =
  ensureInitialized(segIndex)
  if segmentRuns[segIndex].len > 0:
    let firstPacked = segmentRuns[segIndex][0]
    if unpackStart(firstPacked) == 0:
      let firstLen = unpackLen(firstPacked)
      if firstLen == 1:
        deleteRun(segIndex, 0)
      else:
        segmentRuns[segIndex][0] = packRun(1, firstLen - 1)

proc markLastTable(segIndex: int) =
  ensureInitialized(segIndex)
  let lastIndex = segmentRuns[segIndex].len - 1
  if lastIndex >= 0:
    let lastPacked = segmentRuns[segIndex][lastIndex]
    let lastStart = unpackStart(lastPacked)
    let lastLen = unpackLen(lastPacked)
    if lastStart + lastLen == segmentLength(segIndex):
      if lastLen == 1:
        segmentRuns[segIndex].setLen(lastIndex)
      else:
        segmentRuns[segIndex][lastIndex] = packRun(lastStart, lastLen - 1)

proc findFirstSegment(treeValues: seq[int16], neededTables: int): int =
  if int(treeValues[1]) < neededTables:
    return -1
  var nodeIndex = 1
  while nodeIndex < treeBase:
    let leftChild = nodeIndex shl 1
    if int(treeValues[leftChild]) >= neededTables:
      nodeIndex = leftChild
    else:
      nodeIndex = leftChild or 1
  result = nodeIndex - treeBase

proc placeGroup(segIndex, neededTables: int, requirePrivate: bool): int =
  ensureInitialized(segIndex)
  let lengthVal = segmentLength(segIndex)
  let leftBlocked = leftNeighborOcc[segIndex]
  let rightBlocked = rightNeighborOcc[segIndex]
  let runCount = segmentRuns[segIndex].len
  var placedStart = -1
  var placedEnd = -1
  for runIndex in 0 ..< runCount:
    let packed = segmentRuns[segIndex][runIndex]
    let startOffset = unpackStart(packed)
    let runLen = unpackLen(packed)
    if requirePrivate:
      let leftPad = if startOffset == 0: (if leftBlocked: 1 else: 0) else: 1
      let rightPad = if startOffset + runLen == lengthVal: (if rightBlocked: 1 else: 0) else: 1
      if runLen - leftPad - rightPad >= neededTables:
        placedStart = startOffset + leftPad
        placedEnd = placedStart + neededTables - 1
        let rightStart = placedEnd + 1
        let rightLen = startOffset + runLen - rightStart
        if leftPad == 1 and rightLen > 0:
          segmentRuns[segIndex][runIndex] = packRun(startOffset, 1)
          insertRun(segIndex, runIndex + 1, packRun(rightStart, rightLen))
        elif leftPad == 1:
          segmentRuns[segIndex][runIndex] = packRun(startOffset, 1)
        elif rightLen > 0:
          segmentRuns[segIndex][runIndex] = packRun(rightStart, rightLen)
        else:
          deleteRun(segIndex, runIndex)
        break
    else:
      if runLen >= neededTables:
        placedStart = startOffset
        placedEnd = placedStart + neededTables - 1
        let rightLen = runLen - neededTables
        if rightLen > 0:
          segmentRuns[segIndex][runIndex] = packRun(placedEnd + 1, rightLen)
        else:
          deleteRun(segIndex, runIndex)
        break
  recomputeSegment(segIndex)
  if segIndex > 0:
    var changedPrev = false
    if placedStart == 0:
      markLastTable(segIndex - 1)
      changedPrev = true
    if placedStart <= 1 and placedEnd >= 1:
      if not rightNeighborOcc[segIndex - 1]:
        rightNeighborOcc[segIndex - 1] = true
        changedPrev = true
    if changedPrev:
      recomputeSegment(segIndex - 1)
  if segIndex + 1 < segmentCount:
    var changedNext = false
    if placedEnd == lengthVal - 1:
      markFirstTable(segIndex + 1)
      changedNext = true
    if placedStart <= lengthVal - 2 and placedEnd >= lengthVal - 2:
      if not leftNeighborOcc[segIndex + 1]:
        leftNeighborOcc[segIndex + 1] = true
        changedNext = true
    if changedNext:
      recomputeSegment(segIndex + 1)
  result = segmentGlobalStart(segIndex) + placedStart

proc buildTree() =
  pairStride = (rowTables - 1) + (colTables - 1)
  treeBase = 1
  while treeBase < segmentCount:
    treeBase = treeBase shl 1
  treePriv = newSeq[int16](treeBase shl 1)
  treeAny = newSeq[int16](treeBase shl 1)
  segTouched = newSeq[uint8](segmentCount)
  leftNeighborOcc = newSeq[bool](segmentCount)
  rightNeighborOcc = newSeq[bool](segmentCount)
  segmentRuns = newSeq[seq[int32]](segmentCount)
  for segIndex in 0 ..< segmentCount:
    let lengthVal = int16(segmentLength(segIndex))
    treePriv[treeBase + segIndex] = lengthVal
    treeAny[treeBase + segIndex] = lengthVal
  var nodeIndex = treeBase - 1
  while nodeIndex >= 1:
    let leftChild = nodeIndex shl 1
    let rightChild = leftChild or 1
    let leftPriv = treePriv[leftChild]
    let rightPriv = treePriv[rightChild]
    treePriv[nodeIndex] = if leftPriv >= rightPriv: leftPriv else: rightPriv
    let leftAny = treeAny[leftChild]
    let rightAny = treeAny[rightChild]
    treeAny[nodeIndex] = if leftAny >= rightAny: leftAny else: rightAny
    dec nodeIndex

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var rowCount = 0
  var colCount = 0
  var groupCount = 0
  if not readNextInt(inputData, scanPos, rowCount):
    return
  if not readNextInt(inputData, scanPos, colCount):
    return
  if not readNextInt(inputData, scanPos, rowTables):
    return
  if not readNextInt(inputData, scanPos, colTables):
    return
  if not readNextInt(inputData, scanPos, groupCount):
    return
  segmentCount = rowCount + colCount
  buildTree()
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  var neededTables = 0
  for groupIndex in 0 ..< groupCount:
    if not readNextInt(inputData, scanPos, neededTables):
      break
    var targetSegment = findFirstSegment(treePriv, neededTables)
    var requirePrivate = true
    if targetSegment < 0:
      targetSegment = findFirstSegment(treeAny, neededTables)
      requirePrivate = false
    if targetSegment < 0:
      outputBuffer.add "no\n"
    else:
      let answerIndex = placeGroup(targetSegment, neededTables, requirePrivate)
      outputBuffer.add $answerIndex
      outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
