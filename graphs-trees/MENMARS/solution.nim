{.push checks: off.}
{.passC: "-O3".}

const
  readChunkSize = 1 shl 18
  writeBufferSize = 1 shl 18
  maxShipsPerGroup = 10
  maskCount = 1 shl maxShipsPerGroup

var
  inputData: seq[uint8]
  inputPos: int
  inputLen: int
  outputBuf: array[writeBufferSize, char]
  outputPos: int
  popCountTable: array[maskCount, int]
  lowBitTable: array[maskCount, int]

proc initBitTables() =
  popCountTable[0] = 0
  lowBitTable[0] = 0
  for mask in 1 ..< maskCount:
    popCountTable[mask] = popCountTable[mask shr 1] + (mask and 1)
    if (mask and 1) != 0:
      lowBitTable[mask] = 0
    else:
      lowBitTable[mask] = lowBitTable[mask shr 1] + 1

proc loadStdinBuffer() =
  inputData = newSeq[uint8](readChunkSize)
  var total = 0
  while true:
    if total == inputData.len:
      inputData.setLen(inputData.len shl 1)
    let got = stdin.readBuffer(addr inputData[total], inputData.len - total)
    if got <= 0:
      break
    total += got
  inputLen = total
  inputPos = 0

proc skipNoise() =
  while inputPos < inputLen:
    let ch = inputData[inputPos]
    if ch > uint8(' ') and ch != uint8(','):
      break
    inc inputPos

proc readInt(value: var int): bool =
  skipNoise()
  if inputPos >= inputLen:
    return false
  var acc = 0
  var hasDigit = false
  while inputPos < inputLen:
    let ch = inputData[inputPos]
    if ch >= uint8('0') and ch <= uint8('9'):
      acc = acc * 10 + int(ch - uint8('0'))
      hasDigit = true
      inc inputPos
    else:
      break
  value = acc
  result = hasDigit

proc readCmd(): uint8 =
  skipNoise()
  if inputPos >= inputLen:
    return 0'u8
  result = inputData[inputPos]
  inc inputPos

proc flushOutput() =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputPos)
    outputPos = 0

proc writeChar(ch: char) =
  if outputPos == writeBufferSize:
    flushOutput()
  outputBuf[outputPos] = ch
  inc outputPos

proc writeLiteral(text: string) =
  for ch in text:
    writeChar(ch)

proc writeInt(value: int) =
  var digits: array[24, char]
  var count = 0
  var current = value
  if current == 0:
    writeChar('0')
    return
  while current > 0:
    digits[count] = char(ord('0') + (current mod 10))
    current = current div 10
    inc count
  while count > 0:
    dec count
    writeChar(digits[count])

proc bronKerbosch(
  adj: array[maxShipsPerGroup, int],
  chosenSize: int,
  candMask: int,
  exclMask: int,
  bestSize: var int
) =
  if candMask == 0:
    if exclMask == 0 and chosenSize > bestSize:
      bestSize = chosenSize
    return
  if chosenSize + popCountTable[candMask] <= bestSize:
    return
  var unionMask = candMask or exclMask
  var pivotVertex = lowBitTable[unionMask]
  var pivotDegree = -1
  while unionMask != 0:
    let vertex = lowBitTable[unionMask]
    let degree = popCountTable[candMask and adj[vertex]]
    if degree > pivotDegree:
      pivotDegree = degree
      pivotVertex = vertex
    unionMask = unionMask and (unionMask - 1)
  var branchMask = candMask and (not adj[pivotVertex])
  var curCand = candMask
  var curExcl = exclMask
  while branchMask != 0:
    let vertex = lowBitTable[branchMask]
    let bit = 1 shl vertex
    bronKerbosch(
      adj,
      chosenSize + 1,
      curCand and adj[vertex],
      curExcl and adj[vertex],
      bestSize
    )
    curCand = curCand and (not bit)
    curExcl = curExcl or bit
    branchMask = branchMask and (branchMask - 1)

proc computeMaxClique(adj: array[maxShipsPerGroup, int], fullMask: int): int =
  var bestSize = 0
  bronKerbosch(adj, 0, fullMask, 0, bestSize)
  result = bestSize

proc solve() =
  initBitTables()
  loadStdinBuffer()
  var testCount = 0
  if not readInt(testCount):
    return
  var groupClique = newSeq[int](1024)
  var groupIndep = newSeq[int](1024)
  var seenStamp = newSeq[int](1024)
  var mergeStamp = 0
  for caseIndex in 1 .. testCount:
    var totalShips = 0
    var groupCount = 0
    if not readInt(totalShips) or not readInt(groupCount):
      break
    if groupCount > groupClique.len:
      groupClique.setLen(groupCount + 16)
      groupIndep.setLen(groupCount + 16)
      seenStamp.setLen(groupCount + 16)
    for groupIdx in 0 ..< groupCount:
      var shipCount = 0
      var edgeCount = 0
      discard readInt(shipCount)
      discard readInt(edgeCount)
      var adj: array[maxShipsPerGroup, int]
      var uniqueEdges = 0
      for edgeIdx in 0 ..< edgeCount:
        var nodeA = 0
        var nodeB = 0
        discard readInt(nodeA)
        discard readInt(nodeB)
        if nodeA != nodeB and nodeA >= 0 and nodeB >= 0 and nodeA < shipCount and nodeB < shipCount:
          let bitB = 1 shl nodeB
          if (adj[nodeA] and bitB) == 0:
            adj[nodeA] = adj[nodeA] or bitB
            adj[nodeB] = adj[nodeB] or (1 shl nodeA)
            inc uniqueEdges
      if shipCount <= 0:
        groupClique[groupIdx] = 0
        groupIndep[groupIdx] = 0
      elif shipCount == 1:
        groupClique[groupIdx] = 1
        groupIndep[groupIdx] = 1
      elif uniqueEdges == 0:
        groupClique[groupIdx] = 1
        groupIndep[groupIdx] = shipCount
      elif uniqueEdges == shipCount * (shipCount - 1) div 2:
        groupClique[groupIdx] = shipCount
        groupIndep[groupIdx] = 1
      else:
        let fullMask = (1 shl shipCount) - 1
        var compAdj: array[maxShipsPerGroup, int]
        for vertex in 0 ..< shipCount:
          compAdj[vertex] = fullMask xor adj[vertex] xor (1 shl vertex)
        groupClique[groupIdx] = computeMaxClique(adj, fullMask)
        groupIndep[groupIdx] = computeMaxClique(compAdj, fullMask)
    var finalGroup = 0
    while true:
      let cmd = readCmd()
      if cmd == 0'u8 or cmd == uint8('*'):
        break
      elif cmd == uint8('F'):
        var groupId = 0
        if not readInt(groupId):
          break
        if groupId >= 0 and groupId < groupCount:
          let saved = groupClique[groupId]
          groupClique[groupId] = groupIndep[groupId]
          groupIndep[groupId] = saved
      elif cmd == uint8('M'):
        var mergeCount = 0
        if not readInt(mergeCount):
          break
        inc mergeStamp
        var mergedClique = 0
        var mergedIndep = 0
        var targetGroup = -1
        for itemIdx in 0 ..< mergeCount:
          var groupId = 0
          if not readInt(groupId):
            break
          if groupId > targetGroup:
            targetGroup = groupId
          if groupId >= 0 and groupId < groupCount and seenStamp[groupId] != mergeStamp:
            seenStamp[groupId] = mergeStamp
            if groupClique[groupId] > mergedClique:
              mergedClique = groupClique[groupId]
            mergedIndep += groupIndep[groupId]
        if targetGroup >= 0 and targetGroup < groupCount:
          groupClique[targetGroup] = mergedClique
          groupIndep[targetGroup] = mergedIndep
          finalGroup = targetGroup
    var answer = 0
    if finalGroup >= 0 and finalGroup < groupCount:
      answer = groupClique[finalGroup]
    writeLiteral("Case ")
    writeInt(caseIndex)
    writeLiteral(": ")
    writeInt(answer)
    writeChar('\n')
  flushOutput()

solve()
{.pop.}
