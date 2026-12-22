{.push checks: off.}
{.passC: "-O3".}

const
  MaxVillagers = 100
  MaxEdges = 1000
  WordSplit = 64
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  FirstDigitValue = 48
  DeBruijnMul = 0x03f79d71b4cb0a89'u64
  DeBruijnIdx: array[64, int] = [
    0, 47, 1, 56, 48, 27, 2, 60, 57, 49, 41, 37, 28, 16, 3, 61,
    54, 58, 35, 52, 50, 42, 21, 44, 38, 32, 29, 23, 17, 11, 4, 62,
    46, 55, 26, 59, 40, 36, 15, 53, 34, 51, 20, 43, 31, 22, 10, 45,
    25, 39, 14, 33, 19, 30, 9, 24, 13, 18, 8, 12, 7, 6, 5, 63
  ]

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 16)
  adjLo: array[MaxVillagers, uint64]
  adjHi: array[MaxVillagers, uint64]
  unassignedLo: array[MaxVillagers, uint64]
  unassignedHi: array[MaxVillagers, uint64]
  edgeFirst: array[MaxEdges, int]
  edgeSecond: array[MaxEdges, int]
  cliqueCountOfVertex: array[MaxVillagers, int]
  firstCliqueOfVertex: array[MaxVillagers, int]
  cliqueMembers: array[MaxVillagers, int]
  cliqueAdjLo: array[MaxVillagers, uint64]
  cliqueAdjHi: array[MaxVillagers, uint64]
  cliqueColor: array[MaxVillagers, int8]
  bfsQueue: array[MaxVillagers, int]

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendAnswer(possible: bool) =
  if possible:
    outputBuffer.add("YES\n")
  else:
    outputBuffer.add("NO\n")
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (int(inputData[scanPos]) - FirstDigitValue)
    inc scanPos
  value = acc
  return true

proc ctz64(mask: uint64): int {.inline.} =
  let isolated = mask xor (mask - 1'u64)
  DeBruijnIdx[int((isolated * DeBruijnMul) shr 58)]

proc hasBit(loWord, hiWord: uint64; vertex: int): bool {.inline.} =
  if vertex < WordSplit:
    return (loWord and (1'u64 shl vertex)) != 0'u64
  return (hiWord and (1'u64 shl (vertex - WordSplit))) != 0'u64

proc setBit(loWord, hiWord: var uint64; vertex: int) {.inline.} =
  if vertex < WordSplit:
    loWord = loWord or (1'u64 shl vertex)
  else:
    hiWord = hiWord or (1'u64 shl (vertex - WordSplit))

proc addCliqueEdge(cliqueOne, cliqueTwo: int) {.inline.} =
  setBit(cliqueAdjLo[cliqueOne], cliqueAdjHi[cliqueOne], cliqueTwo)
  setBit(cliqueAdjLo[cliqueTwo], cliqueAdjHi[cliqueTwo], cliqueOne)

proc isCliqueGraphBipartite(cliqueTotal: int): bool =
  for idx in 0..<cliqueTotal:
    cliqueColor[idx] = 0
  for rootClique in 0..<cliqueTotal:
    if cliqueColor[rootClique] != 0:
      continue
    cliqueColor[rootClique] = 1
    var head = 0
    var tail = 1
    bfsQueue[0] = rootClique
    while head < tail:
      let currentClique = bfsQueue[head]
      inc head
      let nextColor = int8(3 - int(cliqueColor[currentClique]))
      var lowWord = cliqueAdjLo[currentClique]
      while lowWord != 0'u64:
        let neighborClique = ctz64(lowWord)
        lowWord = lowWord and (lowWord - 1'u64)
        if cliqueColor[neighborClique] == 0:
          cliqueColor[neighborClique] = nextColor
          bfsQueue[tail] = neighborClique
          inc tail
        elif cliqueColor[neighborClique] != nextColor:
          return false
      var highWord = cliqueAdjHi[currentClique]
      while highWord != 0'u64:
        let neighborClique = ctz64(highWord) + WordSplit
        highWord = highWord and (highWord - 1'u64)
        if cliqueColor[neighborClique] == 0:
          cliqueColor[neighborClique] = nextColor
          bfsQueue[tail] = neighborClique
          inc tail
        elif cliqueColor[neighborClique] != nextColor:
          return false
  return true

proc solveCase(villagerCount, edgeCount: int): bool =
  if edgeCount == 0:
    return true
  for vertex in 0..<villagerCount:
    adjLo[vertex] = 0'u64
    adjHi[vertex] = 0'u64
    unassignedLo[vertex] = 0'u64
    unassignedHi[vertex] = 0'u64
    cliqueCountOfVertex[vertex] = 0
    cliqueAdjLo[vertex] = 0'u64
    cliqueAdjHi[vertex] = 0'u64
  for edgeIdx in 0..<edgeCount:
    let firstPerson = edgeFirst[edgeIdx]
    let secondPerson = edgeSecond[edgeIdx]
    setBit(adjLo[firstPerson], adjHi[firstPerson], secondPerson)
    setBit(adjLo[secondPerson], adjHi[secondPerson], firstPerson)
    setBit(unassignedLo[firstPerson], unassignedHi[firstPerson], secondPerson)
    setBit(unassignedLo[secondPerson], unassignedHi[secondPerson], firstPerson)
  var cliqueTotal = 0
  for edgeIdx in 0..<edgeCount:
    let startNode = edgeFirst[edgeIdx]
    let endNode = edgeSecond[edgeIdx]
    if not hasBit(unassignedLo[startNode], unassignedHi[startNode], endNode):
      continue
    if cliqueTotal >= MaxVillagers:
      return false
    var cliqueLo = adjLo[startNode] and adjLo[endNode]
    var cliqueHi = adjHi[startNode] and adjHi[endNode]
    setBit(cliqueLo, cliqueHi, startNode)
    setBit(cliqueLo, cliqueHi, endNode)
    var memberCount = 0
    var lowWord = cliqueLo
    while lowWord != 0'u64:
      cliqueMembers[memberCount] = ctz64(lowWord)
      inc memberCount
      lowWord = lowWord and (lowWord - 1'u64)
    var highWord = cliqueHi
    while highWord != 0'u64:
      cliqueMembers[memberCount] = ctz64(highWord) + WordSplit
      inc memberCount
      highWord = highWord and (highWord - 1'u64)
    for memberIdx in 0..<memberCount:
      let memberNode = cliqueMembers[memberIdx]
      var needLo = cliqueLo
      var needHi = cliqueHi
      if memberNode < WordSplit:
        needLo = needLo and not (1'u64 shl memberNode)
      else:
        needHi = needHi and not (1'u64 shl (memberNode - WordSplit))
      if (unassignedLo[memberNode] and needLo) != needLo or
         (unassignedHi[memberNode] and needHi) != needHi:
        return false
      unassignedLo[memberNode] = unassignedLo[memberNode] and not needLo
      unassignedHi[memberNode] = unassignedHi[memberNode] and not needHi
      let usedCount = cliqueCountOfVertex[memberNode]
      if usedCount >= 2:
        return false
      if usedCount == 1:
        addCliqueEdge(firstCliqueOfVertex[memberNode], cliqueTotal)
        cliqueCountOfVertex[memberNode] = 2
      else:
        firstCliqueOfVertex[memberNode] = cliqueTotal
        cliqueCountOfVertex[memberNode] = 1
    inc cliqueTotal
  return isCliqueGraphBipartite(cliqueTotal)

proc main() =
  inputData = readAllStdin()
  while true:
    var villagerCount = 0
    if not readNextInt(villagerCount) or villagerCount == 0:
      break
    var edgeCount = 0
    if not readNextInt(edgeCount):
      break
    for edgeIdx in 0..<edgeCount:
      var firstPerson = 0
      var secondPerson = 0
      if not readNextInt(firstPerson) or not readNextInt(secondPerson):
        flushOutput()
        return
      edgeFirst[edgeIdx] = firstPerson
      edgeSecond[edgeIdx] = secondPerson
    appendAnswer(solveCase(villagerCount, edgeCount))
  flushOutput()

main()
{.pop.}
