{.push checks: off.}
{.passC: "-O3".}

const
  maxDim = 40000
  maxPix = 1000000
  l0Len = (maxDim + 63) div 64
  l1Len = (l0Len + 63) div 64
  bufSz = 1 shl 18

var
  rawX, rawY, sortX: array[maxPix, uint16]
  rowCnt, rowPos: array[maxDim + 1, int32]
  colCnt: array[maxDim, int32]
  l0: array[l0Len, uint64]
  l1: array[l1Len, uint64]
  inBuf, outBuf: array[bufSz, char]
  inPos, inLen, outPos: int

proc ctz64(mask: uint64): cint {.importc: "__builtin_ctzll", nodecl.}
proc clz64(mask: uint64): cint {.importc: "__builtin_clzll", nodecl.}

proc nextCh(ch: var char): bool {.inline.} =
  if inPos >= inLen:
    inPos = 0
    inLen = readBuffer(stdin, addr inBuf[0], bufSz)
    if inLen <= 0: return false
  ch = inBuf[inPos]
  inc inPos
  true

proc readInt(val: var int): bool =
  var ch = '\0'
  while true:
    if not nextCh(ch): return false
    if ch > ' ': break
  var num = 0
  while ch >= '0' and ch <= '9':
    num = num * 10 + (ord(ch) - 48)
    if not nextCh(ch): break
  val = num
  true

proc flushOut() =
  if outPos > 0:
    discard writeBuffer(stdout, addr outBuf[0], outPos)
    outPos = 0

proc writeCase(idx: int; ans: int64) =
  if outPos + 64 >= bufSz: flushOut()
  for ch in "Case #" & $idx & ": " & $ans & "\n":
    outBuf[outPos] = ch
    inc outPos

proc gapVal(span: int): int64 {.inline.} =
  if span > 0: int64(span) else: 0'i64

proc prevCol(col: int): int {.inline.} =
  let w0 = col shr 6
  let m0 = l0[w0] and ((1'u64 shl (col and 63)) - 1'u64)
  if m0 != 0'u64: return (w0 shl 6) or (63 - int(clz64(m0)))
  let w1 = w0 shr 6
  let m1 = l1[w1] and ((1'u64 shl (w0 and 63)) - 1'u64)
  if m1 != 0'u64:
    let p0 = (w1 shl 6) or (63 - int(clz64(m1)))
    return (p0 shl 6) or (63 - int(clz64(l0[p0])))
  var i = w1 - 1
  while i >= 0:
    if l1[i] != 0'u64:
      let p0 = (i shl 6) or (63 - int(clz64(l1[i])))
      return (p0 shl 6) or (63 - int(clz64(l0[p0])))
    dec i
  -1

proc nextCol(col, width, l1Cap: int): int {.inline.} =
  let w0 = col shr 6
  let b0 = 1'u64 shl (col and 63)
  let m0 = l0[w0] and not (b0 or (b0 - 1'u64))
  if m0 != 0'u64: return (w0 shl 6) or int(ctz64(m0))
  let w1 = w0 shr 6
  let b1 = 1'u64 shl (w0 and 63)
  let m1 = l1[w1] and not (b1 or (b1 - 1'u64))
  if m1 != 0'u64:
    let n0 = (w1 shl 6) or int(ctz64(m1))
    return (n0 shl 6) or int(ctz64(l0[n0]))
  var i = w1 + 1
  while i < l1Cap:
    if l1[i] != 0'u64:
      let n0 = (i shl 6) or int(ctz64(l1[i]))
      return (n0 shl 6) or int(ctz64(l0[n0]))
    inc i
  width

proc updCol(col, width, imgW, l1Cap, delta: int; good: var int64) {.inline.} =
  let old = colCnt[col]
  colCnt[col] = old + int32(delta)
  if (delta > 0 and old != 0) or (delta < 0 and old != 1): return
  let p = prevCol(col)
  let n = nextCol(col, width, l1Cap)
  let chg = gapVal(col - p - imgW) + gapVal(n - col - imgW) - gapVal(n - p - imgW)
  let w0 = col shr 6
  let b0 = 1'u64 shl (col and 63)
  let w1 = w0 shr 6
  let b1 = 1'u64 shl (w0 and 63)
  if delta > 0:
    good += chg
    if l0[w0] == 0'u64: l1[w1] = l1[w1] or b1
    l0[w0] = l0[w0] or b0
  else:
    good -= chg
    l0[w0] = l0[w0] and not b0
    if l0[w0] == 0'u64: l1[w1] = l1[w1] and not b1

proc updRow(row, width, imgW, l1Cap, delta: int; good: var int64) {.inline.} =
  let lo = if row == 0: 0 else: int(rowPos[row - 1])
  for i in lo ..< int(rowPos[row]):
    updCol(int(sortX[i]), width, imgW, l1Cap, delta, good)

proc solve(cfg: array[11, int]): int64 =
  let (w, h, p, q, cnt) = (cfg[0], cfg[1], cfg[2], cfg[3], cfg[4])
  if p == w and q == h: return 0
  let w0Cap = (w + 63) shr 6
  let l1Cap = (w0Cap + 63) shr 6
  zeroMem(addr rowCnt[0], (h + 1) * 4)
  zeroMem(addr colCnt[0], w * 4)
  zeroMem(addr l0[0], w0Cap * 8)
  zeroMem(addr l1[0], l1Cap * 8)
  var cx = cfg[5]
  var cy = cfg[6]
  for i in 0 ..< cnt:
    rawX[i] = uint16(cx)
    rawY[i] = uint16(cy)
    inc rowCnt[cy]
    if i + 1 < cnt:
      let nx = (cx * cfg[7] + cy * cfg[8] + 1) mod w
      cy = (cx * cfg[9] + cy * cfg[10] + 1) mod h
      cx = nx
  var off = 0'i32
  for r in 0 ..< h:
    rowPos[r] = off
    off += rowCnt[r]
  for i in 0 ..< cnt:
    let r = int(rawY[i])
    let d = int(rowPos[r])
    sortX[d] = rawX[i]
    rowPos[r] = int32(d + 1)
  var good = int64(w - p + 1)
  for r in 0 ..< q: updRow(r, w, p, l1Cap, 1, good)
  var tot = good
  for top in 1 .. (h - q):
    updRow(top - 1, w, p, l1Cap, -1, good)
    updRow(top + q - 1, w, p, l1Cap, 1, good)
    tot += good
  tot

var cases = 0
if readInt(cases):
  var cfg: array[11, int]
  for tc in 1 .. cases:
    for i in 0 ..< 11:
      if not readInt(cfg[i]):
        flushOut()
        quit(0)
    writeCase(tc, solve(cfg))
  flushOut()
