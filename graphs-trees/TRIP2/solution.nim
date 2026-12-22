{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const lastDigitValue = 57
const noEdge = -1'i32
const noCity = 0'i32
const noBest = high(int32)

proc readAllInput(): string =
  result = newStringOfCap(flushBlockBytes * 4)
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    result.add lineBuffer
    result.add '\n'

proc nextInt(inputData: string, scanPos: var int, parsedValue: var int32): bool =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = int(inputData[scanPos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    scanPos += 1
  if scanPos >= totalLen:
    return false
  var accum = 0
  while scanPos < totalLen:
    let code = int(inputData[scanPos])
    if code < firstDigitValue or code > lastDigitValue:
      break
    accum = accum * 10 + (code - firstDigitValue)
    scanPos += 1
  parsedValue = int32(accum)
  return true

proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len >= flushBlockBytes or (forceFlush and outputBuffer.len > 0):
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendAnswer(outputBuffer: var string, caseIndex: int, possible: bool,
                  firstEdge: int32, secondEdge: int32) =
  outputBuffer.add "Case "
  outputBuffer.add $caseIndex
  if possible:
    outputBuffer.add ": YES\n"
    outputBuffer.add $firstEdge
    outputBuffer.add ' '
    outputBuffer.add $secondEdge
    outputBuffer.add '\n'
  else:
    outputBuffer.add ": NO\n"
  flushBuffer(outputBuffer, false)

type GraphState = object
  head: seq[int32]
  degree: seq[int32]
  edgeTo: seq[int32]
  edgeNext: seq[int32]
  oddTag: seq[int8]
  visitStamp: seq[int32]
  queue: seq[int32]
  tin: seq[int32]
  low: seq[int32]
  parent: seq[int32]
  parentHalfEdge: seq[int32]
  activeChild: seq[int32]
  upTo: seq[int32]
  sepEdges: seq[int32]
  hasSepChild: seq[bool]
  onPathChild: seq[int32]
  curEdge: seq[int32]
  stackNodes: seq[int32]
  edgeFromStart: seq[int32]
  stampCounter: int32

proc ensureVertexCap(state: var GraphState, vertexCount: int) =
  let needed = vertexCount + 2
  if state.head.len < needed:
    state.head.setLen needed
    state.degree.setLen needed
    state.oddTag.setLen needed
    state.visitStamp.setLen needed
    state.queue.setLen needed
    state.tin.setLen needed
    state.low.setLen needed
    state.parent.setLen needed
    state.parentHalfEdge.setLen needed
    state.activeChild.setLen needed
    state.upTo.setLen needed
    state.sepEdges.setLen needed
    state.hasSepChild.setLen needed
    state.onPathChild.setLen needed
    state.curEdge.setLen needed
    state.stackNodes.setLen needed
    state.edgeFromStart.setLen needed

proc ensureEdgeCap(state: var GraphState, edgeCount: int) =
  let needed = edgeCount * 2 + 2
  if state.edgeTo.len < needed:
    state.edgeTo.setLen needed
    state.edgeNext.setLen needed

proc isConnectedWithoutPair(state: var GraphState, vertexCount: int,
                            skipFirst: int32, skipSecond: int32): bool =
  state.stampCounter += 1
  if state.stampCounter == noBest:
    for city in 1 .. vertexCount:
      state.visitStamp[city] = 0
    state.stampCounter = 1
  let mark = state.stampCounter
  var queueHead = 0
  var queueTail = 0
  state.visitStamp[1] = mark
  state.queue[queueTail] = 1
  queueTail += 1
  while queueHead < queueTail:
    let curCity = state.queue[queueHead]
    queueHead += 1
    var halfIdx = state.head[curCity]
    while halfIdx != noEdge:
      let edgeId = (halfIdx shr 1) + 1
      if edgeId != skipFirst and edgeId != skipSecond:
        let nextCity = state.edgeTo[halfIdx]
        if state.visitStamp[nextCity] != mark:
          state.visitStamp[nextCity] = mark
          state.queue[queueTail] = nextCity
          queueTail += 1
      halfIdx = state.edgeNext[halfIdx]
  return queueTail == vertexCount

proc solveFourOdd(state: var GraphState, vertexCount: int, edgeCount: int,
                  oddCities: array[4, int32],
                  bestFirst: var int32, bestSecond: var int32): bool =
  for slot in 0 .. 3:
    state.oddTag[oddCities[slot]] = int8(slot + 1)
  var pairEdge: array[16, int32]
  for edgeIdx in 0 ..< edgeCount:
    let halfZero = edgeIdx shl 1
    let tagFirst = int(state.oddTag[state.edgeTo[halfZero or 1]])
    let tagSecond = int(state.oddTag[state.edgeTo[halfZero]])
    if tagFirst != 0 and tagSecond != 0:
      let edgeId = int32(edgeIdx + 1)
      pairEdge[(tagFirst - 1) * 4 + (tagSecond - 1)] = edgeId
      pairEdge[(tagSecond - 1) * 4 + (tagFirst - 1)] = edgeId
  for slot in 0 .. 3:
    state.oddTag[oddCities[slot]] = 0
  const pairingLeft = [0, 0, 0]
  const pairingRight = [1, 2, 3]
  const otherLeft = [2, 1, 1]
  const otherRight = [3, 3, 2]
  var candFirst: array[3, int32]
  var candSecond: array[3, int32]
  var candCount = 0
  for pairIdx in 0 .. 2:
    let idFirst = pairEdge[pairingLeft[pairIdx] * 4 + pairingRight[pairIdx]]
    let idSecond = pairEdge[otherLeft[pairIdx] * 4 + otherRight[pairIdx]]
    if idFirst != 0 and idSecond != 0:
      var lowId = idFirst
      var highId = idSecond
      if lowId > highId:
        swap(lowId, highId)
      candFirst[candCount] = lowId
      candSecond[candCount] = highId
      candCount += 1
  for outerIdx in 0 ..< candCount:
    for innerIdx in outerIdx + 1 ..< candCount:
      if candFirst[innerIdx] < candFirst[outerIdx] or
         (candFirst[innerIdx] == candFirst[outerIdx] and candSecond[innerIdx] < candSecond[outerIdx]):
        swap(candFirst[outerIdx], candFirst[innerIdx])
        swap(candSecond[outerIdx], candSecond[innerIdx])
  for candIdx in 0 ..< candCount:
    if isConnectedWithoutPair(state, vertexCount, candFirst[candIdx], candSecond[candIdx]):
      bestFirst = candFirst[candIdx]
      bestSecond = candSecond[candIdx]
      return true
  return false

proc solveTwoOdd(state: var GraphState, vertexCount: int,
                 startCity: int32, targetCity: int32,
                 bestFirst: var int32, bestSecond: var int32): bool =
  for city in 1 .. vertexCount:
    state.tin[city] = 0
    state.low[city] = 0
    state.parent[city] = noCity
    state.parentHalfEdge[city] = noEdge
    state.activeChild[city] = noCity
    state.upTo[city] = 0
    state.sepEdges[city] = 0
    state.hasSepChild[city] = false
    state.onPathChild[city] = noCity
    state.curEdge[city] = state.head[city]
  var stackTop = 0
  state.stackNodes[0] = startCity
  var timer: int32 = 1
  state.tin[startCity] = 1
  state.low[startCity] = 1
  var visitedCount = 1
  var hasBridge = false
  while stackTop >= 0:
    let curCity = state.stackNodes[stackTop]
    let halfIdx = state.curEdge[curCity]
    if halfIdx == noEdge:
      stackTop -= 1
      if curCity != startCity:
        let parCity = state.parent[curCity]
        if state.low[curCity] < state.low[parCity]:
          state.low[parCity] = state.low[curCity]
        if state.low[curCity] > state.tin[parCity]:
          hasBridge = true
          break
        if state.low[curCity] >= state.tin[parCity]:
          state.hasSepChild[parCity] = true
          state.sepEdges[parCity] += state.upTo[curCity]
      continue
    state.curEdge[curCity] = state.edgeNext[halfIdx]
    if halfIdx == state.parentHalfEdge[curCity]:
      continue
    let nextCity = state.edgeTo[halfIdx]
    if state.tin[nextCity] == 0:
      timer += 1
      state.tin[nextCity] = timer
      state.low[nextCity] = timer
      state.parent[nextCity] = curCity
      state.parentHalfEdge[nextCity] = halfIdx xor 1
      state.activeChild[curCity] = nextCity
      state.upTo[nextCity] = 1
      visitedCount += 1
      stackTop += 1
      state.stackNodes[stackTop] = nextCity
    elif state.tin[nextCity] < state.tin[curCity]:
      if state.tin[nextCity] < state.low[curCity]:
        state.low[curCity] = state.tin[nextCity]
      let childCity = state.activeChild[nextCity]
      state.upTo[childCity] += 1
  if visitedCount != vertexCount or hasBridge:
    return false
  var traceCity = targetCity
  while traceCity != startCity:
    let parCity = state.parent[traceCity]
    state.onPathChild[parCity] = traceCity
    traceCity = parCity
  var halfIdx = state.head[startCity]
  while halfIdx != noEdge:
    state.edgeFromStart[state.edgeTo[halfIdx]] = (halfIdx shr 1) + 1
    halfIdx = state.edgeNext[halfIdx]
  bestFirst = noBest
  bestSecond = noBest
  halfIdx = state.head[targetCity]
  while halfIdx != noEdge:
    let midCity = state.edgeTo[halfIdx]
    let firstId = state.edgeFromStart[midCity]
    if firstId != 0:
      let secondId = (halfIdx shr 1) + 1
      var valid = true
      if state.degree[midCity] == 2:
        valid = false
      elif state.hasSepChild[midCity]:
        let pathChild = state.onPathChild[midCity]
        let targetInUp = (pathChild == noCity) or (state.low[pathChild] < state.tin[midCity])
        if targetInUp and (state.degree[midCity] - state.sepEdges[midCity] == 2):
          valid = false
      if valid:
        var lowId = firstId
        var highId = secondId
        if lowId > highId:
          swap(lowId, highId)
        if lowId < bestFirst or (lowId == bestFirst and highId < bestSecond):
          bestFirst = lowId
          bestSecond = highId
    halfIdx = state.edgeNext[halfIdx]
  halfIdx = state.head[startCity]
  while halfIdx != noEdge:
    state.edgeFromStart[state.edgeTo[halfIdx]] = 0
    halfIdx = state.edgeNext[halfIdx]
  return bestFirst != noBest

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes * 2)
  var state: GraphState
  var rawVertexCount: int32 = 0
  var rawEdgeCount: int32 = 0
  var caseIndex = 0
  while nextInt(inputData, scanPos, rawVertexCount):
    if not nextInt(inputData, scanPos, rawEdgeCount):
      break
    caseIndex += 1
    let vertexCount = int(rawVertexCount)
    let edgeCount = int(rawEdgeCount)
    if edgeCount < vertexCount + 2:
      var dummyCity: int32 = 0
      for edgeIdx in 0 ..< edgeCount:
        discard nextInt(inputData, scanPos, dummyCity)
        discard nextInt(inputData, scanPos, dummyCity)
      appendAnswer(outputBuffer, caseIndex, false, 0, 0)
      continue
    ensureVertexCap(state, vertexCount)
    ensureEdgeCap(state, edgeCount)
    for city in 1 .. vertexCount:
      state.head[city] = noEdge
      state.degree[city] = 0
    for edgeIdx in 0 ..< edgeCount:
      var firstCity: int32 = 0
      var secondCity: int32 = 0
      discard nextInt(inputData, scanPos, firstCity)
      discard nextInt(inputData, scanPos, secondCity)
      let halfZero = int32(edgeIdx shl 1)
      let halfOne = halfZero or 1
      state.edgeTo[halfZero] = secondCity
      state.edgeNext[halfZero] = state.head[firstCity]
      state.head[firstCity] = halfZero
      state.edgeTo[halfOne] = firstCity
      state.edgeNext[halfOne] = state.head[secondCity]
      state.head[secondCity] = halfOne
      state.degree[firstCity] += 1
      state.degree[secondCity] += 1
    var oddCities: array[4, int32]
    var oddCount = 0
    var minDegreeBad = false
    for city in 1 .. vertexCount:
      let deg = state.degree[city]
      if deg < 2:
        minDegreeBad = true
        break
      if (deg and 1) != 0:
        if oddCount < 4:
          oddCities[oddCount] = int32(city)
        oddCount += 1
    var bestFirst: int32 = 0
    var bestSecond: int32 = 0
    var possible = false
    if not minDegreeBad:
      if oddCount == 4:
        possible = solveFourOdd(state, vertexCount, edgeCount, oddCities, bestFirst, bestSecond)
      elif oddCount == 2:
        possible = solveTwoOdd(state, vertexCount, oddCities[0], oddCities[1], bestFirst, bestSecond)
    appendAnswer(outputBuffer, caseIndex, possible, bestFirst, bestSecond)
  flushBuffer(outputBuffer, true)

main()
