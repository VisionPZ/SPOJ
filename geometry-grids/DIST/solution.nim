{.push checks: off.}
{.passC: "-O3".}

const
  CoordOffset = 1000
  CoordCount = 2001
  BufSize = 1 shl 18
  FemtoScale = 1_000_000_000_000_000'i64
  HalfFemtoToMilli = 500_000_000_000'i64
  FemtoToMilli = 1_000_000_000_000'i64

type
  BigU = array[4, uint64]
  BigS = object
    neg: bool
    mag: BigU
  AxisMin = object
    base: int64
    hasFrac: bool
    isExact: bool
    num: BigU
    den: BigU

var
  inBuf: array[BufSize, uint8]
  inPos: int
  inLen: int
  outBuf: array[BufSize, uint8]
  outPos: int
  cntX1, cntX2, cntX3: array[CoordCount, int64]
  cntY1, cntY2, cntY3: array[CoordCount, int64]

proc refill() =
  inPos = 0
  inLen = stdin.readBuffer(addr inBuf[0], BufSize)

proc readInt(): int =
  if inPos >= inLen:
    refill()
  while inLen > 0 and inBuf[inPos] <= 32'u8:
    inc inPos
    if inPos >= inLen:
      refill()
  if inLen == 0:
    return 0
  var negative = false
  if inBuf[inPos] == uint8(ord('-')):
    negative = true
    inc inPos
    if inPos >= inLen:
      refill()
  elif inBuf[inPos] == uint8(ord('+')):
    inc inPos
    if inPos >= inLen:
      refill()
  var acc = 0
  while inLen > 0:
    let digit = int(inBuf[inPos]) - ord('0')
    if digit < 0 or digit > 9:
      break
    acc = acc * 10 + digit
    inc inPos
    if inPos >= inLen:
      refill()
  if negative: -acc else: acc

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc emitByte(ch: uint8) =
  if outPos >= BufSize:
    flushOut()
  outBuf[outPos] = ch
  inc outPos

proc emitFixed3(whole: int64, milli: int64) =
  var digits: array[32, uint8]
  var count = 0
  var rem = whole
  if rem == 0:
    digits[0] = uint8(ord('0'))
    count = 1
  else:
    while rem > 0:
      digits[count] = uint8(ord('0') + int(rem mod 10))
      rem = rem div 10
      inc count
  var i = count - 1
  while i >= 0:
    emitByte(digits[i])
    dec i
  emitByte(uint8(ord('.')))
  emitByte(uint8(ord('0') + int((milli div 100) mod 10)))
  emitByte(uint8(ord('0') + int((milli div 10) mod 10)))
  emitByte(uint8(ord('0') + int(milli mod 10)))
  emitByte(uint8(ord('\n')))

proc toBigU(val: uint64): BigU =
  result[0] = val

proc isZeroU(a: BigU): bool =
  (a[0] or a[1] or a[2] or a[3]) == 0'u64

proc cmpU(a, b: BigU): int =
  for i in countdown(3, 0):
    if a[i] < b[i]:
      return -1
    if a[i] > b[i]:
      return 1
  return 0

proc addU(a, b: BigU): BigU =
  var carry = 0'u64
  for i in 0 .. 3:
    let sum1 = a[i] + b[i]
    let carry1 = if sum1 < a[i]: 1'u64 else: 0'u64
    let sum2 = sum1 + carry
    let carry2 = if sum2 < sum1: 1'u64 else: 0'u64
    result[i] = sum2
    carry = carry1 + carry2

proc subU(a, b: BigU): BigU =
  var borrow = 0'u64
  for i in 0 .. 3:
    let diff1 = a[i] - b[i]
    let borrow1 = if a[i] < b[i]: 1'u64 else: 0'u64
    let diff2 = diff1 - borrow
    let borrow2 = if diff1 < borrow: 1'u64 else: 0'u64
    result[i] = diff2
    borrow = borrow1 + borrow2

proc mul64Parts(a, b: uint64): tuple[hi, lo: uint64] =
  let aLo = a and 0xFFFFFFFF'u64
  let aHi = a shr 32
  let bLo = b and 0xFFFFFFFF'u64
  let bHi = b shr 32
  let p0 = aLo * bLo
  let p1 = aLo * bHi
  let p2 = aHi * bLo
  let p3 = aHi * bHi
  let mid = (p0 shr 32) + (p1 and 0xFFFFFFFF'u64) + (p2 and 0xFFFFFFFF'u64)
  result.lo = (p0 and 0xFFFFFFFF'u64) or (mid shl 32)
  result.hi = p3 + (p1 shr 32) + (p2 shr 32) + (mid shr 32)

proc mulU64(a: BigU, b: uint64): BigU =
  var carry = 0'u64
  for i in 0 .. 3:
    let part = mul64Parts(a[i], b)
    let sum1 = part.lo + carry
    let carry1 = if sum1 < part.lo: 1'u64 else: 0'u64
    result[i] = sum1
    carry = part.hi + carry1

proc mulU(a, b: BigU): BigU =
  for i in 0 .. 3:
    if a[i] == 0'u64:
      continue
    var carry = 0'u64
    for j in 0 .. (3 - i):
      let part = mul64Parts(a[i], b[j])
      let sum1 = result[i + j] + part.lo
      let carry1 = if sum1 < result[i + j]: 1'u64 else: 0'u64
      let sum2 = sum1 + carry
      let carry2 = if sum2 < sum1: 1'u64 else: 0'u64
      result[i + j] = sum2
      carry = part.hi + carry1 + carry2

proc shl64(a: BigU): BigU =
  result[1] = a[0]
  result[2] = a[1]
  result[3] = a[2]

proc shl128(a: BigU): BigU =
  result[2] = a[0]
  result[3] = a[1]

proc shl1(a: BigU): BigU =
  var carry = 0'u64
  for i in 0 .. 3:
    let nextCarry = a[i] shr 63
    result[i] = (a[i] shl 1) or carry
    carry = nextCarry

proc shr1(a: BigU): BigU =
  var carry = 0'u64
  for i in countdown(3, 0):
    let nextCarry = a[i] shl 63
    result[i] = (a[i] shr 1) or carry
    carry = nextCarry

proc bitLength(a: BigU): int =
  for i in countdown(3, 0):
    if a[i] != 0'u64:
      var val = a[i]
      var bits = i * 64
      while val > 0'u64:
        val = val shr 1
        inc bits
      return bits
  return 0

proc getBit(a: BigU, pos: int): uint64 =
  (a[pos shr 6] shr (pos and 63)) and 1'u64

proc setBit(a: var BigU, pos: int) =
  a[pos shr 6] = a[pos shr 6] or (1'u64 shl (pos and 63))

proc divModU(num, den: BigU): tuple[q, r: BigU] =
  var rem: BigU
  var quot: BigU
  let totalBits = bitLength(num)
  for i in countdown(totalBits - 1, 0):
    rem = shl1(rem)
    rem[0] = rem[0] or getBit(num, i)
    if cmpU(rem, den) >= 0:
      rem = subU(rem, den)
      setBit(quot, i)
  result.q = quot
  result.r = rem

proc isqrtU(n: BigU): BigU =
  let bits = bitLength(n)
  if bits == 0:
    return
  var rem = n
  var root: BigU
  var bitPos = ((bits - 1) div 2) * 2
  while bitPos >= 0:
    var trial: BigU
    setBit(trial, bitPos)
    let cmpVal = addU(root, trial)
    root = shr1(root)
    if cmpU(rem, cmpVal) >= 0:
      rem = subU(rem, cmpVal)
      root = addU(root, trial)
    dec bitPos, 2
  return root

proc absU64(val: int64): uint64 =
  if val < 0: uint64(-val) else: uint64(val)

proc toBigS(val: int64): BigS =
  result.neg = val < 0
  result.mag = toBigU(absU64(val))

proc addS(a, b: BigS): BigS =
  if a.neg == b.neg:
    result.neg = a.neg
    result.mag = addU(a.mag, b.mag)
  else:
    let ordVal = cmpU(a.mag, b.mag)
    if ordVal == 0:
      result.neg = false
    elif ordVal > 0:
      result.neg = a.neg
      result.mag = subU(a.mag, b.mag)
    else:
      result.neg = b.neg
      result.mag = subU(b.mag, a.mag)

proc negS(a: BigS): BigS =
  result.neg = (not a.neg) and (not isZeroU(a.mag))
  result.mag = a.mag

proc mulS(a, b: BigS): BigS =
  result.mag = mulU(a.mag, b.mag)
  result.neg = (a.neg xor b.neg) and (not isZeroU(result.mag))

proc toInt64U(a: BigU): int64 =
  int64(a[0])

proc minimizeAxis(cnt1, cnt2, cnt3: var array[CoordCount, int64]): AxisMin =
  var left1 = 0'i64
  var right1 = 0'i64
  var left2 = 0'i64
  var right2 = 0'i64
  var left3 = 0'i64
  var right3 = 0'i64
  var left2d = 0'i64
  var right2d = 0'i64
  var left3d = 0'i64
  var right3d = 0'i64
  var left3d2 = 0'i64
  var right3d2 = 0'i64
  var val0 = 0'i64
  for idx in 0 ..< CoordCount:
    let d = int64(idx)
    let w1 = cnt1[idx]
    let w2 = cnt2[idx]
    let w3 = cnt3[idx]
    right1 += w1
    right2 += w2
    right3 += w3
    right2d += w2 * d
    right3d += w3 * d
    right3d2 += w3 * d * d
    val0 += w1 * d + w2 * d * d + w3 * d * d * d
  var bestF0 = val0
  var hasInterior = false
  var bestPoly0 = 0'i64
  var bestPoly1 = 0'i64
  var bestPoly2 = 0'i64
  var bestPoly3 = 0'i64
  for idx in 0 ..< CoordCount:
    let w1 = cnt1[idx]
    let w2 = cnt2[idx]
    let w3 = cnt3[idx]
    right1 -= w1
    left1 += w1
    right2 -= w2
    left2 += w2
    right3 -= w3
    left3 += w3
    if val0 < bestF0:
      bestF0 = val0
    let f1 = (left1 - right1) + 2'i64 * (left2d - right2d) + 3'i64 * (left3d2 - right3d2)
    let f2 = (left2 + right2) + 3'i64 * (left3d + right3d)
    let f3 = left3 - right3
    if idx < CoordCount - 1:
      let g1 = f1 + 2'i64 * f2 + 3'i64 * f3
      if f1 < 0'i64 and g1 > 0'i64:
        hasInterior = true
        bestPoly0 = val0
        bestPoly1 = f1
        bestPoly2 = f2
        bestPoly3 = f3
      val0 += f1 + f2 + f3
      left2d += left2
      right2d -= right2
      left3d2 += 2'i64 * left3d + left3
      left3d += left3
      right3d2 += -2'i64 * right3d + right3
      right3d -= right3
  if not hasInterior:
    result.base = bestF0
    result.hasFrac = false
    result.isExact = true
    return
  result.base = bestPoly0
  result.hasFrac = true
  let f1S = toBigS(bestPoly1)
  let f2S = toBigS(bestPoly2)
  let f3S = toBigS(bestPoly3)
  if bestPoly3 == 0'i64:
    let absF1 = absU64(bestPoly1)
    result.isExact = true
    result.num = mulU64(toBigU(absF1), absF1)
    result.den = toBigU(uint64(4'i64 * bestPoly2))
    return
  let discS = addS(mulS(f2S, f2S), negS(mulS(toBigS(3'i64), mulS(f3S, f1S))))
  let discU = discS.mag
  let rootInt = isqrtU(discU)
  if cmpU(mulU(rootInt, rootInt), discU) == 0:
    let denom = 3'i64 * abs(bestPoly3)
    let rootI64 = toInt64U(rootInt)
    let numer = if bestPoly3 > 0'i64: rootI64 - bestPoly2 else: bestPoly2 - rootI64
    let numerS = toBigS(numer)
    let denomS = toBigS(denom)
    let ab2 = mulS(numerS, mulS(denomS, denomS))
    let a2b = mulS(mulS(numerS, numerS), denomS)
    let a3 = mulS(mulS(numerS, numerS), numerS)
    let deltaS = addS(addS(mulS(f1S, ab2), mulS(f2S, a2b)), mulS(f3S, a3))
    result.isExact = true
    result.num = deltaS.mag
    result.den = mulS(denomS, mulS(denomS, denomS)).mag
    return
  let f2Cube = mulS(f2S, mulS(f2S, f2S))
  let pS = addS(mulS(toBigS(2'i64), f2Cube), negS(mulS(toBigS(9'i64), mulS(f1S, mulS(f2S, f3S)))))
  let discShifted = shl128(discU)
  let sqrtShifted = isqrtU(discShifted)
  let qScaled = mulU(mulU64(discU, 2'u64), sqrtShifted)
  let pScaled = shl64(pS.mag)
  result.isExact = false
  if not pS.neg:
    let f1Sq = mulU(f1S.mag, f1S.mag)
    let factorS = addS(discS, negS(mulS(f3S, f1S)))
    result.num = shl64(mulU(f1Sq, factorS.mag))
    result.den = addU(pScaled, qScaled)
  else:
    result.num = addU(pScaled, qScaled)
    result.den = shl64(mulU64(mulU(f3S.mag, f3S.mag), 27'u64))

proc roundQuotHalfEven(num, den: BigU): int64 =
  let qr = divModU(num, den)
  var quot = toInt64U(qr.q)
  let twiceRem = shl1(qr.r)
  let cmpVal = cmpU(twiceRem, den)
  if cmpVal > 0 or (cmpVal == 0 and (quot and 1'i64) != 0'i64):
    inc quot
  quot

proc toFemtoRounded(rem, den: BigU): int64 =
  let scaled = mulU64(rem, uint64(FemtoScale))
  roundQuotHalfEven(scaled, den)

proc emitCombined(zeroCount: int64, axX, axY: AxisMin) =
  var base = 2'i64 * zeroCount + axX.base + axY.base
  var rX: BigU
  var dX = toBigU(1'u64)
  var rY: BigU
  var dY = toBigU(1'u64)
  if axX.hasFrac:
    let qrX = divModU(axX.num, axX.den)
    base -= toInt64U(qrX.q)
    rX = qrX.r
    dX = axX.den
  if axY.hasFrac:
    let qrY = divModU(axY.num, axY.den)
    base -= toInt64U(qrY.q)
    rY = qrY.r
    dY = axY.den
  if isZeroU(rX) and isZeroU(rY):
    emitFixed3(base, 0'i64)
    return
  if axX.isExact and axY.isExact:
    let commonDen = mulU(dX, dY)
    let sumNum = addU(mulU(rX, dY), mulU(rY, dX))
    let qSub = divModU(sumNum, commonDen)
    base -= toInt64U(qSub.q)
    if isZeroU(qSub.r):
      emitFixed3(base, 0'i64)
      return
    let fracNum = subU(commonDen, qSub.r)
    dec base
    var milli = roundQuotHalfEven(mulU64(fracNum, 1000'u64), commonDen)
    if milli == 1000'i64:
      inc base
      milli = 0'i64
    emitFixed3(base, milli)
    return
  let subFemto = (if isZeroU(rX): 0'i64 else: toFemtoRounded(rX, dX)) +
                 (if isZeroU(rY): 0'i64 else: toFemtoRounded(rY, dY))
  let borrow = (subFemto + FemtoScale - 1'i64) div FemtoScale
  var finalBase = base - borrow
  let finalFemto = borrow * FemtoScale - subFemto
  var milli = finalFemto div FemtoToMilli
  let rem = finalFemto mod FemtoToMilli
  if rem > HalfFemtoToMilli or (rem == HalfFemtoToMilli and (milli and 1'i64) != 0'i64):
    inc milli
  if milli == 1000'i64:
    inc finalBase
    milli = 0'i64
  emitFixed3(finalBase, milli)

proc main() =
  let testCases = readInt()
  for tc in 0 ..< testCases:
    let n = readInt()
    for idx in 0 ..< CoordCount:
      cntX1[idx] = 0
      cntX2[idx] = 0
      cntX3[idx] = 0
      cntY1[idx] = 0
      cntY2[idx] = 0
      cntY3[idx] = 0
    var zeroCount = 0'i64
    for i in 0 ..< n:
      let x = readInt() + CoordOffset
      let y = readInt() + CoordOffset
      let p = readInt()
      if p == 0:
        inc zeroCount
      elif p == 1:
        inc cntX1[x]
        inc cntY1[y]
      elif p == 2:
        inc cntX2[x]
        inc cntY2[y]
      else:
        inc cntX3[x]
        inc cntY3[y]
    let axX = minimizeAxis(cntX1, cntX2, cntX3)
    let axY = minimizeAxis(cntY1, cntY2, cntY3)
    emitCombined(zeroCount, axX, axY)
  flushOut()

main()
