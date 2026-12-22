{.push checks: off, optimization: speed.}
{.passC: "-O3".}

const
  InBufSize = 1 shl 18
  OutBufSize = 1 shl 18
  MaxV = 100
  InitCap = 100005
  InitNameCap = 1 shl 20

var
  inBuf: array[InBufSize, char]
  inPos: int = 0
  inLen: int = 0
  outBuf: array[OutBufSize, char]
  outPos: int = 0
  nameBuf: seq[char]
  nameBufPos: int = 0
  nameOff: seq[int32]
  nameLen: seq[int32]
  costs: seq[int64]
  sel: seq[int32]
  eqArr: seq[int32]
  order: seq[int32]
  cnt: array[MaxV + 1, int]
  stackLo: seq[int]
  stackHi: seq[int]
  stackD: seq[int]
  rngState: uint32 = 0x9E3779B9'u32

proc nextRand(): uint32 {.inline.} =
  var x = rngState
  x = x xor (x shl 13)
  x = x xor (x shr 17)
  x = x xor (x shl 5)
  rngState = x
  result = x

proc refill(): bool {.inline.} =
  inPos = 0
  inLen = readBuffer(stdin, addr inBuf[0], InBufSize)
  result = inLen > 0

proc nextChar(c: var char): bool {.inline.} =
  if inPos >= inLen:
    if not refill():
      return false
  c = inBuf[inPos]
  inc inPos
  result = true

proc readInt64(res: var int64): bool {.inline.} =
  var c: char = '\0'
  while true:
    if not nextChar(c):
      return false
    if c > ' ':
      break
  var neg = false
  if c == '-':
    neg = true
    if not nextChar(c):
      res = 0'i64
      return true
  elif c == '+':
    if not nextChar(c):
      res = 0'i64
      return true
  var v: int64 = 0
  while true:
    if c >= '0' and c <= '9':
      v = v * 10'i64 + int64(ord(c) - ord('0'))
    else:
      break
    if not nextChar(c):
      break
  if neg:
    v = -v
  res = v
  result = true

proc ensureNameCap(needed: int) {.inline.} =
  if needed <= nameBuf.len:
    return
  var nc = nameBuf.len
  while nc < needed:
    nc = nc shl 1
  nameBuf.setLen(nc)

proc ensureItemCap(idx: int) {.inline.} =
  if idx < nameOff.len:
    return
  var nc = nameOff.len shl 1
  if nc <= idx:
    nc = idx + 1024
  nameOff.setLen(nc)
  nameLen.setLen(nc)
  costs.setLen(nc)
  sel.setLen(nc)
  eqArr.setLen(nc)
  order.setLen(nc)

proc readToken(id: int): bool {.inline.} =
  var c: char = '\0'
  while true:
    if not nextChar(c):
      return false
    if c > ' ':
      break
  let start = nameBufPos
  ensureNameCap(start + 128)
  var p = start
  while true:
    if p + 16 >= nameBuf.len:
      ensureNameCap(nameBuf.len shl 1)
    nameBuf[p] = c
    inc p
    if not nextChar(c):
      break
    if c <= ' ':
      break
  nameOff[id] = int32(start)
  nameLen[id] = int32(p - start)
  nameBufPos = p
  result = true

proc flushOut() {.inline.} =
  if outPos > 0:
    discard writeBuffer(stdout, addr outBuf[0], outPos)
    outPos = 0

proc putByte(b: char) {.inline.} =
  if outPos >= OutBufSize:
    flushOut()
  outBuf[outPos] = b
  inc outPos

proc writeBytes(src: pointer, n: int) {.inline.} =
  if n <= 0:
    return
  if outPos + n <= OutBufSize:
    copyMem(addr outBuf[outPos], src, n)
    outPos += n
  else:
    var rem = n
    var off = 0
    while rem > 0:
      let space = OutBufSize - outPos
      let chunk = if rem < space: rem else: space
      copyMem(addr outBuf[outPos], cast[pointer](cast[uint](src) + uint(off)), chunk)
      outPos += chunk
      off += chunk
      rem -= chunk
      if outPos >= OutBufSize:
        flushOut()

proc writeInt(x: int) {.inline.} =
  if x == 0:
    putByte('0')
    return
  var buf: array[24, char]
  var k = 0
  var v = x
  while v > 0:
    let q = v div 10
    buf[k] = chr(ord('0') + (v - q * 10))
    inc k
    v = q
  if outPos + k > OutBufSize:
    flushOut()
  var i = k - 1
  while i >= 0:
    outBuf[outPos] = buf[i]
    inc outPos
    dec i

proc writeScenarioHeader(idx, count: int) {.inline.} =
  if outPos + 40 > OutBufSize:
    flushOut()
  outBuf[outPos] = 'S'
  outBuf[outPos + 1] = 'c'
  outBuf[outPos + 2] = 'e'
  outBuf[outPos + 3] = 'n'
  outBuf[outPos + 4] = 'a'
  outBuf[outPos + 5] = 'r'
  outBuf[outPos + 6] = 'i'
  outBuf[outPos + 7] = 'o'
  outBuf[outPos + 8] = ' '
  outBuf[outPos + 9] = '#'
  outPos += 10
  writeInt(idx)
  putByte(':')
  putByte(' ')
  writeInt(count)
  putByte('\n')

proc bswap64(x: uint64): uint64 {.importc: "__builtin_bswap64", nodecl.}

proc loadWord(id, d: int): uint64 {.inline.} =
  let length = int(nameLen[id])
  let rem = length - d
  if rem <= 0:
    return 0'u64
  let p = int(nameOff[id]) + d
  when system.cpuEndian == littleEndian:
    var w: uint64 = 0
    copyMem(addr w, addr nameBuf[p], 8)
    w = bswap64(w)
    if rem < 8:
      let shift = uint64((8 - rem) * 8)
      w = (w shr shift) shl shift
    result = w
  else:
    var w: uint64 = 0
    let lim = if rem < 8: rem else: 8
    var i = 0
    while i < lim:
      w = w or (uint64(uint8(nameBuf[p + i])) shl uint64(56 - i * 8))
      inc i
    result = w

proc cMemcmp(a, b: pointer, n: int): cint {.importc: "memcmp", header: "<string.h>".}

proc cmpStringsFrom(a, b, d: int): int {.inline.} =
  let la = int(nameLen[a]) - d
  let lb = int(nameLen[b]) - d
  if la <= 0 or lb <= 0:
    return la - lb
  let m = if la < lb: la else: lb
  let c = int(cMemcmp(addr nameBuf[int(nameOff[a]) + d], addr nameBuf[int(nameOff[b]) + d], m))
  if c != 0:
    return c
  result = la - lb

proc insertionSort(arr: var seq[int32], lo, hi, d: int) {.inline.} =
  var i = lo + 1
  while i <= hi:
    let x = arr[i]
    var j = i - 1
    while j >= lo and cmpStringsFrom(int(arr[j]), int(x), d) > 0:
      arr[j + 1] = arr[j]
      dec j
    arr[j + 1] = x
    inc i

proc median3Word(a, b, c: uint64): uint64 {.inline.} =
  if a < b:
    if b < c: return b
    if a < c: return c
    return a
  else:
    if a < c: return a
    if b < c: return c
    return b

proc median3I64(a, b, c: int64): int64 {.inline.} =
  if a < b:
    if b < c: return b
    if a < c: return c
    return a
  else:
    if a < c: return a
    if b < c: return c
    return b

proc pushFrame(lo, hi, d: int) {.inline.} =
  stackLo.add(lo)
  stackHi.add(hi)
  stackD.add(d)

proc sortByCost(arr: var seq[int32], n: int) =
  if n <= 1:
    return
  stackLo.setLen(0)
  stackHi.setLen(0)
  stackD.setLen(0)
  pushFrame(0, n - 1, 0)
  while stackLo.len > 0:
    let lo = stackLo.pop()
    let hi = stackHi.pop()
    discard stackD.pop()
    if hi - lo <= 24:
      var i = lo + 1
      while i <= hi:
        let x = arr[i]
        let cx = costs[int(x)]
        var j = i - 1
        while j >= lo and costs[int(arr[j])] > cx:
          arr[j + 1] = arr[j]
          dec j
        arr[j + 1] = x
        inc i
      continue
    let span = hi - lo + 1
    let i1 = lo + int(nextRand() mod uint32(span))
    let i2 = lo + int(nextRand() mod uint32(span))
    let i3 = lo + int(nextRand() mod uint32(span))
    let piv = median3I64(costs[int(arr[i1])], costs[int(arr[i2])], costs[int(arr[i3])])
    var lt = lo
    var gt = hi
    var i = lo
    while i <= gt:
      let cv = costs[int(arr[i])]
      if cv < piv:
        swap(arr[lt], arr[i])
        inc lt
        inc i
      elif cv > piv:
        swap(arr[i], arr[gt])
        dec gt
      else:
        inc i
    if lo < lt - 1:
      pushFrame(lo, lt - 1, 0)
    if gt + 1 < hi:
      pushFrame(gt + 1, hi, 0)

proc quickSelectNames(arr: var seq[int32], n, target: int) =
  var lo = 0
  var hi = n - 1
  var d = 0
  while lo < hi:
    if hi - lo <= 24:
      insertionSort(arr, lo, hi, d)
      return
    let span = hi - lo + 1
    let i1 = lo + int(nextRand() mod uint32(span))
    let i2 = lo + int(nextRand() mod uint32(span))
    let i3 = lo + int(nextRand() mod uint32(span))
    let piv = median3Word(loadWord(int(arr[i1]), d), loadWord(int(arr[i2]), d), loadWord(int(arr[i3]), d))
    var lt = lo
    var gt = hi
    var i = lo
    while i <= gt:
      let w = loadWord(int(arr[i]), d)
      if w < piv:
        swap(arr[lt], arr[i])
        inc lt
        inc i
      elif w > piv:
        swap(arr[i], arr[gt])
        dec gt
      else:
        inc i
    if target < lt:
      hi = lt - 1
    elif target > gt:
      lo = gt + 1
    else:
      if (piv and 0xFF'u64) == 0'u64:
        return
      lo = lt
      hi = gt
      d += 8

proc sortNames(arr: var seq[int32], n: int) =
  if n <= 1:
    return
  stackLo.setLen(0)
  stackHi.setLen(0)
  stackD.setLen(0)
  pushFrame(0, n - 1, 0)
  while stackLo.len > 0:
    let lo = stackLo.pop()
    let hi = stackHi.pop()
    let d = stackD.pop()
    if hi - lo <= 24:
      insertionSort(arr, lo, hi, d)
      continue
    let span = hi - lo + 1
    let i1 = lo + int(nextRand() mod uint32(span))
    let i2 = lo + int(nextRand() mod uint32(span))
    let i3 = lo + int(nextRand() mod uint32(span))
    let piv = median3Word(loadWord(int(arr[i1]), d), loadWord(int(arr[i2]), d), loadWord(int(arr[i3]), d))
    var lt = lo
    var gt = hi
    var i = lo
    while i <= gt:
      let w = loadWord(int(arr[i]), d)
      if w < piv:
        swap(arr[lt], arr[i])
        inc lt
        inc i
      elif w > piv:
        swap(arr[i], arr[gt])
        dec gt
      else:
        inc i
    if lo < lt - 1:
      pushFrame(lo, lt - 1, d)
    if (piv and 0xFF'u64) != 0'u64 and lt < gt:
      pushFrame(lt, gt, d + 8)
    if gt + 1 < hi:
      pushFrame(gt + 1, hi, d)

proc initAll() =
  nameBuf = newSeq[char](InitNameCap)
  nameOff = newSeq[int32](InitCap)
  nameLen = newSeq[int32](InitCap)
  costs = newSeq[int64](InitCap)
  sel = newSeq[int32](InitCap)
  eqArr = newSeq[int32](InitCap)
  order = newSeq[int32](InitCap)
  stackLo = newSeqOfCap[int](256)
  stackHi = newSeqOfCap[int](256)
  stackD = newSeqOfCap[int](256)

proc solveCase(tc, n: int, initEnergy: int64) =
  var v = 0
  while v <= MaxV:
    cnt[v] = 0
    inc v
  nameBufPos = 0
  var inRange = initEnergy >= 0'i64
  var i = 0
  while i < n:
    ensureItemCap(i)
    discard readToken(i)
    var val: int64 = 0
    discard readInt64(val)
    costs[i] = val
    if val >= 0'i64 and val <= int64(MaxV):
      inc cnt[int(val)]
    else:
      inRange = false
    inc i

  var energy: int64 = initEnergy
  var k = 0
  var threshold: int64 = 0
  var hasThreshold = false
  var need = 0

  if inRange:
    v = 0
    while v <= MaxV:
      let c = cnt[v]
      if c == 0:
        inc v
        continue
      if k + 1 >= v:
        let cc = int64(c)
        energy += cc * int64(k) + (cc * (cc + 1'i64)) div 2'i64 - cc * int64(v)
        k += c
      else:
        var jmin = k + c
        if jmin > v - 1:
          jmin = v - 1
        let d = int64(jmin - k)
        let eMin = energy + d * int64(k) + (d * (d + 1'i64)) div 2'i64 - d * int64(v)
        if eMin >= 0'i64:
          let cc = int64(c)
          energy += cc * int64(k) + (cc * (cc + 1'i64)) div 2'i64 - cc * int64(v)
          k += c
        else:
          var t = 1
          var taken = 0
          while t <= int(d):
            energy += int64(k + t - v)
            if energy < 0'i64:
              taken = t - 1
              break
            inc t
          threshold = int64(v)
          hasThreshold = true
          need = taken
          k += taken
          break
      inc v
  else:
    i = 0
    while i < n:
      order[i] = int32(i)
      inc i
    sortByCost(order, n)
    i = 0
    while i < n:
      let cv = costs[int(order[i])]
      energy = energy - cv + int64(i + 1)
      if energy < 0'i64:
        threshold = cv
        hasThreshold = true
        var j = i - 1
        while j >= 0 and costs[int(order[j])] == cv:
          dec j
        need = (i - 1) - j
        break
      inc k
      inc i

  writeScenarioHeader(tc, k)
  if k == 0:
    putByte('\n')
    return

  var selLen = 0
  var eqLen = 0
  if not hasThreshold:
    i = 0
    while i < n:
      sel[selLen] = int32(i)
      inc selLen
      inc i
  elif need == 0:
    i = 0
    while i < n:
      if costs[i] < threshold:
        sel[selLen] = int32(i)
        inc selLen
      inc i
  else:
    i = 0
    while i < n:
      let cv = costs[i]
      if cv < threshold:
        sel[selLen] = int32(i)
        inc selLen
      elif cv == threshold:
        eqArr[eqLen] = int32(i)
        inc eqLen
      inc i
    if need < eqLen:
      quickSelectNames(eqArr, eqLen, need - 1)
    i = 0
    while i < need:
      sel[selLen] = eqArr[i]
      inc selLen
      inc i

  sortNames(sel, selLen)
  i = 0
  while i < selLen:
    let id = int(sel[i])
    writeBytes(addr nameBuf[int(nameOff[id])], int(nameLen[id]))
    putByte(' ')
    inc i
  putByte('\n')

proc main() =
  initAll()
  var t64: int64 = 0
  if not readInt64(t64):
    return
  let t = int(t64)
  var tc = 1
  while tc <= t:
    var n64: int64 = 0
    var e64: int64 = 0
    if not readInt64(n64):
      break
    discard readInt64(e64)
    solveCase(tc, int(n64), e64)
    inc tc
  flushOut()

main()
