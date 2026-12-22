{.push checks: off.}
{.passC: "-O3".}

proc popcount64(value: uint64): cint {.importc: "__builtin_popcountll", nodecl.}
proc ctz64(value: uint64): cint {.importc: "__builtin_ctzll", nodecl.}

const
  maxVertices = 100
  maxTarget = 10
  flushThreshold = 1 shl 18

var
  binom: array[maxVertices + 1, array[maxTarget + 1, int64]]
  rawRedLo: array[maxVertices, uint64]
  rawRedHi: array[maxVertices, uint64]
  rawBlueLo: array[maxVertices, uint64]
  rawBlueHi: array[maxVertices, uint64]
  adjLo: array[maxVertices, uint64]
  adjHi: array[maxVertices, uint64]
  orderMap: array[maxVertices, int]
  invOrder: array[maxVertices, int]
  outputBuf: string

proc initBinom() =
  for row in 0..maxVertices:
    binom[row][0] = 1'i64
    let limit = min(row, maxTarget)
    for col in 1..limit:
      binom[row][col] = binom[row - 1][col - 1] + binom[row - 1][col]

proc readAllInput(): string =
  const chunkSize = 1 shl 16
  var inputData = newString(chunkSize)
  var totalRead = 0
  while true:
    if totalRead + chunkSize > inputData.len:
      inputData.setLen(inputData.len * 2)
    let got = stdin.readBuffer(addr inputData[totalRead], chunkSize)
    if got <= 0:
      break
    totalRead += got
  inputData.setLen(totalRead)
  result = inputData

proc nextInt(inputData: string, cursor: var int): int =
  let totalLen = inputData.len
  while cursor < totalLen and ord(inputData[cursor]) <= 32:
    inc cursor
  var parsed = 0
  while cursor < totalLen and inputData[cursor] >= '0' and inputData[cursor] <= '9':
    parsed = parsed * 10 + (ord(inputData[cursor]) - ord('0'))
    inc cursor
  result = parsed

proc flushOutput() =
  if outputBuf.len > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputBuf.len)
    outputBuf.setLen(0)

proc appendInt64(value: int64) =
  if value == 0'i64:
    outputBuf.add('0')
    return
  var num = value
  var digits: array[24, char]
  var count = 0
  while num > 0'i64:
    digits[count] = char(ord('0') + int(num mod 10'i64))
    num = num div 10'i64
    inc count
  while count > 0:
    dec count
    outputBuf.add(digits[count])

proc setBit(lo, hi: var uint64, vertex: int) {.inline.} =
  if vertex < 64:
    lo = lo or (1'u64 shl vertex)
  else:
    hi = hi or (1'u64 shl (vertex - 64))

proc clearBit(lo, hi: var uint64, vertex: int) {.inline.} =
  if vertex < 64:
    lo = lo and (not (1'u64 shl vertex))
  else:
    hi = hi and (not (1'u64 shl (vertex - 64)))

proc countBits(lo, hi: uint64): int {.inline.} =
  result = int(popcount64(lo)) + int(popcount64(hi))

proc buildDegeneracyOrder(srcLo, srcHi: var array[maxVertices, uint64], vertexCount: int): int =
  var remLo = 0'u64
  var remHi = 0'u64
  for idx in 0..<vertexCount:
    setBit(remLo, remHi, idx)
  var maxForwardDeg = 0
  for pos in 0..<vertexCount:
    var bestVertex = -1
    var bestDeg = maxVertices + 1
    var scanLo = remLo
    while scanLo != 0'u64:
      let bit = scanLo and (0'u64 - scanLo)
      let vertex = int(ctz64(scanLo))
      scanLo = scanLo xor bit
      let deg = countBits(srcLo[vertex] and remLo, srcHi[vertex] and remHi)
      if deg < bestDeg:
        bestDeg = deg
        bestVertex = vertex
    var scanHi = remHi
    while scanHi != 0'u64:
      let bit = scanHi and (0'u64 - scanHi)
      let vertex = 64 + int(ctz64(scanHi))
      scanHi = scanHi xor bit
      let deg = countBits(srcLo[vertex] and remLo, srcHi[vertex] and remHi)
      if deg < bestDeg:
        bestDeg = deg
        bestVertex = vertex
    if bestDeg > maxForwardDeg:
      maxForwardDeg = bestDeg
    orderMap[pos] = bestVertex
    invOrder[bestVertex] = pos
    clearBit(remLo, remHi, bestVertex)
  for newIdx in 0..<vertexCount:
    let oldIdx = orderMap[newIdx]
    var dstLo = 0'u64
    var dstHi = 0'u64
    var scanLo = srcLo[oldIdx]
    while scanLo != 0'u64:
      let bit = scanLo and (0'u64 - scanLo)
      let oldNbr = int(ctz64(scanLo))
      scanLo = scanLo xor bit
      setBit(dstLo, dstHi, invOrder[oldNbr])
    var scanHi = srcHi[oldIdx]
    while scanHi != 0'u64:
      let bit = scanHi and (0'u64 - scanHi)
      let oldNbr = 64 + int(ctz64(scanHi))
      scanHi = scanHi xor bit
      setBit(dstLo, dstHi, invOrder[oldNbr])
    adjLo[newIdx] = dstLo
    adjHi[newIdx] = dstHi
  result = maxForwardDeg

proc countEdgesIn(candLo, candHi: uint64): int64 =
  var total = 0'i64
  var remLo = candLo
  while remLo != 0'u64:
    let bit = remLo and (0'u64 - remLo)
    let vertex = int(ctz64(remLo))
    remLo = remLo xor bit
    total += int64(countBits(adjLo[vertex] and remLo, adjHi[vertex] and candHi))
  var remHi = candHi
  while remHi != 0'u64:
    let bit = remHi and (0'u64 - remHi)
    let vertex = 64 + int(ctz64(remHi))
    remHi = remHi xor bit
    total += int64(popcount64(adjHi[vertex] and remHi))
  result = total

proc countCliquesForward(candLo, candHi: uint64, candSize, need: int): int64 =
  if candSize < need:
    return 0'i64
  if need == 0:
    return 1'i64
  if need == 1:
    return int64(candSize)
  if need == 2:
    return countEdgesIn(candLo, candHi)
  var total = 0'i64
  var remLo = candLo
  var remHi = candHi
  var remaining = candSize
  while remLo != 0'u64 and remaining >= need:
    let bit = remLo and (0'u64 - remLo)
    let vertex = int(ctz64(remLo))
    remLo = remLo xor bit
    dec remaining
    let nextLo = adjLo[vertex] and remLo
    let nextHi = adjHi[vertex] and remHi
    let nextSize = countBits(nextLo, nextHi)
    if nextSize >= need - 1:
      total += countCliquesForward(nextLo, nextHi, nextSize, need - 1)
  while remHi != 0'u64 and remaining >= need:
    let bit = remHi and (0'u64 - remHi)
    let vertex = 64 + int(ctz64(remHi))
    remHi = remHi xor bit
    dec remaining
    let nextHi = adjHi[vertex] and remHi
    let nextSize = int(popcount64(nextHi))
    if nextSize >= need - 1:
      total += countCliquesForward(0'u64, nextHi, nextSize, need - 1)
  result = total

proc collectCliquesForward(candLo, candHi: uint64, maxDepth, depth: int, poly: var array[11, int64]) =
  poly[depth] += 1'i64
  if depth == maxDepth:
    return
  if depth + 1 == maxDepth:
    poly[maxDepth] += int64(countBits(candLo, candHi))
    return
  var remLo = candLo
  var remHi = candHi
  while remLo != 0'u64:
    let bit = remLo and (0'u64 - remLo)
    let vertex = int(ctz64(remLo))
    remLo = remLo xor bit
    let nextLo = adjLo[vertex] and remLo
    let nextHi = adjHi[vertex] and remHi
    if (nextLo or nextHi) != 0'u64:
      collectCliquesForward(nextLo, nextHi, maxDepth, depth + 1, poly)
    else:
      poly[depth + 1] += 1'i64
  while remHi != 0'u64:
    let bit = remHi and (0'u64 - remHi)
    let vertex = 64 + int(ctz64(remHi))
    remHi = remHi xor bit
    let nextHi = adjHi[vertex] and remHi
    if nextHi != 0'u64:
      collectCliquesForward(0'u64, nextHi, maxDepth, depth + 1, poly)
    else:
      poly[depth + 1] += 1'i64

proc pathIndepPoly(length, maxK: int): array[11, int64] =
  var skipPrev: array[11, int64]
  var takePrev: array[11, int64]
  skipPrev[0] = 1'i64
  if length >= 1 and maxK >= 1:
    takePrev[1] = 1'i64
  for step in 2..length:
    var skipCurr: array[11, int64]
    var takeCurr: array[11, int64]
    for size in 0..maxK:
      skipCurr[size] = skipPrev[size] + takePrev[size]
    for size in 1..maxK:
      takeCurr[size] = skipPrev[size - 1]
    skipPrev = skipCurr
    takePrev = takeCurr
  for size in 0..maxK:
    result[size] = skipPrev[size] + takePrev[size]

proc cycleIndepPoly(length, maxK: int): array[11, int64] =
  let withoutFirst = pathIndepPoly(length - 1, maxK)
  let withFirst = pathIndepPoly(length - 3, maxK - 1)
  result[0] = withoutFirst[0]
  for size in 1..maxK:
    result[size] = withoutFirst[size] + withFirst[size - 1]

proc multiplyPoly(leftPoly, rightPoly: array[11, int64], maxK: int): array[11, int64] =
  for leftIdx in 0..maxK:
    let leftVal = leftPoly[leftIdx]
    if leftVal == 0'i64:
      continue
    let rightLimit = maxK - leftIdx
    for rightIdx in 0..rightLimit:
      result[leftIdx + rightIdx] += leftVal * rightPoly[rightIdx]

proc firstComponent(candLo, candHi: uint64, useComplement: bool, compLo, compHi: var uint64) =
  var unvisLo = candLo
  var unvisHi = candHi
  var frontLo = 0'u64
  var frontHi = 0'u64
  if unvisLo != 0'u64:
    frontLo = unvisLo and (0'u64 - unvisLo)
  else:
    frontHi = unvisHi and (0'u64 - unvisHi)
  compLo = frontLo
  compHi = frontHi
  unvisLo = unvisLo xor frontLo
  unvisHi = unvisHi xor frontHi
  while (frontLo or frontHi) != 0'u64:
    var nextLo = 0'u64
    var nextHi = 0'u64
    var scanLo = frontLo
    while scanLo != 0'u64:
      let bit = scanLo and (0'u64 - scanLo)
      let vertex = int(ctz64(scanLo))
      scanLo = scanLo xor bit
      var addLo: uint64
      var addHi: uint64
      if useComplement:
        addLo = unvisLo and (not adjLo[vertex])
        addHi = unvisHi and (not adjHi[vertex])
      else:
        addLo = unvisLo and adjLo[vertex]
        addHi = unvisHi and adjHi[vertex]
      nextLo = nextLo or addLo
      nextHi = nextHi or addHi
      unvisLo = unvisLo xor addLo
      unvisHi = unvisHi xor addHi
    var scanHi = frontHi
    while scanHi != 0'u64:
      let bit = scanHi and (0'u64 - scanHi)
      let vertex = 64 + int(ctz64(scanHi))
      scanHi = scanHi xor bit
      var addLo: uint64
      var addHi: uint64
      if useComplement:
        addLo = unvisLo and (not adjLo[vertex])
        addHi = unvisHi and (not adjHi[vertex])
      else:
        addLo = unvisLo and adjLo[vertex]
        addHi = unvisHi and adjHi[vertex]
      nextLo = nextLo or addLo
      nextHi = nextHi or addHi
      unvisLo = unvisLo xor addLo
      unvisHi = unvisHi xor addHi
    compLo = compLo or nextLo
    compHi = compHi or nextHi
    frontLo = nextLo
    frontHi = nextHi

proc cliquePoly(candLo, candHi: uint64, maxK: int): array[11, int64] =
  let candSize = countBits(candLo, candHi)
  if candSize == 0 or maxK == 0:
    result[0] = 1'i64
    return
  if candSize == 1:
    result[0] = 1'i64
    result[1] = 1'i64
    return
  let effMaxK = min(maxK, candSize)
  var compLo = 0'u64
  var compHi = 0'u64
  firstComponent(candLo, candHi, true, compLo, compHi)
  if compLo != candLo or compHi != candHi:
    result[0] = 1'i64
    var remLo = candLo
    var remHi = candHi
    var univCount = 0
    while (remLo or remHi) != 0'u64:
      firstComponent(remLo, remHi, true, compLo, compHi)
      remLo = remLo xor compLo
      remHi = remHi xor compHi
      let partSize = countBits(compLo, compHi)
      if partSize == 1:
        inc univCount
      else:
        let partPoly = cliquePoly(compLo, compHi, effMaxK)
        result = multiplyPoly(result, partPoly, effMaxK)
    if univCount > 0:
      var univPoly: array[11, int64]
      let limit = min(univCount, effMaxK)
      for size in 0..limit:
        univPoly[size] = binom[univCount][size]
      result = multiplyPoly(result, univPoly, effMaxK)
    return
  firstComponent(candLo, candHi, false, compLo, compHi)
  if compLo != candLo or compHi != candHi:
    result[0] = 1'i64
    var remLo = candLo
    var remHi = candHi
    while (remLo or remHi) != 0'u64:
      firstComponent(remLo, remHi, false, compLo, compHi)
      remLo = remLo xor compLo
      remHi = remHi xor compHi
      let partPoly = cliquePoly(compLo, compHi, effMaxK)
      for size in 1..effMaxK:
        result[size] += partPoly[size]
    return
  var totalDeg = 0
  var maxDeg = 0
  var maxNonDeg = 0
  var pivotVertex = -1
  var scanLo = candLo
  while scanLo != 0'u64:
    let bit = scanLo and (0'u64 - scanLo)
    let vertex = int(ctz64(scanLo))
    scanLo = scanLo xor bit
    let deg = countBits(adjLo[vertex] and candLo, adjHi[vertex] and candHi)
    let nonDeg = candSize - 1 - deg
    totalDeg += deg
    if deg > maxDeg:
      maxDeg = deg
    if nonDeg > maxNonDeg:
      maxNonDeg = nonDeg
      pivotVertex = vertex
  var scanHi = candHi
  while scanHi != 0'u64:
    let bit = scanHi and (0'u64 - scanHi)
    let vertex = 64 + int(ctz64(scanHi))
    scanHi = scanHi xor bit
    let deg = countBits(adjLo[vertex] and candLo, adjHi[vertex] and candHi)
    let nonDeg = candSize - 1 - deg
    totalDeg += deg
    if deg > maxDeg:
      maxDeg = deg
    if nonDeg > maxNonDeg:
      maxNonDeg = nonDeg
      pivotVertex = vertex
  let edgeCount = totalDeg div 2
  let maxEdges = candSize * (candSize - 1) div 2
  let nonEdgeCount = maxEdges - edgeCount
  if maxDeg <= 2:
    result[0] = 1'i64
    result[1] = int64(candSize)
    if effMaxK >= 2:
      result[2] = int64(edgeCount)
    if effMaxK >= 3 and candSize == 3 and edgeCount == 3:
      result[3] = 1'i64
    return
  if maxNonDeg <= 2:
    var hasLeaf = false
    var checkLo = candLo
    while checkLo != 0'u64 and not hasLeaf:
      let bit = checkLo and (0'u64 - checkLo)
      let vertex = int(ctz64(checkLo))
      checkLo = checkLo xor bit
      let deg = countBits(adjLo[vertex] and candLo, adjHi[vertex] and candHi)
      if candSize - 1 - deg == 1:
        hasLeaf = true
    var checkHi = candHi
    while checkHi != 0'u64 and not hasLeaf:
      let bit = checkHi and (0'u64 - checkHi)
      let vertex = 64 + int(ctz64(checkHi))
      checkHi = checkHi xor bit
      let deg = countBits(adjLo[vertex] and candLo, adjHi[vertex] and candHi)
      if candSize - 1 - deg == 1:
        hasLeaf = true
    if hasLeaf:
      return pathIndepPoly(candSize, effMaxK)
    return cycleIndepPoly(candSize, effMaxK)
  if nonEdgeCount <= 3 * candSize:
    var withoutLo = candLo
    var withoutHi = candHi
    clearBit(withoutLo, withoutHi, pivotVertex)
    let withoutPoly = cliquePoly(withoutLo, withoutHi, effMaxK)
    let withLo = candLo and adjLo[pivotVertex]
    let withHi = candHi and adjHi[pivotVertex]
    let withPoly = cliquePoly(withLo, withHi, effMaxK - 1)
    result[0] = withoutPoly[0]
    for size in 1..effMaxK:
      result[size] = withoutPoly[size] + withPoly[size - 1]
    return
  collectCliquesForward(candLo, candHi, effMaxK, 0, result)

proc solveGraph(srcLo, srcHi: var array[maxVertices, uint64], vertexCount, target: int): int64 =
  if target > vertexCount:
    return 0'i64
  let maxForwardDeg = buildDegeneracyOrder(srcLo, srcHi, vertexCount)
  if maxForwardDeg + 1 < target:
    return 0'i64
  var allLo = 0'u64
  var allHi = 0'u64
  for idx in 0..<vertexCount:
    setBit(allLo, allHi, idx)
  let edgeCount = countEdgesIn(allLo, allHi)
  let needEdges = int64(target * (target - 1) div 2)
  if edgeCount < needEdges:
    return 0'i64
  let maxEdges = int64(vertexCount * (vertexCount - 1) div 2)
  let nonEdgeCount = maxEdges - edgeCount
  var compLo = 0'u64
  var compHi = 0'u64
  firstComponent(allLo, allHi, true, compLo, compHi)
  let compDisconnected = (compLo != allLo or compHi != allHi)
  if not compDisconnected:
    firstComponent(allLo, allHi, false, compLo, compHi)
  let graphDisconnected = (not compDisconnected) and (compLo != allLo or compHi != allHi)
  if compDisconnected or graphDisconnected or nonEdgeCount <= 3'i64 * int64(vertexCount):
    let poly = cliquePoly(allLo, allHi, target)
    return poly[target]
  result = countCliquesForward(allLo, allHi, vertexCount, target)

proc main() =
  initBinom()
  let inputData = readAllInput()
  var cursor = 0
  let caseCount = nextInt(inputData, cursor)
  outputBuf = newStringOfCap(flushThreshold + 4096)
  for caseIdx in 1..caseCount:
    let vertexCount = nextInt(inputData, cursor)
    let blueTarget = nextInt(inputData, cursor)
    let redTarget = nextInt(inputData, cursor)
    let redEdgeCount = nextInt(inputData, cursor)
    for idx in 0..<vertexCount:
      rawRedLo[idx] = 0'u64
      rawRedHi[idx] = 0'u64
    var allLo = 0'u64
    var allHi = 0'u64
    for idx in 0..<vertexCount:
      setBit(allLo, allHi, idx)
    for edgeIdx in 0..<redEdgeCount:
      let x = nextInt(inputData, cursor)
      let y = nextInt(inputData, cursor)
      if x != y:
        setBit(rawRedLo[x], rawRedHi[x], y)
        setBit(rawRedLo[y], rawRedHi[y], x)
    for idx in 0..<vertexCount:
      var selfLo = 0'u64
      var selfHi = 0'u64
      setBit(selfLo, selfHi, idx)
      rawBlueLo[idx] = allLo and (not rawRedLo[idx]) and (not selfLo)
      rawBlueHi[idx] = allHi and (not rawRedHi[idx]) and (not selfHi)
    let blueCount = solveGraph(rawBlueLo, rawBlueHi, vertexCount, blueTarget)
    let redCount = solveGraph(rawRedLo, rawRedHi, vertexCount, redTarget)
    outputBuf.add("Case #")
    appendInt64(int64(caseIdx))
    outputBuf.add(":\nThe number of blue K(")
    appendInt64(int64(blueTarget))
    outputBuf.add(") is ")
    appendInt64(blueCount)
    outputBuf.add(" and the number of red K(")
    appendInt64(int64(redTarget))
    outputBuf.add(") is ")
    appendInt64(redCount)
    outputBuf.add(".\n")
    if outputBuf.len >= flushThreshold:
      flushOutput()
  flushOutput()

main()
