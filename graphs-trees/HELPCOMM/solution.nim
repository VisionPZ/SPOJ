{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const infDist = 1_000_000_000
const maxWeightShift = 16
const nodeMask = 0xFFFF
const heapShift = 11
const heapNodeMask = 2047
const cmdP = ord('P')
const cmdR = ord('R')
const cmdI = ord('I')

var nodeCount = 0
var stride = 0
var hasInit = false
var outPos: seq[uint16]
var inPos: seq[uint16]
var outAdj: seq[seq[int32]]
var inAdj: seq[seq[int32]]
var dist: seq[int32]
var parent: seq[int32]
var state: seq[uint8]
var pathStack: seq[int32]
var orphans: seq[int32]
var needCheckOrphan: seq[int32]
var improvedEdges: seq[int32]
var heapData: seq[int32]
var heapLen = 0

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

proc readNextCmd(inputData: string, scanPos: var int, cmdByte: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue > 32:
      cmdByte = byteValue
      inc scanPos
      return true
    inc scanPos
  result = false

proc heapPush(distanceVal, nodeVal: int) {.inline.} =
  let packed = int32((distanceVal shl heapShift) or nodeVal)
  var pos = heapLen
  if pos >= heapData.len:
    let nextCap = if heapData.len == 0: 256 else: heapData.len shl 1
    heapData.setLen(nextCap)
  inc heapLen
  while pos > 0:
    let par = (pos - 1) shr 1
    if heapData[par] <= packed:
      break
    heapData[pos] = heapData[par]
    pos = par
  heapData[pos] = packed

proc heapPop(): int32 {.inline.} =
  result = heapData[0]
  dec heapLen
  if heapLen == 0:
    return
  let moved = heapData[heapLen]
  var pos = 0
  while true:
    var child = (pos shl 1) + 1
    if child >= heapLen:
      break
    let right = child + 1
    if right < heapLen and heapData[right] < heapData[child]:
      child = right
    if moved <= heapData[child]:
      break
    heapData[pos] = heapData[child]
    pos = child
  heapData[pos] = moved

proc resetGraph(n: int) =
  nodeCount = n
  stride = n + 1
  hasInit = false
  let cellCount = stride * stride
  if outPos.len < cellCount:
    outPos = newSeq[uint16](cellCount)
    inPos = newSeq[uint16](cellCount)
  else:
    zeroMem(addr(outPos[0]), cellCount * sizeof(uint16))
    zeroMem(addr(inPos[0]), cellCount * sizeof(uint16))
  if outAdj.len < stride:
    outAdj.setLen(stride)
    inAdj.setLen(stride)
  for idx in 1 .. n:
    outAdj[idx].setLen(0)
    inAdj[idx].setLen(0)
  if dist.len < stride:
    dist.setLen(stride)
    parent.setLen(stride)
    state.setLen(stride)
  needCheckOrphan.setLen(0)
  improvedEdges.setLen(0)
  orphans.setLen(0)

proc getEdgeWeight(u, v: int): int {.inline.} =
  let idx1 = int(outPos[u * stride + v])
  if idx1 == 0:
    return 0
  result = int(outAdj[u][idx1 - 1]) shr maxWeightShift

proc setEdge(u, v, w: int): int =
  let outKey = u * stride + v
  let idx1 = int(outPos[outKey])
  let packedOut = int32((w shl maxWeightShift) or v)
  let packedIn = int32((w shl maxWeightShift) or u)
  if idx1 != 0:
    let prev = int(outAdj[u][idx1 - 1]) shr maxWeightShift
    outAdj[u][idx1 - 1] = packedOut
    let inIdx1 = int(inPos[v * stride + u])
    inAdj[v][inIdx1 - 1] = packedIn
    return prev
  outAdj[u].add packedOut
  outPos[outKey] = uint16(outAdj[u].len)
  inAdj[v].add packedIn
  inPos[v * stride + u] = uint16(inAdj[v].len)
  result = 0

proc removeEdge(u, v: int): int =
  let outKey = u * stride + v
  let idx1 = int(outPos[outKey])
  if idx1 == 0:
    return 0
  let pos0 = idx1 - 1
  let prev = int(outAdj[u][pos0]) shr maxWeightShift
  let lastOut = outAdj[u].len - 1
  if pos0 != lastOut:
    let movedOut = outAdj[u][lastOut]
    outAdj[u][pos0] = movedOut
    let mv = int(movedOut) and nodeMask
    outPos[u * stride + mv] = uint16(pos0 + 1)
  outAdj[u].setLen(lastOut)
  outPos[outKey] = 0'u16

  let inKey = v * stride + u
  let inIdx1 = int(inPos[inKey])
  let inPos0 = inIdx1 - 1
  let lastIn = inAdj[v].len - 1
  if inPos0 != lastIn:
    let movedIn = inAdj[v][lastIn]
    inAdj[v][inPos0] = movedIn
    let mu = int(movedIn) and nodeMask
    inPos[v * stride + mu] = uint16(inPos0 + 1)
  inAdj[v].setLen(lastIn)
  inPos[inKey] = 0'u16
  result = prev

proc drainHeap() =
  while heapLen > 0:
    let top = heapPop()
    let d = int(top) shr heapShift
    let u = int(top) and heapNodeMask
    if d != int(dist[u]):
      continue
    let deg = outAdj[u].len
    for idx in 0 ..< deg:
      let entry = int(outAdj[u][idx])
      let v = entry and nodeMask
      let nextDist = d + (entry shr maxWeightShift)
      if nextDist < int(dist[v]):
        dist[v] = int32(nextDist)
        parent[v] = int32(u)
        heapPush(nextDist, v)

proc fullDijkstra() =
  for idx in 1 .. nodeCount:
    dist[idx] = int32(infDist)
    parent[idx] = 0'i32
  dist[1] = 0'i32
  heapLen = 0
  heapPush(0, 1)
  drainHeap()

proc seedImprovedEdges() =
  let count = improvedEdges.len
  for idx in 0 ..< count:
    let packed = int(improvedEdges[idx])
    let u = packed shr maxWeightShift
    let v = packed and nodeMask
    let w = getEdgeWeight(u, v)
    if w > 0 and int(dist[u]) < infDist:
      let nextDist = int(dist[u]) + w
      if nextDist < int(dist[v]):
        dist[v] = int32(nextDist)
        parent[v] = int32(u)
        heapPush(nextDist, v)
  improvedEdges.setLen(0)

proc syncDistances() =
  if not hasInit:
    fullDijkstra()
    hasInit = true
    needCheckOrphan.setLen(0)
    improvedEdges.setLen(0)
    return
  if needCheckOrphan.len == 0 and improvedEdges.len == 0:
    return
  orphans.setLen(0)
  let checkCount = needCheckOrphan.len
  if checkCount > 0:
    for idx in 0 ..< checkCount:
      let v = int(needCheckOrphan[idx])
      if v == 1 or int(dist[v]) == infDist:
        continue
      let p = int(parent[v])
      if p != 0:
        let pw = getEdgeWeight(p, v)
        if pw > 0 and int(dist[p]) < infDist and int(dist[p]) + pw == int(dist[v]):
          continue
      let inDeg = inAdj[v].len
      var foundAlt = 0
      let targetDist = int(dist[v])
      for inIdx in 0 ..< inDeg:
        let entry = int(inAdj[v][inIdx])
        let q = entry and nodeMask
        if int(dist[q]) < infDist and int(dist[q]) + (entry shr maxWeightShift) == targetDist:
          foundAlt = q
          break
      if foundAlt != 0:
        parent[v] = int32(foundAlt)
      else:
        orphans.add int32(v)
    needCheckOrphan.setLen(0)

  if orphans.len > 0:
    for idx in 1 .. nodeCount:
      state[idx] = 0'u8
    state[1] = 1'u8
    for idx in 0 ..< orphans.len:
      state[int(orphans[idx])] = 2'u8
    for idx in 1 .. nodeCount:
      if int(dist[idx]) == infDist:
        state[idx] = 2'u8
      elif state[idx] == 0'u8:
        pathStack.setLen(0)
        var cur = idx
        while cur != 0 and state[cur] == 0'u8:
          pathStack.add int32(cur)
          cur = int(parent[cur])
        let resolved = if cur == 0: 2'u8 else: state[cur]
        for sIdx in 0 ..< pathStack.len:
          state[int(pathStack[sIdx])] = resolved
    for idx in 1 .. nodeCount:
      if state[idx] == 2'u8:
        dist[idx] = int32(infDist)
        parent[idx] = 0'i32
    heapLen = 0
    for idx in 1 .. nodeCount:
      if state[idx] == 2'u8:
        var best = infDist
        var bestPar = 0
        let inDeg = inAdj[idx].len
        for inIdx in 0 ..< inDeg:
          let entry = int(inAdj[idx][inIdx])
          let p = entry and nodeMask
          if state[p] == 1'u8 and int(dist[p]) < infDist:
            let cand = int(dist[p]) + (entry shr maxWeightShift)
            if cand < best:
              best = cand
              bestPar = p
        if best < infDist:
          dist[idx] = int32(best)
          parent[idx] = int32(bestPar)
          heapPush(best, idx)
    seedImprovedEdges()
    drainHeap()
  else:
    heapLen = 0
    seedImprovedEdges()
    if heapLen > 0:
      drainHeap()

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  heapData = newSeq[int32](256)
  var n = 0
  var m = 0
  var u = 0
  var v = 0
  var w = 0
  var q = 0
  var cmd = 0
  while readNextInt(inputData, scanPos, n) and readNextInt(inputData, scanPos, m):
    if n == 0 and m == 0:
      break
    resetGraph(n)
    for edgeIdx in 0 ..< m:
      if not (readNextInt(inputData, scanPos, u) and
              readNextInt(inputData, scanPos, v) and
              readNextInt(inputData, scanPos, w)):
        break
      discard setEdge(u, v, w)
    if not readNextInt(inputData, scanPos, q):
      break
    for queryIdx in 0 ..< q:
      if not readNextCmd(inputData, scanPos, cmd):
        break
      if cmd == cmdR:
        if not (readNextInt(inputData, scanPos, u) and readNextInt(inputData, scanPos, v)):
          break
        let prev = removeEdge(u, v)
        if hasInit and prev > 0 and int(parent[v]) == u:
          needCheckOrphan.add int32(v)
      elif cmd == cmdI:
        if not (readNextInt(inputData, scanPos, u) and
                readNextInt(inputData, scanPos, v) and
                readNextInt(inputData, scanPos, w)):
          break
        let prev = setEdge(u, v, w)
        if hasInit:
          if prev > 0 and w > prev and int(parent[v]) == u:
            needCheckOrphan.add int32(v)
          if int(dist[u]) < infDist and int(dist[u]) + w < int(dist[v]):
            improvedEdges.add int32((u shl maxWeightShift) or v)
      elif cmd == cmdP:
        if not readNextInt(inputData, scanPos, v):
          break
        syncDistances()
        let ans = int(dist[v])
        if ans >= infDist:
          outputBuffer.add "-1\n"
        else:
          outputBuffer.add $ans
          outputBuffer.add '\n'
        if outputBuffer.len >= flushBlockBytes:
          stdout.write outputBuffer
          outputBuffer.setLen 0
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
