{.push checks: off.}
{.passC: "-O3".}

const
  MaxMosques = 100
  MaxNodes = 2 * MaxMosques + 2
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FlushMargin = 32
  InfCost = 1'i64 shl 58
  ZeroAscii = ord('0')

var
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int

  coordX: array[MaxMosques, int64]
  endTime: array[MaxMosques, int64]
  reward: array[MaxMosques, int64]
  diffKey: array[MaxMosques, int64]
  sumKey: array[MaxMosques, int64]

  potential: array[MaxNodes, int64]
  distCost: array[MaxNodes, int64]
  firstParent: array[MaxNodes, int]
  visited: array[MaxNodes, bool]

  onFirstPath: array[MaxMosques, bool]
  prevOnFirst: array[MaxMosques, int]
  nextOnFirst: array[MaxMosques, int]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc readNextInt(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break

  var sign = 1'i64
  if ch == '-':
    sign = -1'i64
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
  elif ch == '+':
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos

  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - ZeroAscii)
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos

  parsed = sign * acc
  result = true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int64) =
  if outputPos + FlushMargin >= OutputBufSize:
    flushOutput()

  var cur = value
  if cur == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return

  if cur < 0'i64:
    outputBuf[outputPos] = '-'
    inc outputPos
    cur = -cur

  var digits: array[24, char]
  var digitCount = 0
  while cur > 0'i64:
    let quotient = cur div 10'i64
    let digit = int(cur - quotient * 10'i64)
    digits[digitCount] = char(ZeroAscii + digit)
    inc digitCount
    cur = quotient

  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = digits[digitCount]
    inc outputPos

  outputBuf[outputPos] = '\n'
  inc outputPos

proc sortMosques(count: int) =
  for idx in 1 ..< count:
    let keyX = coordX[idx]
    let keyT = endTime[idx]
    let keyM = reward[idx]
    var pos = idx - 1
    while pos >= 0 and (endTime[pos] > keyT or (endTime[pos] == keyT and coordX[pos] > keyX)):
      coordX[pos + 1] = coordX[pos]
      endTime[pos + 1] = endTime[pos]
      reward[pos + 1] = reward[pos]
      dec pos
    coordX[pos + 1] = keyX
    endTime[pos + 1] = keyT
    reward[pos + 1] = keyM

proc canReach(srcIdx, dstIdx: int): bool {.inline.} =
  result = diffKey[srcIdx] <= diffKey[dstIdx] and sumKey[srcIdx] <= sumKey[dstIdx]

proc solveCase(count: int): int64 =
  if count == 0:
    return 0'i64
  if count == 1:
    return reward[0]

  sortMosques(count)
  for idx in 0 ..< count:
    diffKey[idx] = endTime[idx] - coordX[idx]
    sumKey[idx] = endTime[idx] + coordX[idx]
    onFirstPath[idx] = false
    prevOnFirst[idx] = -1
    nextOnFirst[idx] = -1

  let sourceNode = 0
  let sinkNode = 1 + 2 * count
  let totalNodes = sinkNode + 1

  for node in 0 ..< totalNodes:
    potential[node] = InfCost
    firstParent[node] = -1
  potential[sourceNode] = 0'i64

  for idx in 0 ..< count:
    let inNode = 1 + idx
    let outNode = 1 + count + idx

    if potential[inNode] > 0'i64:
      potential[inNode] = 0'i64
      firstParent[inNode] = sourceNode

    let outCand = potential[inNode] - reward[idx]
    potential[outNode] = outCand
    firstParent[outNode] = inNode

    if outCand < potential[sinkNode]:
      potential[sinkNode] = outCand
      firstParent[sinkNode] = outNode

    for dstIdx in idx + 1 ..< count:
      if canReach(idx, dstIdx):
        let dstIn = 1 + dstIdx
        if outCand < potential[dstIn]:
          potential[dstIn] = outCand
          firstParent[dstIn] = outNode

  let firstCost = potential[sinkNode]

  var walkNode = firstParent[sinkNode]
  var firstEnd = walkNode - 1 - count
  var firstStart = firstEnd
  var rightMosque = -1

  while walkNode != sourceNode:
    let mosqueIdx = walkNode - 1 - count
    onFirstPath[mosqueIdx] = true
    firstStart = mosqueIdx
    if rightMosque != -1:
      nextOnFirst[mosqueIdx] = rightMosque
      prevOnFirst[rightMosque] = mosqueIdx
    rightMosque = mosqueIdx
    let inWalk = firstParent[walkNode]
    walkNode = firstParent[inWalk]

  for node in 0 ..< totalNodes:
    distCost[node] = InfCost
    visited[node] = false
  distCost[sourceNode] = 0'i64

  for step in 0 ..< totalNodes:
    var bestNode = -1
    var bestDist = InfCost
    for node in 0 ..< totalNodes:
      if not visited[node] and distCost[node] < bestDist:
        bestDist = distCost[node]
        bestNode = node

    if bestNode == -1:
      break
    visited[bestNode] = true
    if bestNode == sinkNode:
      break

    let potFrom = potential[bestNode]

    if bestNode == sourceNode:
      for idx in 0 ..< count:
        if idx != firstStart:
          let toNode = 1 + idx
          if not visited[toNode]:
            let cand = bestDist + potFrom - potential[toNode]
            if cand < distCost[toNode]:
              distCost[toNode] = cand
    elif bestNode <= count:
      let mosqueIdx = bestNode - 1
      if not onFirstPath[mosqueIdx]:
        let toNode = 1 + count + mosqueIdx
        if not visited[toNode]:
          let cand = bestDist - reward[mosqueIdx] + potFrom - potential[toNode]
          if cand < distCost[toNode]:
            distCost[toNode] = cand
      elif mosqueIdx != firstStart:
        let toNode = 1 + count + prevOnFirst[mosqueIdx]
        if not visited[toNode]:
          let cand = bestDist + potFrom - potential[toNode]
          if cand < distCost[toNode]:
            distCost[toNode] = cand
    else:
      let mosqueIdx = bestNode - 1 - count
      if mosqueIdx != firstEnd:
        if not visited[sinkNode]:
          let cand = bestDist + potFrom - potential[sinkNode]
          if cand < distCost[sinkNode]:
            distCost[sinkNode] = cand
      if onFirstPath[mosqueIdx]:
        let toNode = 1 + mosqueIdx
        if not visited[toNode]:
          let cand = bestDist + reward[mosqueIdx] + potFrom - potential[toNode]
          if cand < distCost[toNode]:
            distCost[toNode] = cand
      let skipNext = nextOnFirst[mosqueIdx]
      for dstIdx in mosqueIdx + 1 ..< count:
        if dstIdx != skipNext and canReach(mosqueIdx, dstIdx):
          let toNode = 1 + dstIdx
          if not visited[toNode]:
            let cand = bestDist + potFrom - potential[toNode]
            if cand < distCost[toNode]:
              distCost[toNode] = cand

  var totalCost = firstCost
  if distCost[sinkNode] < InfCost:
    let secondRealCost = distCost[sinkNode] + potential[sinkNode]
    if secondRealCost < 0'i64:
      totalCost += secondRealCost

  result = -totalCost

proc solveAll() =
  var rawCount = 0'i64
  while readNextInt(rawCount):
    if rawCount == 0'i64:
      break
    let totalMosques = int(rawCount)
    var keptCount = 0
    for idx in 0 ..< totalMosques:
      var posX = 0'i64
      var finishT = 0'i64
      var gain = 0'i64
      if not readNextInt(posX):
        break
      if not readNextInt(finishT):
        break
      if not readNextInt(gain):
        break
      if gain > 0'i64:
        coordX[keptCount] = posX
        endTime[keptCount] = finishT
        reward[keptCount] = gain
        inc keptCount
    writeIntLine(solveCase(keptCount))

  flushOutput()

solveAll()
