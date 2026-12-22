{.push checks: off.}
{.passC: "-O3".}

const
  FlushBlockBytes = 1 shl 18
  ReadChunkBytes = 1 shl 20
  RadixBits = 11
  RadixBuckets = 1 shl RadixBits
  RadixMask = RadixBuckets - 1
  CostScale = 16'i64
  MaxMultiplier = 20000'i64 * CostScale * 8'i64

type
  LctNode = object
    par: int
    ch0: int
    ch1: int
    maxNode: int
    weight: int32
    rev: uint8

var
  inputData = ""
  scanPos = 0
  outputBuffer = ""

  vertexCount = 0
  rawEdgeCount = 0
  degreeBound = 0
  edgeCount = 0

  edgeU: seq[int]
  edgeV: seq[int]
  edgeC: seq[int]

  dsuParent: seq[int]
  dsuSize: seq[int]

  mstEdges: seq[int]
  mstDeg: seq[int]
  mstCost: int64 = 0
  mstMaxDeg = 0

  bestEdges: seq[int]
  bestCost: int64 = 0
  bestMaxDeg = 0
  hasBest = false

  altEdges: seq[int]
  altCost: int64 = 0
  altMaxDeg = 0
  hasAlt = false

  radixCount: array[RadixBuckets, int]
  radixTemp: seq[int]

  lct: seq[LctNode]
  lctStack: seq[int]
  slotEdge: seq[int]

proc loadInputBuffer() =
  var chunk = newString(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let prevLen = inputData.len
    setLen(inputData, prevLen + got)
    copyMem(addr inputData[prevLen], addr chunk[0], got)

proc nextInt(value: var int): bool =
  let total = inputData.len
  while scanPos < total and ord(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos >= total:
    return false
  var neg = false
  if inputData[scanPos] == '-':
    neg = true
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var parsed = 0
  while scanPos < total:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    parsed = parsed * 10 + (ord(ch) - ord('0'))
    inc scanPos
  if neg:
    parsed = -parsed
  value = parsed
  return true

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(unsafeAddr outputBuffer[0], outputBuffer.len)
    setLen(outputBuffer, 0)

proc appendChar(ch: char) =
  outputBuffer.add(ch)
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc appendInt64(value: int64) =
  var digits: array[24, char]
  var count = 0
  var remaining = value
  if remaining == 0:
    digits[0] = '0'
    count = 1
  else:
    if remaining < 0:
      appendChar('-')
      remaining = -remaining
    while remaining > 0:
      let nextRem = remaining div 10
      digits[count] = char(ord('0') + int(remaining - nextRem * 10))
      inc count
      remaining = nextRem
  for idx in countdown(count - 1, 0):
    outputBuffer.add(digits[idx])
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc resetDsu() =
  for v in 1..vertexCount:
    dsuParent[v] = v
    dsuSize[v] = 1

proc findRoot(x: int): int =
  var cur = x
  while dsuParent[cur] != cur:
    dsuParent[cur] = dsuParent[dsuParent[cur]]
    cur = dsuParent[cur]
  return cur

proc unite(a, b: int): bool =
  var ra = findRoot(a)
  var rb = findRoot(b)
  if ra == rb:
    return false
  if dsuSize[ra] < dsuSize[rb]:
    let tmp = ra
    ra = rb
    rb = tmp
  dsuParent[rb] = ra
  dsuSize[ra] += dsuSize[rb]
  return true

proc radixSortEdges(order: var seq[int], keys: seq[int64], count: int) =
  if count <= 1:
    return
  var maxKey = 0'i64
  for idx in 0..<count:
    let k = keys[order[idx]]
    if k > maxKey:
      maxKey = k
  if maxKey <= 0:
    return
  var shift = 0
  while (maxKey shr shift) > 0:
    for b in 0..<RadixBuckets:
      radixCount[b] = 0
    for idx in 0..<count:
      let bucket = int((keys[order[idx]] shr shift) and RadixMask)
      inc radixCount[bucket]
    var sum = 0
    for b in 0..<RadixBuckets:
      let c = radixCount[b]
      radixCount[b] = sum
      sum += c
    for idx in 0..<count:
      let e = order[idx]
      let bucket = int((keys[e] shr shift) and RadixMask)
      radixTemp[radixCount[bucket]] = e
      inc radixCount[bucket]
    for idx in 0..<count:
      order[idx] = radixTemp[idx]
    shift += RadixBits

proc isBetterTree(costA: int64, degA: int, costB: int64, degB: int): bool =
  let okA = degA <= degreeBound
  let okB = degB <= degreeBound
  if okA != okB:
    return okA
  if okA:
    return costA < costB or (costA == costB and degA < degB)
  return degA < degB or (degA == degB and costA < costB)

proc evaluateTree(edges: seq[int], outCost: var int64, outMaxDeg: var int, degs: var seq[int]) =
  for v in 1..vertexCount:
    degs[v] = 0
  var total = 0'i64
  var mx = 0
  for idx in 0..<edges.len:
    let e = edges[idx]
    let u = edgeU[e]
    let v = edgeV[e]
    total += int64(edgeC[e])
    inc degs[u]
    inc degs[v]
    if degs[u] > mx:
      mx = degs[u]
    if degs[v] > mx:
      mx = degs[v]
  outCost = total
  outMaxDeg = mx

proc updateCandidate(edges: seq[int], cost: int64, maxDeg: int) =
  if not hasBest:
    bestEdges = edges
    bestCost = cost
    bestMaxDeg = maxDeg
    hasBest = true
    return
  if isBetterTree(cost, maxDeg, bestCost, bestMaxDeg):
    if bestMaxDeg <= degreeBound and maxDeg <= degreeBound and bestCost != cost:
      altEdges = bestEdges
      altCost = bestCost
      altMaxDeg = bestMaxDeg
      hasAlt = true
    elif bestMaxDeg > degreeBound and maxDeg > degreeBound and bestMaxDeg != maxDeg:
      altEdges = bestEdges
      altCost = bestCost
      altMaxDeg = bestMaxDeg
      hasAlt = true
    bestEdges = edges
    bestCost = cost
    bestMaxDeg = maxDeg
  elif maxDeg <= degreeBound and bestMaxDeg <= degreeBound:
    var same = (cost == bestCost)
    if not same:
      if not hasAlt or isBetterTree(cost, maxDeg, altCost, altMaxDeg):
        altEdges = edges
        altCost = cost
        altMaxDeg = maxDeg
        hasAlt = true

proc runKruskal(order: seq[int], outEdges: var seq[int], degs: var seq[int],
                outCost: var int64, outMaxDeg: var int): bool =
  resetDsu()
  for v in 1..vertexCount:
    degs[v] = 0
  setLen(outEdges, 0)
  var total = 0'i64
  var mx = 0
  let need = vertexCount - 1
  for idx in 0..<edgeCount:
    let e = order[idx]
    let u = edgeU[e]
    let v = edgeV[e]
    if unite(u, v):
      outEdges.add(e)
      total += int64(edgeC[e])
      inc degs[u]
      inc degs[v]
      if degs[u] > mx:
        mx = degs[u]
      if degs[v] > mx:
        mx = degs[v]
      if outEdges.len == need:
        break
  outCost = total
  outMaxDeg = mx
  return outEdges.len == need

proc runTwoStageDcKruskal(order: seq[int], outEdges: var seq[int], degs: var seq[int],
                          outCost: var int64, outMaxDeg: var int): bool =
  resetDsu()
  for v in 1..vertexCount:
    degs[v] = 0
  setLen(outEdges, 0)
  var total = 0'i64
  var mx = 0
  let need = vertexCount - 1
  for idx in 0..<edgeCount:
    let e = order[idx]
    let u = edgeU[e]
    let v = edgeV[e]
    if degs[u] >= degreeBound or degs[v] >= degreeBound:
      continue
    if findRoot(u) != findRoot(v):
      discard unite(u, v)
      outEdges.add(e)
      total += int64(edgeC[e])
      inc degs[u]
      inc degs[v]
      if degs[u] > mx:
        mx = degs[u]
      if degs[v] > mx:
        mx = degs[v]
      if outEdges.len == need:
        outCost = total
        outMaxDeg = mx
        return true
  var extraCap = degreeBound + 1
  while outEdges.len < need and extraCap <= vertexCount:
    var added = 0
    for idx in 0..<edgeCount:
      let e = order[idx]
      let u = edgeU[e]
      let v = edgeV[e]
      if degs[u] >= extraCap or degs[v] >= extraCap:
        continue
      if findRoot(u) != findRoot(v):
        discard unite(u, v)
        outEdges.add(e)
        total += int64(edgeC[e])
        inc degs[u]
        inc degs[v]
        if degs[u] > mx:
          mx = degs[u]
        if degs[v] > mx:
          mx = degs[v]
        inc added
        if outEdges.len == need:
          break
    if extraCap < degreeBound + 6:
      inc extraCap
    elif extraCap < vertexCount:
      extraCap = extraCap * 2
      if extraCap > vertexCount:
        extraCap = vertexCount
    elif added == 0:
      break
  outCost = total
  outMaxDeg = mx
  return outEdges.len == need

proc isLctRoot(x: int): bool {.inline.} =
  let p = lct[x].par
  return p == 0 or (lct[p].ch0 != x and lct[p].ch1 != x)

proc applyRev(x: int) {.inline.} =
  if x != 0:
    lct[x].rev = lct[x].rev xor 1'u8
    let tmp = lct[x].ch0
    lct[x].ch0 = lct[x].ch1
    lct[x].ch1 = tmp

proc pushDown(x: int) {.inline.} =
  if lct[x].rev != 0'u8:
    applyRev(lct[x].ch0)
    applyRev(lct[x].ch1)
    lct[x].rev = 0'u8

proc pullUp(x: int) {.inline.} =
  var bestNode = x
  var bestW = lct[x].weight
  let l = lct[x].ch0
  if l != 0:
    let lm = lct[l].maxNode
    if lct[lm].weight > bestW:
      bestW = lct[lm].weight
      bestNode = lm
  let r = lct[x].ch1
  if r != 0:
    let rm = lct[r].maxNode
    if lct[rm].weight > bestW:
      bestW = lct[rm].weight
      bestNode = rm
  lct[x].maxNode = bestNode

proc rotate(x: int) {.inline.} =
  let p = lct[x].par
  let g = lct[p].par
  let isRight = (lct[p].ch1 == x)
  if not isLctRoot(p):
    if lct[g].ch0 == p:
      lct[g].ch0 = x
    else:
      lct[g].ch1 = x
  if isRight:
    let b = lct[x].ch0
    lct[x].ch0 = p
    lct[p].ch1 = b
    if b != 0:
      lct[b].par = p
  else:
    let b = lct[x].ch1
    lct[x].ch1 = p
    lct[p].ch0 = b
    if b != 0:
      lct[b].par = p
  lct[p].par = x
  lct[x].par = g
  pullUp(p)
  pullUp(x)

proc splay(x: int) =
  var top = 0
  var cur = x
  lctStack[top] = cur
  inc top
  while not isLctRoot(cur):
    cur = lct[cur].par
    lctStack[top] = cur
    inc top
  while top > 0:
    dec top
    pushDown(lctStack[top])
  while not isLctRoot(x):
    let p = lct[x].par
    if not isLctRoot(p):
      let g = lct[p].par
      if (lct[p].ch0 == x) == (lct[g].ch0 == p):
        rotate(p)
      else:
        rotate(x)
    rotate(x)

proc access(x: int) =
  var last = 0
  var cur = x
  while cur != 0:
    splay(cur)
    lct[cur].ch1 = last
    pullUp(cur)
    last = cur
    cur = lct[cur].par
  splay(x)

proc makeRoot(x: int) {.inline.} =
  access(x)
  applyRev(x)

proc link(x, y: int) {.inline.} =
  makeRoot(x)
  lct[x].par = y

proc cut(x, y: int) {.inline.} =
  makeRoot(x)
  access(y)
  lct[y].ch0 = 0
  lct[x].par = 0
  pullUp(y)

proc queryMaxEdgeNode(u, v: int): int =
  makeRoot(u)
  access(v)
  return lct[v].maxNode

proc queryFirstEdgeNode(u, v: int): int =
  makeRoot(u)
  access(v)
  splay(u)
  pushDown(u)
  var cur = lct[u].ch1
  while true:
    pushDown(cur)
    if lct[cur].ch0 == 0:
      return cur
    cur = lct[cur].ch0

proc initLct(treeEdges: seq[int]) =
  let totalNodes = vertexCount + treeEdges.len
  lct = newSeq[LctNode](totalNodes + 1)
  lctStack = newSeq[int](totalNodes + 2)
  slotEdge = newSeq[int](treeEdges.len)
  for v in 1..vertexCount:
    lct[v].weight = -1'i32
    lct[v].maxNode = v
  for s in 0..<treeEdges.len:
    let e = treeEdges[s]
    let node = vertexCount + 1 + s
    slotEdge[s] = e
    lct[node].weight = int32(edgeC[e])
    lct[node].maxNode = node
    link(edgeU[e], node)
    link(node, edgeV[e])

proc swapTreeEdge(outNode, newEdge: int, inTree: var seq[uint8], degs: var seq[int]) =
  let slot = outNode - vertexCount - 1
  let oldEdge = slotEdge[slot]
  let ou = edgeU[oldEdge]
  let ov = edgeV[oldEdge]
  let nu = edgeU[newEdge]
  let nv = edgeV[newEdge]
  cut(ou, outNode)
  cut(outNode, ov)
  lct[outNode].par = 0
  lct[outNode].ch0 = 0
  lct[outNode].ch1 = 0
  lct[outNode].rev = 0'u8
  lct[outNode].weight = int32(edgeC[newEdge])
  lct[outNode].maxNode = outNode
  slotEdge[slot] = newEdge
  link(nu, outNode)
  link(outNode, nv)
  inTree[oldEdge] = 0'u8
  inTree[newEdge] = 1'u8
  dec degs[ou]
  dec degs[ov]
  inc degs[nu]
  inc degs[nv]

proc polishWithLct(costOrder: seq[int], edges: var seq[int], outCost: var int64,
                   outMaxDeg: var int, degLimit: int) =
  let need = vertexCount - 1
  if need <= 1:
    return
  initLct(edges)
  var inTree = newSeq[uint8](edgeCount + 1)
  var degs = newSeq[int](vertexCount + 1)
  for s in 0..<need:
    let e = edges[s]
    inTree[e] = 1'u8
    inc degs[edgeU[e]]
    inc degs[edgeV[e]]
  let maxPasses =
    if edgeCount <= 2000: 60
    elif edgeCount <= 15000: 20
    elif edgeCount <= 50000: 6
    else: 2
  var passIdx = 0
  var improved = true
  while passIdx < maxPasses and improved:
    improved = false
    var swapsInPass = 0
    var maxTreeCost = 0
    for s in 0..<need:
      let c = edgeC[slotEdge[s]]
      if c > maxTreeCost:
        maxTreeCost = c
    for idx in 0..<edgeCount:
      let e = costOrder[idx]
      if inTree[e] != 0'u8:
        continue
      let c = edgeC[e]
      if c >= maxTreeCost:
        break
      let u = edgeU[e]
      let v = edgeV[e]
      let du = degs[u]
      let dv = degs[v]
      if du >= degLimit and dv >= degLimit:
        continue
      var outNode = 0
      if du >= degLimit:
        outNode = queryFirstEdgeNode(u, v)
      elif dv >= degLimit:
        outNode = queryFirstEdgeNode(v, u)
      else:
        outNode = queryMaxEdgeNode(u, v)
      if outNode > vertexCount:
        let outEdge = slotEdge[outNode - vertexCount - 1]
        if c < edgeC[outEdge]:
          swapTreeEdge(outNode, e, inTree, degs)
          improved = true
          inc swapsInPass
    inc passIdx
    if edgeCount > 50000 and swapsInPass < 16:
      break
  for s in 0..<need:
    edges[s] = slotEdge[s]
  evaluateTree(edges, outCost, outMaxDeg, degs)

proc buildTreeAdjacency(edges: seq[int], head: var seq[int], adjTo: var seq[int],
                        adjNext: var seq[int], adjEdge: var seq[int]) =
  for v in 1..vertexCount:
    head[v] = -1
  var edgePtr = 0
  for idx in 0..<edges.len:
    let e = edges[idx]
    let u = edgeU[e]
    let v = edgeV[e]
    adjTo[edgePtr] = v
    adjEdge[edgePtr] = e
    adjNext[edgePtr] = head[u]
    head[u] = edgePtr
    inc edgePtr
    adjTo[edgePtr] = u
    adjEdge[edgePtr] = e
    adjNext[edgePtr] = head[v]
    head[v] = edgePtr
    inc edgePtr

proc rootTreeBfs(head: seq[int], adjTo: seq[int], adjNext: seq[int], adjEdge: seq[int],
                 parent: var seq[int], parentEdge: var seq[int], depth: var seq[int],
                 queue: var seq[int]) =
  for v in 1..vertexCount:
    parent[v] = -1
    parentEdge[v] = 0
    depth[v] = 0
  var qh = 0
  var qt = 0
  parent[1] = 0
  queue[qt] = 1
  inc qt
  while qh < qt:
    let u = queue[qh]
    inc qh
    var edgePtr = head[u]
    while edgePtr != -1:
      let v = adjTo[edgePtr]
      if parent[v] == -1:
        parent[v] = u
        parentEdge[v] = adjEdge[edgePtr]
        depth[v] = depth[u] + 1
        queue[qt] = v
        inc qt
      edgePtr = adjNext[edgePtr]

proc findEdgeOnPathMatching(target: int, a, b: int, parent: seq[int],
                            parentEdge: seq[int], depth: seq[int]): int =
  var x = a
  var y = b
  while depth[x] > depth[y]:
    if x == target:
      return parentEdge[x]
    let px = parent[x]
    if px == target:
      return parentEdge[x]
    x = px
  while depth[y] > depth[x]:
    if y == target:
      return parentEdge[y]
    let py = parent[y]
    if py == target:
      return parentEdge[y]
    y = py
  while x != y:
    if x == target:
      return parentEdge[x]
    if y == target:
      return parentEdge[y]
    let px = parent[x]
    if px == target:
      return parentEdge[x]
    let py = parent[y]
    if py == target:
      return parentEdge[y]
    x = px
    y = py
  return 0

proc reduceMaxDegreeFR(costOrder: seq[int], edges: var seq[int],
                       outCost: var int64, outMaxDeg: var int) =
  let need = vertexCount - 1
  if need <= 1:
    return
  var degs = newSeq[int](vertexCount + 1)
  var inTree = newSeq[uint8](edgeCount + 1)
  var head = newSeq[int](vertexCount + 1)
  var adjTo = newSeq[int](2 * need + 4)
  var adjNext = newSeq[int](2 * need + 4)
  var adjEdge = newSeq[int](2 * need + 4)
  var parent = newSeq[int](vertexCount + 1)
  var parentEdge = newSeq[int](vertexCount + 1)
  var depth = newSeq[int](vertexCount + 1)
  var queue = newSeq[int](vertexCount + 2)
  var state = newSeq[uint8](vertexCount + 1)
  var witEdge = newSeq[int](vertexCount + 1)
  var treeSlot = newSeq[int](edgeCount + 1)
  var pathList = newSeq[int](vertexCount + 2)

  var curCost = 0'i64
  var curMax = 0
  evaluateTree(edges, curCost, curMax, degs)
  for s in 0..<need:
    let e = edges[s]
    inTree[e] = 1'u8
    treeSlot[e] = s

  let maxPasses =
    if vertexCount <= 500: 1200
    elif vertexCount <= 3000: 400
    else: 100
  var passes = 0
  while curMax > degreeBound and passes < maxPasses:
    inc passes
    let k = curMax
    var badCount = 0
    for v in 1..vertexCount:
      if degs[v] == k:
        state[v] = 2'u8
        inc badCount
      elif degs[v] == k - 1:
        state[v] = 1'u8
      else:
        state[v] = 0'u8
      witEdge[v] = 0

    buildTreeAdjacency(edges, head, adjTo, adjNext, adjEdge)
    rootTreeBfs(head, adjTo, adjNext, adjEdge, parent, parentEdge, depth, queue)

    resetDsu()
    for s in 0..<need:
      let e = edges[s]
      let u = edgeU[e]
      let v = edgeV[e]
      if state[u] == 0'u8 and state[v] == 0'u8:
        discard unite(u, v)

    var improved = false
    var expanded = true
    var waveGuard = 0
    while expanded and not improved and waveGuard < 32:
      expanded = false
      inc waveGuard
      for idx in 0..<edgeCount:
        let e = costOrder[idx]
        if inTree[e] != 0'u8:
          continue
        let u = edgeU[e]
        let v = edgeV[e]
        if state[u] != 0'u8 or state[v] != 0'u8:
          continue
        if findRoot(u) == findRoot(v):
          continue
        var x = u
        var y = v
        var pLen = 0
        var badNode = 0
        while depth[x] > depth[y]:
          if state[x] == 2'u8:
            badNode = x
            break
          if state[x] == 1'u8:
            pathList[pLen] = x
            inc pLen
          x = parent[x]
        if badNode == 0:
          while depth[y] > depth[x]:
            if state[y] == 2'u8:
              badNode = y
              break
            if state[y] == 1'u8:
              pathList[pLen] = y
              inc pLen
            y = parent[y]
        if badNode == 0:
          while x != y:
            if state[x] == 2'u8:
              badNode = x
              break
            if state[y] == 2'u8:
              badNode = y
              break
            if state[x] == 1'u8:
              pathList[pLen] = x
              inc pLen
            if state[y] == 1'u8:
              pathList[pLen] = y
              inc pLen
            x = parent[x]
            y = parent[y]
        if badNode == 0 and state[x] == 2'u8:
          badNode = x
        if badNode == 0 and state[x] == 1'u8:
          pathList[pLen] = x
          inc pLen

        if badNode != 0:
          let outEdge = findEdgeOnPathMatching(badNode, u, v, parent, parentEdge, depth)
          if outEdge != 0:
            if degs[u] <= k - 2 and degs[v] <= k - 2:
              let slot = treeSlot[outEdge]
              let ou = edgeU[outEdge]
              let ov = edgeV[outEdge]
              edges[slot] = e
              treeSlot[outEdge] = -1
              treeSlot[e] = slot
              inTree[outEdge] = 0'u8
              inTree[e] = 1'u8
              dec degs[ou]
              dec degs[ov]
              inc degs[u]
              inc degs[v]
              improved = true
              break
            else:
              var backupEdges = edges
              var backupDegs = degs
              var backupInTree = inTree
              var backupSlot = treeSlot
              var seenVert = newSeq[uint8](vertexCount + 1)
              var activeEdges = newSeq[int](0)
              var ok = true
              var workQueue = newSeq[int](0)
              var wqh = 0
              workQueue.add(u)
              workQueue.add(v)
              while wqh < workQueue.len and ok:
                let z = workQueue[wqh]
                inc wqh
                if degs[z] <= k - 2:
                  continue
                if seenVert[z] != 0'u8:
                  ok = false
                  break
                seenVert[z] = 1'u8
                let we = witEdge[z]
                if we == 0:
                  ok = false
                  break
                activeEdges.add(we)
                workQueue.add(edgeU[we])
                workQueue.add(edgeV[we])
              if ok and activeEdges.len > 0:
                var appliedOk = true
                for aIdx in countdown(activeEdges.len - 1, 0):
                  let we = activeEdges[aIdx]
                  let wu = edgeU[we]
                  let wv = edgeV[we]
                  if inTree[we] != 0'u8 or degs[wu] >= k - 1 or degs[wv] >= k - 1:
                    appliedOk = false
                    break
                  buildTreeAdjacency(edges, head, adjTo, adjNext, adjEdge)
                  rootTreeBfs(head, adjTo, adjNext, adjEdge, parent, parentEdge, depth, queue)
                  var tx = wu
                  var ty = wv
                  var cutEdge = 0
                  var bestCutDeg = -1
                  while depth[tx] > depth[ty]:
                    if degs[tx] >= k - 1 and degs[tx] > bestCutDeg:
                      bestCutDeg = degs[tx]
                      cutEdge = parentEdge[tx]
                    elif degs[parent[tx]] >= k - 1 and degs[parent[tx]] > bestCutDeg:
                      bestCutDeg = degs[parent[tx]]
                      cutEdge = parentEdge[tx]
                    tx = parent[tx]
                  while depth[ty] > depth[tx]:
                    if degs[ty] >= k - 1 and degs[ty] > bestCutDeg:
                      bestCutDeg = degs[ty]
                      cutEdge = parentEdge[ty]
                    elif degs[parent[ty]] >= k - 1 and degs[parent[ty]] > bestCutDeg:
                      bestCutDeg = degs[parent[ty]]
                      cutEdge = parentEdge[ty]
                    ty = parent[ty]
                  while tx != ty:
                    if degs[tx] >= k - 1 and degs[tx] > bestCutDeg:
                      bestCutDeg = degs[tx]
                      cutEdge = parentEdge[tx]
                    elif degs[parent[tx]] >= k - 1 and degs[parent[tx]] > bestCutDeg:
                      bestCutDeg = degs[parent[tx]]
                      cutEdge = parentEdge[tx]
                    if degs[ty] >= k - 1 and degs[ty] > bestCutDeg:
                      bestCutDeg = degs[ty]
                      cutEdge = parentEdge[ty]
                    elif degs[parent[ty]] >= k - 1 and degs[parent[ty]] > bestCutDeg:
                      bestCutDeg = degs[parent[ty]]
                      cutEdge = parentEdge[ty]
                    tx = parent[tx]
                    ty = parent[ty]
                  if cutEdge == 0:
                    appliedOk = false
                    break
                  let slot = treeSlot[cutEdge]
                  edges[slot] = we
                  treeSlot[cutEdge] = -1
                  treeSlot[we] = slot
                  inTree[cutEdge] = 0'u8
                  inTree[we] = 1'u8
                  dec degs[edgeU[cutEdge]]
                  dec degs[edgeV[cutEdge]]
                  inc degs[wu]
                  inc degs[wv]
                if appliedOk and inTree[e] == 0'u8 and degs[u] <= k - 2 and degs[v] <= k - 2:
                  buildTreeAdjacency(edges, head, adjTo, adjNext, adjEdge)
                  rootTreeBfs(head, adjTo, adjNext, adjEdge, parent, parentEdge, depth, queue)
                  let finOut = findEdgeOnPathMatching(badNode, u, v, parent, parentEdge, depth)
                  if finOut != 0 and degs[badNode] == k:
                    let slot = treeSlot[finOut]
                    edges[slot] = e
                    treeSlot[finOut] = -1
                    treeSlot[e] = slot
                    inTree[finOut] = 0'u8
                    inTree[e] = 1'u8
                    dec degs[edgeU[finOut]]
                    dec degs[edgeV[finOut]]
                    inc degs[u]
                    inc degs[v]
                    improved = true
                  else:
                    appliedOk = false
                else:
                  appliedOk = false
                if not appliedOk:
                  edges = backupEdges
                  degs = backupDegs
                  inTree = backupInTree
                  treeSlot = backupSlot
                else:
                  break
        elif pLen > 0:
          var anyNew = false
          for pi in 0..<pLen:
            let w = pathList[pi]
            if state[w] == 1'u8:
              state[w] = 0'u8
              witEdge[w] = e
              discard unite(u, w)
              anyNew = true
          if anyNew:
            discard unite(u, v)
            expanded = true
            break
    if not improved:
      break
    evaluateTree(edges, curCost, curMax, degs)
  evaluateTree(edges, outCost, outMaxDeg, degs)

proc main() =
  loadInputBuffer()
  if not nextInt(vertexCount):
    return
  discard nextInt(rawEdgeCount)
  discard nextInt(degreeBound)

  if vertexCount <= 1:
    appendInt64(0)
    appendChar(' ')
    appendInt64(0)
    appendChar('\n')
    flushOutput()
    return

  var tableCap = 16
  while tableCap < rawEdgeCount * 2 + 16:
    tableCap = tableCap shl 1
  let tableMask = uint64(tableCap - 1)
  var htKey = newSeq[uint64](tableCap)
  var htVal = newSeq[int](tableCap)

  edgeU = newSeq[int](rawEdgeCount + 1)
  edgeV = newSeq[int](rawEdgeCount + 1)
  edgeC = newSeq[int](rawEdgeCount + 1)
  edgeCount = 0

  for i in 0..<rawEdgeCount:
    var u = 0
    var v = 0
    var c = 0
    if not nextInt(u) or not nextInt(v) or not nextInt(c):
      break
    if u == v or u < 1 or u > vertexCount or v < 1 or v > vertexCount:
      continue
    var a = u
    var b = v
    if a > b:
      let tmp = a
      a = b
      b = tmp
    let key = (uint64(a) shl 16) or uint64(b)
    var slot = int((((key xor (key shr 30)) * 0xbf58476d1ce4e5b9'u64) and tableMask))
    while true:
      let curKey = htKey[slot]
      if curKey == 0'u64:
        inc edgeCount
        edgeU[edgeCount] = u
        edgeV[edgeCount] = v
        edgeC[edgeCount] = c
        htKey[slot] = key
        htVal[slot] = edgeCount
        break
      elif curKey == key:
        let idx = htVal[slot]
        if c < edgeC[idx]:
          edgeC[idx] = c
          edgeU[idx] = u
          edgeV[idx] = v
        break
      slot = (slot + 1) and int(tableMask)

  dsuParent = newSeq[int](vertexCount + 1)
  dsuSize = newSeq[int](vertexCount + 1)
  radixTemp = newSeq[int](edgeCount + 2)

  var costOrder = newSeq[int](edgeCount)
  var keys = newSeq[int64](edgeCount + 1)
  for e in 1..edgeCount:
    costOrder[e - 1] = e
    keys[e] = int64(edgeC[e])
  radixSortEdges(costOrder, keys, edgeCount)

  mstEdges = newSeq[int](vertexCount - 1)
  mstDeg = newSeq[int](vertexCount + 1)
  discard runKruskal(costOrder, mstEdges, mstDeg, mstCost, mstMaxDeg)
  updateCandidate(mstEdges, mstCost, mstMaxDeg)

  if mstMaxDeg > degreeBound and vertexCount >= 3:
    var workOrder = costOrder
    var workEdges = newSeq[int](vertexCount - 1)
    var workDeg = newSeq[int](vertexCount + 1)
    var workCost = 0'i64
    var workMaxDeg = 0

    if runTwoStageDcKruskal(costOrder, workEdges, workDeg, workCost, workMaxDeg):
      updateCandidate(workEdges, workCost, workMaxDeg)

    var excess = newSeq[int64](vertexCount + 1)
    for v in 1..vertexCount:
      if mstDeg[v] > degreeBound:
        excess[v] = int64(mstDeg[v] - degreeBound)

    let biases = [8'i64, 32'i64, 128'i64, 512'i64]
    for bi in 0..<biases.len:
      let bWeight = biases[bi]
      for e in 1..edgeCount:
        keys[e] = (int64(edgeC[e]) shl 4) + bWeight * (excess[edgeU[e]] + excess[edgeV[e]])
        workOrder[e - 1] = e
      radixSortEdges(workOrder, keys, edgeCount)
      if runTwoStageDcKruskal(workOrder, workEdges, workDeg, workCost, workMaxDeg):
        updateCandidate(workEdges, workCost, workMaxDeg)
      if runKruskal(workOrder, workEdges, workDeg, workCost, workMaxDeg):
        evaluateTree(workEdges, workCost, workMaxDeg, workDeg)
        updateCandidate(workEdges, workCost, workMaxDeg)

    var lam = newSeq[int64](vertexCount + 1)
    var costScaled = newSeq[int64](edgeCount + 1)
    var sumEdgeCost = 0'i64
    for e in 1..edgeCount:
      costScaled[e] = int64(edgeC[e]) * CostScale
      sumEdgeCost += int64(edgeC[e])
    let avgCost = max(1'i64, sumEdgeCost div max(1'i64, int64(edgeCount)))

    let maxLagIter =
      if edgeCount <= 2000: 100
      elif edgeCount <= 10000: 60
      elif edgeCount <= 40000: 40
      else: 32

    var dcEdges = newSeq[int](vertexCount - 1)
    var dcDeg = newSeq[int](vertexCount + 1)
    var dcCost = 0'i64
    var dcMaxDeg = 0

    var bestLB = -1000000000000000'i64
    var alpha = 2.0
    var stale = 0
    for iter in 0..<maxLagIter:
      var sumLam = 0'i64
      for v in 1..vertexCount:
        sumLam += lam[v]
      for e in 1..edgeCount:
        keys[e] = costScaled[e] + lam[edgeU[e]] + lam[edgeV[e]]
        workOrder[e - 1] = e
      radixSortEdges(workOrder, keys, edgeCount)

      var lagObj = 0'i64
      if runKruskal(workOrder, workEdges, workDeg, workCost, workMaxDeg):
        for idx in 0..<workEdges.len:
          lagObj += keys[workEdges[idx]]
        lagObj -= int64(degreeBound) * sumLam
        updateCandidate(workEdges, workCost, workMaxDeg)

      if workMaxDeg > degreeBound:
        if runTwoStageDcKruskal(workOrder, dcEdges, dcDeg, dcCost, dcMaxDeg):
          updateCandidate(dcEdges, dcCost, dcMaxDeg)

      if lagObj > bestLB:
        bestLB = lagObj
        stale = 0
      else:
        inc stale
        if stale >= 5:
          alpha *= 0.65
          stale = 0

      var norm2 = 0'i64
      var violated = 0
      for v in 1..vertexCount:
        let g = int64(workDeg[v] - degreeBound)
        norm2 += g * g
        if g > 0:
          inc violated
      if violated == 0:
        break

      let ubRef =
        if bestMaxDeg <= degreeBound: bestCost * CostScale
        else: max(mstCost * 2'i64, mstCost + avgCost * int64(vertexCount)) * CostScale
      var gap = float(ubRef - lagObj)
      if gap < float(CostScale * max(4'i64, avgCost)):
        gap = float(CostScale * max(4'i64, avgCost))
      let step = alpha * gap / float(norm2)
      for v in 1..vertexCount:
        let g = workDeg[v] - degreeBound
        var delta = int64(step * float(g))
        if g > 0 and delta <= 0:
          delta = max(1'i64, CostScale div 2'i64)
        var nextLam = lam[v] + delta
        if nextLam < 0'i64:
          nextLam = 0'i64
        elif nextLam > MaxMultiplier:
          nextLam = MaxMultiplier
        lam[v] = nextLam

    if bestMaxDeg > degreeBound:
      for v in 1..vertexCount:
        lam[v] = 0'i64
      let feasIter =
        if edgeCount <= 5000: 60
        elif edgeCount <= 30000: 25
        else: 10
      for iter in 0..<feasIter:
        for e in 1..edgeCount:
          keys[e] = int64(edgeC[e]) + lam[edgeU[e]] + lam[edgeV[e]]
          workOrder[e - 1] = e
        radixSortEdges(workOrder, keys, edgeCount)
        if runKruskal(workOrder, workEdges, workDeg, workCost, workMaxDeg):
          updateCandidate(workEdges, workCost, workMaxDeg)
          if bestMaxDeg <= degreeBound:
            break
        if runTwoStageDcKruskal(workOrder, dcEdges, dcDeg, dcCost, dcMaxDeg):
          updateCandidate(dcEdges, dcCost, dcMaxDeg)
          if bestMaxDeg <= degreeBound:
            break
        for v in 1..vertexCount:
          if workDeg[v] > degreeBound:
            let bump = int64(workDeg[v] - degreeBound) * 4000'i64
            var nextLam = lam[v] + bump
            if nextLam > MaxMultiplier:
              nextLam = MaxMultiplier
            lam[v] = nextLam

    if bestMaxDeg > degreeBound:
      var redEdges = bestEdges
      var redCost = bestCost
      var redMax = bestMaxDeg
      reduceMaxDegreeFR(costOrder, redEdges, redCost, redMax)
      updateCandidate(redEdges, redCost, redMax)

    let polishLimit =
      if bestMaxDeg <= degreeBound: degreeBound
      else: bestMaxDeg
    polishWithLct(costOrder, bestEdges, bestCost, bestMaxDeg, polishLimit)

    if hasAlt and edgeCount <= 20000 and altMaxDeg <= polishLimit:
      polishWithLct(costOrder, altEdges, altCost, altMaxDeg, polishLimit)
      if isBetterTree(altCost, altMaxDeg, bestCost, bestMaxDeg):
        bestEdges = altEdges
        bestCost = altCost
        bestMaxDeg = altMaxDeg

  var finalDegs = newSeq[int](vertexCount + 1)
  evaluateTree(bestEdges, bestCost, bestMaxDeg, finalDegs)

  appendInt64(bestCost)
  appendChar(' ')
  appendInt64(int64(bestMaxDeg))
  appendChar('\n')
  for idx in 0..<bestEdges.len:
    let e = bestEdges[idx]
    appendInt64(int64(edgeU[e]))
    appendChar(' ')
    appendInt64(int64(edgeV[e]))
    appendChar('\n')
  flushOutput()

main()
