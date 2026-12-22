{.push checks: off.}
{.passC: "-O3".}

const
  FirstDigitValue = 48
  FlushBlockBytes = 1 shl 18
  MaxDim = 10
  MaxCells = MaxDim * MaxDim
  OrientCount = 24
  MaxStates = MaxCells * OrientCount
  MaxEdges = MaxStates * 4
  NegInf = -1_000_000_000
  DirRow: array[4, int] = [0, 0, -1, 1]
  DirCol: array[4, int] = [1, -1, 0, 0]

var
  orientPerms: array[OrientCount, array[6, int]]
  orientTrans: array[OrientCount, array[4, int]]
  builtOrients = 0

proc rotatePerm(perm: array[6, int]; dir: int): array[6, int] {.inline.} =
  case dir
  of 0:
    result = [perm[4], perm[5], perm[2], perm[3], perm[1], perm[0]]
  of 1:
    result = [perm[5], perm[4], perm[2], perm[3], perm[0], perm[1]]
  of 2:
    result = [perm[0], perm[1], perm[4], perm[5], perm[3], perm[2]]
  else:
    result = [perm[0], perm[1], perm[5], perm[4], perm[2], perm[3]]

proc samePerm(firstPerm, secondPerm: array[6, int]): bool {.inline.} =
  for idx in 0..<6:
    if firstPerm[idx] != secondPerm[idx]:
      return false
  return true

proc findOrAddOrient(perm: array[6, int]): int =
  for idx in 0..<builtOrients:
    if samePerm(orientPerms[idx], perm):
      return idx
  orientPerms[builtOrients] = perm
  let assigned = builtOrients
  builtOrients += 1
  return assigned

proc initOrients() =
  builtOrients = 0
  let identity: array[6, int] = [0, 1, 2, 3, 4, 5]
  discard findOrAddOrient(identity)
  var head = 0
  while head < builtOrients:
    let cur = orientPerms[head]
    for dir in 0..<4:
      let nextPerm = rotatePerm(cur, dir)
      orientTrans[head][dir] = findOrAddOrient(nextPerm)
    head += 1

var
  inputData = ""
  inputLine = ""
  scanPos = 0
  outputBuffer = ""

proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - FirstDigitValue
    scanPos += 1
  return value

proc nextOrientDigits(faces: var array[6, int]) =
  var count = 0
  while scanPos < inputData.len and count < 6:
    let ch = inputData[scanPos]
    scanPos += 1
    if ch >= '1' and ch <= '6':
      faces[count] = int(ch) - FirstDigitValue
      count += 1

proc nextBoardChar(): char =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos += 1
  if scanPos >= inputData.len:
    return '.'
  let ch = inputData[scanPos]
  scanPos += 1
  return ch

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= FlushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var
  boardChars: array[MaxCells, char]
  bottomFace: array[OrientCount, int]
  adjHead: array[MaxStates, int]
  adjTo: array[MaxEdges, int]
  adjWeight: array[MaxEdges, int]
  adjNext: array[MaxEdges, int]
  revHead: array[MaxStates, int]
  revFrom: array[MaxEdges, int]
  revNext: array[MaxEdges, int]
  edgeCount: int
  revEdgeCount: int
  reachFromStart: array[MaxStates, bool]
  reachToTarget: array[MaxStates, bool]
  isActive: array[MaxStates, bool]
  bfsQueue: array[MaxStates, int]
  dist: array[MaxStates, int]
  seenDist: array[MaxStates, bool]
  inTree: array[MaxStates, bool]
  treeParent: array[MaxStates, int]
  firstChild: array[MaxStates, int]
  nextSibling: array[MaxStates, int]
  prevSibling: array[MaxStates, int]
  inQueue: array[MaxStates, bool]
  qNext: array[MaxStates, int]
  qPrev: array[MaxStates, int]
  qHead: int
  qTail: int
  subStack: array[MaxStates, int]
  heapNode: array[MaxEdges + 4, int]
  heapDist: array[MaxEdges + 4, int]
  heapSize: int
  cellAdjCount: array[MaxCells, int]
  cellAdjTo: array[MaxCells, array[4, int]]
  cellAdjDir: array[MaxCells, array[4, int]]
  activeAdjHead: array[MaxStates, int]
  activeAdjTo: array[MaxEdges, int]
  activeAdjWeight: array[MaxEdges, int]
  activeAdjNext: array[MaxEdges, int]
  activeEdgeCount: int

proc qPushBack(node: int) {.inline.} =
  if inQueue[node]:
    return
  inQueue[node] = true
  qNext[node] = -1
  qPrev[node] = qTail
  if qTail != -1:
    qNext[qTail] = node
  else:
    qHead = node
  qTail = node

proc qPopFront(): int {.inline.} =
  let node = qHead
  qHead = qNext[node]
  if qHead != -1:
    qPrev[qHead] = -1
  else:
    qTail = -1
  qNext[node] = -1
  qPrev[node] = -1
  inQueue[node] = false
  return node

proc qRemove(node: int) {.inline.} =
  if not inQueue[node]:
    return
  let prevNode = qPrev[node]
  let nextNode = qNext[node]
  if prevNode != -1:
    qNext[prevNode] = nextNode
  else:
    qHead = nextNode
  if nextNode != -1:
    qPrev[nextNode] = prevNode
  else:
    qTail = prevNode
  qNext[node] = -1
  qPrev[node] = -1
  inQueue[node] = false

proc detachNode(node: int) {.inline.} =
  let par = treeParent[node]
  if par == -1:
    return
  let prevSib = prevSibling[node]
  let nextSib = nextSibling[node]
  if prevSib != -1:
    nextSibling[prevSib] = nextSib
  else:
    firstChild[par] = nextSib
  if nextSib != -1:
    prevSibling[nextSib] = prevSib
  prevSibling[node] = -1
  nextSibling[node] = -1
  treeParent[node] = -1

proc attachNode(par, node: int) {.inline.} =
  treeParent[node] = par
  prevSibling[node] = -1
  let oldFirst = firstChild[par]
  nextSibling[node] = oldFirst
  if oldFirst != -1:
    prevSibling[oldFirst] = node
  firstChild[par] = node

proc disassembleSubtree(rootNode, forbiddenNode: int): bool =
  var top = 0
  var child = firstChild[rootNode]
  firstChild[rootNode] = -1
  while child != -1:
    let nextChild = nextSibling[child]
    prevSibling[child] = -1
    nextSibling[child] = -1
    treeParent[child] = -1
    subStack[top] = child
    top += 1
    child = nextChild
  while top > 0:
    top -= 1
    let cur = subStack[top]
    if cur == forbiddenNode:
      return true
    inTree[cur] = false
    qRemove(cur)
    var sub = firstChild[cur]
    firstChild[cur] = -1
    while sub != -1:
      let nextSub = nextSibling[sub]
      prevSibling[sub] = -1
      nextSibling[sub] = -1
      treeParent[sub] = -1
      subStack[top] = sub
      top += 1
      sub = nextSub
  return false

proc heapPush(node, d: int) {.inline.} =
  heapSize += 1
  var idx = heapSize
  while idx > 1:
    let par = idx shr 1
    if heapDist[par] >= d:
      break
    heapNode[idx] = heapNode[par]
    heapDist[idx] = heapDist[par]
    idx = par
  heapNode[idx] = node
  heapDist[idx] = d

proc heapPop(node, d: var int) {.inline.} =
  node = heapNode[1]
  d = heapDist[1]
  let lastNode = heapNode[heapSize]
  let lastDist = heapDist[heapSize]
  heapSize -= 1
  var idx = 1
  while (idx shl 1) <= heapSize:
    var best = idx shl 1
    if best + 1 <= heapSize and heapDist[best + 1] > heapDist[best]:
      best += 1
    if lastDist >= heapDist[best]:
      break
    heapNode[idx] = heapNode[best]
    heapDist[idx] = heapDist[best]
    idx = best
  heapNode[idx] = lastNode
  heapDist[idx] = lastDist

proc solveCase(): string =
  let rows = nextInt()
  let cols = nextInt()
  var initFaces: array[6, int]
  nextOrientDigits(initFaces)
  let cellCount = rows * cols
  var startCell = -1
  var targetCell = -1
  for cell in 0..<cellCount:
    let ch = nextBoardChar()
    boardChars[cell] = ch
    if ch == 'S':
      startCell = cell
    elif ch == 'T':
      targetCell = cell
  for o in 0..<OrientCount:
    bottomFace[o] = initFaces[orientPerms[o][5]]
  let stateCount = cellCount * OrientCount
  for cell in 0..<cellCount:
    cellAdjCount[cell] = 0
  for r in 0..<rows:
    for c in 0..<cols:
      let cell = r * cols + c
      let ch = boardChars[cell]
      if ch == '.' or ch == 'T':
        continue
      for dir in 0..<4:
        let nr = r + DirRow[dir]
        let nc = c + DirCol[dir]
        if nr >= 0 and nr < rows and nc >= 0 and nc < cols:
          let nextCell = nr * cols + nc
          let nextCh = boardChars[nextCell]
          if nextCh != '.' and nextCh != 'S':
            let slot = cellAdjCount[cell]
            cellAdjTo[cell][slot] = nextCell
            cellAdjDir[cell][slot] = dir
            cellAdjCount[cell] = slot + 1
  for s in 0..<stateCount:
    adjHead[s] = -1
    revHead[s] = -1
    reachFromStart[s] = false
    reachToTarget[s] = false
    isActive[s] = false
  edgeCount = 0
  revEdgeCount = 0
  for cell in 0..<cellCount:
    let ch = boardChars[cell]
    if ch == '.' or ch == 'T':
      continue
    let deg = cellAdjCount[cell]
    for o in 0..<OrientCount:
      let u = cell * OrientCount + o
      for idx in 0..<deg:
        let nextCell = cellAdjTo[cell][idx]
        let dir = cellAdjDir[cell][idx]
        let nextOrient = orientTrans[o][dir]
        let v = nextCell * OrientCount + nextOrient
        let nextCh = boardChars[nextCell]
        var w = 0
        if nextCh != 'T':
          let digitVal = int(nextCh) - FirstDigitValue
          let bot = bottomFace[nextOrient]
          if bot == digitVal:
            w = bot + digitVal
          else:
            w = -(bot + digitVal)
        adjTo[edgeCount] = v
        adjWeight[edgeCount] = w
        adjNext[edgeCount] = adjHead[u]
        adjHead[u] = edgeCount
        edgeCount += 1
        revFrom[revEdgeCount] = u
        revNext[revEdgeCount] = revHead[v]
        revHead[v] = revEdgeCount
        revEdgeCount += 1
  let startState = startCell * OrientCount
  var bHead = 0
  var bTail = 0
  reachFromStart[startState] = true
  bfsQueue[bTail] = startState
  bTail += 1
  while bHead < bTail:
    let u = bfsQueue[bHead]
    bHead += 1
    var e = adjHead[u]
    while e != -1:
      let v = adjTo[e]
      if not reachFromStart[v]:
        reachFromStart[v] = true
        bfsQueue[bTail] = v
        bTail += 1
      e = adjNext[e]
  bHead = 0
  bTail = 0
  for o in 0..<OrientCount:
    let tState = targetCell * OrientCount + o
    reachToTarget[tState] = true
    bfsQueue[bTail] = tState
    bTail += 1
  while bHead < bTail:
    let v = bfsQueue[bHead]
    bHead += 1
    var e = revHead[v]
    while e != -1:
      let u = revFrom[e]
      if not reachToTarget[u]:
        reachToTarget[u] = true
        bfsQueue[bTail] = u
        bTail += 1
      e = revNext[e]
  if not reachToTarget[startState]:
    return "Impossible"
  for s in 0..<stateCount:
    if reachFromStart[s] and reachToTarget[s]:
      isActive[s] = true
    activeAdjHead[s] = -1
  activeEdgeCount = 0
  var hasPositiveEdge = false
  for u in 0..<stateCount:
    if not isActive[u]:
      continue
    var e = adjHead[u]
    while e != -1:
      let v = adjTo[e]
      if isActive[v]:
        let w = adjWeight[e]
        if w > 0:
          hasPositiveEdge = true
        activeAdjTo[activeEdgeCount] = v
        activeAdjWeight[activeEdgeCount] = w
        activeAdjNext[activeEdgeCount] = activeAdjHead[u]
        activeAdjHead[u] = activeEdgeCount
        activeEdgeCount += 1
      e = adjNext[e]
  if not hasPositiveEdge:
    for s in 0..<stateCount:
      dist[s] = NegInf
    dist[startState] = 0
    heapSize = 0
    heapPush(startState, 0)
    while heapSize > 0:
      var u = 0
      var d = 0
      heapPop(u, d)
      if d < dist[u]:
        continue
      var e = activeAdjHead[u]
      while e != -1:
        let v = activeAdjTo[e]
        let nd = d + activeAdjWeight[e]
        if nd > dist[v]:
          dist[v] = nd
          heapPush(v, nd)
        e = activeAdjNext[e]
    var bestScore = NegInf
    for o in 0..<OrientCount:
      let tState = targetCell * OrientCount + o
      if isActive[tState] and dist[tState] > bestScore:
        bestScore = dist[tState]
    return $bestScore
  for s in 0..<stateCount:
    dist[s] = NegInf
    seenDist[s] = false
    inTree[s] = false
    treeParent[s] = -1
    firstChild[s] = -1
    nextSibling[s] = -1
    prevSibling[s] = -1
    inQueue[s] = false
    qNext[s] = -1
    qPrev[s] = -1
  qHead = -1
  qTail = -1
  dist[startState] = 0
  seenDist[startState] = true
  inTree[startState] = true
  qPushBack(startState)
  while qHead != -1:
    let u = qPopFront()
    let du = dist[u]
    var e = activeAdjHead[u]
    while e != -1:
      let v = activeAdjTo[e]
      let nd = du + activeAdjWeight[e]
      if (not seenDist[v]) or nd > dist[v]:
        if v == startState or u == v:
          return "Infinity"
        if inTree[v]:
          if disassembleSubtree(v, u):
            return "Infinity"
          detachNode(v)
        seenDist[v] = true
        dist[v] = nd
        inTree[v] = true
        attachNode(u, v)
        qPushBack(v)
      e = activeAdjNext[e]
  var bestScore = NegInf
  for o in 0..<OrientCount:
    let tState = targetCell * OrientCount + o
    if isActive[tState] and dist[tState] > bestScore:
      bestScore = dist[tState]
  return $bestScore

initOrients()

while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

let caseCount = nextInt()
for caseIdx in 0..<caseCount:
  appendOutput(solveCase())
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
