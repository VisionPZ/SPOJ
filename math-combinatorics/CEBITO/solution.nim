{.push checks: off.}
{.passC: "-O3".}
import math

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 20
  firstDigitCode = 48
  nameLength = 5
  alphaCount = 26
  maxNameCodes = 11881376
  neverCode = -2'i32
  noNode = -1'i32
  hugeCost = 1_000_000_000_000_000_000'i64
  hugeEstimate = 1e30
  invLn2 = 1.4426950408889634
  smallExactLimit = 7
  smallMaskCount = 1 shl smallExactLimit

var
  inputData: string
  scanPos: int
  witchCount: int
  edgeCount: int
  nameToNode: seq[int32]
  names: seq[char]
  weights: seq[int32]
  treeParent: seq[int32]
  adjHead: seq[int32]
  adjTo: seq[int32]
  adjNext: seq[int32]
  log2Table: seq[float64]

  removed: seq[bool]
  compParent: seq[int32]
  compNodes: seq[int32]
  subWeight: seq[int64]
  subSize: seq[int32]
  subMaxWeight: seq[int32]
  upMaxWeight: seq[int32]
  workStart: seq[int32]
  workParent: seq[int32]
  workBridge: seq[int32]
  elimOrder: seq[int32]
  subtreeCost: seq[int64]

  candHead: seq[int32]
  candNext: seq[int32]
  candBridge: seq[int32]
  candRoot: int32

  bestHead: seq[int32]
  bestNext: seq[int32]
  bestBridge: seq[int32]
  bestRoot: int32
  bestCost: int64

  smallAdj: array[smallExactLimit, int32]
  smallWeight: array[smallExactLimit, int64]
  smallDpCost: array[smallMaskCount, int64]
  smallDpRoot: array[smallMaskCount, int8]
  smallQueue: array[smallExactLimit, int8]
  smallIndex: seq[int8]

  outputBuffer: string

proc readAllInput() =
  inputData = newStringOfCap(readChunkBytes)
  var chunk: array[readChunkBytes, char]
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let oldLen = inputData.len
    inputData.setLen(oldLen + bytesRead)
    copyMem(addr inputData[oldLen], addr chunk[0], bytesRead)

proc isAsciiLetter(ch: char): bool {.inline.} =
  (ch >= 'A' and ch <= 'Z') or (ch >= 'a' and ch <= 'z')

proc nextInt(): int {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + (int(ch) - firstDigitCode)
    inc scanPos
  result = value

proc skipWord() {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and not isAsciiLetter(inputData[scanPos]):
    inc scanPos
  while scanPos < totalLen and isAsciiLetter(inputData[scanPos]):
    inc scanPos

proc readNameAndStore(nodeIdx: int): int32 {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and not isAsciiLetter(inputData[scanPos]):
    inc scanPos
  let nameStart = nodeIdx * nameLength
  var code = 0'i32
  for i in 0 ..< nameLength:
    let ch = inputData[scanPos]
    names[nameStart + i] = ch
    let digit = if i == 0: int32(ch) - int32('A') else: int32(ch) - int32('a')
    code = code * alphaCount + digit
    inc scanPos
  while scanPos < totalLen and isAsciiLetter(inputData[scanPos]):
    inc scanPos
  result = code

proc readNameCode(): int32 {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and not isAsciiLetter(inputData[scanPos]):
    inc scanPos
  var code = 0'i32
  for i in 0 ..< nameLength:
    let ch = inputData[scanPos]
    let digit = if i == 0: int32(ch) - int32('A') else: int32(ch) - int32('a')
    code = code * alphaCount + digit
    inc scanPos
  while scanPos < totalLen and isAsciiLetter(inputData[scanPos]):
    inc scanPos
  result = code

proc addUndirectedEdge(firstNode, secondNode: int32) {.inline.} =
  adjTo[edgeCount] = secondNode
  adjNext[edgeCount] = adjHead[firstNode]
  adjHead[firstNode] = int32(edgeCount)
  inc edgeCount
  adjTo[edgeCount] = firstNode
  adjNext[edgeCount] = adjHead[secondNode]
  adjHead[secondNode] = int32(edgeCount)
  inc edgeCount

proc solveSmallMask(mask: int32): int64 =
  let cached = smallDpCost[mask]
  if cached >= 0:
    return cached
  if (mask and (mask - 1)) == 0:
    var bitIdx = 0
    while (mask and (1'i32 shl bitIdx)) == 0:
      inc bitIdx
    smallDpCost[mask] = smallWeight[bitIdx]
    smallDpRoot[mask] = int8(bitIdx)
    return smallWeight[bitIdx]
  var bestLocal = hugeCost
  var bestChoice = 0'i8
  var pickBits = mask
  while pickBits != 0:
    let lowBit = pickBits and (-pickBits)
    pickBits = pickBits xor lowBit
    var rootBit = 0
    var probe = lowBit
    while probe > 1:
      probe = probe shr 1
      inc rootBit
    var remain = mask xor lowBit
    var maxChildCost = 0'i64
    while remain != 0:
      let seedBit = remain and (-remain)
      var seedIdx = 0
      probe = seedBit
      while probe > 1:
        probe = probe shr 1
        inc seedIdx
      var compMask = seedBit
      remain = remain xor seedBit
      var queueHead = 0
      var queueTail = 1
      smallQueue[0] = int8(seedIdx)
      while queueHead < queueTail:
        let curBit = int(smallQueue[queueHead])
        inc queueHead
        var nextBits = smallAdj[curBit] and remain
        while nextBits != 0:
          let nbBit = nextBits and (-nextBits)
          nextBits = nextBits xor nbBit
          remain = remain xor nbBit
          compMask = compMask or nbBit
          var nbIdx = 0
          probe = nbBit
          while probe > 1:
            probe = probe shr 1
            inc nbIdx
          smallQueue[queueTail] = int8(nbIdx)
          inc queueTail
      let childCost = solveSmallMask(compMask)
      if childCost > maxChildCost:
        maxChildCost = childCost
        if smallWeight[rootBit] + maxChildCost >= bestLocal:
          break
    let candidate = smallWeight[rootBit] + maxChildCost
    if candidate < bestLocal:
      bestLocal = candidate
      bestChoice = int8(rootBit)
  smallDpCost[mask] = bestLocal
  smallDpRoot[mask] = bestChoice
  result = bestLocal

proc pickExactSmallRoot(compLen: int): int32 =
  for i in 0 ..< compLen:
    let node = compNodes[i]
    smallIndex[node] = int8(i)
    smallWeight[i] = int64(weights[node])
    smallAdj[i] = 0'i32
  for i in 0 ..< compLen:
    let node = compNodes[i]
    var edgeIdx = adjHead[node]
    while edgeIdx != noNode:
      let neighbor = adjTo[edgeIdx]
      if not removed[neighbor]:
        let neighborLocal = int(smallIndex[neighbor])
        smallAdj[i] = smallAdj[i] or (1'i32 shl neighborLocal)
      edgeIdx = adjNext[edgeIdx]
  let fullMask = (1'i32 shl compLen) - 1'i32
  for mask in 1 .. int(fullMask):
    smallDpCost[mask] = -1'i64
  discard solveSmallMask(fullMask)
  result = compNodes[int(smallDpRoot[fullMask])]

proc pickWeightedCentroid(compLen: int, totalWeight: int64): int32 =
  var bestNode = compNodes[0]
  var bestMaxWeight = totalWeight + 1
  var bestSelfWeight = hugeCost
  for i in 0 ..< compLen:
    let node = compNodes[i]
    var maxWeight = totalWeight - subWeight[node]
    var edgeIdx = adjHead[node]
    while edgeIdx != noNode:
      let neighbor = adjTo[edgeIdx]
      if not removed[neighbor] and neighbor != compParent[node]:
        if subWeight[neighbor] > maxWeight:
          maxWeight = subWeight[neighbor]
      edgeIdx = adjNext[edgeIdx]
    let selfWeight = int64(weights[node])
    if maxWeight < bestMaxWeight or (maxWeight == bestMaxWeight and selfWeight < bestSelfWeight):
      bestMaxWeight = maxWeight
      bestSelfWeight = selfWeight
      bestNode = node
  result = bestNode

proc pickSizeCentroid(compLen: int): int32 =
  var bestNode = compNodes[0]
  var bestMaxSize = int32(compLen + 1)
  var bestSelfWeight = hugeCost
  for i in 0 ..< compLen:
    let node = compNodes[i]
    var maxSize = int32(compLen) - subSize[node]
    var edgeIdx = adjHead[node]
    while edgeIdx != noNode:
      let neighbor = adjTo[edgeIdx]
      if not removed[neighbor] and neighbor != compParent[node]:
        if subSize[neighbor] > maxSize:
          maxSize = subSize[neighbor]
      edgeIdx = adjNext[edgeIdx]
    let selfWeight = int64(weights[node])
    if maxSize < bestMaxSize or (maxSize == bestMaxSize and selfWeight < bestSelfWeight):
      bestMaxSize = maxSize
      bestSelfWeight = selfWeight
      bestNode = node
  result = bestNode

proc computeUpMaxWeights(compLen: int) =
  let rootNode = compNodes[0]
  upMaxWeight[rootNode] = 0'i32
  for i in 0 ..< compLen:
    let node = compNodes[i]
    let parentMax = upMaxWeight[node]
    let selfWeight = weights[node]
    var firstMax = selfWeight
    var secondMax = parentMax
    if parentMax > selfWeight:
      firstMax = parentMax
      secondMax = selfWeight
    var edgeIdx = adjHead[node]
    while edgeIdx != noNode:
      let neighbor = adjTo[edgeIdx]
      if not removed[neighbor] and neighbor != compParent[node]:
        let childMax = subMaxWeight[neighbor]
        if childMax >= firstMax:
          secondMax = firstMax
          firstMax = childMax
        elif childMax > secondMax:
          secondMax = childMax
      edgeIdx = adjNext[edgeIdx]
    edgeIdx = adjHead[node]
    while edgeIdx != noNode:
      let neighbor = adjTo[edgeIdx]
      if not removed[neighbor] and neighbor != compParent[node]:
        if subMaxWeight[neighbor] == firstMax:
          upMaxWeight[neighbor] = secondMax
        else:
          upMaxWeight[neighbor] = firstMax
      edgeIdx = adjNext[edgeIdx]

proc estimateCost(compWeight: int64, compMaxWeight: int32, compSize: int32): float64 {.inline.} =
  if compSize <= 1:
    return float64(compWeight)
  let averageWeight = float64(compWeight) / float64(compSize)
  let logEstimate = averageWeight * log2Table[int(compSize) + 1]
  let maxEstimate = float64(compMaxWeight)
  if maxEstimate > logEstimate:
    result = maxEstimate
  else:
    result = logEstimate

proc pickSeparator(compLen: int, totalWeight: int64, strategy: int): int32 =
  if compLen == 3:
    for i in 0 ..< 3:
      let node = compNodes[i]
      var deg = 0
      var edgeIdx = adjHead[node]
      while edgeIdx != noNode:
        if not removed[adjTo[edgeIdx]]:
          inc deg
        edgeIdx = adjNext[edgeIdx]
      if deg >= 2:
        return node
  if compLen <= smallExactLimit:
    return pickExactSmallRoot(compLen)
  if strategy == 5:
    return pickSizeCentroid(compLen)
  if strategy == 1 or strategy == 2:
    computeUpMaxWeights(compLen)
  var bestNode = compNodes[0]
  var found = false
  if strategy == 0:
    var bestCostVal = hugeCost
    var bestMaxWeight = totalWeight + 1
    let weightCap = (totalWeight * 9) div 10
    for i in 0 ..< compLen:
      let node = compNodes[i]
      var maxWeight = totalWeight - subWeight[node]
      var deg = 0
      var edgeIdx = adjHead[node]
      while edgeIdx != noNode:
        let neighbor = adjTo[edgeIdx]
        if not removed[neighbor]:
          inc deg
          if neighbor != compParent[node] and subWeight[neighbor] > maxWeight:
            maxWeight = subWeight[neighbor]
        edgeIdx = adjNext[edgeIdx]
      if deg == 1 or (compLen > 64 and maxWeight > weightCap):
        continue
      let candidateCost = int64(weights[node]) + maxWeight
      if candidateCost < bestCostVal or (candidateCost == bestCostVal and maxWeight < bestMaxWeight):
        bestCostVal = candidateCost
        bestMaxWeight = maxWeight
        bestNode = node
        found = true
    if not found:
      return pickWeightedCentroid(compLen, totalWeight)
    return bestNode
  if strategy == 1:
    var bestVal = hugeEstimate
    let weightCap = (totalWeight * 3) div 4
    for i in 0 ..< compLen:
      let node = compNodes[i]
      var maxEst = 0.0
      var maxWeight = 0'i64
      var deg = 0
      var edgeIdx = adjHead[node]
      while edgeIdx != noNode:
        let neighbor = adjTo[edgeIdx]
        if not removed[neighbor]:
          inc deg
          var partWeight: int64
          var partMax: int32
          var partSize: int32
          if neighbor != compParent[node]:
            partWeight = subWeight[neighbor]
            partMax = subMaxWeight[neighbor]
            partSize = subSize[neighbor]
          else:
            partWeight = totalWeight - subWeight[node]
            partMax = upMaxWeight[node]
            partSize = int32(compLen) - subSize[node]
          if partWeight > maxWeight:
            maxWeight = partWeight
          let est = estimateCost(partWeight, partMax, partSize)
          if est > maxEst:
            maxEst = est
        edgeIdx = adjNext[edgeIdx]
      if deg == 1 or (compLen > 32 and maxWeight > weightCap):
        continue
      let candidateVal = float64(weights[node]) + maxEst
      if candidateVal < bestVal:
        bestVal = candidateVal
        bestNode = node
        found = true
    if not found:
      return pickWeightedCentroid(compLen, totalWeight)
    return bestNode
  if strategy == 2:
    var bestVal = hugeEstimate
    let sizeCap = int32((compLen * 3) div 4)
    for i in 0 ..< compLen:
      let node = compNodes[i]
      var maxEst = 0.0
      var maxSize = 0'i32
      var deg = 0
      var edgeIdx = adjHead[node]
      while edgeIdx != noNode:
        let neighbor = adjTo[edgeIdx]
        if not removed[neighbor]:
          inc deg
          var partWeight: int64
          var partMax: int32
          var partSize: int32
          if neighbor != compParent[node]:
            partWeight = subWeight[neighbor]
            partMax = subMaxWeight[neighbor]
            partSize = subSize[neighbor]
          else:
            partWeight = totalWeight - subWeight[node]
            partMax = upMaxWeight[node]
            partSize = int32(compLen) - subSize[node]
          if partSize > maxSize:
            maxSize = partSize
          let est = estimateCost(partWeight, partMax, partSize)
          if est > maxEst:
            maxEst = est
        edgeIdx = adjNext[edgeIdx]
      if deg == 1 or (compLen > 32 and maxSize > sizeCap):
        continue
      let candidateVal = float64(weights[node]) + maxEst
      if candidateVal < bestVal:
        bestVal = candidateVal
        bestNode = node
        found = true
    if not found:
      return pickSizeCentroid(compLen)
    return bestNode
  if strategy == 3:
    var bestSelfWeight = hugeCost
    var bestMaxSize = int32(compLen + 1)
    let sizeCap = int32((compLen * 3) div 4)
    for i in 0 ..< compLen:
      let node = compNodes[i]
      var maxSize = int32(compLen) - subSize[node]
      var deg = 0
      var edgeIdx = adjHead[node]
      while edgeIdx != noNode:
        let neighbor = adjTo[edgeIdx]
        if not removed[neighbor]:
          inc deg
          if neighbor != compParent[node] and subSize[neighbor] > maxSize:
            maxSize = subSize[neighbor]
        edgeIdx = adjNext[edgeIdx]
      if deg == 1 or (compLen > 32 and maxSize > sizeCap):
        continue
      let selfWeight = int64(weights[node])
      if selfWeight < bestSelfWeight or (selfWeight == bestSelfWeight and maxSize < bestMaxSize):
        bestSelfWeight = selfWeight
        bestMaxSize = maxSize
        bestNode = node
        found = true
    if not found:
      return pickSizeCentroid(compLen)
    return bestNode
  if strategy == 6:
    var bestVal = hugeEstimate
    let averageAll = float64(totalWeight) / float64(compLen)
    let sizeCap = int32((compLen * 9) div 10)
    for i in 0 ..< compLen:
      let node = compNodes[i]
      var maxSize = int32(compLen) - subSize[node]
      var deg = 0
      var edgeIdx = adjHead[node]
      while edgeIdx != noNode:
        let neighbor = adjTo[edgeIdx]
        if not removed[neighbor]:
          inc deg
          if neighbor != compParent[node] and subSize[neighbor] > maxSize:
            maxSize = subSize[neighbor]
        edgeIdx = adjNext[edgeIdx]
      if deg == 1 or (compLen > 32 and maxSize > sizeCap):
        continue
      let candidateVal = float64(weights[node]) + 1.5 * averageAll * log2Table[int(maxSize) + 1]
      if candidateVal < bestVal:
        bestVal = candidateVal
        bestNode = node
        found = true
    if not found:
      return pickSizeCentroid(compLen)
    return bestNode
  if strategy == 7:
    var bestVal = hugeEstimate
    let weightCap = (totalWeight * 9) div 10
    for i in 0 ..< compLen:
      let node = compNodes[i]
      var maxWeight = totalWeight - subWeight[node]
      var maxSize = int32(compLen) - subSize[node]
      var deg = 0
      var edgeIdx = adjHead[node]
      while edgeIdx != noNode:
        let neighbor = adjTo[edgeIdx]
        if not removed[neighbor]:
          inc deg
          if neighbor != compParent[node]:
            if subWeight[neighbor] > maxWeight:
              maxWeight = subWeight[neighbor]
            if subSize[neighbor] > maxSize:
              maxSize = subSize[neighbor]
        edgeIdx = adjNext[edgeIdx]
      if deg == 1 or (compLen > 32 and maxWeight > weightCap):
        continue
      let est = (float64(maxWeight) / float64(maxSize)) * log2Table[int(maxSize) + 1]
      let candidateVal = float64(weights[node]) + est
      if candidateVal < bestVal:
        bestVal = candidateVal
        bestNode = node
        found = true
    if not found:
      return pickWeightedCentroid(compLen, totalWeight)
    return bestNode
  var bestSelfWeight = hugeCost
  var bestMaxWeight = totalWeight + 1
  let weightCap = (totalWeight * 3) div 4
  for i in 0 ..< compLen:
    let node = compNodes[i]
    var maxWeight = totalWeight - subWeight[node]
    var deg = 0
    var edgeIdx = adjHead[node]
    while edgeIdx != noNode:
      let neighbor = adjTo[edgeIdx]
      if not removed[neighbor]:
        inc deg
        if neighbor != compParent[node] and subWeight[neighbor] > maxWeight:
          maxWeight = subWeight[neighbor]
      edgeIdx = adjNext[edgeIdx]
    if deg == 1 or (compLen > 32 and maxWeight > weightCap):
      continue
    let selfWeight = int64(weights[node])
    if selfWeight < bestSelfWeight or (selfWeight == bestSelfWeight and maxWeight < bestMaxWeight):
      bestSelfWeight = selfWeight
      bestMaxWeight = maxWeight
      bestNode = node
      found = true
  if not found:
    return pickWeightedCentroid(compLen, totalWeight)
  result = bestNode

proc buildStrategy(strategy: int): int64 =
  for i in 0 ..< witchCount:
    removed[i] = false
    candHead[i] = noNode
    candNext[i] = noNode
    candBridge[i] = noNode
  var stackTop = 0
  workStart[stackTop] = 0'i32
  workParent[stackTop] = noNode
  workBridge[stackTop] = noNode
  inc stackTop
  var orderLen = 0
  candRoot = noNode
  while stackTop > 0:
    dec stackTop
    let startNode = workStart[stackTop]
    let elimParent = workParent[stackTop]
    let bridgeNode = workBridge[stackTop]
    var compLen = 0
    compNodes[compLen] = startNode
    compParent[startNode] = noNode
    inc compLen
    var readIdx = 0
    while readIdx < compLen:
      let node = compNodes[readIdx]
      inc readIdx
      var edgeIdx = adjHead[node]
      while edgeIdx != noNode:
        let neighbor = adjTo[edgeIdx]
        if not removed[neighbor] and neighbor != compParent[node]:
          compParent[neighbor] = node
          compNodes[compLen] = neighbor
          inc compLen
        edgeIdx = adjNext[edgeIdx]
    if compLen == 1:
      let onlyNode = compNodes[0]
      removed[onlyNode] = true
      elimOrder[orderLen] = onlyNode
      inc orderLen
      if elimParent == noNode:
        candRoot = onlyNode
      else:
        candBridge[onlyNode] = bridgeNode
        candNext[onlyNode] = candHead[elimParent]
        candHead[elimParent] = onlyNode
      continue
    if compLen == 2:
      let firstNode = compNodes[0]
      let secondNode = compNodes[1]
      removed[firstNode] = true
      removed[secondNode] = true
      elimOrder[orderLen] = firstNode
      inc orderLen
      elimOrder[orderLen] = secondNode
      inc orderLen
      if elimParent == noNode:
        candRoot = firstNode
      else:
        candBridge[firstNode] = bridgeNode
        candNext[firstNode] = candHead[elimParent]
        candHead[elimParent] = firstNode
      candBridge[secondNode] = secondNode
      candNext[secondNode] = candHead[firstNode]
      candHead[firstNode] = secondNode
      continue
    let needSubMax = (strategy == 1 or strategy == 2)
    for i in countdown(compLen - 1, 0):
      let node = compNodes[i]
      var sumW = int64(weights[node])
      var sumS = 1'i32
      var maxW = weights[node]
      var edgeIdx = adjHead[node]
      while edgeIdx != noNode:
        let neighbor = adjTo[edgeIdx]
        if not removed[neighbor] and neighbor != compParent[node]:
          sumW += subWeight[neighbor]
          sumS += subSize[neighbor]
          if needSubMax and subMaxWeight[neighbor] > maxW:
            maxW = subMaxWeight[neighbor]
        edgeIdx = adjNext[edgeIdx]
      subWeight[node] = sumW
      subSize[node] = sumS
      if needSubMax:
        subMaxWeight[node] = maxW
    let chosen = pickSeparator(compLen, subWeight[startNode], strategy)
    removed[chosen] = true
    elimOrder[orderLen] = chosen
    inc orderLen
    if elimParent == noNode:
      candRoot = chosen
    else:
      candBridge[chosen] = bridgeNode
      candNext[chosen] = candHead[elimParent]
      candHead[elimParent] = chosen
    var edgeIdx = adjHead[chosen]
    while edgeIdx != noNode:
      let neighbor = adjTo[edgeIdx]
      if not removed[neighbor]:
        workStart[stackTop] = neighbor
        workParent[stackTop] = chosen
        workBridge[stackTop] = neighbor
        inc stackTop
      edgeIdx = adjNext[edgeIdx]
  for i in countdown(orderLen - 1, 0):
    let node = elimOrder[i]
    var maxChild = 0'i64
    var childNode = candHead[node]
    while childNode != noNode:
      if subtreeCost[childNode] > maxChild:
        maxChild = subtreeCost[childNode]
      childNode = candNext[childNode]
    subtreeCost[node] = int64(weights[node]) + maxChild
  result = subtreeCost[candRoot]

proc flushIfFull(force: bool) {.inline.} =
  if force or outputBuffer.len >= flushBlockBytes:
    if outputBuffer.len > 0:
      stdout.write outputBuffer
      outputBuffer.setLen 0

proc appendName(nodeIdx: int32) {.inline.} =
  let nameStart = int(nodeIdx) * nameLength
  for i in 0 ..< nameLength:
    outputBuffer.add names[nameStart + i]

proc emitStrategy() =
  outputBuffer = newStringOfCap(flushBlockBytes + 64)
  var stackTop = 0
  workStart[stackTop] = bestRoot
  workParent[stackTop] = noNode
  inc stackTop
  var firstToken = true
  while stackTop > 0:
    dec stackTop
    let node = workStart[stackTop]
    let answerCode = workParent[stackTop]
    if answerCode == neverCode:
      outputBuffer.add ' '
      outputBuffer.add "NEVER"
    elif answerCode >= 0:
      outputBuffer.add ' '
      appendName(answerCode)
    if not firstToken:
      outputBuffer.add ' '
    firstToken = false
    appendName(node)
    flushIfFull(false)
    let motherNode = treeParent[node]
    var childNode = bestHead[node]
    while childNode != noNode:
      let bridgeNode = bestBridge[childNode]
      let childAnswer = if bridgeNode == motherNode: neverCode else: bridgeNode
      workStart[stackTop] = childNode
      workParent[stackTop] = childAnswer
      inc stackTop
      childNode = bestNext[childNode]
  outputBuffer.add '\n'
  flushIfFull(true)

readAllInput()
witchCount = nextInt()
if witchCount <= 0:
  quit(0)

nameToNode = newSeq[int32](maxNameCodes)
names = newSeq[char](witchCount * nameLength)
weights = newSeq[int32](witchCount)
treeParent = newSeq[int32](witchCount)
adjHead = newSeq[int32](witchCount)
for i in 0 ..< witchCount:
  adjHead[i] = noNode
let directedCap = if witchCount > 1: (witchCount - 1) * 2 else: 1
adjTo = newSeq[int32](directedCap)
adjNext = newSeq[int32](directedCap)
edgeCount = 0

let rootCode = readNameAndStore(0)
nameToNode[rootCode] = 1'i32
treeParent[0] = noNode
skipWord()
weights[0] = int32(nextInt())
skipWord()

for i in 1 ..< witchCount:
  let childCode = readNameAndStore(i)
  nameToNode[childCode] = int32(i + 1)
  skipWord()
  skipWord()
  skipWord()
  skipWord()
  let motherCode = readNameCode()
  let motherNode = nameToNode[motherCode] - 1'i32
  treeParent[i] = motherNode
  addUndirectedEdge(int32(i), motherNode)
  skipWord()
  skipWord()
  weights[i] = int32(nextInt())
  skipWord()

if witchCount == 1:
  outputBuffer = newStringOfCap(16)
  appendName(0'i32)
  outputBuffer.add '\n'
  flushIfFull(true)
  quit(0)

log2Table = newSeq[float64](witchCount + 3)
for i in 2 .. witchCount + 2:
  log2Table[i] = ln(float64(i)) * invLn2

removed = newSeq[bool](witchCount)
compParent = newSeq[int32](witchCount)
compNodes = newSeq[int32](witchCount)
subWeight = newSeq[int64](witchCount)
subSize = newSeq[int32](witchCount)
subMaxWeight = newSeq[int32](witchCount)
upMaxWeight = newSeq[int32](witchCount)
workStart = newSeq[int32](witchCount + 4)
workParent = newSeq[int32](witchCount + 4)
workBridge = newSeq[int32](witchCount + 4)
elimOrder = newSeq[int32](witchCount)
subtreeCost = newSeq[int64](witchCount)
smallIndex = newSeq[int8](witchCount)

candHead = newSeq[int32](witchCount)
candNext = newSeq[int32](witchCount)
candBridge = newSeq[int32](witchCount)
bestHead = newSeq[int32](witchCount)
bestNext = newSeq[int32](witchCount)
bestBridge = newSeq[int32](witchCount)
bestCost = hugeCost
bestRoot = noNode

let strategyLimit = if witchCount > 250000: 4 else: 8
for strategy in 0 ..< strategyLimit:
  let cost = buildStrategy(strategy)
  if cost < bestCost:
    bestCost = cost
    bestRoot = candRoot
    swap(bestHead, candHead)
    swap(bestNext, candNext)
    swap(bestBridge, candBridge)

emitStrategy()
{.pop.}
