{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  idBits = 18
  idMask = (1'i64 shl idBits) - 1'i64

proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let inputLen = inputData.len
  while scanPos < inputLen:
    let ch = inputData[scanPos]
    if (ch >= '0' and ch <= '9') or ch == '-' or ch == '+':
      break
    inc scanPos
  var isNegative = false
  if scanPos < inputLen:
    if inputData[scanPos] == '-':
      isNegative = true
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var value = 0'i64
  while scanPos < inputLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10'i64 + int64(int(ch) - firstDigitValue)
    inc scanPos
  if isNegative:
    result = -value
  else:
    result = value

proc siftDown(costHeap: var seq[int64], startIdx: int, heapSize: int) =
  var parentIdx = startIdx
  let movingEntry = costHeap[parentIdx]
  while true:
    var childIdx = (parentIdx shl 1) + 1
    if childIdx >= heapSize:
      break
    let rightChildIdx = childIdx + 1
    if rightChildIdx < heapSize and costHeap[rightChildIdx] < costHeap[childIdx]:
      childIdx = rightChildIdx
    if costHeap[childIdx] >= movingEntry:
      break
    costHeap[parentIdx] = costHeap[childIdx]
    parentIdx = childIdx
  costHeap[parentIdx] = movingEntry

proc siftUp(costHeap: var seq[int64], startIdx: int) =
  var childIdx = startIdx
  let movingEntry = costHeap[childIdx]
  while childIdx > 0:
    let parentIdx = (childIdx - 1) shr 1
    if costHeap[parentIdx] <= movingEntry:
      break
    costHeap[childIdx] = costHeap[parentIdx]
    childIdx = parentIdx
  costHeap[childIdx] = movingEntry

proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len >= flushBlockBytes or (forceFlush and outputBuffer.len > 0):
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let itemCount = int(nextInt64(inputData, scanPos))
  let flipLimit = int(nextInt64(inputData, scanPos))

  var totalSum = 0'i64
  var totalPositive = 0'i64
  var blockCost = newSeq[int64](0)
  var lastSign = 0
  var currentSum = 0'i64

  for i in 0 ..< itemCount:
    let flippedValue = -nextInt64(inputData, scanPos)
    totalSum -= flippedValue
    if flippedValue == 0'i64:
      continue
    let currentSign = if flippedValue > 0'i64: 1 else: -1
    if lastSign == 0:
      if currentSign < 0:
        continue
      lastSign = 1
      currentSum = flippedValue
    elif currentSign == lastSign:
      currentSum += flippedValue
    else:
      if lastSign > 0:
        totalPositive += currentSum
        blockCost.add(currentSum)
      else:
        blockCost.add(-currentSum)
      lastSign = currentSign
      currentSum = flippedValue

  if lastSign > 0:
    totalPositive += currentSum
    blockCost.add(currentSum)

  let blockCount = blockCost.len
  let positiveCount = (blockCount + 1) div 2
  var answer = totalSum

  if flipLimit > 0 and blockCount > 0:
    if flipLimit >= positiveCount:
      answer = totalSum + 2'i64 * totalPositive
    else:
      var prevNode = newSeq[int](blockCount)
      var nextNode = newSeq[int](blockCount)
      var isAlive = newSeq[bool](blockCount)
      var costHeap = newSeq[int64](blockCount)
      for i in 0 ..< blockCount:
        prevNode[i] = i - 1
        nextNode[i] = i + 1
        isAlive[i] = true
        costHeap[i] = (blockCost[i] shl idBits) or int64(i)
      nextNode[blockCount - 1] = -1

      var heapSize = blockCount
      for i in countdown((heapSize div 2) - 1, 0):
        siftDown(costHeap, i, heapSize)

      var remainingMerges = positiveCount - flipLimit
      var totalLoss = 0'i64
      while remainingMerges > 0:
        let topEntry = costHeap[0]
        dec heapSize
        if heapSize > 0:
          costHeap[0] = costHeap[heapSize]
          siftDown(costHeap, 0, heapSize)
        let nodeIdx = int(topEntry and idMask)
        if not isAlive[nodeIdx]:
          continue
        let entryCost = topEntry shr idBits
        totalLoss += entryCost
        dec remainingMerges
        let leftIdx = prevNode[nodeIdx]
        let rightIdx = nextNode[nodeIdx]
        if leftIdx == -1:
          isAlive[nodeIdx] = false
          if rightIdx != -1:
            isAlive[rightIdx] = false
            let afterRight = nextNode[rightIdx]
            if afterRight != -1:
              prevNode[afterRight] = -1
        elif rightIdx == -1:
          isAlive[nodeIdx] = false
          isAlive[leftIdx] = false
          let beforeLeft = prevNode[leftIdx]
          if beforeLeft != -1:
            nextNode[beforeLeft] = -1
        else:
          isAlive[leftIdx] = false
          isAlive[rightIdx] = false
          let beforeLeft = prevNode[leftIdx]
          let afterRight = nextNode[rightIdx]
          prevNode[nodeIdx] = beforeLeft
          nextNode[nodeIdx] = afterRight
          if beforeLeft != -1:
            nextNode[beforeLeft] = nodeIdx
          if afterRight != -1:
            prevNode[afterRight] = nodeIdx
          let mergedCost = blockCost[leftIdx] + blockCost[rightIdx] - entryCost
          blockCost[nodeIdx] = mergedCost
          costHeap[heapSize] = (mergedCost shl idBits) or int64(nodeIdx)
          siftUp(costHeap, heapSize)
          inc heapSize
      answer = totalSum + 2'i64 * (totalPositive - totalLoss)

  var outputBuffer = newString(0)
  outputBuffer.add($answer)
  outputBuffer.add('\n')
  flushBuffer(outputBuffer, true)

solve()
