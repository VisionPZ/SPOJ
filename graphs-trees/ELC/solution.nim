{.push checks: off.}
{.passC: "-O3".}

import math

const
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  Sqrt3 = 1.7320508075688772935274463415059
  MinCoord = 0.0
  MaxCoord = 10000.0
  LeafSize = 16
  InfDist = 1e300

type
  KdNode = object
    minX, maxX, minY, maxY: float
    left, right: int
    startIdx, stopIdx: int
    compId: int

  SplitCand = object
    saving: float
    u, v, w: int

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 256)

  rawX: seq[float]
  rawY: seq[float]
  orderIdx: seq[int]
  dupFrom: seq[int]
  dupTo: seq[int]
  repHouse: seq[int]
  ux: seq[float]
  uy: seq[float]

  kdPts: seq[int]
  kdNodes: seq[KdNode]
  kdStack: array[128, int]
  kdStackDist: array[128, float]

  dsuParent: seq[int]
  dsuRank: seq[int]
  pointRoot: seq[int]
  compBestD2: seq[float]
  compBestU: seq[int]
  compBestV: seq[int]
  mstU: seq[int]
  mstV: seq[int]

  vx: seq[float]
  vy: seq[float]
  isSteiner: seq[bool]
  alive: seq[bool]
  adj: seq[seq[int]]
  freeSteiner: seq[int]
  splitHeap: seq[SplitCand]
  outNodeId: seq[int]
  outEdgeU: seq[int]
  outEdgeV: seq[int]
  bfsParent: seq[int]
  bfsDepth: seq[int]
  bfsQueue: seq[int]
  dirtyNode: seq[int]
  dirtyStamp: int
  nbrIdx: array[4, int]
  nbrDist2: array[4, float]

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

proc maybeFlush() =
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc appendInt(value: int) =
  var digits: array[20, char]
  var n = value
  if n < 0:
    outputBuffer.add('-')
    n = -n
  var cnt = 0
  if n == 0:
    outputBuffer.add('0')
    return
  while n > 0:
    let q = n div 10
    digits[cnt] = char(ord('0') + (n - q * 10))
    inc cnt
    n = q
  for i in countdown(cnt - 1, 0):
    outputBuffer.add(digits[i])

proc appendCoord(rawVal: float) =
  var val = rawVal
  if val < MinCoord:
    val = MinCoord
  elif val > MaxCoord:
    val = MaxCoord
  let scaled = int64(val * 1000000.0 + 0.5)
  let intPart = scaled div 1000000'i64
  var fracPart = scaled - intPart * 1000000'i64
  if intPart == 0'i64:
    outputBuffer.add('0')
  else:
    var digits: array[12, char]
    var t = intPart
    var cnt = 0
    while t > 0'i64:
      let q = t div 10'i64
      digits[cnt] = char(ord('0') + int(t - q * 10'i64))
      inc cnt
      t = q
    for i in countdown(cnt - 1, 0):
      outputBuffer.add(digits[i])
  outputBuffer.add('.')
  if fracPart == 0'i64:
    outputBuffer.add('0')
    return
  var fdigits: array[6, char]
  var ft = fracPart
  for i in countdown(5, 0):
    let q = ft div 10'i64
    fdigits[i] = char(ord('0') + int(ft - q * 10'i64))
    ft = q
  var lastPos = 5
  while lastPos > 0 and fdigits[lastPos] == '0':
    dec lastPos
  for i in 0..lastPos:
    outputBuffer.add(fdigits[i])

proc isSpaceByte(ch: char): bool =
  return ch == ' ' or ch == '\n' or ch == '\r' or ch == '\t' or ch == '\v' or ch == '\f'

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and isSpaceByte(inputData[scanPos]):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var sign = 1
  if inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  value = acc * sign
  return true

proc readNextFloat(value: var float): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and isSpaceByte(inputData[scanPos]):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var neg = false
  if inputData[scanPos] == '-':
    neg = true
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var acc = 0.0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10.0 + float(ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  if scanPos < dataLen and inputData[scanPos] == '.':
    inc scanPos
    var scale = 0.1
    while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
      acc += float(ord(inputData[scanPos]) - ord('0')) * scale
      scale *= 0.1
      inc scanPos
  if scanPos < dataLen and (inputData[scanPos] == 'e' or inputData[scanPos] == 'E'):
    inc scanPos
    var expNeg = false
    if scanPos < dataLen and inputData[scanPos] == '-':
      expNeg = true
      inc scanPos
    elif scanPos < dataLen and inputData[scanPos] == '+':
      inc scanPos
    var expVal = 0
    while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
      if expVal < 308:
        expVal = expVal * 10 + (ord(inputData[scanPos]) - ord('0'))
      inc scanPos
    if expVal != 0:
      var mult = 1.0
      var base = 10.0
      var e = expVal
      while e > 0:
        if (e and 1) != 0:
          mult *= base
        base *= base
        e = e shr 1
      if expNeg:
        acc /= mult
      else:
        acc *= mult
  if neg:
    acc = -acc
  if acc == 0.0:
    acc = 0.0
  value = acc
  return true

proc cmpHouse(a, b: int): int =
  let ax = rawX[a]
  let bx = rawX[b]
  if ax < bx: return -1
  if ax > bx: return 1
  let ay = rawY[a]
  let by = rawY[b]
  if ay < by: return -1
  if ay > by: return 1
  if a < b: return -1
  if a > b: return 1
  return 0

proc sortOrderIdx(n: int) =
  var stackLo: array[64, int]
  var stackHi: array[64, int]
  var sp = 0
  if n <= 1:
    return
  stackLo[0] = 0
  stackHi[0] = n - 1
  sp = 1
  while sp > 0:
    dec sp
    var lo = stackLo[sp]
    var hi = stackHi[sp]
    while hi - lo > 16:
      let mid = (lo + hi) shr 1
      if cmpHouse(orderIdx[mid], orderIdx[lo]) < 0:
        swap(orderIdx[mid], orderIdx[lo])
      if cmpHouse(orderIdx[hi], orderIdx[lo]) < 0:
        swap(orderIdx[hi], orderIdx[lo])
      if cmpHouse(orderIdx[hi], orderIdx[mid]) < 0:
        swap(orderIdx[hi], orderIdx[mid])
      let pivot = orderIdx[mid]
      var i = lo
      var j = hi
      while i <= j:
        while cmpHouse(orderIdx[i], pivot) < 0: inc i
        while cmpHouse(orderIdx[j], pivot) > 0: dec j
        if i <= j:
          swap(orderIdx[i], orderIdx[j])
          inc i
          dec j
      if j - lo < hi - i:
        if i < hi:
          stackLo[sp] = i
          stackHi[sp] = hi
          inc sp
        hi = j
      else:
        if lo < j:
          stackLo[sp] = lo
          stackHi[sp] = j
          inc sp
        lo = i
    for i in (lo + 1)..hi:
      let key = orderIdx[i]
      var j = i - 1
      while j >= lo and cmpHouse(orderIdx[j], key) > 0:
        orderIdx[j + 1] = orderIdx[j]
        dec j
      orderIdx[j + 1] = key

proc selectByAxis(loStart, hiStart, target: int, useX: bool) =
  var lo = loStart
  var hi = hiStart
  while lo < hi:
    let mid = (lo + hi) shr 1
    var va = if useX: ux[kdPts[lo]] else: uy[kdPts[lo]]
    var vb = if useX: ux[kdPts[mid]] else: uy[kdPts[mid]]
    var vc = if useX: ux[kdPts[hi]] else: uy[kdPts[hi]]
    if vb < va:
      swap(kdPts[mid], kdPts[lo])
      swap(va, vb)
    if vc < va:
      swap(kdPts[hi], kdPts[lo])
      swap(va, vc)
    if vc < vb:
      swap(kdPts[hi], kdPts[mid])
      swap(vb, vc)
    let pivot = vb
    var lt = lo
    var i = lo
    var gt = hi
    while i <= gt:
      let vi = if useX: ux[kdPts[i]] else: uy[kdPts[i]]
      if vi < pivot:
        swap(kdPts[lt], kdPts[i])
        inc lt
        inc i
      elif vi > pivot:
        swap(kdPts[i], kdPts[gt])
        dec gt
      else:
        inc i
    if target < lt:
      hi = lt - 1
    elif target > gt:
      lo = gt + 1
    else:
      return

proc buildKdNode(startIdx, stopIdx: int): int =
  var minX = InfDist
  var maxX = -InfDist
  var minY = InfDist
  var maxY = -InfDist
  for k in startIdx..<stopIdx:
    let p = kdPts[k]
    let px = ux[p]
    let py = uy[p]
    if px < minX: minX = px
    if px > maxX: maxX = px
    if py < minY: minY = py
    if py > maxY: maxY = py
  let nodeId = kdNodes.len
  kdNodes.add(KdNode(
    minX: minX, maxX: maxX, minY: minY, maxY: maxY,
    left: -1, right: -1, startIdx: startIdx, stopIdx: stopIdx, compId: -1
  ))
  if stopIdx - startIdx <= LeafSize:
    return nodeId
  let useX = (maxX - minX) >= (maxY - minY)
  let mid = (startIdx + stopIdx) shr 1
  selectByAxis(startIdx, stopIdx - 1, mid, useX)
  let leftId = buildKdNode(startIdx, mid)
  let rightId = buildKdNode(mid, stopIdx)
  kdNodes[nodeId].left = leftId
  kdNodes[nodeId].right = rightId
  return nodeId

proc dsuFind(x: int): int =
  var r = x
  while dsuParent[r] != r:
    r = dsuParent[r]
  var cur = x
  while dsuParent[cur] != r:
    let nxt = dsuParent[cur]
    dsuParent[cur] = r
    cur = nxt
  return r

proc dsuUnion(a, b: int): bool =
  var ra = dsuFind(a)
  var rb = dsuFind(b)
  if ra == rb:
    return false
  if dsuRank[ra] < dsuRank[rb]:
    swap(ra, rb)
  dsuParent[rb] = ra
  if dsuRank[ra] == dsuRank[rb]:
    inc dsuRank[ra]
  return true

proc boxDist2(px, py: float, node: KdNode): float =
  var dx = 0.0
  if px < node.minX:
    dx = node.minX - px
  elif px > node.maxX:
    dx = px - node.maxX
  var dy = 0.0
  if py < node.minY:
    dy = node.minY - py
  elif py > node.maxY:
    dy = py - node.maxY
  return dx * dx + dy * dy

proc updateNodeComps() =
  for i in countdown(kdNodes.len - 1, 0):
    if kdNodes[i].left == -1:
      let s = kdNodes[i].startIdx
      let e = kdNodes[i].stopIdx
      let firstComp = pointRoot[kdPts[s]]
      var same = true
      for k in (s + 1)..<e:
        if pointRoot[kdPts[k]] != firstComp:
          same = false
          break
      kdNodes[i].compId = if same: firstComp else: -1
    else:
      let lc = kdNodes[kdNodes[i].left].compId
      let rc = kdNodes[kdNodes[i].right].compId
      kdNodes[i].compId = if lc >= 0 and lc == rc: lc else: -1

proc computeEmst(n: int) =
  mstU.setLen(0)
  mstV.setLen(0)
  if n <= 1:
    return
  kdPts.setLen(n)
  for i in 0..<n:
    kdPts[i] = i
  kdNodes.setLen(0)
  discard buildKdNode(0, n)

  dsuParent.setLen(n)
  dsuRank.setLen(n)
  pointRoot.setLen(n)
  compBestD2.setLen(n)
  compBestU.setLen(n)
  compBestV.setLen(n)
  for i in 0..<n:
    dsuParent[i] = i
    dsuRank[i] = 0

  var compCount = n
  while compCount > 1:
    for i in 0..<n:
      let r = dsuFind(i)
      pointRoot[i] = r
      compBestD2[r] = InfDist
      compBestU[r] = -1
      compBestV[r] = -1
    updateNodeComps()

    for u in 0..<n:
      let myComp = pointRoot[u]
      let px = ux[u]
      let py = uy[u]
      var bestD2 = compBestD2[myComp]
      var bestU = compBestU[myComp]
      var bestV = compBestV[myComp]
      var sp = 1
      kdStack[0] = 0
      kdStackDist[0] = 0.0
      while sp > 0:
        dec sp
        if kdStackDist[sp] > bestD2:
          continue
        let nodeId = kdStack[sp]
        if kdNodes[nodeId].compId == myComp:
          continue
        let leftId = kdNodes[nodeId].left
        if leftId == -1:
          let s = kdNodes[nodeId].startIdx
          let e = kdNodes[nodeId].stopIdx
          for k in s..<e:
            let v = kdPts[k]
            if pointRoot[v] == myComp:
              continue
            let dx = px - ux[v]
            let dy = py - uy[v]
            let d2 = dx * dx + dy * dy
            if d2 < bestD2:
              bestD2 = d2
              bestU = u
              bestV = v
            elif d2 == bestD2 and bestU != -1:
              if u < bestU or (u == bestU and v < bestV):
                bestU = u
                bestV = v
        else:
          let rightId = kdNodes[nodeId].right
          let dl = if kdNodes[leftId].compId == myComp: InfDist else: boxDist2(px, py, kdNodes[leftId])
          let dr = if kdNodes[rightId].compId == myComp: InfDist else: boxDist2(px, py, kdNodes[rightId])
          if dl <= dr:
            if dr <= bestD2:
              kdStack[sp] = rightId
              kdStackDist[sp] = dr
              inc sp
            if dl <= bestD2:
              kdStack[sp] = leftId
              kdStackDist[sp] = dl
              inc sp
          else:
            if dl <= bestD2:
              kdStack[sp] = leftId
              kdStackDist[sp] = dl
              inc sp
            if dr <= bestD2:
              kdStack[sp] = rightId
              kdStackDist[sp] = dr
              inc sp
      if bestU != -1:
        compBestD2[myComp] = bestD2
        compBestU[myComp] = bestU
        compBestV[myComp] = bestV

    var mergedAny = false
    for i in 0..<n:
      if pointRoot[i] == i and compBestU[i] != -1:
        let u = compBestU[i]
        let v = compBestV[i]
        if dsuUnion(u, v):
          mstU.add(u)
          mstV.add(v)
          dec compCount
          mergedAny = true
    if not mergedAny:
      break

proc distXY(ax, ay, bx, by: float): float =
  let dx = bx - ax
  let dy = by - ay
  return sqrt(dx * dx + dy * dy)

proc fermatPoint(ax, ay, bx, by, cx, cy: float, sx, sy: var float) =
  let abx = bx - ax
  let aby = by - ay
  let acx = cx - ax
  let acy = cy - ay
  let bcx = cx - bx
  let bcy = cy - by
  let c2 = abx * abx + aby * aby
  let b2 = acx * acx + acy * acy
  let a2 = bcx * bcx + bcy * bcy
  let a = sqrt(a2)
  let b = sqrt(b2)
  let c = sqrt(c2)
  if a <= 1e-12:
    sx = bx
    sy = by
    return
  if b <= 1e-12 or c <= 1e-12:
    sx = ax
    sy = ay
    return
  if abx * acx + aby * acy <= -0.5 * b * c:
    sx = ax
    sy = ay
    return
  if -abx * bcx - aby * bcy <= -0.5 * a * c:
    sx = bx
    sy = by
    return
  if acx * bcx + acy * bcy <= -0.5 * a * b:
    sx = cx
    sy = cy
    return
  let twiceArea = abs(abx * acy - aby * acx)
  let scaleGuard = 1e-14 * (a2 + b2 + c2)
  let dA = 2.0 * twiceArea + Sqrt3 * (b2 + c2 - a2)
  let dB = 2.0 * twiceArea + Sqrt3 * (a2 + c2 - b2)
  let dC = 2.0 * twiceArea + Sqrt3 * (a2 + b2 - c2)
  if dA <= scaleGuard:
    sx = ax
    sy = ay
    return
  if dB <= scaleGuard:
    sx = bx
    sy = by
    return
  if dC <= scaleGuard:
    sx = cx
    sy = cy
    return
  let wA = 1.0 / dA
  let wB = 1.0 / dB
  let wC = 1.0 / dC
  let wSum = wA + wB + wC
  let fx = (wA * ax + wB * bx + wC * cx) / wSum
  let fy = (wA * ay + wB * by + wC * cy) / wSum
  let costF = distXY(fx, fy, ax, ay) + distXY(fx, fy, bx, by) + distXY(fx, fy, cx, cy)
  let costA = b + c
  let costB = a + c
  let costC = a + b
  if costF <= costA and costF <= costB and costF <= costC:
    sx = fx
    sy = fy
  elif costA <= costB and costA <= costC:
    sx = ax
    sy = ay
  elif costB <= costC:
    sx = bx
    sy = by
  else:
    sx = cx
    sy = cy

proc hasEdge(u, v: int): bool =
  for x in adj[u]:
    if x == v:
      return true
  return false

proc addEdge(u, v: int) =
  adj[u].add(v)
  adj[v].add(u)

proc removeHalfEdge(u, target: int) =
  let lastIdx = adj[u].len - 1
  for i in 0..lastIdx:
    if adj[u][i] == target:
      adj[u][i] = adj[u][lastIdx]
      adj[u].setLen(lastIdx)
      return

proc removeEdge(u, v: int) =
  removeHalfEdge(u, v)
  removeHalfEdge(v, u)

proc heapPush(item: SplitCand) =
  var idx = splitHeap.len
  splitHeap.add(item)
  while idx > 0:
    let parent = (idx - 1) shr 1
    if splitHeap[parent].saving >= splitHeap[idx].saving:
      break
    swap(splitHeap[parent], splitHeap[idx])
    idx = parent

proc heapPop(): SplitCand =
  result = splitHeap[0]
  let lastIdx = splitHeap.len - 1
  if lastIdx == 0:
    splitHeap.setLen(0)
    return
  splitHeap[0] = splitHeap[lastIdx]
  splitHeap.setLen(lastIdx)
  var idx = 0
  while true:
    let left = (idx shl 1) + 1
    let right = left + 1
    var best = idx
    if left < lastIdx and splitHeap[left].saving > splitHeap[best].saving:
      best = left
    if right < lastIdx and splitHeap[right].saving > splitHeap[best].saving:
      best = right
    if best == idx:
      break
    swap(splitHeap[idx], splitHeap[best])
    idx = best

proc tripleSaving(u, v, w: int, sx, sy: var float): float =
  let ax = vx[u]
  let ay = vy[u]
  let bx = vx[v]
  let by = vy[v]
  let cx = vx[w]
  let cy = vy[w]
  fermatPoint(ax, ay, bx, by, cx, cy, sx, sy)
  let oldLen = distXY(ax, ay, bx, by) + distXY(ax, ay, cx, cy)
  let newLen = distXY(sx, sy, ax, ay) + distXY(sx, sy, bx, by) + distXY(sx, sy, cx, cy)
  return oldLen - newLen

proc pushTriplesAroundEdge(u, newNbr: int) =
  if not alive[u]:
    return
  if isSteiner[u] and adj[u].len < 4:
    return
  var sx = 0.0
  var sy = 0.0
  for other in adj[u]:
    if other == newNbr or not alive[other]:
      continue
    let sav = tripleSaving(u, newNbr, other, sx, sy)
    if sav > 1e-8:
      heapPush(SplitCand(saving: sav, u: u, v: newNbr, w: other))

proc pushAllSplitCandidates(totalCap: int) =
  splitHeap.setLen(0)
  var sx = 0.0
  var sy = 0.0
  for u in 0..<totalCap:
    if not alive[u]:
      continue
    if isSteiner[u] and adj[u].len < 4:
      continue
    let deg = adj[u].len
    if deg < 2:
      continue
    for i in 0..<deg:
      let v = adj[u][i]
      if not alive[v]:
        continue
      for j in (i + 1)..<deg:
        let w = adj[u][j]
        if not alive[w]:
          continue
        let sav = tripleSaving(u, v, w, sx, sy)
        if sav > 1e-8:
          heapPush(SplitCand(saving: sav, u: u, v: v, w: w))

proc runGreedySplits(n: int) =
  var sx = 0.0
  var sy = 0.0
  while splitHeap.len > 0:
    let cand = heapPop()
    let u = cand.u
    let v = cand.v
    let w = cand.w
    if not alive[u] or not alive[v] or not alive[w]:
      continue
    if isSteiner[u] and adj[u].len < 4:
      continue
    if not hasEdge(u, v) or not hasEdge(u, w):
      continue
    if freeSteiner.len == 0:
      break
    let sav = tripleSaving(u, v, w, sx, sy)
    if sav <= 1e-8:
      continue
    if distXY(sx, sy, vx[u], vy[u]) <= 1e-7 or
       distXY(sx, sy, vx[v], vy[v]) <= 1e-7 or
       distXY(sx, sy, vx[w], vy[w]) <= 1e-7:
      continue
    let s = freeSteiner[freeSteiner.len - 1]
    freeSteiner.setLen(freeSteiner.len - 1)
    vx[s] = sx
    vy[s] = sy
    isSteiner[s] = true
    alive[s] = true
    adj[s].setLen(0)
    removeEdge(u, v)
    removeEdge(u, w)
    addEdge(s, u)
    addEdge(s, v)
    addEdge(s, w)
    pushTriplesAroundEdge(u, s)
    pushTriplesAroundEdge(v, s)
    pushTriplesAroundEdge(w, s)

proc evalPairing(ax, ay, bx, by, cx, cy, dx, dy, init1x, init1y, init2x, init2y: float,
                 out1x, out1y, out2x, out2y: var float): float =
  var p1x = init1x
  var p1y = init1y
  var p2x = init2x
  var p2y = init2y
  for it in 0..<5:
    fermatPoint(ax, ay, bx, by, p2x, p2y, p1x, p1y)
    fermatPoint(cx, cy, dx, dy, p1x, p1y, p2x, p2y)
  out1x = p1x
  out1y = p1y
  out2x = p2x
  out2y = p2y
  return distXY(ax, ay, p1x, p1y) + distXY(bx, by, p1x, p1y) +
         distXY(p1x, p1y, p2x, p2y) +
         distXY(cx, cy, p2x, p2y) + distXY(dx, dy, p2x, p2y)

proc relaxAndCollapse(n, totalCap: int): float =
  var maxMove = 0.0
  var fx = 0.0
  var fy = 0.0
  for s in n..<totalCap:
    if not alive[s]:
      continue
    if adj[s].len != 3:
      continue
    let a = adj[s][0]
    let b = adj[s][1]
    let c = adj[s][2]
    fermatPoint(vx[a], vy[a], vx[b], vy[b], vx[c], vy[c], fx, fy)
    let move = distXY(vx[s], vy[s], fx, fy)
    if move > maxMove:
      maxMove = move
    vx[s] = fx
    vy[s] = fy
    var mergeTarget = -1
    if distXY(fx, fy, vx[a], vy[a]) <= 1e-7:
      mergeTarget = a
    elif distXY(fx, fy, vx[b], vy[b]) <= 1e-7:
      mergeTarget = b
    elif distXY(fx, fy, vx[c], vy[c]) <= 1e-7:
      mergeTarget = c
    if mergeTarget != -1:
      let other1 = if mergeTarget == a: b else: a
      let other2 = if mergeTarget == c: b else: c
      removeEdge(s, a)
      removeEdge(s, b)
      removeEdge(s, c)
      addEdge(mergeTarget, other1)
      addEdge(mergeTarget, other2)
      alive[s] = false
      freeSteiner.add(s)
  return maxMove

proc tryTopologyFlips(n, totalCap: int): bool =
  var changed = false
  var c1x = 0.0
  var c1y = 0.0
  var c2x = 0.0
  var c2y = 0.0
  var p1x = 0.0
  var p1y = 0.0
  var p2x = 0.0
  var p2y = 0.0
  var q1x = 0.0
  var q1y = 0.0
  var q2x = 0.0
  var q2y = 0.0
  for s1 in n..<totalCap:
    if not alive[s1] or adj[s1].len != 3:
      continue
    var foundPeer = -1
    for nb in adj[s1]:
      if nb > s1 and alive[nb] and isSteiner[nb] and adj[nb].len == 3:
        foundPeer = nb
        break
    if foundPeer == -1:
      continue
    var s2List: array[3, int]
    var s2Count = 0
    for nb in adj[s1]:
      if nb > s1 and alive[nb] and isSteiner[nb] and adj[nb].len == 3:
        s2List[s2Count] = nb
        inc s2Count
    for idx in 0..<s2Count:
      if not alive[s1] or adj[s1].len != 3:
        break
      let s2 = s2List[idx]
      if not alive[s2] or adj[s2].len != 3 or not hasEdge(s1, s2):
        continue
      var a = -1
      var b = -1
      for nb in adj[s1]:
        if nb != s2:
          if a == -1: a = nb
          else: b = nb
      var c = -1
      var d = -1
      for nb in adj[s2]:
        if nb != s1:
          if c == -1: c = nb
          else: d = nb
      if a == -1 or b == -1 or c == -1 or d == -1:
        continue
      let curLen = distXY(vx[a], vy[a], vx[s1], vy[s1]) +
                   distXY(vx[b], vy[b], vx[s1], vy[s1]) +
                   distXY(vx[s1], vy[s1], vx[s2], vy[s2]) +
                   distXY(vx[c], vy[c], vx[s2], vy[s2]) +
                   distXY(vx[d], vy[d], vx[s2], vy[s2])
      let mx = 0.5 * (vx[s1] + vx[s2])
      let my = 0.5 * (vy[s1] + vy[s2])
      let len1 = evalPairing(vx[a], vy[a], vx[c], vy[c], vx[b], vy[b], vx[d], vy[d],
                             0.5 * (vx[a] + vx[c]), 0.5 * (vy[a] + vy[c]),
                             0.5 * (vx[b] + vx[d]), 0.5 * (vy[b] + vy[d]),
                             p1x, p1y, p2x, p2y)
      let len2 = evalPairing(vx[a], vy[a], vx[d], vy[d], vx[b], vy[b], vx[c], vy[c],
                             0.5 * (vx[a] + vx[d]), 0.5 * (vy[a] + vy[d]),
                             0.5 * (vx[b] + vx[c]), 0.5 * (vy[b] + vy[c]),
                             q1x, q1y, q2x, q2y)
      let len1b = evalPairing(vx[a], vy[a], vx[c], vy[c], vx[b], vy[b], vx[d], vy[d],
                              mx, my, mx, my, c1x, c1y, c2x, c2y)
      var best1 = len1
      var b1x = p1x
      var b1y = p1y
      var b2x = p2x
      var b2y = p2y
      if len1b < best1:
        best1 = len1b
        b1x = c1x
        b1y = c1y
        b2x = c2x
        b2y = c2y
      let len2b = evalPairing(vx[a], vy[a], vx[d], vy[d], vx[b], vy[b], vx[c], vy[c],
                              mx, my, mx, my, c1x, c1y, c2x, c2y)
      var best2 = len2
      var e1x = q1x
      var e1y = q1y
      var e2x = q2x
      var e2y = q2y
      if len2b < best2:
        best2 = len2b
        e1x = c1x
        e1y = c1y
        e2x = c2x
        e2y = c2y
      if best1 < curLen - 1e-6 and best1 <= best2:
        removeEdge(s1, b)
        removeEdge(s2, c)
        addEdge(s1, c)
        addEdge(s2, b)
        vx[s1] = b1x
        vy[s1] = b1y
        vx[s2] = b2x
        vy[s2] = b2y
        changed = true
      elif best2 < curLen - 1e-6:
        removeEdge(s1, b)
        removeEdge(s2, d)
        addEdge(s1, d)
        addEdge(s2, b)
        vx[s1] = e1x
        vy[s1] = e1y
        vx[s2] = e2x
        vy[s2] = e2y
        changed = true
  return changed

proc cleanupSteiner(n, totalCap: int) =
  var changed = true
  while changed:
    changed = false
    for s in n..<totalCap:
      if not alive[s]:
        continue
      let deg = adj[s].len
      if deg == 0:
        alive[s] = false
        freeSteiner.add(s)
        changed = true
      elif deg == 1:
        let nb = adj[s][0]
        removeEdge(s, nb)
        alive[s] = false
        freeSteiner.add(s)
        changed = true
      elif deg == 2:
        let a = adj[s][0]
        let b = adj[s][1]
        removeEdge(s, a)
        removeEdge(s, b)
        if not hasEdge(a, b):
          addEdge(a, b)
        alive[s] = false
        freeSteiner.add(s)
        changed = true

proc rootTree(totalCap: int) =
  bfsParent.setLen(totalCap)
  bfsDepth.setLen(totalCap)
  for i in 0..<totalCap:
    bfsParent[i] = -2
    bfsDepth[i] = 0
  bfsQueue.setLen(0)
  for start in 0..<totalCap:
    if not alive[start] or bfsParent[start] != -2:
      continue
    bfsParent[start] = -1
    bfsDepth[start] = 0
    bfsQueue.add(start)
    var qh = 0
    while qh < bfsQueue.len:
      let cur = bfsQueue[qh]
      inc qh
      for nb in adj[cur]:
        if alive[nb] and bfsParent[nb] == -2:
          bfsParent[nb] = cur
          bfsDepth[nb] = bfsDepth[cur] + 1
          bfsQueue.add(nb)

proc findMaxEdgeOnPath(u, w, exclA, exclB: int, ea, eb: var int, maxLen: var float): bool =
  var a = u
  var b = w
  var steps = 0
  ea = -1
  eb = -1
  maxLen = -1.0
  while bfsDepth[a] > bfsDepth[b]:
    let pa = bfsParent[a]
    if pa < 0: return false
    if not ((a == exclA and pa == exclB) or (a == exclB and pa == exclA)):
      let l = distXY(vx[a], vy[a], vx[pa], vy[pa])
      if l > maxLen:
        maxLen = l
        ea = a
        eb = pa
    a = pa
    inc steps
    if steps > 128: return false
  while bfsDepth[b] > bfsDepth[a]:
    let pb = bfsParent[b]
    if pb < 0: return false
    if not ((b == exclA and pb == exclB) or (b == exclB and pb == exclA)):
      let l = distXY(vx[b], vy[b], vx[pb], vy[pb])
      if l > maxLen:
        maxLen = l
        ea = b
        eb = pb
    b = pb
    inc steps
    if steps > 128: return false
  while a != b:
    let pa = bfsParent[a]
    let pb = bfsParent[b]
    if pa < 0 or pb < 0: return false
    if not ((a == exclA and pa == exclB) or (a == exclB and pa == exclA)):
      let l = distXY(vx[a], vy[a], vx[pa], vy[pa])
      if l > maxLen:
        maxLen = l
        ea = a
        eb = pa
    if not ((b == exclA and pb == exclB) or (b == exclB and pb == exclA)):
      let l = distXY(vx[b], vy[b], vx[pb], vy[pb])
      if l > maxLen:
        maxLen = l
        ea = b
        eb = pb
    a = pa
    b = pb
    inc steps
    if steps > 128: return false
  return ea != -1

proc markPathDirty(u, w: int) =
  var a = u
  var b = w
  while bfsDepth[a] > bfsDepth[b]:
    dirtyNode[a] = dirtyStamp
    a = bfsParent[a]
  while bfsDepth[b] > bfsDepth[a]:
    dirtyNode[b] = dirtyStamp
    b = bfsParent[b]
  while a != b:
    dirtyNode[a] = dirtyStamp
    dirtyNode[b] = dirtyStamp
    a = bfsParent[a]
    b = bfsParent[b]
  dirtyNode[a] = dirtyStamp

proc isPathClean(u, w: int): bool =
  var a = u
  var b = w
  var steps = 0
  while bfsDepth[a] > bfsDepth[b]:
    if dirtyNode[a] == dirtyStamp: return false
    a = bfsParent[a]
    inc steps
    if steps > 128: return false
  while bfsDepth[b] > bfsDepth[a]:
    if dirtyNode[b] == dirtyStamp: return false
    b = bfsParent[b]
    inc steps
    if steps > 128: return false
  while a != b:
    if dirtyNode[a] == dirtyStamp or dirtyNode[b] == dirtyStamp: return false
    a = bfsParent[a]
    b = bfsParent[b]
    inc steps
    if steps > 128: return false
  if dirtyNode[a] == dirtyStamp: return false
  return true

proc queryKNearest(u, kMax: int): int =
  let px = ux[u]
  let py = uy[u]
  var cnt = 0
  var worstD2 = InfDist
  var sp = 1
  kdStack[0] = 0
  kdStackDist[0] = 0.0
  while sp > 0:
    dec sp
    if kdStackDist[sp] > worstD2:
      continue
    let nodeId = kdStack[sp]
    let leftId = kdNodes[nodeId].left
    if leftId == -1:
      let s = kdNodes[nodeId].startIdx
      let e = kdNodes[nodeId].stopIdx
      for idx in s..<e:
        let v = kdPts[idx]
        if v == u:
          continue
        let dx = px - ux[v]
        let dy = py - uy[v]
        let d2 = dx * dx + dy * dy
        if cnt < kMax:
          var pos = cnt
          inc cnt
          while pos > 0 and d2 < nbrDist2[pos - 1]:
            nbrDist2[pos] = nbrDist2[pos - 1]
            nbrIdx[pos] = nbrIdx[pos - 1]
            dec pos
          nbrDist2[pos] = d2
          nbrIdx[pos] = v
          if cnt == kMax:
            worstD2 = nbrDist2[kMax - 1]
        elif d2 < worstD2:
          var pos = kMax - 1
          while pos > 0 and d2 < nbrDist2[pos - 1]:
            nbrDist2[pos] = nbrDist2[pos - 1]
            nbrIdx[pos] = nbrIdx[pos - 1]
            dec pos
          nbrDist2[pos] = d2
          nbrIdx[pos] = v
          worstD2 = nbrDist2[kMax - 1]
    else:
      let rightId = kdNodes[nodeId].right
      let dl = boxDist2(px, py, kdNodes[leftId])
      let dr = boxDist2(px, py, kdNodes[rightId])
      if dl <= dr:
        if dr <= worstD2:
          kdStack[sp] = rightId
          kdStackDist[sp] = dr
          inc sp
        if dl <= worstD2:
          kdStack[sp] = leftId
          kdStackDist[sp] = dl
          inc sp
      else:
        if dl <= worstD2:
          kdStack[sp] = leftId
          kdStackDist[sp] = dl
          inc sp
        if dr <= worstD2:
          kdStack[sp] = rightId
          kdStackDist[sp] = dr
          inc sp
  return cnt

proc runOneSteinerBridgePass(n, totalCap: int): bool =
  if dirtyNode.len < totalCap:
    dirtyNode.setLen(totalCap)
  inc dirtyStamp
  rootTree(totalCap)
  var changed = false
  var fx = 0.0
  var fy = 0.0
  for u in 0..<n:
    if not alive[u] or dirtyNode[u] == dirtyStamp:
      continue
    if freeSteiner.len == 0:
      break
    if adj[u].len == 0:
      continue
    let kFound = queryKNearest(u, 4)
    var bestSav = 1e-4
    var bestX = -1
    var bestW = -1
    var bestEA = -1
    var bestEB = -1
    var bestSX = 0.0
    var bestSY = 0.0
    for ki in 0..<kFound:
      let w = nbrIdx[ki]
      if not alive[w] or w == u or dirtyNode[w] == dirtyStamp:
        continue
      if hasEdge(u, w):
        continue
      if not isPathClean(u, w):
        continue
      for x in adj[u]:
        if not alive[x] or x == w or dirtyNode[x] == dirtyStamp:
          continue
        var ea = -1
        var eb = -1
        var maxLen = -1.0
        if not findMaxEdgeOnPath(u, w, u, x, ea, eb, maxLen):
          continue
        if dirtyNode[ea] == dirtyStamp or dirtyNode[eb] == dirtyStamp:
          continue
        let uxLen = distXY(vx[u], vy[u], vx[x], vy[x])
        fermatPoint(vx[u], vy[u], vx[x], vy[x], vx[w], vy[w], fx, fy)
        let newLen = distXY(fx, fy, vx[u], vy[u]) +
                     distXY(fx, fy, vx[x], vy[x]) +
                     distXY(fx, fy, vx[w], vy[w])
        let sav = uxLen + maxLen - newLen
        if sav > bestSav and
           distXY(fx, fy, vx[u], vy[u]) > 1e-6 and
           distXY(fx, fy, vx[x], vy[x]) > 1e-6 and
           distXY(fx, fy, vx[w], vy[w]) > 1e-6:
          bestSav = sav
          bestX = x
          bestW = w
          bestEA = ea
          bestEB = eb
          bestSX = fx
          bestSY = fy
    if bestX != -1:
      markPathDirty(u, bestW)
      dirtyNode[u] = dirtyStamp
      dirtyNode[bestX] = dirtyStamp
      dirtyNode[bestW] = dirtyStamp
      dirtyNode[bestEA] = dirtyStamp
      dirtyNode[bestEB] = dirtyStamp
      let s = freeSteiner[freeSteiner.len - 1]
      freeSteiner.setLen(freeSteiner.len - 1)
      vx[s] = bestSX
      vy[s] = bestSY
      isSteiner[s] = true
      alive[s] = true
      adj[s].setLen(0)
      removeEdge(u, bestX)
      removeEdge(bestEA, bestEB)
      addEdge(s, u)
      addEdge(s, bestX)
      addEdge(s, bestW)
      changed = true
  return changed

proc solveCity(houseCount: int) =
  rawX.setLen(houseCount)
  rawY.setLen(houseCount)
  orderIdx.setLen(houseCount)
  for i in 0..<houseCount:
    var x = 0.0
    var y = 0.0
    discard readNextFloat(x)
    discard readNextFloat(y)
    if x < MinCoord: x = MinCoord
    elif x > MaxCoord: x = MaxCoord
    if y < MinCoord: y = MinCoord
    elif y > MaxCoord: y = MaxCoord
    rawX[i] = x
    rawY[i] = y
    orderIdx[i] = i

  sortOrderIdx(houseCount)
  dupFrom.setLen(0)
  dupTo.setLen(0)
  repHouse.setLen(0)
  ux.setLen(0)
  uy.setLen(0)
  for i in 0..<houseCount:
    let h = orderIdx[i]
    if ux.len > 0 and rawX[h] == ux[ux.len - 1] and rawY[h] == uy[uy.len - 1]:
      dupFrom.add(h)
      dupTo.add(repHouse[repHouse.len - 1])
    else:
      repHouse.add(h)
      ux.add(rawX[h])
      uy.add(rawY[h])

  let n = ux.len
  if n <= 1:
    appendInt(0)
    outputBuffer.add('\n')
    appendInt(houseCount - 1)
    outputBuffer.add('\n')
    for i in 0..<dupFrom.len:
      appendInt(dupFrom[i])
      outputBuffer.add(' ')
      appendInt(dupTo[i])
      outputBuffer.add('\n')
    maybeFlush()
    return

  if n == 2:
    appendInt(0)
    outputBuffer.add('\n')
    appendInt(houseCount - 1)
    outputBuffer.add('\n')
    appendInt(repHouse[0])
    outputBuffer.add(' ')
    appendInt(repHouse[1])
    outputBuffer.add('\n')
    for i in 0..<dupFrom.len:
      appendInt(dupFrom[i])
      outputBuffer.add(' ')
      appendInt(dupTo[i])
      outputBuffer.add('\n')
    maybeFlush()
    return

  computeEmst(n)

  let maxSteiner = n - 2
  let totalCap = n + maxSteiner
  vx.setLen(totalCap)
  vy.setLen(totalCap)
  isSteiner.setLen(totalCap)
  alive.setLen(totalCap)
  if adj.len < totalCap:
    adj.setLen(totalCap)
  for i in 0..<n:
    vx[i] = ux[i]
    vy[i] = uy[i]
    isSteiner[i] = false
    alive[i] = true
    adj[i].setLen(0)
  freeSteiner.setLen(0)
  for s in countdown(totalCap - 1, n):
    isSteiner[s] = true
    alive[s] = false
    adj[s].setLen(0)
    freeSteiner.add(s)

  for i in 0..<mstU.len:
    addEdge(mstU[i], mstV[i])

  pushAllSplitCandidates(totalCap)
  runGreedySplits(n)

  var passes = 18
  for pass in 0..<passes:
    let maxMove = relaxAndCollapse(n, totalCap)
    if pass == 3 or pass == 7 or pass == 12:
      discard tryTopologyFlips(n, totalCap)
    elif maxMove < 1e-6 and pass >= 4:
      break

  cleanupSteiner(n, totalCap)
  if n >= 4:
    let bridgeRounds = if n <= 1200: 4 else: 2
    for br in 0..<bridgeRounds:
      if not runOneSteinerBridgePass(n, totalCap):
        break
      pushAllSplitCandidates(totalCap)
      runGreedySplits(n)
      for pass in 0..<10:
        let maxMove = relaxAndCollapse(n, totalCap)
        if pass == 3:
          discard tryTopologyFlips(n, totalCap)
        elif maxMove < 1e-6 and pass >= 3:
          break
      cleanupSteiner(n, totalCap)
  pushAllSplitCandidates(totalCap)
  runGreedySplits(n)
  for pass in 0..<10:
    let maxMove = relaxAndCollapse(n, totalCap)
    if maxMove < 1e-6:
      break
  cleanupSteiner(n, totalCap)

  outNodeId.setLen(totalCap)
  var steinerCount = 0
  for i in 0..<n:
    outNodeId[i] = repHouse[i]
  for s in n..<totalCap:
    if alive[s]:
      outNodeId[s] = houseCount + steinerCount
      inc steinerCount

  outEdgeU.setLen(0)
  outEdgeV.setLen(0)
  for u in 0..<totalCap:
    if not alive[u]:
      continue
    for v in adj[u]:
      if v > u and alive[v]:
        outEdgeU.add(outNodeId[u])
        outEdgeV.add(outNodeId[v])

  appendInt(steinerCount)
  outputBuffer.add('\n')
  for s in n..<totalCap:
    if alive[s]:
      appendCoord(vx[s])
      outputBuffer.add(' ')
      appendCoord(vy[s])
      outputBuffer.add('\n')
      maybeFlush()

  let totalEdges = outEdgeU.len + dupFrom.len
  appendInt(totalEdges)
  outputBuffer.add('\n')
  for i in 0..<outEdgeU.len:
    appendInt(outEdgeU[i])
    outputBuffer.add(' ')
    appendInt(outEdgeV[i])
    outputBuffer.add('\n')
    maybeFlush()
  for i in 0..<dupFrom.len:
    appendInt(dupFrom[i])
    outputBuffer.add(' ')
    appendInt(dupTo[i])
    outputBuffer.add('\n')
    maybeFlush()

proc solve() =
  inputData = readAllStdin()
  var testCount = 0
  if not readNextInt(testCount):
    return
  for tc in 0..<testCount:
    var houseCount = 0
    if not readNextInt(houseCount):
      break
    solveCity(houseCount)
  flushOutput()

solve()
