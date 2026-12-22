{.push checks: off.}
{.passC: "-O3".}

const
  baseVal = 1000000000'u64
  maxLimbs = 24
  alphaCount = 26
  maxVars = 20
  flushBytes = 1 shl 18
  chunkBytes = 1 shl 16

type
  Big = object
    neg: bool
    ln: int
    d: array[maxLimbs, uint32]

proc isZero(x: Big): bool = x.ln == 0
proc isOne(x: Big): bool = x.ln == 1 and x.d[0] == 1'u32

proc trim(x: var Big) =
  while x.ln > 0 and x.d[x.ln - 1] == 0'u32: dec(x.ln)
  if x.ln == 0: x.neg = false

proc fromInt(val: int64): Big =
  if val == 0'i64: return
  var mag: uint64
  if val > 0'i64:
    mag = uint64(val)
  else:
    result.neg = true
    mag = uint64(-(val + 1'i64)) + 1'u64
  while mag > 0'u64:
    result.d[result.ln] = uint32(mag mod baseVal)
    inc(result.ln)
    mag = mag div baseVal

proc cmpAbs(a, b: Big): int =
  if a.ln != b.ln: return if a.ln < b.ln: -1 else: 1
  for i in countdown(a.ln - 1, 0):
    if a.d[i] != b.d[i]: return if a.d[i] < b.d[i]: -1 else: 1
  0

proc addAbs(a, b: Big): Big =
  let n = max(a.ln, b.ln)
  var c = 0'u64
  for i in 0..<n:
    var s = c
    if i < a.ln: s += uint64(a.d[i])
    if i < b.ln: s += uint64(b.d[i])
    if s >= baseVal:
      result.d[i] = uint32(s - baseVal)
      c = 1'u64
    else:
      result.d[i] = uint32(s)
      c = 0'u64
  result.ln = n
  if c > 0'u64:
    result.d[n] = 1'u32
    result.ln = n + 1

proc subAbs(a, b: Big): Big =
  var br = 0'i64
  for i in 0..<a.ln:
    var df = int64(a.d[i]) - br
    if i < b.ln: df -= int64(b.d[i])
    if df < 0'i64:
      df += int64(baseVal)
      br = 1'i64
    else:
      br = 0'i64
    result.d[i] = uint32(df)
  result.ln = a.ln
  trim(result)

proc addBig(a, b: Big): Big =
  if a.isZero: return b
  if b.isZero: return a
  if a.neg == b.neg:
    result = addAbs(a, b)
    result.neg = a.neg
  else:
    let c = cmpAbs(a, b)
    if c > 0:
      result = subAbs(a, b)
      result.neg = a.neg
    elif c < 0:
      result = subAbs(b, a)
      result.neg = b.neg

proc subBig(a, b: Big): Big =
  if b.isZero: return a
  var nb = b
  nb.neg = not nb.neg
  addBig(a, nb)

proc mulBig(a, b: Big): Big =
  if a.isZero or b.isZero: return
  for i in 0..<a.ln:
    let ai = uint64(a.d[i])
    var c = 0'u64
    for j in 0..<b.ln:
      let cur = uint64(result.d[i + j]) + ai * uint64(b.d[j]) + c
      result.d[i + j] = uint32(cur mod baseVal)
      c = cur div baseVal
    var p = i + b.ln
    while c > 0'u64:
      let cur = uint64(result.d[p]) + c
      result.d[p] = uint32(cur mod baseVal)
      c = cur div baseVal
      inc(p)
  result.ln = a.ln + b.ln
  result.neg = a.neg != b.neg
  trim(result)

proc mulSmall(a: Big, f: uint64): Big =
  if a.isZero or f == 0'u64: return
  var c = 0'u64
  for i in 0..<a.ln:
    let cur = uint64(a.d[i]) * f + c
    result.d[i] = uint32(cur mod baseVal)
    c = cur div baseVal
  result.ln = a.ln
  if c > 0'u64:
    result.d[a.ln] = uint32(c)
    result.ln = a.ln + 1

proc divSmall(a: Big, dv: uint32): tuple[q: Big, r: uint32] =
  let d64 = uint64(dv)
  var q: Big
  var rem = 0'u64
  for i in countdown(a.ln - 1, 0):
    let cur = rem * baseVal + uint64(a.d[i])
    q.d[i] = uint32(cur div d64)
    rem = cur mod d64
  q.ln = a.ln
  trim(q)
  (q, uint32(rem))

proc divModAbs(a, b: Big): tuple[q: Big, r: Big] =
  if a.isZero or cmpAbs(a, b) < 0:
    var z, rm: Big
    rm = a
    rm.neg = false
    return (z, rm)
  if b.ln == 1:
    let (q, rm) = divSmall(a, b.d[0])
    var rem: Big
    if rm > 0'u32:
      rem.d[0] = rm
      rem.ln = 1
    return (q, rem)
  let bn = b.ln
  let sc = uint32(baseVal div (uint64(b.d[bn - 1]) + 1'u64))
  var u = if sc == 1'u32: a else: mulSmall(a, uint64(sc))
  var v = if sc == 1'u32: b else: mulSmall(b, uint64(sc))
  u.neg = false
  v.neg = false
  let vTop = uint64(v.d[bn - 1])
  var q, rem: Big
  q.ln = u.ln
  for i in countdown(u.ln - 1, 0):
    if rem.ln > 0 or u.d[i] > 0'u32:
      for k in countdown(rem.ln, 1): rem.d[k] = rem.d[k - 1]
      rem.d[0] = u.d[i]
      inc(rem.ln)
    var qh = 0'u64
    if rem.ln >= bn:
      let rTop = if rem.ln == bn + 1:
        uint64(rem.d[bn]) * baseVal + uint64(rem.d[bn - 1])
      else: uint64(rem.d[bn - 1])
      qh = min(baseVal - 1'u64, rTop div vTop)
      if qh > 0'u64:
        var prod = mulSmall(v, qh)
        while cmpAbs(prod, rem) > 0:
          dec(qh)
          if qh == 0'u64: break
          prod = subAbs(prod, v)
        if qh > 0'u64: rem = subAbs(rem, prod)
    q.d[i] = uint32(qh)
  trim(q)
  if sc > 1'u32 and not rem.isZero:
    rem = divSmall(rem, sc).q
  (q, rem)

proc divExact(a, b: Big): Big =
  if a.isZero: return
  result = if b.isOne: a else: divModAbs(a, b).q
  if not result.isZero: result.neg = a.neg != b.neg

proc gcdBig(a, b: Big): Big =
  var x = a
  var y = b
  x.neg = false
  y.neg = false
  while not y.isZero:
    let rm = divModAbs(x, y).r
    x = y
    y = rm
  x

proc appendLimb(buf: var string, v: uint32, pad: bool) =
  var tmp: array[10, char]
  var ln = 0
  var n = v
  if n == 0'u32:
    tmp[0] = '0'
    ln = 1
  else:
    while n > 0'u32:
      tmp[ln] = chr(48 + int(n mod 10'u32))
      n = n div 10'u32
      inc(ln)
  if pad:
    for i in ln..<9: buf.add('0')
  for i in countdown(ln - 1, 0): buf.add(tmp[i])

proc appendBig(buf: var string, x: Big) =
  if x.isZero:
    buf.add('0')
    return
  appendLimb(buf, x.d[x.ln - 1], false)
  for i in countdown(x.ln - 2, 0): appendLimb(buf, x.d[i], true)

proc readAll(): string =
  var cap = chunkBytes
  result = newString(cap)
  var total = 0
  while true:
    if total + chunkBytes > cap:
      cap = cap * 2
      result.setLen(cap)
    let got = stdin.readBuffer(addr result[total], chunkBytes)
    if got <= 0: break
    total += got
  result.setLen(total)

proc nextTok(data: string, pos, s, e: var int): bool =
  let n = data.len
  while pos < n and ord(data[pos]) <= 32: inc(pos)
  if pos >= n: return false
  s = pos
  while pos < n and ord(data[pos]) > 32: inc(pos)
  e = pos
  true

proc parseIntTok(data: string, s, e: int): int =
  for i in s..<e:
    let ch = data[i]
    if ch >= '0' and ch <= '9': result = result * 10 + (ord(ch) - 48)

proc parseEq(data: string, s, e: int, coef: var array[alphaCount, int64], rhs: var int64) =
  for i in 0..<alphaCount: coef[i] = 0'i64
  rhs = 0'i64
  var side = 1'i64
  var sgn = 1'i64
  var p = s
  while p < e:
    let ch = data[p]
    if ch == '=':
      side = -1'i64; sgn = 1'i64; inc(p)
    elif ch == '+':
      sgn = 1'i64; inc(p)
    elif ch == '-':
      sgn = -1'i64; inc(p)
    elif ch >= '0' and ch <= '9':
      var mag = 0'i64
      while p < e and data[p] >= '0' and data[p] <= '9':
        mag = mag * 10'i64 + int64(ord(data[p]) - 48); inc(p)
      if p < e and data[p] >= 'a' and data[p] <= 'z':
        coef[ord(data[p]) - 97] += side * sgn * mag; inc(p)
      else:
        rhs -= side * sgn * mag
      sgn = 1'i64
    elif ch >= 'a' and ch <= 'z':
      coef[ord(ch) - 97] += side * sgn; inc(p); sgn = 1'i64
    else: inc(p)

proc flushOut(buf: var string, force: bool) =
  if buf.len > 0 and (force or buf.len >= flushBytes):
    discard stdout.writeBuffer(addr buf[0], buf.len)
    buf.setLen(0)

var
  mat: array[maxVars, array[maxVars + 1, Big]]
  raw: array[maxVars, array[alphaCount, int64]]
  rhs: array[maxVars, int64]
  used: array[alphaCount, bool]
  letters: array[maxVars, char]
  cols: array[maxVars, int]

proc solveCase(data: string, pos: var int, outBuf: var string, tc: int) =
  var s, e: int
  if not nextTok(data, pos, s, e): return
  let eqCount = parseIntTok(data, s, e)
  for v in 0..<alphaCount: used[v] = false
  for r in 0..<eqCount:
    if not nextTok(data, pos, s, e): return
    parseEq(data, s, e, raw[r], rhs[r])
    for v in 0..<alphaCount:
      if raw[r][v] != 0'i64: used[v] = true
  var n = 0
  for v in 0..<alphaCount:
    if used[v]:
      letters[n] = chr(97 + v)
      cols[n] = v
      inc(n)
  for r in 0..<eqCount:
    for c in 0..<n: mat[r][c] = fromInt(raw[r][cols[c]])
    mat[r][n] = fromInt(rhs[r])
  var prev = fromInt(1'i64)
  for c in 0..<n:
    var pr = c
    while pr < eqCount and mat[pr][c].isZero: inc(pr)
    if pr != c: swap(mat[pr], mat[c])
    let piv = mat[c][c]
    for r in 0..<eqCount:
      if r == c: continue
      let fac = mat[r][c]
      for j in (c + 1)..n:
        if fac.isZero and mat[r][j].isZero: continue
        let lt = mulBig(mat[r][j], piv)
        let num = if fac.isZero: lt else: subBig(lt, mulBig(fac, mat[c][j]))
        mat[r][j] = divExact(num, prev)
    prev = piv
  if tc > 0: outBuf.add('\n')
  for r in 0..<n:
    outBuf.add(letters[r]); outBuf.add('=')
    let num = mat[r][n]
    if num.isZero:
      outBuf.add('0')
    else:
      let negRes = num.neg != prev.neg
      var an = num; var ad = prev
      an.neg = false; ad.neg = false
      let g = gcdBig(an, ad)
      if not g.isOne:
        an = divExact(an, g)
        ad = divExact(ad, g)
      if negRes: outBuf.add('-')
      appendBig(outBuf, an)
      if not ad.isOne:
        outBuf.add('/'); appendBig(outBuf, ad)
    outBuf.add('\n')
    flushOut(outBuf, false)

proc main() =
  let data = readAll()
  var pos, s, e: int
  if not nextTok(data, pos, s, e): return
  let testCount = parseIntTok(data, s, e)
  var outBuf = newStringOfCap(flushBytes)
  for tc in 0..<testCount: solveCase(data, pos, outBuf, tc)
  flushOut(outBuf, true)

main()
