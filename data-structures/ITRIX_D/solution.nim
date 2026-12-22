{.push checks: off.}
{.passC: "-O3".}

const
  MaxN = 500
  GridSize = 512
  LeafSide = 16
  QNodes = 1365
  InChunk = 1 shl 16
  OutChunk = 1 shl 18

var
  rawInput: string
  inputLen: int
  inputPos: int
  outBuf: string
  outPos: int
  curD: array[GridSize, array[GridSize, int32]]
  prefS: array[MaxN + 1, array[MaxN + 1, int64]]
  qVal: array[QNodes, int64]
  qLazy: array[QNodes, uint8]

proc loadInput() =
  rawInput = newString(InChunk)
  inputLen = 0
  inputPos = 0
  while true:
    if inputLen + InChunk > rawInput.len:
      rawInput.setLen(rawInput.len * 2)
    let got = stdin.readBuffer(addr rawInput[inputLen], InChunk)
    if got <= 0:
      break
    inputLen += got

proc readInt(): int =
  while inputPos < inputLen and ord(rawInput[inputPos]) <= 32:
    inc inputPos
  var val = 0
  while inputPos < inputLen:
    let ch = ord(rawInput[inputPos])
    if ch < ord('0') or ch > ord('9'):
      break
    val = val * 10 + (ch - ord('0'))
    inc inputPos
  return val

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeLineInt64(val: int64) =
  if outPos + 32 > OutChunk:
    flushOut()
  var x = val
  var digits: array[24, char]
  var count = 0
  if x == 0:
    digits[0] = '0'
    count = 1
  else:
    while x > 0:
      let q = x div 10
      digits[count] = chr(ord('0') + int(x - q * 10))
      inc count
      x = q
  var i = count - 1
  while i >= 0:
    outBuf[outPos] = digits[i]
    inc outPos
    dec i
  outBuf[outPos] = '\n'
  inc outPos

proc flipRect(r0, r1, c0, c1: int): int64 {.inline.} =
  var delta: int64 = 0
  for i in r0 .. r1:
    var rowSum: int32 = 0
    for j in c0 .. c1:
      let v = curD[i][j]
      curD[i][j] = -v
      rowSum += v
    delta -= int64(rowSum) + int64(rowSum)
  return delta

proc sumRect(r0, r1, c0, c1: int): int64 {.inline.} =
  var total: int64 = 0
  for i in r0 .. r1:
    var rowSum: int32 = 0
    for j in c0 .. c1:
      rowSum += curD[i][j]
    total += int64(rowSum)
  return total

proc buildTree(node, x0, x1, y0, y1: int) =
  qLazy[node] = 0
  if x1 - x0 + 1 <= LeafSide:
    qVal[node] = sumRect(x0, x1, y0, y1)
    return
  let mx = (x0 + x1) shr 1
  let my = (y0 + y1) shr 1
  let child = node * 4 + 1
  buildTree(child, x0, mx, y0, my)
  buildTree(child + 1, x0, mx, my + 1, y1)
  buildTree(child + 2, mx + 1, x1, y0, my)
  buildTree(child + 3, mx + 1, x1, my + 1, y1)
  qVal[node] = qVal[child] + qVal[child + 1] + qVal[child + 2] + qVal[child + 3]

proc updateTree(node, x0, x1, y0, y1, qx0, qx1, qy0, qy1: int) =
  if qx0 <= x0 and x1 <= qx1 and qy0 <= y0 and y1 <= qy1:
    qLazy[node] = qLazy[node] xor 1
    qVal[node] = -qVal[node]
    return
  let side = x1 - x0 + 1
  if side <= LeafSide:
    let rx0 = if qx0 > x0: qx0 else: x0
    let rx1 = if qx1 < x1: qx1 else: x1
    let ry0 = if qy0 > y0: qy0 else: y0
    let ry1 = if qy1 < y1: qy1 else: y1
    let rows = rx1 - rx0 + 1
    let cols = ry1 - ry0 + 1
    if ry0 == y0 and ry1 == y1 and rows * 2 > side:
      qLazy[node] = qLazy[node] xor 1
      qVal[node] = -qVal[node]
      var comp: int64 = 0
      if rx0 > x0:
        comp += flipRect(x0, rx0 - 1, y0, y1)
      if rx1 < x1:
        comp += flipRect(rx1 + 1, x1, y0, y1)
      if qLazy[node] == 0:
        qVal[node] += comp
      else:
        qVal[node] -= comp
      return
    if rx0 == x0 and rx1 == x1 and cols * 2 > side:
      qLazy[node] = qLazy[node] xor 1
      qVal[node] = -qVal[node]
      var comp: int64 = 0
      if ry0 > y0:
        comp += flipRect(x0, x1, y0, ry0 - 1)
      if ry1 < y1:
        comp += flipRect(x0, x1, ry1 + 1, y1)
      if qLazy[node] == 0:
        qVal[node] += comp
      else:
        qVal[node] -= comp
      return
    let delta = flipRect(rx0, rx1, ry0, ry1)
    if qLazy[node] == 0:
      qVal[node] += delta
    else:
      qVal[node] -= delta
    return
  let mx = (x0 + x1) shr 1
  let my = (y0 + y1) shr 1
  let child = node * 4 + 1
  if qx0 <= mx:
    if qy0 <= my:
      updateTree(child, x0, mx, y0, my, qx0, qx1, qy0, qy1)
    if qy1 > my:
      updateTree(child + 1, x0, mx, my + 1, y1, qx0, qx1, qy0, qy1)
  if qx1 > mx:
    if qy0 <= my:
      updateTree(child + 2, mx + 1, x1, y0, my, qx0, qx1, qy0, qy1)
    if qy1 > my:
      updateTree(child + 3, mx + 1, x1, my + 1, y1, qx0, qx1, qy0, qy1)
  let total = qVal[child] + qVal[child + 1] + qVal[child + 2] + qVal[child + 3]
  qVal[node] = if qLazy[node] == 0: total else: -total

proc queryTree(node, x0, x1, y0, y1, qx0, qx1, qy0, qy1, parity: int): int64 =
  if qx0 <= x0 and x1 <= qx1 and qy0 <= y0 and y1 <= qy1:
    return if parity == 0: qVal[node] else: -qVal[node]
  let side = x1 - x0 + 1
  let nextParity = parity xor int(qLazy[node])
  if side <= LeafSide:
    let rx0 = if qx0 > x0: qx0 else: x0
    let rx1 = if qx1 < x1: qx1 else: x1
    let ry0 = if qy0 > y0: qy0 else: y0
    let ry1 = if qy1 < y1: qy1 else: y1
    let rows = rx1 - rx0 + 1
    let cols = ry1 - ry0 + 1
    if ry0 == y0 and ry1 == y1 and rows * 2 > side:
      var comp: int64 = 0
      if rx0 > x0:
        comp += sumRect(x0, rx0 - 1, y0, y1)
      if rx1 < x1:
        comp += sumRect(rx1 + 1, x1, y0, y1)
      let base = if parity == 0: qVal[node] else: -qVal[node]
      let sub = if nextParity == 0: comp else: -comp
      return base - sub
    if rx0 == x0 and rx1 == x1 and cols * 2 > side:
      var comp: int64 = 0
      if ry0 > y0:
        comp += sumRect(x0, x1, y0, ry0 - 1)
      if ry1 < y1:
        comp += sumRect(x0, x1, ry1 + 1, y1)
      let base = if parity == 0: qVal[node] else: -qVal[node]
      let sub = if nextParity == 0: comp else: -comp
      return base - sub
    let total = sumRect(rx0, rx1, ry0, ry1)
    return if nextParity == 0: total else: -total
  let mx = (x0 + x1) shr 1
  let my = (y0 + y1) shr 1
  let child = node * 4 + 1
  var total: int64 = 0
  if qx0 <= mx:
    if qy0 <= my:
      total += queryTree(child, x0, mx, y0, my, qx0, qx1, qy0, qy1, nextParity)
    if qy1 > my:
      total += queryTree(child + 1, x0, mx, my + 1, y1, qx0, qx1, qy0, qy1, nextParity)
  if qx1 > mx:
    if qy0 <= my:
      total += queryTree(child + 2, mx + 1, x1, y0, my, qx0, qx1, qy0, qy1, nextParity)
    if qy1 > my:
      total += queryTree(child + 3, mx + 1, x1, my + 1, y1, qx0, qx1, qy0, qy1, nextParity)
  return total

proc rectSumTotal(x1, y1, x2, y2: int): int64 {.inline.} =
  return prefS[x2][y2] - prefS[x1 - 1][y2] - prefS[x2][y1 - 1] + prefS[x1 - 1][y1 - 1]

proc main() =
  loadInput()
  outBuf = newString(OutChunk)
  outPos = 0

  if inputLen == 0:
    return
  let n = readInt()
  if n <= 0:
    flushOut()
    return

  for i in 0 ..< n:
    for j in 0 ..< n:
      curD[i][j] = int32(readInt())

  for i in 1 .. n:
    var rowSum: int64 = 0
    for j in 1 .. n:
      let yVal = int32(readInt())
      let xVal = curD[i - 1][j - 1]
      curD[i - 1][j - 1] = xVal - yVal
      rowSum += int64(xVal) + int64(yVal)
      prefS[i][j] = prefS[i - 1][j] + rowSum

  buildTree(0, 0, GridSize - 1, 0, GridSize - 1)

  let qCount = readInt()
  let lastIdx = n - 1
  for step in 0 ..< qCount:
    let qType = readInt()
    var x1 = readInt()
    var y1 = readInt()
    var x2 = readInt()
    var y2 = readInt()
    if x1 > x2:
      let tmp = x1
      x1 = x2
      x2 = tmp
    if y1 > y2:
      let tmp = y1
      y1 = y2
      y2 = tmp
    let qx0 = x1 - 1
    let qy0 = y1 - 1
    let qx1 = if x2 - 1 == lastIdx: GridSize - 1 else: x2 - 1
    let qy1 = if y2 - 1 == lastIdx: GridSize - 1 else: y2 - 1
    if qType == 0:
      updateTree(0, 0, GridSize - 1, 0, GridSize - 1, qx0, qx1, qy0, qy1)
    else:
      let totalS = rectSumTotal(x1, y1, x2, y2)
      let diff = queryTree(0, 0, GridSize - 1, 0, GridSize - 1, qx0, qx1, qy0, qy1, 0)
      if qType == 1:
        writeLineInt64((totalS + diff) shr 1)
      else:
        writeLineInt64((totalS - diff) shr 1)

  flushOut()

main()
