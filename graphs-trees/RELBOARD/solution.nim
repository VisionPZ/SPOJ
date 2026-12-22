{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  MaxNodes = 1000
  MaxWords = 16
  MaxBudgetUnits = 45000000
  ExactDfsLimit = 120000

type
  BitRow = array[MaxWords, uint64]

  GraphData = object
    size: int
    words: int
    hasseOut: array[MaxNodes, seq[int]]
    hasseIn: array[MaxNodes, seq[int]]
    ltMinOut: array[MaxNodes, seq[int]]
    ltMinIn: array[MaxNodes, seq[int]]
    leTrans: array[MaxNodes, BitRow]
    lePredTrans: array[MaxNodes, BitRow]
    ltTrans: array[MaxNodes, BitRow]
    ltPredTrans: array[MaxNodes, BitRow]
    neqAdj: array[MaxNodes, BitRow]
    conflictAdj: array[MaxNodes, BitRow]
    dpLow: array[MaxNodes, int]
    dpHigh: array[MaxNodes, int]
    ltOutDeg: array[MaxNodes, int]
    leOutDeg: array[MaxNodes, int]
    neqDeg: array[MaxNodes, int]
    conflictDeg: array[MaxNodes, int]

  PeelState = object
    alive: array[MaxNodes, bool]
    eligible: array[MaxNodes, bool]
    inHasse: array[MaxNodes, int]
    hassePredSum: array[MaxNodes, int]
    inLt: array[MaxNodes, int]
    eligChildCount: array[MaxNodes, int]
    isMaxElig: array[MaxNodes, bool]
    eligQueue: array[MaxNodes * 4, int]
    maxEligList: array[MaxNodes, int]
    maxEligPos: array[MaxNodes, int]
    maxEligCount: int
    chainNodes: array[MaxNodes, int]
    chainStampArr: array[MaxNodes, int]
    chainStamp: int
    remCount: int
    inQueue: array[MaxNodes, bool]

  SatSolver = object
    litCount: int
    head: array[MaxNodes * 2, int]
    edgeTo: seq[int]
    edgeNext: seq[int]
    edgeCount: int
    disc: array[MaxNodes * 2, int]
    low: array[MaxNodes * 2, int]
    compId: array[MaxNodes * 2, int]
    onStack: array[MaxNodes * 2, bool]
    sccStack: array[MaxNodes * 2, int]
    iterNode: array[MaxNodes * 2, int]
    iterEdge: array[MaxNodes * 2, int]
    timer: int
    sccCount: int

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 64)

  rawN: int
  rawLe: array[MaxNodes, BitRow]
  rawLt: array[MaxNodes, BitRow]
  rawNeq: array[MaxNodes, BitRow]
  rawLeOut: array[MaxNodes, seq[int]]
  rawWords: int

  tarjanDisc: array[MaxNodes, int]
  tarjanLow: array[MaxNodes, int]
  tarjanOnStack: array[MaxNodes, bool]
  tarjanStack: array[MaxNodes, int]
  tarjanIterNode: array[MaxNodes, int]
  tarjanIterIdx: array[MaxNodes, int]
  tarjanTimer: int
  rawCompId: array[MaxNodes, int]
  rawCompCount: int
  nodeToTopo: array[MaxNodes, int]

  fwdGraph: GraphData
  revGraph: GraphData
  peel: PeelState
  sat: SatSolver

  bestLayers: array[MaxNodes, int]
  curLayers: array[MaxNodes, int]
  tmpLayers: array[MaxNodes, int]
  bestScore: int
  lowerBound: int
  workUnits: int
  rngState: uint64

  layerMasks: array[MaxNodes + 2, BitRow]
  layerCounts: array[MaxNodes + 2, int]
  windowNodes: array[MaxNodes, int]
  windowLocal: array[MaxNodes, int]
  windowSatAssign: array[MaxNodes, int]

  dfsNodeCount: int
  dfsFoundBetter: bool
  dfsTargetLimit: int
  dfsAlive: array[124, array[124, bool]]
  dfsElig: array[124, array[124, bool]]
  dfsInHasse: array[124, array[124, int]]
  dfsPredSum: array[124, array[124, int]]
  dfsInLt: array[124, array[124, int]]
  dfsChildCnt: array[124, array[124, int]]
  dfsIsMax: array[124, array[124, bool]]
  dfsMaxList: array[124, array[124, int]]
  dfsMaxPos: array[124, array[124, int]]
  dfsMaxCnt: array[124, int]
  dfsRemCnt: array[124, int]
  dfsCands: array[124, array[124, int]]
  dfsScores: array[124, array[124, int]]

proc popcount64(value: uint64): int {.inline.} =
  var bits = value
  bits = bits - ((bits shr 1) and 0x5555555555555555'u64)
  bits = (bits and 0x3333333333333333'u64) + ((bits shr 2) and 0x3333333333333333'u64)
  bits = (bits + (bits shr 4)) and 0x0f0f0f0f0f0f0f0f'u64
  result = int((bits * 0x0101010101010101'u64) shr 56)

proc ctz64(value: uint64): int {.inline.} =
  let isolated = value and (0'u64 - value)
  var bits = isolated - 1'u64
  result = popcount64(bits)

proc setBit(row: var BitRow, idx: int) {.inline.} =
  row[idx shr 6] = row[idx shr 6] or (1'u64 shl (idx and 63))

proc clearBit(row: var BitRow, idx: int) {.inline.} =
  row[idx shr 6] = row[idx shr 6] and (not (1'u64 shl (idx and 63)))

proc testBit(row: BitRow, idx: int): bool {.inline.} =
  (row[idx shr 6] and (1'u64 shl (idx and 63))) != 0'u64

proc zeroRow(row: var BitRow, words: int) {.inline.} =
  for wordIdx in 0..<words:
    row[wordIdx] = 0'u64

proc nextRand(): uint64 {.inline.} =
  rngState = rngState + 0x9e3779b97f4a7c15'u64
  var mixed = rngState
  mixed = (mixed xor (mixed shr 30)) * 0xbf58476d1ce4e5b9'u64
  mixed = (mixed xor (mixed shr 27)) * 0x94d049bb133111eb'u64
  result = mixed xor (mixed shr 31)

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

proc nextInt(): int {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  var negative = false
  if scanPos < totalLen and inputData[scanPos] == '-':
    negative = true
    inc scanPos
  elif scanPos < totalLen and inputData[scanPos] == '+':
    inc scanPos
  var val = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    val = val * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  if negative: -val else: val

proc appendInt(value: int) =
  var digits: array[24, char]
  var count = 0
  var rem = value
  if rem == 0:
    outputBuffer.add('0')
    return
  while rem > 0:
    let q = rem div 10
    digits[count] = chr(ord('0') + (rem - q * 10))
    rem = q
    inc count
  while count > 0:
    dec count
    outputBuffer.add(digits[count])

proc computeRawSccs() =
  var stackTop = 0
  var callTop = 0
  tarjanTimer = 0
  rawCompCount = 0
  for startNode in 0..<rawN:
    if tarjanDisc[startNode] != 0:
      continue
    inc tarjanTimer
    tarjanDisc[startNode] = tarjanTimer
    tarjanLow[startNode] = tarjanTimer
    tarjanStack[stackTop] = startNode
    inc stackTop
    tarjanOnStack[startNode] = true
    tarjanIterNode[callTop] = startNode
    tarjanIterIdx[callTop] = 0
    inc callTop
    while callTop > 0:
      let topIdx = callTop - 1
      let currNode = tarjanIterNode[topIdx]
      let edgeIdx = tarjanIterIdx[topIdx]
      if edgeIdx < rawLeOut[currNode].len:
        tarjanIterIdx[topIdx] = edgeIdx + 1
        let nextNode = rawLeOut[currNode][edgeIdx]
        if tarjanDisc[nextNode] == 0:
          inc tarjanTimer
          tarjanDisc[nextNode] = tarjanTimer
          tarjanLow[nextNode] = tarjanTimer
          tarjanStack[stackTop] = nextNode
          inc stackTop
          tarjanOnStack[nextNode] = true
          tarjanIterNode[callTop] = nextNode
          tarjanIterIdx[callTop] = 0
          inc callTop
        elif tarjanOnStack[nextNode]:
          if tarjanDisc[nextNode] < tarjanLow[currNode]:
            tarjanLow[currNode] = tarjanDisc[nextNode]
      else:
        dec callTop
        if callTop > 0:
          let parentNode = tarjanIterNode[callTop - 1]
          if tarjanLow[currNode] < tarjanLow[parentNode]:
            tarjanLow[parentNode] = tarjanLow[currNode]
        if tarjanLow[currNode] == tarjanDisc[currNode]:
          while true:
            dec stackTop
            let popped = tarjanStack[stackTop]
            tarjanOnStack[popped] = false
            rawCompId[popped] = rawCompCount
            if popped == currNode:
              break
          inc rawCompCount

proc finalizeGraph(graph: var GraphData) =
  let size = graph.size
  let words = graph.words
  var rawLeCopy: array[MaxNodes, BitRow]
  var rawLtCopy: array[MaxNodes, BitRow]
  for rowIdx in 0..<size:
    rawLeCopy[rowIdx] = graph.leTrans[rowIdx]
    rawLtCopy[rowIdx] = graph.conflictAdj[rowIdx]
    zeroRow(graph.leTrans[rowIdx], words)
    zeroRow(graph.lePredTrans[rowIdx], words)
    zeroRow(graph.ltPredTrans[rowIdx], words)
    zeroRow(graph.ltTrans[rowIdx], words)
    zeroRow(graph.conflictAdj[rowIdx], words)
    graph.hasseOut[rowIdx].setLen(0)
    graph.hasseIn[rowIdx].setLen(0)
    graph.ltMinOut[rowIdx].setLen(0)
    graph.ltMinIn[rowIdx].setLen(0)

  for u in countdown(size - 1, 0):
    for wordIdx in 0..<words:
      var bits = rawLeCopy[u][wordIdx]
      while bits != 0'u64:
        let bitPos = ctz64(bits)
        bits = bits and (bits - 1'u64)
        let v = (wordIdx shl 6) + bitPos
        if v <= u:
          continue
        if not testBit(graph.leTrans[u], v):
          graph.hasseOut[u].add(v)
          graph.hasseIn[v].add(u)
          setBit(graph.leTrans[u], v)
          for mergeWord in 0..<words:
            graph.leTrans[u][mergeWord] = graph.leTrans[u][mergeWord] or graph.leTrans[v][mergeWord]

  var ltDirect: array[MaxNodes, BitRow]
  for u in 0..<size:
    for wordIdx in 0..<words:
      ltDirect[u][wordIdx] = rawLtCopy[u][wordIdx] or (graph.leTrans[u][wordIdx] and graph.neqAdj[u][wordIdx])

  for u in countdown(size - 1, 0):
    graph.ltTrans[u] = ltDirect[u]
    for wordIdx in 0..<words:
      var bits = ltDirect[u][wordIdx]
      while bits != 0'u64:
        let bitPos = ctz64(bits)
        bits = bits and (bits - 1'u64)
        let v = (wordIdx shl 6) + bitPos
        for mergeWord in 0..<words:
          graph.ltTrans[u][mergeWord] = graph.ltTrans[u][mergeWord] or graph.leTrans[v][mergeWord]
    for nextNode in graph.hasseOut[u]:
      for mergeWord in 0..<words:
        graph.ltTrans[u][mergeWord] = graph.ltTrans[u][mergeWord] or graph.ltTrans[nextNode][mergeWord]

  for u in 0..<size:
    for wordIdx in 0..<words:
      var leBits = graph.leTrans[u][wordIdx]
      while leBits != 0'u64:
        let bitPos = ctz64(leBits)
        leBits = leBits and (leBits - 1'u64)
        let v = (wordIdx shl 6) + bitPos
        setBit(graph.lePredTrans[v], u)
      var ltBits = graph.ltTrans[u][wordIdx]
      while ltBits != 0'u64:
        let bitPos = ctz64(ltBits)
        ltBits = ltBits and (ltBits - 1'u64)
        let v = (wordIdx shl 6) + bitPos
        setBit(graph.ltPredTrans[v], u)

  var minMask: BitRow
  for u in 0..<size:
    minMask = graph.ltTrans[u]
    for succNode in graph.hasseOut[u]:
      for wordIdx in 0..<words:
        minMask[wordIdx] = minMask[wordIdx] and (not graph.ltTrans[succNode][wordIdx])
    for wordIdx in 0..<words:
      var ltBits = graph.ltTrans[u][wordIdx]
      while ltBits != 0'u64:
        let bitPos = ctz64(ltBits)
        ltBits = ltBits and (ltBits - 1'u64)
        let succNode = (wordIdx shl 6) + bitPos
        for clearWord in 0..<words:
          minMask[clearWord] = minMask[clearWord] and (not graph.leTrans[succNode][clearWord])
    for wordIdx in 0..<words:
      var bits = minMask[wordIdx]
      while bits != 0'u64:
        let bitPos = ctz64(bits)
        bits = bits and (bits - 1'u64)
        let v = (wordIdx shl 6) + bitPos
        graph.ltMinOut[u].add(v)
        graph.ltMinIn[v].add(u)

  for u in 0..<size:
    var ltOutCnt = 0
    var leOutCnt = 0
    var neqCnt = 0
    var confCnt = 0
    for wordIdx in 0..<words:
      let confWord = graph.ltTrans[u][wordIdx] or graph.ltPredTrans[u][wordIdx] or graph.neqAdj[u][wordIdx]
      graph.conflictAdj[u][wordIdx] = confWord
      ltOutCnt += popcount64(graph.ltTrans[u][wordIdx])
      leOutCnt += popcount64(graph.leTrans[u][wordIdx])
      neqCnt += popcount64(graph.neqAdj[u][wordIdx])
      confCnt += popcount64(confWord)
    graph.ltOutDeg[u] = ltOutCnt
    graph.leOutDeg[u] = leOutCnt
    graph.neqDeg[u] = neqCnt
    graph.conflictDeg[u] = confCnt

  for u in 0..<size:
    var bestVal = 1
    for prevNode in graph.hasseIn[u]:
      if graph.dpLow[prevNode] > bestVal:
        bestVal = graph.dpLow[prevNode]
    for prevNode in graph.ltMinIn[u]:
      if graph.dpLow[prevNode] + 1 > bestVal:
        bestVal = graph.dpLow[prevNode] + 1
    graph.dpLow[u] = bestVal

  for u in countdown(size - 1, 0):
    var bestVal = 1
    for nextNode in graph.hasseOut[u]:
      if graph.dpHigh[nextNode] > bestVal:
        bestVal = graph.dpHigh[nextNode]
    for nextNode in graph.ltMinOut[u]:
      if graph.dpHigh[nextNode] + 1 > bestVal:
        bestVal = graph.dpHigh[nextNode] + 1
    graph.dpHigh[u] = bestVal

proc buildGraphFromMatrix(graph: var GraphData, compCount: int) =
  graph.size = compCount
  graph.words = (compCount + 63) shr 6
  for u in 0..<compCount:
    zeroRow(graph.leTrans[u], graph.words)
    zeroRow(graph.conflictAdj[u], graph.words)
    zeroRow(graph.neqAdj[u], graph.words)
  for rowIdx in 0..<rawN:
    let u = nodeToTopo[rowIdx]
    for wordIdx in 0..<rawWords:
      var bits = rawLe[rowIdx][wordIdx]
      while bits != 0'u64:
        let bitPos = ctz64(bits)
        bits = bits and (bits - 1'u64)
        let colIdx = (wordIdx shl 6) + bitPos
        let v = nodeToTopo[colIdx]
        if u < v:
          setBit(graph.leTrans[u], v)
      var ltBits = rawLt[rowIdx][wordIdx]
      while ltBits != 0'u64:
        let bitPos = ctz64(ltBits)
        ltBits = ltBits and (ltBits - 1'u64)
        let colIdx = (wordIdx shl 6) + bitPos
        let v = nodeToTopo[colIdx]
        if u < v:
          setBit(graph.conflictAdj[u], v)
          setBit(graph.leTrans[u], v)
      var neqBits = rawNeq[rowIdx][wordIdx]
      while neqBits != 0'u64:
        let bitPos = ctz64(neqBits)
        neqBits = neqBits and (neqBits - 1'u64)
        let colIdx = (wordIdx shl 6) + bitPos
        let v = nodeToTopo[colIdx]
        if u != v:
          setBit(graph.neqAdj[u], v)
  finalizeGraph(graph)

proc buildReversedGraph(src: GraphData, dst: var GraphData) =
  let size = src.size
  let words = src.words
  dst.size = size
  dst.words = words
  for u in 0..<size:
    zeroRow(dst.leTrans[u], words)
    zeroRow(dst.conflictAdj[u], words)
    zeroRow(dst.neqAdj[u], words)
  for u in 0..<size:
    let ru = size - 1 - u
    for nextNode in src.hasseOut[u]:
      let rv = size - 1 - nextNode
      setBit(dst.leTrans[rv], ru)
    for nextNode in src.ltMinOut[u]:
      let rv = size - 1 - nextNode
      setBit(dst.conflictAdj[rv], ru)
      setBit(dst.leTrans[rv], ru)
    for wordIdx in 0..<words:
      var bits = src.neqAdj[u][wordIdx]
      while bits != 0'u64:
        let bitPos = ctz64(bits)
        bits = bits and (bits - 1'u64)
        let other = (wordIdx shl 6) + bitPos
        setBit(dst.neqAdj[ru], size - 1 - other)
  finalizeGraph(dst)

proc computeLowerBoundClique(graph: GraphData): int =
  let size = graph.size
  let words = graph.words
  var order: array[MaxNodes, int]
  for u in 0..<size:
    order[u] = u
  for idx in 1..<size:
    let key = order[idx]
    let keyDeg = graph.conflictDeg[key]
    var pos = idx - 1
    while pos >= 0 and graph.conflictDeg[order[pos]] < keyDeg:
      order[pos + 1] = order[pos]
      dec pos
    order[pos + 1] = key

  var bestClique = 1
  let starts = min(size, 40)
  var cand: BitRow
  for sIdx in 0..<starts:
    let startNode = order[sIdx]
    cand = graph.conflictAdj[startNode]
    var cliqueSize = 1
    while true:
      var remCnt = 0
      var pickNode = -1
      var pickDeg = -1
      for wordIdx in 0..<words:
        var bits = cand[wordIdx]
        while bits != 0'u64:
          let bitPos = ctz64(bits)
          bits = bits and (bits - 1'u64)
          let node = (wordIdx shl 6) + bitPos
          inc remCnt
          let deg = graph.conflictDeg[node]
          if deg > pickDeg:
            pickDeg = deg
            pickNode = node
      if pickNode == -1 or cliqueSize + remCnt <= bestClique:
        break
      inc cliqueSize
      for wordIdx in 0..<words:
        cand[wordIdx] = cand[wordIdx] and graph.conflictAdj[pickNode][wordIdx]
    if cliqueSize > bestClique:
      bestClique = cliqueSize
  result = bestClique

proc satInit(litCount: int) =
  sat.litCount = litCount
  sat.edgeCount = 0
  for idx in 0..<litCount:
    sat.head[idx] = -1
    sat.disc[idx] = 0
    sat.compId[idx] = -1
    sat.onStack[idx] = false

proc satAddEdge(fromLit, toLit: int) {.inline.} =
  if sat.edgeCount >= sat.edgeTo.len:
    let newCap = max(sat.edgeTo.len * 2, 1024)
    sat.edgeTo.setLen(newCap)
    sat.edgeNext.setLen(newCap)
  sat.edgeTo[sat.edgeCount] = toLit
  sat.edgeNext[sat.edgeCount] = sat.head[fromLit]
  sat.head[fromLit] = sat.edgeCount
  inc sat.edgeCount

proc satSolve(assignOut: var array[MaxNodes, int], varCount: int): bool =
  let litCount = sat.litCount
  var stackTop = 0
  var callTop = 0
  sat.timer = 0
  sat.sccCount = 0
  for startLit in 0..<litCount:
    if sat.disc[startLit] != 0:
      continue
    inc sat.timer
    sat.disc[startLit] = sat.timer
    sat.low[startLit] = sat.timer
    sat.sccStack[stackTop] = startLit
    inc stackTop
    sat.onStack[startLit] = true
    sat.iterNode[callTop] = startLit
    sat.iterEdge[callTop] = sat.head[startLit]
    inc callTop
    while callTop > 0:
      let topIdx = callTop - 1
      let currLit = sat.iterNode[topIdx]
      let edgeIdx = sat.iterEdge[topIdx]
      if edgeIdx != -1:
        sat.iterEdge[topIdx] = sat.edgeNext[edgeIdx]
        let nextLit = sat.edgeTo[edgeIdx]
        if sat.disc[nextLit] == 0:
          inc sat.timer
          sat.disc[nextLit] = sat.timer
          sat.low[nextLit] = sat.timer
          sat.sccStack[stackTop] = nextLit
          inc stackTop
          sat.onStack[nextLit] = true
          sat.iterNode[callTop] = nextLit
          sat.iterEdge[callTop] = sat.head[nextLit]
          inc callTop
        elif sat.onStack[nextLit]:
          if sat.disc[nextLit] < sat.low[currLit]:
            sat.low[currLit] = sat.disc[nextLit]
      else:
        dec callTop
        if callTop > 0:
          let parentLit = sat.iterNode[callTop - 1]
          if sat.low[currLit] < sat.low[parentLit]:
            sat.low[parentLit] = sat.low[currLit]
        if sat.low[currLit] == sat.disc[currLit]:
          while true:
            dec stackTop
            let popped = sat.sccStack[stackTop]
            sat.onStack[popped] = false
            sat.compId[popped] = sat.sccCount
            if popped == currLit:
              break
          inc sat.sccCount
  for varIdx in 0..<varCount:
    let falseComp = sat.compId[varIdx shl 1]
    let trueComp = sat.compId[(varIdx shl 1) or 1]
    if falseComp == trueComp:
      return false
    if trueComp < falseComp:
      assignOut[varIdx] = 1
    else:
      assignOut[varIdx] = 0
  return true

proc checkTwoColorable(nodesCount: int, nodes: array[MaxNodes, int], assignOut: var array[MaxNodes, int]): bool =
  satInit(nodesCount * 2)
  for idxA in 0..<nodesCount:
    let u = nodes[idxA]
    for idxB in (idxA + 1)..<nodesCount:
      let v = nodes[idxB]
      if testBit(fwdGraph.ltTrans[u], v):
        satAddEdge((idxA shl 1) or 1, idxA shl 1)
        satAddEdge(idxB shl 1, (idxB shl 1) or 1)
      elif testBit(fwdGraph.leTrans[u], v):
        satAddEdge((idxA shl 1) or 1, (idxB shl 1) or 1)
        satAddEdge(idxB shl 1, idxA shl 1)
      elif testBit(fwdGraph.neqAdj[u], v):
        satAddEdge(idxA shl 1, (idxB shl 1) or 1)
        satAddEdge(idxB shl 1, (idxA shl 1) or 1)
        satAddEdge((idxA shl 1) or 1, idxB shl 1)
        satAddEdge((idxB shl 1) or 1, idxA shl 1)
  return satSolve(assignOut, nodesCount)

proc peelAddMaxElig(node: int) {.inline.} =
  if not peel.isMaxElig[node]:
    peel.isMaxElig[node] = true
    peel.maxEligPos[node] = peel.maxEligCount
    peel.maxEligList[peel.maxEligCount] = node
    inc peel.maxEligCount

proc peelRemoveMaxElig(node: int) {.inline.} =
  if peel.isMaxElig[node]:
    peel.isMaxElig[node] = false
    let pos = peel.maxEligPos[node]
    dec peel.maxEligCount
    if pos < peel.maxEligCount:
      let swapped = peel.maxEligList[peel.maxEligCount]
      peel.maxEligList[pos] = swapped
      peel.maxEligPos[swapped] = pos

proc peelInit(graph: GraphData) =
  let size = graph.size
  peel.remCount = size
  peel.maxEligCount = 0
  peel.chainStamp = 0
  var qTail = 0
  for u in 0..<size:
    peel.alive[u] = true
    peel.eligible[u] = false
    peel.isMaxElig[u] = false
    peel.inQueue[u] = false
    peel.eligChildCount[u] = 0
    peel.chainStampArr[u] = 0
    peel.inHasse[u] = graph.hasseIn[u].len
    var predSum = 0
    for predNode in graph.hasseIn[u]:
      predSum += predNode
    peel.hassePredSum[u] = predSum
    peel.inLt[u] = graph.ltMinIn[u].len
    if peel.inLt[u] == 0 and peel.inHasse[u] == 0:
      peel.eligQueue[qTail] = u
      peel.inQueue[u] = true
      inc qTail
  var qHead = 0
  while qHead < qTail:
    let currNode = peel.eligQueue[qHead]
    inc qHead
    peel.inQueue[currNode] = false
    if not peel.alive[currNode] or peel.eligible[currNode] or peel.inLt[currNode] != 0:
      continue
    var canBeElig = false
    var parentElig = -1
    if peel.inHasse[currNode] == 0:
      canBeElig = true
    elif peel.inHasse[currNode] == 1:
      let predNode = peel.hassePredSum[currNode]
      if peel.eligible[predNode]:
        canBeElig = true
        parentElig = predNode
    if canBeElig:
      peel.eligible[currNode] = true
      if parentElig != -1:
        inc peel.eligChildCount[parentElig]
        peelRemoveMaxElig(parentElig)
      if peel.eligChildCount[currNode] == 0:
        peelAddMaxElig(currNode)
      for succNode in graph.hasseOut[currNode]:
        if peel.alive[succNode] and not peel.eligible[succNode] and peel.inLt[succNode] == 0 and peel.inHasse[succNode] == 1:
          if not peel.inQueue[succNode]:
            peel.eligQueue[qTail] = succNode
            peel.inQueue[succNode] = true
            inc qTail

proc collectChain(node: int): int {.inline.} =
  var lenCount = 0
  var curr = node
  while true:
    peel.chainNodes[lenCount] = curr
    inc lenCount
    if peel.inHasse[curr] == 0:
      break
    curr = peel.hassePredSum[curr]
  result = lenCount

proc peelChain(graph: GraphData, topNode: int, layerVal: int, outLayers: var array[MaxNodes, int]): int =
  let chainLen = collectChain(topNode)
  var qTail = 0
  for idx in 0..<chainLen:
    let currNode = peel.chainNodes[idx]
    outLayers[currNode] = layerVal
    peel.alive[currNode] = false
    peel.eligible[currNode] = false
    peelRemoveMaxElig(currNode)
    dec peel.remCount
    for succNode in graph.hasseOut[currNode]:
      if peel.alive[succNode]:
        dec peel.inHasse[succNode]
        peel.hassePredSum[succNode] -= currNode
        if peel.inLt[succNode] == 0 and peel.inHasse[succNode] <= 1 and not peel.eligible[succNode]:
          if not peel.inQueue[succNode]:
            peel.eligQueue[qTail] = succNode
            peel.inQueue[succNode] = true
            inc qTail
    for succNode in graph.ltMinOut[currNode]:
      if peel.alive[succNode]:
        dec peel.inLt[succNode]
        if peel.inLt[succNode] == 0 and peel.inHasse[succNode] <= 1 and not peel.eligible[succNode]:
          if not peel.inQueue[succNode]:
            peel.eligQueue[qTail] = succNode
            peel.inQueue[succNode] = true
            inc qTail
  var qHead = 0
  while qHead < qTail:
    let currNode = peel.eligQueue[qHead]
    inc qHead
    peel.inQueue[currNode] = false
    if not peel.alive[currNode] or peel.eligible[currNode] or peel.inLt[currNode] != 0:
      continue
    var canBeElig = false
    var parentElig = -1
    if peel.inHasse[currNode] == 0:
      canBeElig = true
    elif peel.inHasse[currNode] == 1:
      let predNode = peel.hassePredSum[currNode]
      if peel.eligible[predNode]:
        canBeElig = true
        parentElig = predNode
    if canBeElig:
      peel.eligible[currNode] = true
      if parentElig != -1:
        inc peel.eligChildCount[parentElig]
        peelRemoveMaxElig(parentElig)
      if peel.eligChildCount[currNode] == 0:
        peelAddMaxElig(currNode)
      for succNode in graph.hasseOut[currNode]:
        if peel.alive[succNode] and not peel.eligible[succNode] and peel.inLt[succNode] == 0 and peel.inHasse[succNode] == 1:
          if not peel.inQueue[succNode]:
            peel.eligQueue[qTail] = succNode
            peel.inQueue[succNode] = true
            inc qTail
  result = chainLen

proc isForcedChain(graph: GraphData, topNode: int): bool =
  inc peel.chainStamp
  let stamp = peel.chainStamp
  let chainLen = collectChain(topNode)
  workUnits += chainLen * 2 + 4
  for idx in 0..<chainLen:
    peel.chainStampArr[peel.chainNodes[idx]] = stamp
  for idx in 0..<chainLen:
    let currNode = peel.chainNodes[idx]
    for succNode in graph.hasseOut[currNode]:
      if peel.alive[succNode] and peel.chainStampArr[succNode] != stamp:
        if not testBit(graph.ltTrans[currNode], succNode):
          return false
  return true

proc scoreCandidate(graph: GraphData, topNode: int, strategy: int, noiseMag: int): int =
  let chainLen = collectChain(topNode)
  inc peel.chainStamp
  let stamp = peel.chainStamp
  workUnits += chainLen * 4 + 8
  var maxHigh = 0
  var sumHigh = 0
  var sumLtDeg = 0
  var sumLeDeg = 0
  var sumNeqDeg = 0
  for idx in 0..<chainLen:
    let node = peel.chainNodes[idx]
    peel.chainStampArr[node] = stamp
    if graph.dpHigh[node] > maxHigh:
      maxHigh = graph.dpHigh[node]
    sumHigh += graph.dpHigh[node]
    sumLtDeg += graph.ltOutDeg[node]
    sumLeDeg += graph.leOutDeg[node]
    sumNeqDeg += graph.neqDeg[node]
  var unlockCount = 0
  var weakOutCount = 0
  if strategy >= 3:
    for idx in 0..<chainLen:
      let node = peel.chainNodes[idx]
      for succNode in graph.hasseOut[node]:
        if peel.alive[succNode] and peel.chainStampArr[succNode] != stamp:
          if peel.inHasse[succNode] == 1 and peel.inLt[succNode] == 0:
            inc unlockCount
          if not testBit(graph.ltTrans[node], succNode):
            inc weakOutCount
      for succNode in graph.ltMinOut[node]:
        if peel.alive[succNode] and peel.inLt[succNode] == 1:
          inc unlockCount
  var baseScore = 0
  case strategy
  of 0:
    baseScore = chainLen * 10000 + maxHigh * 10 + (sumLtDeg shr 2)
  of 1:
    baseScore = maxHigh * 10000 + chainLen * 100 + sumLtDeg
  of 2:
    baseScore = sumHigh * 100 + chainLen * 50 + sumLtDeg
  of 3:
    baseScore = chainLen * 1000 + unlockCount * 2000 - weakOutCount * 500 + maxHigh * 50
  of 4:
    baseScore = unlockCount * 5000 + chainLen * 500 + maxHigh * 200 - weakOutCount * 800
  of 5:
    baseScore = maxHigh * 5000 + unlockCount * 1000 + chainLen * 300 - weakOutCount * 400
  of 6:
    baseScore = sumNeqDeg * 20 + chainLen * 5000 + maxHigh * 100
  of 7:
    baseScore = sumLtDeg * 30 + sumLeDeg * 5 + chainLen * 1500 + maxHigh * 100
  of 8:
    baseScore = chainLen * 10000 - weakOutCount * 4000 - sumLeDeg * 2
  of 9:
    baseScore = (sumNeqDeg * 100) div max(chainLen, 1) + chainLen * 2000 - weakOutCount * 1000
  else:
    baseScore = -weakOutCount * 3000 + unlockCount * 2500 + chainLen * 3000
  if noiseMag > 0:
    let randVal = int(nextRand() mod uint64(noiseMag))
    baseScore += randVal
  result = baseScore

proc runPeelRollout(graph: GraphData, reversed: bool, strategy: int, noiseMag: int, limitScore: int, outLayers: var array[MaxNodes, int]): int =
  peelInit(graph)
  var curLayer = 0
  while peel.remCount > 0:
    inc curLayer
    if curLayer >= limitScore:
      return limitScore
    if workUnits >= MaxBudgetUnits and limitScore <= graph.size:
      return limitScore
    var chosen = -1
    if peel.maxEligCount == 1:
      chosen = peel.maxEligList[0]
    else:
      for idx in 0..<peel.maxEligCount:
        let cand = peel.maxEligList[idx]
        if isForcedChain(graph, cand):
          chosen = cand
          break
      if chosen == -1:
        var bestVal = low(int)
        for idx in 0..<peel.maxEligCount:
          let cand = peel.maxEligList[idx]
          let val = scoreCandidate(graph, cand, strategy, noiseMag)
          if val > bestVal:
            bestVal = val
            chosen = cand
    let removed = peelChain(graph, chosen, curLayer, outLayers)
    workUnits += removed * 8 + peel.maxEligCount * 16 + 40
  if reversed:
    let size = graph.size
    for revNode in 0..<size:
      tmpLayers[size - 1 - revNode] = curLayer + 1 - outLayers[revNode]
    for node in 0..<size:
      outLayers[node] = tmpLayers[node]
  result = curLayer

proc rebuildLayerMasks(size: int, maxLayer: int, layers: array[MaxNodes, int]) =
  let words = fwdGraph.words
  for layerVal in 1..maxLayer:
    zeroRow(layerMasks[layerVal], words)
    layerCounts[layerVal] = 0
  for u in 0..<size:
    let layerVal = layers[u]
    setBit(layerMasks[layerVal], u)
    inc layerCounts[layerVal]

proc layerHasConflict(node: int, layerVal: int): bool {.inline.} =
  let words = fwdGraph.words
  for wordIdx in 0..<words:
    if (fwdGraph.neqAdj[node][wordIdx] and layerMasks[layerVal][wordIdx]) != 0'u64:
      return true
  return false

proc tightenLayers(size: int, maxLayer: int, layers: var array[MaxNodes, int]): int =
  rebuildLayerMasks(size, maxLayer, layers)
  var changed = true
  var passes = 0
  while changed and passes < 8:
    changed = false
    inc passes
    for u in 0..<size:
      var lo = 1
      var hi = maxLayer
      for predNode in fwdGraph.hasseIn[u]:
        if layers[predNode] > lo:
          lo = layers[predNode]
      for predNode in fwdGraph.ltMinIn[u]:
        if layers[predNode] + 1 > lo:
          lo = layers[predNode] + 1
      for succNode in fwdGraph.hasseOut[u]:
        if layers[succNode] < hi:
          hi = layers[succNode]
      for succNode in fwdGraph.ltMinOut[u]:
        if layers[succNode] - 1 < hi:
          hi = layers[succNode] - 1
      let oldVal = layers[u]
      let targetHi = min(oldVal - 1, hi)
      if lo <= targetHi:
        for candVal in lo..targetHi:
          if not layerHasConflict(u, candVal):
            clearBit(layerMasks[oldVal], u)
            dec layerCounts[oldVal]
            setBit(layerMasks[candVal], u)
            inc layerCounts[candVal]
            layers[u] = candVal
            changed = true
            break
    for u in countdown(size - 1, 0):
      var lo = 1
      var hi = maxLayer
      for predNode in fwdGraph.hasseIn[u]:
        if layers[predNode] > lo:
          lo = layers[predNode]
      for predNode in fwdGraph.ltMinIn[u]:
        if layers[predNode] + 1 > lo:
          lo = layers[predNode] + 1
      for succNode in fwdGraph.hasseOut[u]:
        if layers[succNode] < hi:
          hi = layers[succNode]
      for succNode in fwdGraph.ltMinOut[u]:
        if layers[succNode] - 1 < hi:
          hi = layers[succNode] - 1
      let oldVal = layers[u]
      let targetLo = max(oldVal + 1, lo)
      if targetLo <= hi:
        for candVal in countdown(hi, targetLo):
          if not layerHasConflict(u, candVal):
            clearBit(layerMasks[oldVal], u)
            dec layerCounts[oldVal]
            setBit(layerMasks[candVal], u)
            inc layerCounts[candVal]
            layers[u] = candVal
            changed = true
            break
  var newMax = 0
  var mapLayer: array[MaxNodes + 2, int]
  for layerVal in 1..maxLayer:
    if layerCounts[layerVal] > 0:
      inc newMax
      mapLayer[layerVal] = newMax
  if newMax < maxLayer:
    for u in 0..<size:
      layers[u] = mapLayer[layers[u]]
  result = newMax

proc trySwapAndTighten(size: int, curMax: int, layers: var array[MaxNodes, int]): int =
  rebuildLayerMasks(size, curMax, layers)
  let words = fwdGraph.words
  for layerVal in 1..<curMax:
    if workUnits >= MaxBudgetUnits:
      break
    var blocked = false
    for wordIdx in 0..<words:
      var bits = layerMasks[layerVal][wordIdx]
      while bits != 0'u64:
        let bitPos = ctz64(bits)
        bits = bits and (bits - 1'u64)
        let u = (wordIdx shl 6) + bitPos
        inc workUnits
        for wIdx in 0..<words:
          if (fwdGraph.leTrans[u][wIdx] and layerMasks[layerVal + 1][wIdx]) != 0'u64:
            blocked = true
            break
        if blocked:
          break
      if blocked:
        break
    if not blocked:
      for u in 0..<size:
        if layers[u] == layerVal:
          layers[u] = layerVal + 1
        elif layers[u] == layerVal + 1:
          layers[u] = layerVal
      let tmpMask = layerMasks[layerVal]
      layerMasks[layerVal] = layerMasks[layerVal + 1]
      layerMasks[layerVal + 1] = tmpMask
      let tmpCnt = layerCounts[layerVal]
      layerCounts[layerVal] = layerCounts[layerVal + 1]
      layerCounts[layerVal + 1] = tmpCnt
  workUnits += size * 4
  result = tightenLayers(size, curMax, layers)

proc compressWithTwoSat(size: int, maxLayer: int, layers: var array[MaxNodes, int]): int =
  var curMax = tightenLayers(size, maxLayer, layers)
  var improved = true
  while improved and curMax > lowerBound and workUnits < MaxBudgetUnits:
    improved = false
    var startLayer = 1
    while startLayer + 2 <= curMax:
      var count = 0
      for u in 0..<size:
        let lv = layers[u]
        if lv >= startLayer and lv <= startLayer + 2:
          windowNodes[count] = u
          windowLocal[u] = count
          inc count
      workUnits += count * count div 8 + count
      if checkTwoColorable(count, windowNodes, windowSatAssign):
        for idx in 0..<count:
          let u = windowNodes[idx]
          layers[u] = startLayer + windowSatAssign[idx]
        for u in 0..<size:
          if layers[u] > startLayer + 2:
            dec layers[u]
        dec curMax
        curMax = tightenLayers(size, curMax, layers)
        improved = true
        break
      inc startLayer
  result = curMax

proc improveBest(candidateScore: int, candidateLayers: array[MaxNodes, int]) =
  if candidateScore < bestScore:
    bestScore = candidateScore
    for u in 0..<fwdGraph.size:
      bestLayers[u] = candidateLayers[u]
    let compressed = compressWithTwoSat(fwdGraph.size, bestScore, bestLayers)
    if compressed < bestScore:
      bestScore = compressed

proc randomShakeAndCompress(size: int, curMax: int, srcLayers: array[MaxNodes, int]): int =
  for u in 0..<size:
    curLayers[u] = srcLayers[u]
  rebuildLayerMasks(size, curMax, curLayers)
  let goUp = (nextRand() and 1'u64) == 0'u64
  if goUp:
    for u in countdown(size - 1, 0):
      var lo = 1
      var hi = curMax
      for predNode in fwdGraph.hasseIn[u]:
        if curLayers[predNode] > lo:
          lo = curLayers[predNode]
      for predNode in fwdGraph.ltMinIn[u]:
        if curLayers[predNode] + 1 > lo:
          lo = curLayers[predNode] + 1
      for succNode in fwdGraph.hasseOut[u]:
        if curLayers[succNode] < hi:
          hi = curLayers[succNode]
      for succNode in fwdGraph.ltMinOut[u]:
        if curLayers[succNode] - 1 < hi:
          hi = curLayers[succNode] - 1
      let oldVal = curLayers[u]
      if hi > oldVal and (nextRand() and 3'u64) != 0'u64:
        for candVal in countdown(hi, oldVal + 1):
          if not layerHasConflict(u, candVal):
            clearBit(layerMasks[oldVal], u)
            dec layerCounts[oldVal]
            setBit(layerMasks[candVal], u)
            inc layerCounts[candVal]
            curLayers[u] = candVal
            break
  else:
    for u in 0..<size:
      var lo = 1
      var hi = curMax
      for predNode in fwdGraph.hasseIn[u]:
        if curLayers[predNode] > lo:
          lo = curLayers[predNode]
      for predNode in fwdGraph.ltMinIn[u]:
        if curLayers[predNode] + 1 > lo:
          lo = curLayers[predNode] + 1
      for succNode in fwdGraph.hasseOut[u]:
        if curLayers[succNode] < hi:
          hi = curLayers[succNode]
      for succNode in fwdGraph.ltMinOut[u]:
        if curLayers[succNode] - 1 < hi:
          hi = curLayers[succNode] - 1
      let oldVal = curLayers[u]
      if lo < oldVal and (nextRand() and 3'u64) != 0'u64:
        for candVal in lo..(oldVal - 1):
          if not layerHasConflict(u, candVal):
            clearBit(layerMasks[oldVal], u)
            dec layerCounts[oldVal]
            setBit(layerMasks[candVal], u)
            inc layerCounts[candVal]
            curLayers[u] = candVal
            break
  let afterSwap = trySwapAndTighten(size, curMax, curLayers)
  result = compressWithTwoSat(size, afterSwap, curLayers)

proc exactDfs(curLayer: int) =
  if dfsFoundBetter or dfsNodeCount >= ExactDfsLimit:
    return
  inc dfsNodeCount
  if peel.remCount == 0:
    if curLayer < bestScore:
      bestScore = curLayer
      for u in 0..<fwdGraph.size:
        bestLayers[u] = tmpLayers[u]
      dfsFoundBetter = true
    return
  var maxRemHigh = 0
  for idx in 0..<peel.maxEligCount:
    let cand = peel.maxEligList[idx]
    if fwdGraph.dpHigh[cand] > maxRemHigh:
      maxRemHigh = fwdGraph.dpHigh[cand]
  if curLayer + maxRemHigh >= dfsTargetLimit:
    return
  var forcedNode = -1
  if peel.maxEligCount == 1:
    forcedNode = peel.maxEligList[0]
  else:
    for idx in 0..<peel.maxEligCount:
      let cand = peel.maxEligList[idx]
      if isForcedChain(fwdGraph, cand):
        forcedNode = cand
        break
  let size = fwdGraph.size
  for u in 0..<size:
    dfsAlive[curLayer][u] = peel.alive[u]
    dfsElig[curLayer][u] = peel.eligible[u]
    dfsInHasse[curLayer][u] = peel.inHasse[u]
    dfsPredSum[curLayer][u] = peel.hassePredSum[u]
    dfsInLt[curLayer][u] = peel.inLt[u]
    dfsChildCnt[curLayer][u] = peel.eligChildCount[u]
    dfsIsMax[curLayer][u] = peel.isMaxElig[u]
    dfsMaxPos[curLayer][u] = peel.maxEligPos[u]
  let savedMaxCnt = peel.maxEligCount
  dfsMaxCnt[curLayer] = savedMaxCnt
  dfsRemCnt[curLayer] = peel.remCount
  for idx in 0..<savedMaxCnt:
    dfsMaxList[curLayer][idx] = peel.maxEligList[idx]

  if forcedNode != -1:
    discard peelChain(fwdGraph, forcedNode, curLayer + 1, tmpLayers)
    exactDfs(curLayer + 1)
    for u in 0..<size:
      peel.alive[u] = dfsAlive[curLayer][u]
      peel.eligible[u] = dfsElig[curLayer][u]
      peel.inHasse[u] = dfsInHasse[curLayer][u]
      peel.hassePredSum[u] = dfsPredSum[curLayer][u]
      peel.inLt[u] = dfsInLt[curLayer][u]
      peel.eligChildCount[u] = dfsChildCnt[curLayer][u]
      peel.isMaxElig[u] = dfsIsMax[curLayer][u]
      peel.maxEligPos[u] = dfsMaxPos[curLayer][u]
    peel.maxEligCount = savedMaxCnt
    peel.remCount = dfsRemCnt[curLayer]
    for idx in 0..<savedMaxCnt:
      peel.maxEligList[idx] = dfsMaxList[curLayer][idx]
    return

  for idx in 0..<savedMaxCnt:
    dfsCands[curLayer][idx] = dfsMaxList[curLayer][idx]
    dfsScores[curLayer][idx] = scoreCandidate(fwdGraph, dfsCands[curLayer][idx], 3, 0)
  for idx in 1..<savedMaxCnt:
    let keyNode = dfsCands[curLayer][idx]
    let keyScore = dfsScores[curLayer][idx]
    var pos = idx - 1
    while pos >= 0 and dfsScores[curLayer][pos] < keyScore:
      dfsCands[curLayer][pos + 1] = dfsCands[curLayer][pos]
      dfsScores[curLayer][pos + 1] = dfsScores[curLayer][pos]
      dec pos
    dfsCands[curLayer][pos + 1] = keyNode
    dfsScores[curLayer][pos + 1] = keyScore

  for idx in 0..<savedMaxCnt:
    if dfsFoundBetter or dfsNodeCount >= ExactDfsLimit:
      break
    discard peelChain(fwdGraph, dfsCands[curLayer][idx], curLayer + 1, tmpLayers)
    exactDfs(curLayer + 1)
    for u in 0..<size:
      peel.alive[u] = dfsAlive[curLayer][u]
      peel.eligible[u] = dfsElig[curLayer][u]
      peel.inHasse[u] = dfsInHasse[curLayer][u]
      peel.hassePredSum[u] = dfsPredSum[curLayer][u]
      peel.inLt[u] = dfsInLt[curLayer][u]
      peel.eligChildCount[u] = dfsChildCnt[curLayer][u]
      peel.isMaxElig[u] = dfsIsMax[curLayer][u]
      peel.maxEligPos[u] = dfsMaxPos[curLayer][u]
    peel.maxEligCount = savedMaxCnt
    peel.remCount = dfsRemCnt[curLayer]
    for copyIdx in 0..<savedMaxCnt:
      peel.maxEligList[copyIdx] = dfsMaxList[curLayer][copyIdx]

proc solve() =
  inputData = readAllStdin()
  scanPos = 0
  if inputData.len == 0:
    return
  rawN = nextInt()
  rawWords = (rawN + 63) shr 6
  for rowIdx in 0..<rawN:
    zeroRow(rawLe[rowIdx], rawWords)
    zeroRow(rawLt[rowIdx], rawWords)
    zeroRow(rawNeq[rowIdx], rawWords)
    rawLeOut[rowIdx].setLen(0)

  for rowIdx in 0..<rawN:
    for colIdx in 0..<rawN:
      let entry = nextInt()
      if rowIdx == colIdx:
        continue
      case entry
      of 0:
        setBit(rawLe[rowIdx], colIdx)
        setBit(rawLe[colIdx], rowIdx)
      of 1:
        setBit(rawLe[rowIdx], colIdx)
        setBit(rawLt[rowIdx], colIdx)
      of -1:
        setBit(rawLe[colIdx], rowIdx)
        setBit(rawLt[colIdx], rowIdx)
      of 2:
        setBit(rawLe[rowIdx], colIdx)
      of -2:
        setBit(rawLe[colIdx], rowIdx)
      of 3:
        setBit(rawNeq[rowIdx], colIdx)
        setBit(rawNeq[colIdx], rowIdx)
      else:
        discard

  for rowIdx in 0..<rawN:
    for wordIdx in 0..<rawWords:
      var bits = rawLe[rowIdx][wordIdx]
      while bits != 0'u64:
        let bitPos = ctz64(bits)
        bits = bits and (bits - 1'u64)
        let colIdx = (wordIdx shl 6) + bitPos
        rawLeOut[rowIdx].add(colIdx)

  computeRawSccs()
  for rowIdx in 0..<rawN:
    nodeToTopo[rowIdx] = rawCompCount - 1 - rawCompId[rowIdx]

  if rawCompCount == 1:
    appendInt(1)
    outputBuffer.add('\n')
    for idx in 0..<rawN:
      if idx > 0:
        outputBuffer.add(' ')
      appendInt(1)
    outputBuffer.add('\n')
    if outputBuffer.len > 0:
      discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    return

  buildGraphFromMatrix(fwdGraph, rawCompCount)
  buildReversedGraph(fwdGraph, revGraph)

  var lbChain = 1
  for u in 0..<rawCompCount:
    if fwdGraph.dpLow[u] > lbChain:
      lbChain = fwdGraph.dpLow[u]
  let lbClique = computeLowerBoundClique(fwdGraph)
  lowerBound = max(lbChain, lbClique)
  bestScore = rawCompCount + 1
  workUnits = 0
  rngState = 0x517cc1b727220a95'u64 xor (uint64(rawN) * 1315423911'u64 + uint64(rawCompCount) * 2654435761'u64)

  if lowerBound == rawCompCount:
    bestScore = rawCompCount
    for u in 0..<rawCompCount:
      bestLayers[u] = u + 1
  elif lowerBound <= 2:
    for u in 0..<rawCompCount:
      windowNodes[u] = u
    if checkTwoColorable(rawCompCount, windowNodes, windowSatAssign):
      bestScore = 2
      for u in 0..<rawCompCount:
        bestLayers[u] = windowSatAssign[u] + 1
    else:
      lowerBound = 3

  if bestScore > lowerBound:
    for strategy in 0..10:
      if bestScore <= rawCompCount and workUnits >= MaxBudgetUnits:
        break
      let scoreFwd = runPeelRollout(fwdGraph, false, strategy, 0, bestScore, curLayers)
      improveBest(scoreFwd, curLayers)
      if bestScore <= lowerBound or workUnits >= MaxBudgetUnits:
        break
      let scoreRev = runPeelRollout(revGraph, true, strategy, 0, bestScore, curLayers)
      improveBest(scoreRev, curLayers)
      if bestScore <= lowerBound or workUnits >= MaxBudgetUnits:
        break

  if bestScore > lowerBound and rawCompCount <= 120:
    while bestScore > lowerBound:
      dfsNodeCount = 0
      dfsFoundBetter = false
      dfsTargetLimit = bestScore
      peelInit(fwdGraph)
      exactDfs(0)
      if not dfsFoundBetter:
        break

  var iterCount = 0
  while bestScore > lowerBound and workUnits < MaxBudgetUnits and iterCount < 600:
    inc iterCount
    let useRev = (iterCount and 1) == 1
    let strategy = int(nextRand() mod 11'u64)
    let noiseChoices = [500, 1500, 4000, 12000]
    let noiseMag = noiseChoices[int(nextRand() and 3'u64)]
    let score = if useRev:
      runPeelRollout(revGraph, true, strategy, noiseMag, bestScore, curLayers)
    else:
      runPeelRollout(fwdGraph, false, strategy, noiseMag, bestScore, curLayers)
    if score < bestScore:
      improveBest(score, curLayers)
    elif (iterCount and 7) == 0 and bestScore >= 4:
      let shakenScore = randomShakeAndCompress(rawCompCount, bestScore, bestLayers)
      if shakenScore < bestScore:
        improveBest(shakenScore, curLayers)

  appendInt(bestScore)
  outputBuffer.add('\n')
  for idx in 0..<rawN:
    if idx > 0:
      outputBuffer.add(' ')
    appendInt(bestLayers[nodeToTopo[idx]])
  outputBuffer.add('\n')
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)

solve()
