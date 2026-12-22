{.push checks: off.}
{.passC: "-O3".}

const
  ModVal: int64 = 100000007'i64
  InChunk = 1 shl 16
  OutChunk = 1 shl 18

var
  outBuf = newString(OutChunk)
  outPos = 0

proc readAllInput(): string =
  var data = newString(InChunk)
  var totalLen = 0
  while true:
    if totalLen + InChunk > data.len:
      data.setLen(data.len * 2)
    let got = stdin.readBuffer(addr data[totalLen], InChunk)
    if got <= 0:
      break
    totalLen += got
  data.setLen(totalLen)
  return data

proc nextInt(buf: string; pos: var int; value: var int): bool =
  let totalLen = buf.len
  while pos < totalLen and buf[pos] <= ' ':
    inc pos
  if pos >= totalLen:
    return false
  var sign = 1
  if buf[pos] == '-':
    sign = -1
    inc pos
  var acc = 0
  while pos < totalLen and buf[pos] >= '0' and buf[pos] <= '9':
    acc = acc * 10 + (ord(buf[pos]) - ord('0'))
    inc pos
  value = if sign < 0: -acc else: acc
  return true

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeIntLine(val: int64) =
  if outPos + 32 > OutChunk:
    flushOut()
  var digits: array[24, char]
  var count = 0
  var rem = val
  if rem == 0'i64:
    digits[0] = '0'
    count = 1
  else:
    while rem > 0'i64:
      let nextRem = rem div 10'i64
      digits[count] = chr(ord('0') + int(rem - nextRem * 10'i64))
      inc count
      rem = nextRem
  for i in countdown(count - 1, 0):
    outBuf[outPos] = digits[i]
    inc outPos
  outBuf[outPos] = '\n'
  inc outPos

proc solveCase(inputData: string; pos: var int): int64 =
  var cityCount = 0
  var roadCount = 0
  var targetPairs = 0
  if not nextInt(inputData, pos, cityCount):
    return 0'i64
  discard nextInt(inputData, pos, roadCount)
  discard nextInt(inputData, pos, targetPairs)

  var head = newSeq[int](cityCount + 1)
  for i in 0 .. cityCount:
    head[i] = -1
  var to = newSeq[int](roadCount * 2)
  var nextEdge = newSeq[int](roadCount * 2)
  var edgeIdx = 0

  for _ in 0 ..< roadCount:
    var u = 0
    var v = 0
    discard nextInt(inputData, pos, u)
    discard nextInt(inputData, pos, v)
    if u == v or u < 1 or v < 1 or u > cityCount or v > cityCount:
      continue
    to[edgeIdx] = v
    nextEdge[edgeIdx] = head[u]
    head[u] = edgeIdx
    inc edgeIdx
    to[edgeIdx] = u
    nextEdge[edgeIdx] = head[v]
    head[v] = edgeIdx
    inc edgeIdx

  if targetPairs == 0:
    return 1'i64
  if targetPairs < 0 or targetPairs > cityCount div 2:
    return 0'i64

  let limit = targetPairs
  let stride = limit + 1
  var dpFree = newSeq[int64]((cityCount + 1) * stride)
  var dpUsed = newSeq[int64]((cityCount + 1) * stride)
  var tmpFree = newSeq[int64](stride)
  var tmpUsed = newSeq[int64](stride)
  var ways = newSeq[int64](stride)
  var nextWays = newSeq[int64](stride)
  var subSize = newSeq[int](cityCount + 1)
  var parent = newSeq[int](cityCount + 1)
  var order = newSeq[int](cityCount)
  var visited = newSeq[bool](cityCount + 1)

  ways[0] = 1'i64
  var waysMax = 0

  for root in 1 .. cityCount:
    if visited[root]:
      continue
    visited[root] = true
    parent[root] = 0
    order[0] = root
    var ordLen = 1
    var qPos = 0
    while qPos < ordLen:
      let curr = order[qPos]
      inc qPos
      var e = head[curr]
      while e != -1:
        let nxt = to[e]
        if not visited[nxt]:
          visited[nxt] = true
          parent[nxt] = curr
          order[ordLen] = nxt
          inc ordLen
        e = nextEdge[e]

    for i in 0 ..< ordLen:
      let node = order[i]
      subSize[node] = 1
      let base = node * stride
      dpFree[base] = 1'i64
      dpUsed[base] = 0'i64

    for i in countdown(ordLen - 1, 1):
      let child = order[i]
      let par = parent[child]
      let maxPar = min(limit, subSize[par] div 2)
      let maxChild = min(limit, subSize[child] div 2)
      let newSize = subSize[par] + subSize[child]
      let newMax = min(limit, newSize div 2)
      let pBase = par * stride
      let cBase = child * stride

      for k in 0 .. newMax:
        tmpFree[k] = 0'i64
        tmpUsed[k] = 0'i64

      for a in 0 .. maxPar:
        let pFree = dpFree[pBase + a]
        let pUsed = dpUsed[pBase + a]
        let bLimit = min(maxChild, limit - a)
        for b in 0 .. bLimit:
          let cFree = dpFree[cBase + b]
          let cUsed = dpUsed[cBase + b]
          var cTot = cFree + cUsed
          if cTot >= ModVal:
            cTot -= ModVal
          let ab = a + b
          tmpFree[ab] += pFree * cTot
          tmpUsed[ab] += pUsed * cTot
          if ab + 1 <= limit:
            tmpUsed[ab + 1] += pFree * cFree

      for k in 0 .. newMax:
        dpFree[pBase + k] = tmpFree[k] mod ModVal
        dpUsed[pBase + k] = tmpUsed[k] mod ModVal
      subSize[par] = newSize

    let rBase = root * stride
    let compMax = min(limit, subSize[root] div 2)
    let newWaysMax = min(limit, waysMax + compMax)
    for k in 0 .. newWaysMax:
      nextWays[k] = 0'i64
    for a in 0 .. waysMax:
      let wa = ways[a]
      if wa == 0'i64:
        continue
      let bLimit = min(compMax, limit - a)
      for b in 0 .. bLimit:
        var cTot = dpFree[rBase + b] + dpUsed[rBase + b]
        if cTot >= ModVal:
          cTot -= ModVal
        nextWays[a + b] += wa * cTot
    for k in 0 .. newWaysMax:
      ways[k] = nextWays[k] mod ModVal
    waysMax = newWaysMax

  return ways[limit]

proc main() =
  let inputData = readAllInput()
  var pos = 0
  var testCount = 0
  if not nextInt(inputData, pos, testCount):
    return
  for _ in 0 ..< testCount:
    writeIntLine(solveCase(inputData, pos))
  flushOut()

main()
{.pop.}
