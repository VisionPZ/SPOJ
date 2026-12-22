{.push checks: off.}
{.passC: "-O3".}

const
  MaxProblems = 1_000_000
  MaxHeapCap = MaxProblems + 5
  IdBits = 20
  IdMask = (1 shl IdBits) - 1
  IdMask64 = int64(IdMask)
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FlushMargin = 32
  FirstDigitCode = 48
  MakeNoiseLine = "Make noise\n"

var
  problemCount: int32
  minuteCount: int32
  remainingCount: int32
  zeroMaxPtr: int32
  maxHeapLen: int
  minHeapLen: int
  counts: array[MaxProblems + 2, int32]
  solved: array[MaxProblems + 2, bool]
  maxHeap: array[MaxHeapCap, int64]
  minHeap: array[MaxHeapCap, int64]
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int
  digitBuf: array[16, char]

proc packEntry(countVal: int32; problemId: int32): int64 {.inline.} =
  (int64(countVal) shl IdBits) or int64(IdMask - int(problemId))

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc nextByte(curByte: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  curByte = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt32(parsed: var int32): bool =
  var curByte = '\0'
  while true:
    if not nextByte(curByte):
      return false
    if curByte > ' ':
      break
  var acc = 0'i32
  while curByte >= '0' and curByte <= '9':
    acc = acc * 10'i32 + int32(ord(curByte) - FirstDigitCode)
    if not nextByte(curByte):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendInt(value: int32) {.inline.} =
  var remainingVal = value
  var digitCount = 0
  while true:
    digitBuf[digitCount] = char(FirstDigitCode + int(remainingVal mod 10'i32))
    inc digitCount
    remainingVal = remainingVal div 10'i32
    if remainingVal == 0'i32:
      break
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = digitBuf[digitCount]
    inc outputPos

proc appendMakeNoise() {.inline.} =
  if outputPos > OutputBufSize - FlushMargin:
    flushOutput()
  for charIdx in 0 ..< MakeNoiseLine.len:
    outputBuf[outputPos] = MakeNoiseLine[charIdx]
    inc outputPos

proc appendPairLine(easiestId: int32; hardestId: int32) {.inline.} =
  if outputPos > OutputBufSize - FlushMargin:
    flushOutput()
  appendInt(easiestId)
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt(hardestId)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc pushMax(entry: int64) =
  var idx = maxHeapLen
  inc maxHeapLen
  while idx > 0:
    let parentIdx = (idx - 1) shr 1
    let parentVal = maxHeap[parentIdx]
    if parentVal >= entry:
      break
    maxHeap[idx] = parentVal
    idx = parentIdx
  maxHeap[idx] = entry

proc popMax() =
  dec maxHeapLen
  if maxHeapLen == 0:
    return
  let lastVal = maxHeap[maxHeapLen]
  var idx = 0
  while true:
    let leftIdx = (idx shl 1) + 1
    if leftIdx >= maxHeapLen:
      break
    var bestIdx = leftIdx
    let rightIdx = leftIdx + 1
    if rightIdx < maxHeapLen and maxHeap[rightIdx] > maxHeap[leftIdx]:
      bestIdx = rightIdx
    let bestVal = maxHeap[bestIdx]
    if lastVal >= bestVal:
      break
    maxHeap[idx] = bestVal
    idx = bestIdx
  maxHeap[idx] = lastVal

proc popMin() =
  dec minHeapLen
  if minHeapLen == 0:
    return
  let lastVal = minHeap[minHeapLen]
  var idx = 0
  while true:
    let leftIdx = (idx shl 1) + 1
    if leftIdx >= minHeapLen:
      break
    var bestIdx = leftIdx
    let rightIdx = leftIdx + 1
    if rightIdx < minHeapLen and minHeap[rightIdx] < minHeap[leftIdx]:
      bestIdx = rightIdx
    let bestVal = minHeap[bestIdx]
    if lastVal <= bestVal:
      break
    minHeap[idx] = bestVal
    idx = bestIdx
  minHeap[idx] = lastVal

proc replaceMinTop(entry: int64) =
  var idx = 0
  while true:
    let leftIdx = (idx shl 1) + 1
    if leftIdx >= minHeapLen:
      break
    var bestIdx = leftIdx
    let rightIdx = leftIdx + 1
    if rightIdx < minHeapLen and minHeap[rightIdx] < minHeap[leftIdx]:
      bestIdx = rightIdx
    let bestVal = minHeap[bestIdx]
    if entry <= bestVal:
      break
    minHeap[idx] = bestVal
    idx = bestIdx
  minHeap[idx] = entry

proc findEasiest(): int32 {.inline.} =
  while maxHeapLen > 0:
    let topEntry = maxHeap[0]
    let topCount = int32(topEntry shr IdBits)
    let topId = int32(IdMask - int(topEntry and IdMask64))
    if solved[topId] or counts[topId] != topCount:
      popMax()
    else:
      return topId
  while zeroMaxPtr <= problemCount and (solved[zeroMaxPtr] or counts[zeroMaxPtr] > 0'i32):
    inc zeroMaxPtr
  return zeroMaxPtr

proc findHardest(): int32 {.inline.} =
  while true:
    let topEntry = minHeap[0]
    let topCount = int32(topEntry shr IdBits)
    let topId = int32(IdMask - int(topEntry and IdMask64))
    if solved[topId]:
      popMin()
    elif counts[topId] != topCount:
      replaceMinTop(packEntry(counts[topId], topId))
    else:
      return topId

proc main() =
  if not readNextInt32(problemCount):
    return
  if not readNextInt32(minuteCount):
    return
  remainingCount = problemCount
  zeroMaxPtr = 1'i32
  minHeapLen = int(problemCount)
  for heapIdx in 0 ..< minHeapLen:
    minHeap[heapIdx] = int64(IdMask - (int(problemCount) - heapIdx))
  var eventType = 0'i32
  var problemId = 0'i32
  for stepIdx in 0'i32 ..< minuteCount:
    if not readNextInt32(eventType):
      break
    if not readNextInt32(problemId):
      break
    if eventType == 1'i32:
      if not solved[problemId]:
        solved[problemId] = true
        dec remainingCount
    else:
      if not solved[problemId]:
        let nextCount = counts[problemId] + 1'i32
        counts[problemId] = nextCount
        pushMax(packEntry(nextCount, problemId))
    if remainingCount == 0'i32:
      appendMakeNoise()
    else:
      let easiestId = findEasiest()
      let hardestId = findHardest()
      appendPairLine(easiestId, hardestId)
  flushOutput()

main()
