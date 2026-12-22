{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  debruijn64 = 0x03F79D71B4CB0A89'u64
  ctzTable: array[64, int] = [
    0, 1, 48, 2, 57, 49, 28, 3,
    61, 58, 50, 42, 38, 29, 17, 4,
    62, 55, 59, 36, 53, 51, 43, 22,
    45, 39, 33, 30, 24, 18, 12, 5,
    63, 47, 56, 27, 60, 41, 37, 16,
    54, 35, 52, 21, 44, 32, 23, 11,
    46, 26, 40, 15, 34, 20, 31, 10,
    25, 14, 19, 9, 13, 8, 7, 6
  ]

proc ctz64(word: uint64): int =
  let isolated = word and (0'u64 - word)
  ctzTable[int((isolated * debruijn64) shr 58)]

proc popcount64(word: uint64): int =
  var bits = word
  bits = bits - ((bits shr 1) and 0x5555555555555555'u64)
  bits = (bits and 0x3333333333333333'u64) + ((bits shr 2) and 0x3333333333333333'u64)
  bits = (bits + (bits shr 4)) and 0x0F0F0F0F0F0F0F0F'u64
  int((bits * 0x0101010101010101'u64) shr 56)

proc readAllInput(): string =
  var buffer = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes == buffer.len:
      buffer.setLen(buffer.len * 2)
    let freeBytes = buffer.len - totalBytes
    let gotBytes = readBuffer(stdin, addr buffer[totalBytes], freeBytes)
    if gotBytes <= 0:
      break
    totalBytes += gotBytes
  buffer.setLen(totalBytes)
  buffer

proc nextInt(inputData: string, scanPos: var int, inputLen: int): int =
  while scanPos < inputLen:
    let charCode = int(inputData[scanPos])
    if charCode >= firstDigitValue and charCode <= lastDigitValue:
      break
    inc scanPos
  var value = 0
  while scanPos < inputLen:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    value = value * 10 + digitValue
    inc scanPos
  value

proc ensureIntLen(target: var seq[int], neededLen: int) =
  if target.len < neededLen:
    target.setLen(neededLen)

proc ensureBoolLen(target: var seq[bool], neededLen: int) =
  if target.len < neededLen:
    target.setLen(neededLen)

proc ensureWordLen(target: var seq[uint64], neededLen: int) =
  if target.len < neededLen:
    target.setLen(neededLen)

proc main() =
  let inputData = readAllInput()
  let inputLen = inputData.len
  if inputLen == 0:
    return
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos, inputLen)
  var outputBuffer = newStringOfCap(flushBlockBytes)

  var head: seq[int] = @[]
  var edgeFrom: seq[int] = @[]
  var edgeTo: seq[int] = @[]
  var edgeNext: seq[int] = @[]
  var disc: seq[int] = @[]
  var low: seq[int] = @[]
  var inStack: seq[bool] = @[]
  var compId: seq[int] = @[]
  var compSize: seq[int] = @[]
  var tarjanStack: seq[int] = @[]
  var dfsNodeStack: seq[int] = @[]
  var dfsEdgeStack: seq[int] = @[]
  var bucketHead: seq[int] = @[]
  var bucketSource: seq[int] = @[]
  var bucketNext: seq[int] = @[]
  var condHead: seq[int] = @[]
  var lastTarget: seq[int] = @[]
  var condTarget: seq[int] = @[]
  var condNext: seq[int] = @[]
  var reach: seq[uint64] = @[]
  var nonSingletonMask: seq[uint64] = @[]

  for caseIdx in 1..caseCount:
    let nodeCount = nextInt(inputData, scanPos, inputLen)
    let edgeCount = nextInt(inputData, scanPos, inputLen)
    let nodeLimit = nodeCount + 1

    ensureIntLen(head, nodeLimit)
    ensureIntLen(disc, nodeLimit)
    ensureIntLen(low, nodeLimit)
    ensureBoolLen(inStack, nodeLimit)
    ensureIntLen(compId, nodeLimit)
    ensureIntLen(compSize, nodeLimit)
    ensureIntLen(tarjanStack, nodeLimit)
    ensureIntLen(dfsNodeStack, nodeLimit)
    ensureIntLen(dfsEdgeStack, nodeLimit)
    ensureIntLen(edgeFrom, edgeCount)
    ensureIntLen(edgeTo, edgeCount)
    ensureIntLen(edgeNext, edgeCount)

    for nodeIdx in 1..nodeCount:
      head[nodeIdx] = -1
      disc[nodeIdx] = 0
      inStack[nodeIdx] = false

    var keptEdgeCount = 0
    for edgeIdx in 0..<edgeCount:
      let fromNode = nextInt(inputData, scanPos, inputLen)
      let toNode = nextInt(inputData, scanPos, inputLen)
      if fromNode != toNode:
        edgeFrom[keptEdgeCount] = fromNode
        edgeTo[keptEdgeCount] = toNode
        edgeNext[keptEdgeCount] = head[fromNode]
        head[fromNode] = keptEdgeCount
        inc keptEdgeCount

    var compCount = 0
    var tarjanTimer = 1
    var tarjanTop = 0
    var dfsTop = 0

    for startNode in 1..nodeCount:
      if disc[startNode] != 0:
        continue
      disc[startNode] = tarjanTimer
      low[startNode] = tarjanTimer
      inc tarjanTimer
      tarjanStack[tarjanTop] = startNode
      inc tarjanTop
      inStack[startNode] = true
      dfsNodeStack[dfsTop] = startNode
      dfsEdgeStack[dfsTop] = head[startNode]
      inc dfsTop

      while dfsTop > 0:
        let frameIdx = dfsTop - 1
        let currentNode = dfsNodeStack[frameIdx]
        let currentEdge = dfsEdgeStack[frameIdx]
        if currentEdge != -1:
          dfsEdgeStack[frameIdx] = edgeNext[currentEdge]
          let neighbor = edgeTo[currentEdge]
          if disc[neighbor] == 0:
            disc[neighbor] = tarjanTimer
            low[neighbor] = tarjanTimer
            inc tarjanTimer
            tarjanStack[tarjanTop] = neighbor
            inc tarjanTop
            inStack[neighbor] = true
            dfsNodeStack[dfsTop] = neighbor
            dfsEdgeStack[dfsTop] = head[neighbor]
            inc dfsTop
          elif inStack[neighbor]:
            if disc[neighbor] < low[currentNode]:
              low[currentNode] = disc[neighbor]
        else:
          dec dfsTop
          if low[currentNode] == disc[currentNode]:
            var memberCount = 0
            while true:
              dec tarjanTop
              let poppedNode = tarjanStack[tarjanTop]
              inStack[poppedNode] = false
              compId[poppedNode] = compCount
              inc memberCount
              if poppedNode == currentNode:
                break
            compSize[compCount] = memberCount
            inc compCount
          if dfsTop > 0:
            let parentNode = dfsNodeStack[dfsTop - 1]
            if low[currentNode] < low[parentNode]:
              low[parentNode] = low[currentNode]

    ensureIntLen(bucketHead, compCount)
    ensureIntLen(bucketSource, keptEdgeCount)
    ensureIntLen(bucketNext, keptEdgeCount)
    ensureIntLen(condHead, compCount)
    ensureIntLen(lastTarget, compCount)

    for compIdx in 0..<compCount:
      bucketHead[compIdx] = -1
      condHead[compIdx] = -1
      lastTarget[compIdx] = -1

    var bucketCount = 0
    for edgeIdx in 0..<keptEdgeCount:
      let sourceComp = compId[edgeFrom[edgeIdx]]
      let targetComp = compId[edgeTo[edgeIdx]]
      if sourceComp != targetComp:
        bucketSource[bucketCount] = sourceComp
        bucketNext[bucketCount] = bucketHead[targetComp]
        bucketHead[targetComp] = bucketCount
        inc bucketCount

    ensureIntLen(condTarget, bucketCount)
    ensureIntLen(condNext, bucketCount)

    var condEdgeCount = 0
    for targetComp in 0..<compCount:
      var walkIdx = bucketHead[targetComp]
      while walkIdx != -1:
        let sourceComp = bucketSource[walkIdx]
        if lastTarget[sourceComp] != targetComp:
          lastTarget[sourceComp] = targetComp
          condTarget[condEdgeCount] = targetComp
          condNext[condEdgeCount] = condHead[sourceComp]
          condHead[sourceComp] = condEdgeCount
          inc condEdgeCount
        walkIdx = bucketNext[walkIdx]

    let wordCount = (compCount + 63) shr 6
    ensureWordLen(reach, compCount * wordCount)
    ensureWordLen(nonSingletonMask, wordCount)
    for wordIdx in 0..<wordCount:
      nonSingletonMask[wordIdx] = 0'u64

    var minPairs: int64 = 0
    for compIdx in 0..<compCount:
      if compSize[compIdx] > 1:
        minPairs += int64(compSize[compIdx])
        let wordIdx = compIdx shr 6
        nonSingletonMask[wordIdx] = nonSingletonMask[wordIdx] or (1'u64 shl (compIdx and 63))

    var maxPairs: int64 = 0
    for compIdx in 0..<compCount:
      let rowOffset = compIdx * wordCount
      for wordIdx in 0..<wordCount:
        reach[rowOffset + wordIdx] = 0'u64
      reach[rowOffset + (compIdx shr 6)] = 1'u64 shl (compIdx and 63)

      var walkIdx = condHead[compIdx]
      while walkIdx != -1:
        let targetComp = condTarget[walkIdx]
        let targetWord = targetComp shr 6
        let targetBit = 1'u64 shl (targetComp and 63)
        if (reach[rowOffset + targetWord] and targetBit) == 0'u64:
          inc minPairs
          let targetOffset = targetComp * wordCount
          for wordIdx in 0..<wordCount:
            reach[rowOffset + wordIdx] = reach[rowOffset + wordIdx] or reach[targetOffset + wordIdx]
        walkIdx = condNext[walkIdx]

      var reachNodeCount: int64 = 0
      for wordIdx in 0..<wordCount:
        let word = reach[rowOffset + wordIdx]
        if word != 0'u64:
          reachNodeCount += int64(popcount64(word))
          var extraBits = word and nonSingletonMask[wordIdx]
          let baseComp = wordIdx shl 6
          while extraBits != 0'u64:
            let bitPos = ctz64(extraBits)
            reachNodeCount += int64(compSize[baseComp + bitPos] - 1)
            extraBits = extraBits and (extraBits - 1'u64)

      maxPairs += int64(compSize[compIdx]) * (reachNodeCount - 1)

    outputBuffer.add("Case #")
    outputBuffer.add($caseIdx)
    outputBuffer.add(": ")
    outputBuffer.add($minPairs)
    outputBuffer.add(' ')
    outputBuffer.add($maxPairs)
    outputBuffer.add('\n')

    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
