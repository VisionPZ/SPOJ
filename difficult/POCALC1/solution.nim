{.push checks: off.}
{.passC: "-O3".}

const
  Base = 1_000_000_000'u64
  FracL = 16
  NumL = 29
  BufCap = 1 shl 18
  Pow10: array[10, uint64] = [
    1'u64, 10'u64, 100'u64, 1000'u64, 10_000'u64,
    100_000'u64, 1_000_000'u64, 10_000_000'u64, 100_000_000'u64, Base
  ]

type
  Dec = object
    neg: bool
    d: array[NumL, uint32]

var
  inBuf, outBuf: array[BufCap, char]
  inPos, inLen, outPos: int

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc emitLine(text: string) =
  for ch in text:
    if outPos == BufCap: flushOut()
    outBuf[outPos] = ch
    inc outPos
  if outPos == BufCap: flushOut()
  outBuf[outPos] = '\n'
  inc outPos

proc peekCh(): int =
  if inPos >= inLen:
    inLen = stdin.readBuffer(addr inBuf[0], BufCap)
    inPos = 0
    if inLen == 0: return -1
  ord(inBuf[inPos])

proc nextCh(): int =
  result = peekCh()
  if result != -1: inc inPos

proc readInt(): int =
  var ch = nextCh()
  while ch != -1 and ch <= 32: ch = nextCh()
  if ch == -1: return -1
  var sign = 1
  if ch == ord('-'):
    sign = -1
    ch = nextCh()
  var val = 0
  while ch >= ord('0') and ch <= ord('9'):
    val = val * 10 + (ch - ord('0'))
    ch = nextCh()
  val * sign

proc skipToBracket(): bool =
  var ch = peekCh()
  while ch != -1:
    if ch == ord('['): return true
    inc inPos
    ch = peekCh()
  false

proc nextKey(): char =
  var ch = nextCh()
  while ch != -1 and ch != ord('\n'):
    if ch == ord('['):
      let k = nextCh()
      if k == -1: return '\0'
      var c = nextCh()
      while c != -1 and c != ord(']'): c = nextCh()
      return chr(k)
    ch = nextCh()
  '\0'

proc zeroDec(a: var Dec) =
  a.neg = false
  for i in 0 ..< NumL: a.d[i] = 0'u32

proc isZero(a: Dec): bool =
  for i in 0 ..< NumL:
    if a.d[i] != 0'u32: return false
  true

proc cmpMag(a, b: Dec): int =
  for i in countdown(NumL - 1, 0):
    if a.d[i] != b.d[i]:
      return if a.d[i] < b.d[i]: -1 else: 1
  0

proc addMag(dst: var Dec; a, b: Dec) =
  var carry = 0'u64
  for i in 0 ..< NumL:
    let s = uint64(a.d[i]) + uint64(b.d[i]) + carry
    if s >= Base:
      dst.d[i] = uint32(s - Base)
      carry = 1'u64
    else:
      dst.d[i] = uint32(s)
      carry = 0'u64

proc subMag(dst: var Dec; hi, lo: Dec) =
  var borrow = 0'i64
  for i in 0 ..< NumL:
    var v = int64(hi.d[i]) - int64(lo.d[i]) - borrow
    if v < 0:
      v += int64(Base)
      borrow = 1
    else:
      borrow = 0
    dst.d[i] = uint32(v)

proc mulSmall(a: var Dec; factor: uint64) =
  var carry = 0'u64
  for i in 0 ..< NumL:
    let p = uint64(a.d[i]) * factor + carry
    a.d[i] = uint32(p mod Base)
    carry = p div Base

proc divSmall(a: var Dec; divisor: uint64; doRound: bool) =
  var rem = 0'u64
  for i in countdown(NumL - 1, 0):
    let cur = rem * Base + uint64(a.d[i])
    a.d[i] = uint32(cur div divisor)
    rem = cur mod divisor
  if doRound and rem * 2'u64 >= divisor:
    var carry = 1'u64
    var i = 0
    while carry > 0'u64 and i < NumL:
      let s = uint64(a.d[i]) + carry
      if s >= Base:
        a.d[i] = uint32(s - Base)
      else:
        a.d[i] = uint32(s)
        carry = 0'u64
      inc i

proc smallDec(val: uint64; scale: int; neg: bool): Dec =
  zeroDec(result)
  if val == 0'u64: return
  let s = val * Pow10[9 + scale]
  result.d[FracL - 1] = uint32(s mod Base)
  result.d[FracL] = uint32(s div Base)
  result.neg = neg

proc addSigned(a: var Dec; b: Dec) =
  if isZero(b): return
  if isZero(a):
    a = b
    return
  if a.neg == b.neg:
    addMag(a, a, b)
  else:
    let c = cmpMag(a, b)
    if c == 0: zeroDec(a)
    elif c > 0: subMag(a, a, b)
    else:
      let sn = b.neg
      subMag(a, b, a)
      a.neg = sn

proc checkBounds(a: var Dec): bool =
  if isZero(a):
    a.neg = false
    return true
  var above = false
  for i in 5 ..< NumL:
    if a.d[i] != 0'u32:
      above = true
      break
  if not above:
    if a.d[4] < 100_000_000'u32:
      zeroDec(a)
      return true
    if a.d[4] == 100_000_000'u32:
      if (a.d[0] or a.d[1] or a.d[2] or a.d[3]) == 0'u32:
        zeroDec(a)
        return true
  if a.d[28] > 0'u32 or a.d[27] >= 10'u32: return false
  if a.d[27] == 9'u32 and a.d[26] >= 999_950_000'u32: return false
  true

proc applyOp(acc: var Dec; op: char; val: uint64; scale: int): bool =
  if op == '+':
    addSigned(acc, smallDec(val, scale, false))
  elif op == '-':
    addSigned(acc, smallDec(val, scale, true))
  elif op == 'x':
    if val == 0'u64 or isZero(acc):
      zeroDec(acc)
      return true
    mulSmall(acc, val)
    if scale < 0: divSmall(acc, Pow10[-scale], false)
  elif op == ':':
    if val == 0'u64: return false
    if isZero(acc):
      zeroDec(acc)
      return true
    if scale < 0: mulSmall(acc, Pow10[-scale])
    divSmall(acc, val, true)
  else:
    acc = smallDec(val, scale, false)
  checkBounds(acc)

proc digitAt(a: Dec; pos: int): int =
  let p = pos + FracL * 9
  if p < 0 or p >= NumL * 9: return 0
  int((uint64(a.d[p div 9]) div Pow10[p mod 9]) mod 10'u64)

proc topDigit(a: Dec): int =
  for i in countdown(NumL - 1, 0):
    if a.d[i] != 0'u32:
      var v = a.d[i]
      var k = 0
      while v >= 10'u32:
        v = v div 10'u32
        inc k
      return (i - FracL) * 9 + k
  -999

proc rpad(raw: string): string =
  if raw.len >= 10: return raw
  result = newString(10)
  let pad = 10 - raw.len
  for i in 0 ..< pad: result[i] = ' '
  for i in 0 ..< raw.len: result[pad + i] = raw[i]

proc roundDigits(dg: var openArray[int]; roundUp: bool): bool =
  if not roundUp: return false
  var carry = 1
  for i in countdown(dg.high, 0):
    let s = dg[i] + carry
    if s >= 10: dg[i] = s - 10
    else:
      dg[i] = s
      return false
  true

proc fmtDigits(neg: bool; dg: openArray[int]; intLen: int): string =
  var last = dg.high
  while last >= intLen and dg[last] == 0: dec last
  result = if neg: "-" else: ""
  for i in 0 ..< intLen: result.add(chr(ord('0') + dg[i]))
  result.add('.')
  for i in intLen .. last: result.add(chr(ord('0') + dg[i]))

proc fmtSci(a: Dec; top: int): string =
  var dg: array[5, int]
  for i in 0 .. 4: dg[i] = digitAt(a, top - i)
  var exp = top
  if roundDigits(dg, digitAt(a, top - 5) >= 5):
    dg[0] = 1
    for i in 1 .. 4: dg[i] = 0
    inc exp
  if exp >= 100: return rpad("Error.")
  if exp <= -100: return rpad("0.")
  var s = fmtDigits(a.neg, dg, 1)
  s.add(if exp < 0: '-' else: ' ')
  let ae = if exp < 0: -exp else: exp
  if ae < 10: s.add('0')
  s.add($ae)
  rpad(s)

proc fmtDec(a: Dec; hasErr: bool): string =
  if hasErr: return rpad("Error.")
  if isZero(a): return rpad("0.")
  let top = topDigit(a)
  if top >= 8: return fmtSci(a, top)
  var dg: array[8, int]
  if top >= 0:
    for i in 0 .. 7: dg[i] = digitAt(a, top - i)
    var intLen = top + 1
    if roundDigits(dg, digitAt(a, top - 8) >= 5):
      if intLen >= 8: return rpad((if a.neg: "-" else: "") & "1. 08")
      for i in countdown(7, 1): dg[i] = dg[i - 1]
      dg[0] = 1
      inc intLen
    return rpad(fmtDigits(a.neg, dg, intLen))
  for i in 0 .. 7: dg[i] = digitAt(a, -i)
  discard roundDigits(dg, digitAt(a, -8) >= 5)
  var anyNz = false
  for i in 0 .. 7:
    if dg[i] != 0: anyNz = true
  if not anyNz: return fmtSci(a, top)
  rpad(fmtDigits(a.neg, dg, 1))

proc main() =
  let tc = readInt()
  if tc <= 0: return
  for _ in 0 ..< tc:
    if not skipToBracket(): break
    var acc: Dec
    zeroDec(acc)
    var op = '\0'
    var entering, hasDot, hasErr = false
    var digits, scale = 0
    var curVal = 0'u64
    while true:
      let k = nextKey()
      if k == '\0': break
      if k == 'C':
        zeroDec(acc)
        op = '\0'
        entering = false; hasDot = false; hasErr = false
        digits = 0; scale = 0; curVal = 0'u64
        continue
      if hasErr: continue
      if k >= '0' and k <= '9':
        if not entering:
          entering = true; hasDot = false
          digits = 0; scale = 0; curVal = 0'u64
        if digits < 8 and not (k == '0' and digits == 0 and not hasDot):
          curVal = curVal * 10'u64 + uint64(ord(k) - ord('0'))
          if hasDot: dec scale
          inc digits
      elif k == '.':
        if not entering:
          entering = true; hasDot = true
          digits = 0; scale = 0; curVal = 0'u64
        else:
          hasDot = true
      elif k == '+' or k == '-' or k == 'x' or k == ':' or k == '=':
        if entering:
          if not applyOp(acc, op, curVal, scale): hasErr = true
          entering = false; hasDot = false
          digits = 0; scale = 0; curVal = 0'u64
        op = if k == '=': '\0' else: k
    emitLine(fmtDec(acc, hasErr))
  flushOut()

main()
{.pop.}
