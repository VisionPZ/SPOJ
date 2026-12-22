{.push checks: off.}
{.passC: "-O3".}
const
  bufSize = 1 shl 18
  digitZero = 48
  poolCap = 2048
  splitCap = 512
  recipShift = 22
  thirdMul = 21846
  thirdShift = 16
  len4Count = 10000
  stackCap = 64
var
  inBuf, outBuf: array[bufSize, char]
  inPos, inLen, outPos: int
  pool: array[poolCap, uint8]
  lBuf, rBuf: array[splitCap, uint8]
  recip: array[splitCap, uint32]
  len4Tab: array[len4Count, uint8]
  stStart, stLen, stSum: array[stackCap, int]
proc initTables() =
  for d in 1 ..< splitCap: recip[d] = uint32(((1 shl recipShift) + d - 1) div d)
  var key = 0
  for d0 in 0..9:
    for d1 in 0..9:
      for d2 in 0..9:
        for d3 in 0..9:
          let avg = (d0 + d1 + d2 + d3) shr 2
          var lp, rp = 4
          lBuf[4] = uint8(avg)
          for v in [d0, d1, d2, d3]:
            if v > avg: inc rp; lBuf[rp] = uint8(v)
            else: dec lp; lBuf[lp] = uint8(v)
          let oSum = int(lBuf[lp]) + int(lBuf[lp+2]) + int(lBuf[lp+4])
          len4Tab[key] = uint8(avg + ((oSum * thirdMul) shr thirdShift))
          inc key
proc refill(): bool {.inline.} =
  inPos = 0
  inLen = readBuffer(stdin, addr inBuf[0], bufSize)
  inLen > 0
proc readDigits(dSum, dMask: var int): int =
  var pos = inPos; var lim = inLen
  while true:
    if pos >= lim:
      if not refill(): inPos = 0; return 0
      pos = 0; lim = inLen
    if inBuf[pos] > ' ': break
    inc pos
  var count, total, mask = 0
  while true:
    if pos >= lim:
      if not refill(): break
      pos = 0; lim = inLen
    let ch = inBuf[pos]
    if ch < '0' or ch > '9': break
    let d = ord(ch) - digitZero
    pool[count] = uint8(d); inc count
    total += d; mask = mask or (1 shl d); inc pos
  inPos = pos; dSum = total; dMask = mask; count
proc readInt(): int =
  var dSum, dMask = 0
  for i in 0 ..< readDigits(dSum, dMask): result = result * 10 + int(pool[i])
proc flushOut() =
  if outPos > 0:
    discard writeBuffer(stdout, addr outBuf[0], outPos)
    outPos = 0
proc writeLine(alpha: int; magic: bool) =
  if outPos + 16 > bufSize: flushOut()
  let ch = char(digitZero + alpha)
  outBuf[outPos] = ch; outBuf[outPos + 1] = ' '
  outBuf[outPos + 2] = ch; outBuf[outPos + 3] = ' '; outPos += 4
  let word = if magic: "yes\n" else: "no\n"
  for i in 0 ..< word.len: outBuf[outPos + i] = word[i]
  outPos += word.len
proc len4Lookup(off: int): int {.inline.} =
  int(len4Tab[int(pool[off]) * 1000 + int(pool[off + 1]) * 100 + int(pool[off + 2]) * 10 + int(pool[off + 3])])
proc pushChild(off, len, dSum: int; top, total: var int) {.inline.} =
  if len == 4: total += len4Lookup(off)
  elif len == 3: total += (dSum * thirdMul) shr thirdShift
  elif len > 4: stStart[top] = off; stLen[top] = len; stSum[top] = dSum; inc top
proc sumAvgs(length, digitSum: int): int =
  var top = 1
  stStart[0] = 0; stLen[0] = length; stSum[0] = digitSum
  while top > 0:
    dec top
    let cStart = stStart[top]; let cLen = stLen[top]; let cSum = stSum[top]
    if cSum == 0: continue
    let avg = int((uint32(cSum) * recip[cLen]) shr recipShift)
    result += avg
    let avgByte = uint8(avg)
    var lc = 1; var rc = 0
    lBuf[0] = avgByte
    let stopPos = cStart + cLen
    for idx in cStart ..< stopPos:
      let d = pool[idx]; let g = ord(d > avgByte)
      lBuf[lc] = d; rBuf[rc] = d; rc += g; lc += 1 - g
    let oddLen = (cLen + 2) shr 1
    let eveLen = (cLen + 1) shr 1
    let oPos = stopPos; let ePos = oPos + oddLen
    var oddSum, oi, ei = 0
    var lp = lc - 1
    while lp >= 1:
      let od = lBuf[lp]
      pool[oPos+oi] = od; pool[ePos+ei] = lBuf[lp-1]
      oddSum += int(od); inc oi; inc ei; lp -= 2
    var rp = 0
    if lp == 0:
      let od = lBuf[0]
      pool[oPos+oi] = od; oddSum += int(od); inc oi
      if rp < rc: pool[ePos+ei] = rBuf[rp]; inc ei; inc rp
    while rp + 1 < rc:
      let od = rBuf[rp]
      pool[oPos+oi] = od; pool[ePos+ei] = rBuf[rp+1]
      oddSum += int(od); inc oi; inc ei; rp += 2
    if rp < rc:
      let od = rBuf[rp]; pool[oPos+oi] = od; oddSum += int(od)
    pushChild(oPos, oddLen, oddSum, top, result)
    pushChild(ePos, eveLen, cSum + avg - oddSum, top, result)
proc main() =
  initTables()
  for t in 0 ..< readInt():
    for j in 0 ..< readInt():
      var dSum, dMask = 0
      let length = readDigits(dSum, dMask)
      if length == 0: flushOut(); return
      let avgSum =
        if length == 4: len4Lookup(0)
        elif length == 3: (dSum * thirdMul) shr thirdShift
        elif length == 2: dSum shr 1
        elif length == 1: dSum
        else: sumAvgs(length, dSum)
      let total = dSum + avgSum
      let alpha = if total == 0: 0 else: ((total - 1) mod 9) + 1
      writeLine(alpha, ((dMask and 1) != 0) and ((dMask and (1 shl alpha)) != 0))
  flushOut()
main()
