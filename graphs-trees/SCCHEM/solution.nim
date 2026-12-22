{.push checks: off.}
{.passC: "-O3".}

proc ctz64(mask: uint64): cint {.importc: "__builtin_ctzll", nodecl.}
proc popcnt64(mask: uint64): cint {.importc: "__builtin_popcountll", nodecl.}

var
  inputBuf = ""
  lineBuf = ""
  outBuf = ""
  pos = 0
  rowAdj: array[50, uint64]
  colAdj: array[50, uint64]
  rowComp: array[50, uint64]
  colComp: array[50, uint64]
  rowDeg: array[50, int]
  colDeg: array[50, int]
  rowOrder: array[50, int]
  colOrder: array[50, int]
  globalMatchU: array[50, int]
  globalMatchV: array[50, int]
  curMatchU: array[50, int]
  curMatchV: array[50, int]
  globalUnvisited: uint64
  subUnvisited: uint64
  queue: array[50, int]

proc readInt(): int =
  while pos < inputBuf.len and inputBuf[pos] <= ' ':
    inc pos
  var val = 0
  while pos < inputBuf.len and inputBuf[pos] >= '0' and inputBuf[pos] <= '9':
    val = val * 10 + (ord(inputBuf[pos]) - 48)
    inc pos
  return val

proc readBit(): int =
  while pos < inputBuf.len and inputBuf[pos] != '0' and inputBuf[pos] != '1':
    inc pos
  let bit = ord(inputBuf[pos]) - 48
  inc pos
  return bit

proc dfsGlobal(u: int): bool =
  while true:
    var cands = rowComp[u] and globalUnvisited
    if cands == 0'u64:
      return false
    let v = int(ctz64(cands))
    globalUnvisited = globalUnvisited and not (1'u64 shl v)
    let matchedU = globalMatchV[v]
    if matchedU < 0 or dfsGlobal(matchedU):
      globalMatchV[v] = u
      globalMatchU[u] = v
      return true

proc dfsSub(u: int): bool =
  var cands = rowComp[u] and subUnvisited
  while cands != 0'u64:
    let v = int(ctz64(cands))
    cands = cands and (cands - 1'u64)
    subUnvisited = subUnvisited and not (1'u64 shl v)
    let matchedU = curMatchV[v]
    if matchedU < 0:
      curMatchV[v] = u
      curMatchU[u] = v
      return true
    if dfsSub(matchedU):
      curMatchV[v] = u
      curMatchU[u] = v
      return true
  return false

proc solveCase(origM: int, origN: int): int =
  var m = origM
  var n = origN
  if origM <= origN:
    for i in 0 ..< m:
      rowAdj[i] = 0'u64
      rowComp[i] = 0'u64
    for j in 0 ..< n:
      colAdj[j] = 0'u64
      colComp[j] = 0'u64
    for i in 0 ..< m:
      let rowBit = 1'u64 shl i
      for j in 0 ..< n:
        let colBit = 1'u64 shl j
        if readBit() == 1:
          rowAdj[i] = rowAdj[i] or colBit
          colAdj[j] = colAdj[j] or rowBit
        else:
          rowComp[i] = rowComp[i] or colBit
          colComp[j] = colComp[j] or rowBit
  else:
    m = origN
    n = origM
    for i in 0 ..< m:
      rowAdj[i] = 0'u64
      rowComp[i] = 0'u64
    for j in 0 ..< n:
      colAdj[j] = 0'u64
      colComp[j] = 0'u64
    for r in 0 ..< origM:
      let colBit = 1'u64 shl r
      for c in 0 ..< origN:
        let rowBit = 1'u64 shl c
        if readBit() == 1:
          rowAdj[c] = rowAdj[c] or colBit
          colAdj[r] = colAdj[r] or rowBit
        else:
          rowComp[c] = rowComp[c] or colBit
          colComp[r] = colComp[r] or rowBit

  var hasEdge = false
  var best = 0
  for i in 0 ..< m:
    let deg = int(popcnt64(rowAdj[i]))
    rowDeg[i] = deg
    if deg > 0:
      hasEdge = true
      if deg + 1 > best:
        best = deg + 1
  if not hasEdge:
    return 0
  for j in 0 ..< n:
    let deg = int(popcnt64(colAdj[j]))
    colDeg[j] = deg
    if deg > 0 and deg + 1 > best:
      best = deg + 1

  let fullUMask = (1'u64 shl m) - 1'u64
  let fullVMask = (1'u64 shl n) - 1'u64

  for i in 0 ..< m:
    globalMatchU[i] = -1
  for j in 0 ..< n:
    globalMatchV[j] = -1

  var globalMatched = 0
  for i in 0 ..< m:
    var freeMask = rowComp[i]
    while freeMask != 0'u64:
      let v = int(ctz64(freeMask))
      if globalMatchV[v] < 0:
        globalMatchV[v] = i
        globalMatchU[i] = v
        inc globalMatched
        break
      freeMask = freeMask and (freeMask - 1'u64)

  for i in 0 ..< m:
    if globalMatchU[i] < 0:
      globalUnvisited = fullVMask
      if dfsGlobal(i):
        inc globalMatched

  if globalMatched < m:
    return m + n - globalMatched

  if m < n:
    var visitedU = 0'u64
    var visitedV = 0'u64
    var head = 0
    var tail = 0
    for j in 0 ..< n:
      if globalMatchV[j] < 0:
        visitedV = visitedV or (1'u64 shl j)
        queue[tail] = j
        inc tail
    while head < tail:
      let v = queue[head]
      inc head
      var cands = colComp[v] and not visitedU
      while cands != 0'u64:
        let u = int(ctz64(cands))
        cands = cands and (cands - 1'u64)
        visitedU = visitedU or (1'u64 shl u)
        let nv = globalMatchU[u]
        if nv >= 0 and (visitedV and (1'u64 shl nv)) == 0'u64:
          visitedV = visitedV or (1'u64 shl nv)
          queue[tail] = nv
          inc tail
    if visitedU != fullUMask:
      return n
  else:
    var visitedFwd = 1'u64
    var head = 0
    var tail = 1
    queue[0] = 0
    while head < tail:
      let u = queue[head]
      inc head
      var cands = rowComp[u]
      while cands != 0'u64:
        let v = int(ctz64(cands))
        cands = cands and (cands - 1'u64)
        let w = globalMatchV[v]
        if w >= 0 and (visitedFwd and (1'u64 shl w)) == 0'u64:
          visitedFwd = visitedFwd or (1'u64 shl w)
          queue[tail] = w
          inc tail
    if visitedFwd != fullUMask:
      return n
    var visitedBwd = 1'u64
    head = 0
    tail = 1
    queue[0] = 0
    while head < tail:
      let w = queue[head]
      inc head
      let v = globalMatchU[w]
      var cands = colComp[v] and not visitedBwd
      while cands != 0'u64:
        let u = int(ctz64(cands))
        cands = cands and (cands - 1'u64)
        visitedBwd = visitedBwd or (1'u64 shl u)
        queue[tail] = u
        inc tail
    if visitedBwd != fullUMask:
      return n

  let globalUb = n - 1
  if best >= globalUb:
    return best

  var rowCount = 0
  for i in 0 ..< m:
    if rowDeg[i] == 0:
      continue
    var dominated = false
    for j in 0 ..< m:
      if j == i:
        continue
      if (rowAdj[i] and rowAdj[j]) == rowAdj[i]:
        if rowAdj[i] != rowAdj[j] or j < i:
          dominated = true
          break
    if not dominated:
      rowOrder[rowCount] = i
      inc rowCount

  var colCount = 0
  for i in 0 ..< n:
    if colDeg[i] == 0:
      continue
    var dominated = false
    for j in 0 ..< n:
      if j == i:
        continue
      if (colAdj[i] and colAdj[j]) == colAdj[i]:
        if colAdj[i] != colAdj[j] or j < i:
          dominated = true
          break
    if not dominated:
      colOrder[colCount] = i
      inc colCount

  for i in 1 ..< rowCount:
    let key = rowOrder[i]
    let keyDeg = rowDeg[key]
    var j = i - 1
    while j >= 0 and rowDeg[rowOrder[j]] < keyDeg:
      rowOrder[j + 1] = rowOrder[j]
      dec j
    rowOrder[j + 1] = key

  for i in 1 ..< colCount:
    let key = colOrder[i]
    let keyDeg = colDeg[key]
    var j = i - 1
    while j >= 0 and colDeg[colOrder[j]] < keyDeg:
      colOrder[j + 1] = colOrder[j]
      dec j
    colOrder[j + 1] = key

  for ri in 0 ..< rowCount:
    let u = rowOrder[ri]
    let uBit = 1'u64 shl u
    let uDeg = rowDeg[u]
    for ci in 0 ..< colCount:
      let v = colOrder[ci]
      let vBit = 1'u64 shl v
      if (rowAdj[u] and vBit) == 0'u64:
        continue
      let upperBound = uDeg + colDeg[v]
      if upperBound <= best:
        break
      let uMask = colAdj[v] xor uBit
      let vMask = rowAdj[u] xor vBit
      if uMask == 0'u64 or vMask == 0'u64:
        continue
      let limit = upperBound - best

      var matched = 0
      var usedU = 0'u64
      var usedV = 0'u64
      var scan = uMask
      while scan != 0'u64:
        let x = int(ctz64(scan))
        scan = scan and (scan - 1'u64)
        let y = globalMatchU[x]
        if (vMask and (1'u64 shl y)) != 0'u64:
          curMatchU[x] = y
          curMatchV[y] = x
          usedU = usedU or (1'u64 shl x)
          usedV = usedV or (1'u64 shl y)
          inc matched
        else:
          curMatchU[x] = -1

      if matched >= limit:
        continue

      var clearV = vMask and not usedV
      while clearV != 0'u64:
        let y = int(ctz64(clearV))
        clearV = clearV and (clearV - 1'u64)
        curMatchV[y] = -1

      var freeU = uMask and not usedU
      var freeV = vMask and not usedV
      var remFreeU = freeU
      while remFreeU != 0'u64:
        let x = int(ctz64(remFreeU))
        remFreeU = remFreeU and (remFreeU - 1'u64)
        let avail = rowComp[x] and freeV
        if avail != 0'u64:
          let y = int(ctz64(avail))
          curMatchU[x] = y
          curMatchV[y] = x
          freeV = freeV and not (1'u64 shl y)
          freeU = freeU and not (1'u64 shl x)
          inc matched
          if matched >= limit:
            break

      if matched >= limit:
        continue

      remFreeU = freeU
      while remFreeU != 0'u64 and matched < limit:
        let x = int(ctz64(remFreeU))
        remFreeU = remFreeU and (remFreeU - 1'u64)
        subUnvisited = vMask
        if dfsSub(x):
          inc matched

      if matched < limit:
        best = upperBound - matched
        if best >= globalUb:
          return best

  return best

while readLine(stdin, lineBuf):
  inputBuf.add lineBuf
  inputBuf.add ' '

let totalCases = readInt()
for caseIdx in 1 .. totalCases:
  let m = readInt()
  let n = readInt()
  let ans = solveCase(m, n)
  outBuf.add "Case "
  outBuf.add $caseIdx
  outBuf.add ": "
  outBuf.add $ans
  outBuf.add '\n'
  if outBuf.len > 65536:
    stdout.write outBuf
    outBuf.setLen 0
stdout.write outBuf
