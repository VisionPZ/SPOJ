{.push checks: off.}
{.passC: "-O3".}

const
  MaxCities = 304
  MaxFlowNodes = MaxCities * 2
  MaxIntersections = 64
  MaxTokenLen = 128
  MaxNamePool = 32768
  HashSize = 1024
  HashMask = HashSize - 1
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FlushMargin = 64
  SourceCityId = 0
  SinkCityId = 1
  SourceFlowNode = 0
  SinkFlowNode = 1
  FnvOffsetBasis = 14695981039346656037'u64
  FnvPrime = 1099511628211'u64

var
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int

  namePool: array[MaxNamePool, char]
  namePoolLen: int
  nameOffset: array[MaxCities, int]
  nameLength: array[MaxCities, int]
  tokenBuf: array[MaxTokenLen, char]

  hashUsed: array[HashSize, bool]
  hashValue: array[HashSize, uint64]
  hashCityId: array[HashSize, int]

  cityCap: array[MaxCities, int64]
  cityIsSingle: array[MaxCities, bool]

  aveCap: array[MaxIntersections, array[MaxIntersections, int64]]
  aveHasNbr: array[MaxIntersections, array[MaxIntersections, bool]]
  aveNbr: array[MaxIntersections, array[MaxIntersections, int16]]
  aveDeg: array[MaxIntersections, int]
  aveLevel: array[MaxIntersections, int]
  aveArc: array[MaxIntersections, int]
  aveQueue: array[MaxIntersections, int]

  edgeCap: array[MaxFlowNodes, array[MaxFlowNodes, int64]]
  hasNeighbor: array[MaxFlowNodes, array[MaxFlowNodes, bool]]
  neighbors: array[MaxFlowNodes, array[MaxFlowNodes, int16]]
  neighborCount: array[MaxFlowNodes, int]
  nodeLevel: array[MaxFlowNodes, int]
  curArc: array[MaxFlowNodes, int]
  bfsQueue: array[MaxFlowNodes, int]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch >= '0' and ch <= '9':
      break
    if ch == '-' or ch == '+':
      break

  var sign = 1
  if ch == '-':
    sign = -1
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

  var value = 0
  while ch >= '0' and ch <= '9':
    value = value * 10 + (ord(ch) - ord('0'))
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos

  parsed = sign * value
  result = true

proc readNextToken(tokenLen: var int): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ' and ch < '\x7f':
      break

  tokenLen = 0
  while ch > ' ' and ch < '\x7f':
    if tokenLen < MaxTokenLen:
      tokenBuf[tokenLen] = ch
      inc tokenLen
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos

  result = tokenLen > 0

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeLiteral(text: string) =
  for i in 0 ..< text.len:
    outputBuf[outputPos] = text[i]
    inc outputPos

proc writeInt64(value: int64) =
  var digits: array[24, char]
  var count = 0
  var current = value
  if current == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  if current < 0'i64:
    outputBuf[outputPos] = '-'
    inc outputPos
    current = -current
  while current > 0'i64:
    let quotient = current div 10'i64
    let digit = int(current - quotient * 10'i64)
    digits[count] = char(ord('0') + digit)
    inc count
    current = quotient
  while count > 0:
    dec count
    outputBuf[outputPos] = digits[count]
    inc outputPos

proc writeScenarioLine(scenarioIdx: int; answer: int64) =
  if outputPos + FlushMargin >= OutputBufSize:
    flushOutput()
  writeLiteral("Scenario #")
  writeInt64(int64(scenarioIdx))
  writeLiteral(": ")
  writeInt64(answer)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc computeTokenHash(tokenLen: int): uint64 =
  var hashAcc = FnvOffsetBasis
  for i in 0 ..< tokenLen:
    hashAcc = hashAcc xor uint64(ord(tokenBuf[i]))
    hashAcc = hashAcc * FnvPrime
  result = hashAcc

proc tokenEqualsCity(tokenLen: int; cityId: int): bool =
  if nameLength[cityId] != tokenLen:
    return false
  let baseOffset = nameOffset[cityId]
  for i in 0 ..< tokenLen:
    if namePool[baseOffset + i] != tokenBuf[i]:
      return false
  result = true

proc insertCityName(cityId: int; tokenLen: int) =
  let baseOffset = namePoolLen
  nameOffset[cityId] = baseOffset
  nameLength[cityId] = tokenLen
  for i in 0 ..< tokenLen:
    namePool[baseOffset + i] = tokenBuf[i]
  namePoolLen += tokenLen

  let keyHash = computeTokenHash(tokenLen)
  var slot = int(keyHash and uint64(HashMask))
  while hashUsed[slot]:
    slot = (slot + 1) and HashMask
  hashUsed[slot] = true
  hashValue[slot] = keyHash
  hashCityId[slot] = cityId

proc lookupCityId(tokenLen: int): int =
  let keyHash = computeTokenHash(tokenLen)
  var slot = int(keyHash and uint64(HashMask))
  while hashUsed[slot]:
    if hashValue[slot] == keyHash:
      let candidateId = hashCityId[slot]
      if tokenEqualsCity(tokenLen, candidateId):
        return candidateId
    slot = (slot + 1) and HashMask
  result = -1

proc registerLiteralCity(cityId: int; cityLabel: string) =
  for i in 0 ..< cityLabel.len:
    tokenBuf[i] = cityLabel[i]
  insertCityName(cityId, cityLabel.len)

proc resetNameTable() =
  namePoolLen = 0
  for slot in 0 ..< HashSize:
    hashUsed[slot] = false
  registerLiteralCity(SourceCityId, "ronnys_work")
  registerLiteralCity(SinkCityId, "ronnys_house")

proc buildCityLevelGraph(interCount: int): bool =
  for idx in 1 .. interCount:
    aveLevel[idx] = -1
  var headIdx = 0
  var tailIdx = 0
  aveLevel[1] = 0
  aveQueue[tailIdx] = 1
  inc tailIdx

  while headIdx < tailIdx:
    let curNode = aveQueue[headIdx]
    inc headIdx
    let nextLevel = aveLevel[curNode] + 1
    let deg = aveDeg[curNode]
    for i in 0 ..< deg:
      let adjNode = int(aveNbr[curNode][i])
      if aveCap[curNode][adjNode] > 0'i64 and aveLevel[adjNode] < 0:
        aveLevel[adjNode] = nextLevel
        aveQueue[tailIdx] = adjNode
        inc tailIdx

  result = aveLevel[interCount] >= 0

proc pushCityBlockingFlow(curNode: int; sinkInter: int; flowLimit: int64): int64 =
  if curNode == sinkInter or flowLimit == 0'i64:
    return flowLimit
  let deg = aveDeg[curNode]
  let neededLevel = aveLevel[curNode] + 1
  while aveArc[curNode] < deg:
    let adjNode = int(aveNbr[curNode][aveArc[curNode]])
    let residual = aveCap[curNode][adjNode]
    if residual > 0'i64 and aveLevel[adjNode] == neededLevel:
      let nextLimit = (if flowLimit < residual: flowLimit else: residual)
      let pushed = pushCityBlockingFlow(adjNode, sinkInter, nextLimit)
      if pushed > 0'i64:
        aveCap[curNode][adjNode] -= pushed
        aveCap[adjNode][curNode] += pushed
        return pushed
    inc aveArc[curNode]
  result = 0'i64

proc computeCityMaxFlow(interCount: int; aveCount: int): int64 =
  for row in 1 .. interCount:
    aveDeg[row] = 0
    for col in 1 .. interCount:
      aveCap[row][col] = 0'i64
      aveHasNbr[row][col] = false

  var flowBound = 0'i64
  for aveIdx in 0 ..< aveCount:
    var fromInter = 0
    var toInter = 0
    var capVal = 0
    if not readNextInt(fromInter):
      break
    if not readNextInt(toInter):
      break
    if not readNextInt(capVal):
      break
    if fromInter != toInter and capVal > 0:
      let cap64 = int64(capVal)
      flowBound += cap64
      aveCap[fromInter][toInter] += cap64
      aveCap[toInter][fromInter] += cap64
      if not aveHasNbr[fromInter][toInter]:
        aveHasNbr[fromInter][toInter] = true
        aveHasNbr[toInter][fromInter] = true
        aveNbr[fromInter][aveDeg[fromInter]] = int16(toInter)
        inc aveDeg[fromInter]
        aveNbr[toInter][aveDeg[toInter]] = int16(fromInter)
        inc aveDeg[toInter]

  if interCount <= 1 or flowBound == 0'i64:
    return 0'i64

  var totalFlow = 0'i64
  while buildCityLevelGraph(interCount):
    for idx in 1 .. interCount:
      aveArc[idx] = 0
    while true:
      let pushed = pushCityBlockingFlow(1, interCount, flowBound)
      if pushed == 0'i64:
        break
      totalFlow += pushed
  result = totalFlow

proc cityInNode(cityId: int): int =
  if cityId <= 1:
    return cityId
  result = (cityId - 1) shl 1

proc cityOutNode(cityId: int): int =
  if cityId <= 1:
    return cityId
  result = ((cityId - 1) shl 1) + 1

proc resetFlowGraph(totalNodes: int) =
  for row in 0 ..< totalNodes:
    neighborCount[row] = 0
    for col in 0 ..< totalNodes:
      edgeCap[row][col] = 0'i64
      hasNeighbor[row][col] = false

proc addDirectedEdge(fromNode: int; toNode: int; capVal: int64) =
  if capVal <= 0'i64 or fromNode == toNode:
    return
  edgeCap[fromNode][toNode] += capVal
  if not hasNeighbor[fromNode][toNode]:
    hasNeighbor[fromNode][toNode] = true
    hasNeighbor[toNode][fromNode] = true
    neighbors[fromNode][neighborCount[fromNode]] = int16(toNode)
    inc neighborCount[fromNode]
    neighbors[toNode][neighborCount[toNode]] = int16(fromNode)
    inc neighborCount[toNode]

proc buildLevelGraph(totalNodes: int): bool =
  for idx in 0 ..< totalNodes:
    nodeLevel[idx] = -1
  var headIdx = 0
  var tailIdx = 0
  nodeLevel[SourceFlowNode] = 0
  bfsQueue[tailIdx] = SourceFlowNode
  inc tailIdx

  while headIdx < tailIdx:
    let curNode = bfsQueue[headIdx]
    inc headIdx
    let nextLevel = nodeLevel[curNode] + 1
    let deg = neighborCount[curNode]
    for i in 0 ..< deg:
      let adjNode = int(neighbors[curNode][i])
      if edgeCap[curNode][adjNode] > 0'i64 and nodeLevel[adjNode] < 0:
        nodeLevel[adjNode] = nextLevel
        bfsQueue[tailIdx] = adjNode
        inc tailIdx

  result = nodeLevel[SinkFlowNode] >= 0

proc pushBlockingFlow(curNode: int; flowLimit: int64): int64 =
  if curNode == SinkFlowNode or flowLimit == 0'i64:
    return flowLimit
  let deg = neighborCount[curNode]
  let neededLevel = nodeLevel[curNode] + 1
  while curArc[curNode] < deg:
    let adjNode = int(neighbors[curNode][curArc[curNode]])
    let residual = edgeCap[curNode][adjNode]
    if residual > 0'i64 and nodeLevel[adjNode] == neededLevel:
      let nextLimit = (if flowLimit < residual: flowLimit else: residual)
      let pushed = pushBlockingFlow(adjNode, nextLimit)
      if pushed > 0'i64:
        edgeCap[curNode][adjNode] -= pushed
        edgeCap[adjNode][curNode] += pushed
        return pushed
    inc curArc[curNode]
  result = 0'i64

proc computeMaxFlow(totalNodes: int; flowBound: int64): int64 =
  var totalFlow = 0'i64
  while buildLevelGraph(totalNodes):
    for idx in 0 ..< totalNodes:
      curArc[idx] = 0
    while true:
      let pushed = pushBlockingFlow(SourceFlowNode, flowBound)
      if pushed == 0'i64:
        break
      totalFlow += pushed
  result = totalFlow

proc solveScenario(scenarioIdx: int) =
  var cityCount = 0
  var roadCount = 0
  if not readNextInt(cityCount):
    return
  if not readNextInt(roadCount):
    return

  resetNameTable()
  let totalNodes = (cityCount shl 1) + 2
  resetFlowGraph(totalNodes)

  for offset in 0 ..< cityCount:
    let cityId = offset + 2
    var nameLen = 0
    if not readNextToken(nameLen):
      return
    insertCityName(cityId, nameLen)

    var interCount = 0
    var aveCount = 0
    if not readNextInt(interCount):
      return
    if not readNextInt(aveCount):
      return

    if interCount <= 1:
      cityIsSingle[cityId] = true
      cityCap[cityId] = 0'i64
      discard computeCityMaxFlow(interCount, aveCount)
    else:
      cityIsSingle[cityId] = false
      cityCap[cityId] = computeCityMaxFlow(interCount, aveCount)

  var totalRoadCap = 0'i64
  for roadIdx in 0 ..< roadCount:
    var srcLen = 0
    var dstLen = 0
    if not readNextToken(srcLen):
      break
    let srcCity = lookupCityId(srcLen)
    if not readNextToken(dstLen):
      break
    let dstCity = lookupCityId(dstLen)
    var roadCap = 0
    if not readNextInt(roadCap):
      break
    if srcCity >= 0 and dstCity >= 0 and srcCity != dstCity and roadCap > 0:
      let cap64 = int64(roadCap)
      totalRoadCap += cap64
      addDirectedEdge(cityOutNode(srcCity), cityInNode(dstCity), cap64)

  for offset in 0 ..< cityCount:
    let cityId = offset + 2
    let splitCap = (if cityIsSingle[cityId]: totalRoadCap else: cityCap[cityId])
    addDirectedEdge(cityInNode(cityId), cityOutNode(cityId), splitCap)

  let answer = (if totalRoadCap > 0'i64: computeMaxFlow(totalNodes, totalRoadCap) else: 0'i64)
  writeScenarioLine(scenarioIdx, answer)

proc solveAll() =
  var scenarioCount = 0
  if not readNextInt(scenarioCount):
    return
  for scenarioIdx in 1 .. scenarioCount:
    solveScenario(scenarioIdx)
  flushOutput()

solveAll()
