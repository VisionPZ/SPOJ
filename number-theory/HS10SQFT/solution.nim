{.push checks: off.}
{.passC: "-O3".}
type Entry = object
  inv, lim: uint64
var
  evens: array[23170, Entry]
  odds: array[23169, Entry]
  shifts: array[23169, uint8]
  inBuf, outBuf: string
  inPos: int
  hits: seq[(uint64, uint64)]
proc modInv(val: uint64): uint64 =
  result = 1
  for i in 0..5: result *= 2'u64 - val * result
proc initTables() =
  let maxVal = not 0'u64
  for i in 0..<23170:
    let root = uint64((i + 1) shl 1)
    let divVal = root * root - 1
    evens[i] = Entry(inv: modInv(divVal), lim: maxVal div divVal)
  for i in 0..<23169:
    let root = uint64((i shl 1) + 3)
    let divVal = root * root - 1
    var part = divVal
    var bits = 0
    while (part and 1) == 0:
      part = part shr 1
      inc bits
    odds[i] = Entry(inv: modInv(part), lim: maxVal div divVal)
    shifts[i] = uint8(bits)
proc isqrt(val: uint64): uint64 =
  var low = 0'u64
  var high = min(val, 2147483648'u64)
  while low <= high:
    let mid = low + ((high - low) shr 1)
    let sq = mid * mid
    if sq == val: return mid
    if sq < val: low = mid + 1 else: high = mid - 1
  high
proc tryHit(first, quot: uint64) =
  let val = quot + 1
  if ((0x213'u64 shr (val and 15)) and 1) == 0: return
  let root = isqrt(val)
  if root * root == val: hits.add((first, root))
proc readAll() =
  var buf: array[65536, char]
  while true:
    let got = readBuffer(stdin, addr buf[0], 65536)
    if got <= 0: break
    let prev = inBuf.len
    inBuf.setLen(prev + got)
    copyMem(addr inBuf[prev], addr buf[0], got)
proc nextU64(): uint64 =
  while inPos < inBuf.len and inBuf[inPos] <= ' ': inc inPos
  while inPos < inBuf.len and inBuf[inPos] in '0'..'9':
    result = result * 10 + uint64(ord(inBuf[inPos]) - ord('0'))
    inc inPos
proc flushOut() =
  if outBuf.len > 0:
    discard writeBuffer(stdout, unsafeAddr outBuf[0], outBuf.len)
    outBuf.setLen(0)
proc putU64(val: uint64) =
  var buf: array[24, char]
  var count = 0
  var rem = val
  while rem != 0:
    buf[count] = char(ord('0') + int(rem mod 10))
    rem = rem div 10
    inc count
  if count == 0: outBuf.add('0')
  for i in countdown(count - 1, 0): outBuf.add(buf[i])
proc scanEven(target: uint64, lim, start, step: int) =
  var i = start
  while i < lim:
    let quot = target * evens[i].inv
    if quot <= evens[i].lim: tryHit(uint64((i + 1) shl 1), quot)
    inc i, step
proc scanOdd(target: uint64, lim, start, step: int) =
  var i = start
  while i < lim:
    let bits = int(shifts[i])
    let prod = target * odds[i].inv
    let quot = (prod shr bits) or (prod shl (64 - bits))
    if quot <= odds[i].lim: tryHit(uint64((i shl 1) + 3), quot)
    inc i, step
proc main() =
  initTables()
  readAll()
  outBuf = newStringOfCap(266240)
  for caseIdx in 1..int(nextU64()):
    let target = nextU64()
    outBuf.add("Case #")
    putU64(uint64(caseIdx))
    outBuf.add(":\n")
    hits.setLen(0)
    let mod8 = target and 7
    if (mod8 == 0 or mod8 == 1 or mod8 == 5) and target mod 3 != 2:
      let limRoot = int(isqrt(isqrt(target) + 1))
      if limRoot >= 2:
        let step = if target mod 3 == 0: 1 else: 3
        scanEven(target, limRoot shr 1, if step == 1: 0 else: 2, step)
        if mod8 == 0 and limRoot >= 3:
          scanOdd(target, (limRoot - 1) shr 1, 0, step)
    if hits.len == 0:
      outBuf.add("For n=")
      putU64(target)
      outBuf.add(" there is no almost square factorisation.\n")
    else:
      for i in 1..<hits.len:
        let item = hits[i]
        var j = i - 1
        while j >= 0 and hits[j][0] > item[0]:
          hits[j + 1] = hits[j]
          dec j
        hits[j + 1] = item
      putU64(target)
      for item in hits:
        outBuf.add("=(")
        putU64(item[0])
        outBuf.add("^2-1)*(")
        putU64(item[1])
        outBuf.add("^2-1)")
      outBuf.add('\n')
    if outBuf.len >= 262144: flushOut()
  flushOut()
main()
