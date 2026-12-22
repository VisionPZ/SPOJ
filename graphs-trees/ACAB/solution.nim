{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value

const outputFlushLimit = 1 shl 20
var outputBuffer = ""

proc flushOutput() =
  stdout.write outputBuffer
  outputBuffer.setLen 0

proc writeInt(value: int) =
  if outputBuffer.len > outputFlushLimit - 32:
    flushOutput()
  var number = value
  if number < 0:
    outputBuffer.add '-'
    number = -number
  var digits = ""
  if number == 0:
    digits.add '0'
  while number > 0:
    digits.add char(48 + number mod 10)
    number = number div 10
  var index = digits.len - 1
  while index >= 0:
    outputBuffer.add digits[index]
    dec index
  outputBuffer.add '\n'

type
  Fenwick = object
    n: int
    bit: seq[int]

proc initFenwick(size: int): Fenwick =
  result.n = size
  result.bit = newSeq[int](size + 2)

proc add(fenwick: var Fenwick, index: int, delta: int) =
  var i = index
  while i <= fenwick.n:
    fenwick.bit[i] += delta
    i += i and -i

proc point(fenwick: Fenwick, index: int): int =
  var i = index
  var total = 0
  while i > 0:
    total += fenwick.bit[i]
    i -= i and -i
  total

type
  TreeSolver = object
    n, root, LOG: int
    adj: seq[seq[int]]
    depth, parent, tin, tout, val: seq[int]
    up: seq[seq[int]]
    fw: Fenwick

proc build(tree: seq[seq[int]], treeRoot: int): TreeSolver =
  result.n = tree.len
  result.root = treeRoot
  result.adj = tree
  result.depth = newSeq[int](result.n)
  result.parent = newSeq[int](result.n)
  result.tin = newSeq[int](result.n)
  result.tout = newSeq[int](result.n)
  result.val = newSeq[int](result.n)
  for v in 0..<result.n:
    result.parent[v] = -1
  var timer = 0
  var stack = @[treeRoot]
  var nextEdge = newSeq[int](result.n)
  while stack.len > 0:
    let v = stack[stack.len - 1]
    if nextEdge[v] == 0:
      result.tin[v] = timer
      inc timer
    if nextEdge[v] < result.adj[v].len:
      let w = result.adj[v][nextEdge[v]]
      inc nextEdge[v]
      if w == result.parent[v]:
        continue
      result.parent[w] = v
      result.depth[w] = result.depth[v] + 1
      stack.add w
    else:
      result.tout[v] = timer - 1
      discard stack.pop()
  result.LOG = 1
  while (1 shl result.LOG) <= result.n:
    inc result.LOG
  result.up = newSeq[seq[int]](result.LOG)
  result.up[0] = newSeq[int](result.n)
  for v in 0..<result.n:
    if result.parent[v] == -1:
      result.up[0][v] = v
    else:
      result.up[0][v] = result.parent[v]
  for j in 1..<result.LOG:
    result.up[j] = newSeq[int](result.n)
    for v in 0..<result.n:
      result.up[j][v] = result.up[j - 1][result.up[j - 1][v]]
  result.fw = initFenwick(result.n)

proc lca(s: TreeSolver, a0: int, b0: int): int =
  var a = a0
  var b = b0
  if s.depth[a] < s.depth[b]:
    let temporary = a
    a = b
    b = temporary
  var lift = s.depth[a] - s.depth[b]
  for j in 0..<s.LOG:
    if ((lift shr j) and 1) == 1:
      a = s.up[j][a]
  if a == b:
    return a
  var j = s.LOG - 1
  while j >= 0:
    if s.up[j][a] != s.up[j][b]:
      a = s.up[j][a]
      b = s.up[j][b]
    dec j
  s.up[0][a]

proc pref(s: TreeSolver, v: int): int =
  s.fw.point(s.tin[v] + 1)

proc setVal(s: var TreeSolver, x: int, newVal: int) =
  let delta = newVal - s.val[x]
  if delta == 0:
    return
  s.val[x] = newVal
  s.fw.add(s.tin[x] + 1, delta)
  s.fw.add(s.tout[x] + 2, -delta)

proc countNodes(s: TreeSolver, a: int, b: int): int =
  let l = s.lca(a, b)
  s.pref(a) + s.pref(b) - 2 * s.pref(l) + s.val[l]

proc countEdges(s: TreeSolver, a: int, b: int): int =
  let l = s.lca(a, b)
  s.pref(a) + s.pref(b) - 2 * s.pref(l)

proc kthNode(s: TreeSolver, a: int, b: int, k: int): int =
  let l = s.lca(a, b)
  let pa = s.pref(a)
  let pl = s.pref(l)
  let upCount = pa - pl + s.val[l]
  if k <= upCount:
    let need = pa - k + 1
    var x = a
    var j = s.LOG - 1
    while j >= 0:
      let c = s.up[j][x]
      if s.depth[c] >= s.depth[l] and s.pref(c) >= need:
        x = c
      dec j
    return x
  let rem = k - upCount
  let threshold = pl + rem
  var x = b
  var j = s.LOG - 1
  while j >= 0:
    let c = s.up[j][x]
    if s.depth[c] > s.depth[l] and s.pref(c) >= threshold:
      x = c
    dec j
  x

proc kthEdge(s: TreeSolver, a: int, b: int, k: int): int =
  let l = s.lca(a, b)
  let pa = s.pref(a)
  let pl = s.pref(l)
  let upCount = pa - pl
  if k <= upCount:
    let need = pa - k + 1
    var x = a
    var j = s.LOG - 1
    while j >= 0:
      let c = s.up[j][x]
      if s.depth[c] > s.depth[l] and s.pref(c) >= need:
        x = c
      dec j
    return x
  let rem = k - upCount
  let threshold = pl + rem
  var x = b
  var j = s.LOG - 1
  while j >= 0:
    let c = s.up[j][x]
    if s.depth[c] > s.depth[l] and s.pref(c) >= threshold:
      x = c
    dec j
  x

let cityCount = nextInt()
let roadCount = nextInt()

var roadFrom = newSeq[int](roadCount)
var roadTo = newSeq[int](roadCount)
var head = newSeq[int](cityCount)
for v in 0..<cityCount:
  head[v] = -1
var nextArc = newSeq[int](2 * roadCount)
var arcTo = newSeq[int](2 * roadCount)
var arcCount = 0
for i in 0..<roadCount:
  let a = nextInt() - 1
  let b = nextInt() - 1
  roadFrom[i] = a
  roadTo[i] = b
  nextArc[arcCount] = head[a]
  arcTo[arcCount] = b
  head[a] = arcCount
  inc arcCount
  nextArc[arcCount] = head[b]
  arcTo[arcCount] = a
  head[b] = arcCount
  inc arcCount

var tin = newSeq[int](cityCount)
for v in 0..<cityCount:
  tin[v] = -1
var low = newSeq[int](cityCount)
var parentCity = newSeq[int](cityCount)
var parentArc = newSeq[int](cityCount)
for v in 0..<cityCount:
  parentCity[v] = -1
  parentArc[v] = -1
var nextArcOf = newSeq[int](cityCount)
var edgeStack: seq[int] = @[]
var isBridge = newSeq[bool](roadCount)
var blockCut = newSeq[seq[int]](cityCount)
for v in 0..<cityCount:
  blockCut[v] = @[]
var mark = newSeq[int](cityCount)
var timer = 0
var dfsStack: seq[int] = @[]

for start in 0..<cityCount:
  if tin[start] != -1:
    continue
  tin[start] = timer
  low[start] = timer
  inc timer
  parentCity[start] = -1
  parentArc[start] = -1
  nextArcOf[start] = head[start]
  dfsStack.add start
  while dfsStack.len > 0:
    let v = dfsStack[dfsStack.len - 1]
    if nextArcOf[v] != -1:
      let e = nextArcOf[v]
      nextArcOf[v] = nextArc[e]
      if e == (parentArc[v] xor 1):
        continue
      let w = arcTo[e]
      if tin[w] == -1:
        parentCity[w] = v
        parentArc[w] = e
        tin[w] = timer
        low[w] = timer
        inc timer
        nextArcOf[w] = head[w]
        edgeStack.add(e shr 1)
        dfsStack.add w
      else:
        if tin[w] < tin[v]:
          edgeStack.add(e shr 1)
        if tin[w] < low[v]:
          low[v] = tin[w]
    else:
      discard dfsStack.pop()
      if parentCity[v] != -1:
        let p = parentCity[v]
        if low[v] < low[p]:
          low[p] = low[v]
        if low[v] >= tin[p]:
          let blockId = blockCut.len
          blockCut.add @[]
          let stamp = blockId + 1
          let stopEdge = parentArc[v] shr 1
          while true:
            let e = edgeStack[edgeStack.len - 1]
            edgeStack.setLen edgeStack.len - 1
            let x = roadFrom[e]
            let y = roadTo[e]
            if mark[x] != stamp:
              mark[x] = stamp
              blockCut[blockId].add x
              blockCut[x].add blockId
            if mark[y] != stamp:
              mark[y] = stamp
              blockCut[blockId].add y
              blockCut[y].add blockId
            if e == stopEdge:
              break
        if low[v] > tin[p]:
          isBridge[parentArc[v] shr 1] = true

if edgeStack.len > 0:
  let blockId = blockCut.len
  blockCut.add @[]
  let stamp = blockId + 1
  while edgeStack.len > 0:
    let e = edgeStack[edgeStack.len - 1]
    edgeStack.setLen edgeStack.len - 1
    let x = roadFrom[e]
    let y = roadTo[e]
    if mark[x] != stamp:
      mark[x] = stamp
      blockCut[blockId].add x
      blockCut[x].add blockId
    if mark[y] != stamp:
      mark[y] = stamp
      blockCut[blockId].add y
      blockCut[y].add blockId

var articulation = newSeq[bool](cityCount)
for v in 0..<cityCount:
  articulation[v] = blockCut[v].len >= 2

var cityTree = build(blockCut, 0)
for v in 0..<cityCount:
  if articulation[v]:
    cityTree.setVal(v, 1)

var dsu = newSeq[int](cityCount)
for v in 0..<cityCount:
  dsu[v] = v

proc find(x0: int): int =
  var x = x0
  while dsu[x] != x:
    dsu[x] = dsu[dsu[x]]
    x = dsu[x]
  x

for i in 0..<roadCount:
  if not isBridge[i]:
    let a = find(roadFrom[i])
    let b = find(roadTo[i])
    if a != b:
      dsu[a] = b

var componentId = newSeq[int](cityCount)
var representative = newSeq[int](cityCount)
for v in 0..<cityCount:
  representative[v] = -1
var componentCount = 0
for v in 0..<cityCount:
  let r = find(v)
  if representative[r] == -1:
    representative[r] = componentCount
    inc componentCount
  componentId[v] = representative[r]

var bridgeTree = newSeq[seq[int]](componentCount)
for c in 0..<componentCount:
  bridgeTree[c] = @[]
for i in 0..<roadCount:
  if isBridge[i]:
    let a = componentId[roadFrom[i]]
    let b = componentId[roadTo[i]]
    bridgeTree[a].add b
    bridgeTree[b].add a

var roadTree = build(bridgeTree, componentId[0])

var roadAtNode = newSeq[int](componentCount)
var treeChildOfRoad = newSeq[int](roadCount)
for x in 0..<componentCount:
  roadAtNode[x] = -1
for i in 0..<roadCount:
  treeChildOfRoad[i] = -1
for i in 0..<roadCount:
  if isBridge[i]:
    let a = componentId[roadFrom[i]]
    let b = componentId[roadTo[i]]
    var child = a
    if roadTree.parent[a] != b:
      child = b
    roadAtNode[child] = i
    treeChildOfRoad[i] = child
for x in 0..<componentCount:
  if roadAtNode[x] != -1:
    roadTree.setVal(x, 1)

var copCity = newSeq[bool](cityCount)
var copRoad = newSeq[bool](roadCount)

let queryCount = nextInt()
for _ in 0..<queryCount:
  let kind = nextInt()
  if kind == 1:
    let x = nextInt() - 1
    copCity[x] = not copCity[x]
    if articulation[x]:
      if copCity[x]:
        cityTree.setVal(x, 0)
      else:
        cityTree.setVal(x, 1)
  elif kind == 2:
    let e = nextInt() - 1
    copRoad[e] = not copRoad[e]
    if isBridge[e]:
      if copRoad[e]:
        roadTree.setVal(treeChildOfRoad[e], 0)
      else:
        roadTree.setVal(treeChildOfRoad[e], 1)
  elif kind == 3:
    let a = nextInt() - 1
    let b = nextInt() - 1
    var answer = cityTree.countNodes(a, b)
    answer -= cityTree.val[a]
    if b != a:
      answer -= cityTree.val[b]
    writeInt(answer)
  elif kind == 4:
    let a = nextInt() - 1
    let b = nextInt() - 1
    writeInt(roadTree.countEdges(componentId[a], componentId[b]))
  elif kind == 5:
    let a = nextInt() - 1
    let b = nextInt() - 1
    let k = nextInt()
    let savedA = cityTree.val[a]
    var savedB = savedA
    if b != a:
      savedB = cityTree.val[b]
    cityTree.setVal(a, 0)
    if b != a:
      cityTree.setVal(b, 0)
    let available = cityTree.countNodes(a, b)
    if k > available:
      writeInt(-1)
    else:
      writeInt(cityTree.kthNode(a, b, k) + 1)
    cityTree.setVal(a, savedA)
    if b != a:
      cityTree.setVal(b, savedB)
  else:
    let a = nextInt() - 1
    let b = nextInt() - 1
    let k = nextInt()
    let u = componentId[a]
    let v = componentId[b]
    let available = roadTree.countEdges(u, v)
    if k > available:
      writeInt(-1)
    else:
      writeInt(roadAtNode[roadTree.kthEdge(u, v, k)] + 1)

flushOutput()
