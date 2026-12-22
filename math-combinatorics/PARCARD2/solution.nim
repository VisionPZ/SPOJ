{.push checks: off.}
{.passC: "-O3".}

import math

const
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  AsciiZero = 48
  AsciiNine = 57
  KaraCutoff = 40
  GuardLimbs = 6
  LimbBits = 32
  LimbBaseFloat = 4294967296.0
  InvLimbBaseFloat = 1.0 / 4294967296.0
  PiFloat = 3.1415926535897932384626433832795
  Ln2Float = 0.69314718055994530941723212145818
  Sqrt3Float = 1.73205080756887729352744634150587
  RadC1 = 44.0 * PiFloat * PiFloat / (225.0 * Sqrt3Float)
  RadC2 = PiFloat * 1.4142135623730950488016887242097 / 75.0
  RadC3 = PiFloat * 0.81649658092772603273242802490196

type
  BigUint = seq[uint32]
  BigFloat = object
    sign: int
    exp: int
    limbs: BigUint
  AngleTerm = object
    isSin: bool
    num: int64
    den: int64
  AkDesc = object
    coeff: int64
    hasSqrt3: bool
    angleCount: int
    angles: array[8, AngleTerm]
  PrimeFactor = object
    prime: int
    exp: int

proc trimU(val: var BigUint) =
  var topIndex = val.len - 1
  while topIndex >= 0 and val[topIndex] == 0'u32:
    dec topIndex
  val.setLen(topIndex + 1)

proc fromUintU(num: uint64): BigUint =
  result = @[]
  if num == 0'u64:
    return
  result.add(uint32(num and 0xFFFFFFFF'u64))
  let highPart = uint32(num shr 32)
  if highPart != 0'u32:
    result.add(highPart)

proc cmpU(left: BigUint; right: BigUint): int =
  if left.len != right.len:
    return (if left.len < right.len: -1 else: 1)
  var idx = left.len - 1
  while idx >= 0:
    if left[idx] != right[idx]:
      return (if left[idx] < right[idx]: -1 else: 1)
    dec idx
  return 0

proc addU(left: BigUint; right: BigUint): BigUint =
  let leftLen = left.len
  let rightLen = right.len
  let maxLen = (if leftLen > rightLen: leftLen else: rightLen)
  result = newSeq[uint32](maxLen + 1)
  var carry = 0'u64
  for idx in 0 ..< maxLen:
    var sumVal = carry
    if idx < leftLen:
      sumVal += uint64(left[idx])
    if idx < rightLen:
      sumVal += uint64(right[idx])
    result[idx] = uint32(sumVal and 0xFFFFFFFF'u64)
    carry = sumVal shr 32
  result[maxLen] = uint32(carry)
  trimU(result)

proc subU(left: BigUint; right: BigUint): BigUint =
  let leftLen = left.len
  let rightLen = right.len
  result = newSeq[uint32](leftLen)
  var borrow = 0'u64
  for idx in 0 ..< leftLen:
    let subVal = (if idx < rightLen: uint64(right[idx]) else: 0'u64) + borrow
    let curVal = uint64(left[idx])
    if curVal >= subVal:
      result[idx] = uint32(curVal - subVal)
      borrow = 0'u64
    else:
      result[idx] = uint32(curVal + (1'u64 shl 32) - subVal)
      borrow = 1'u64
  trimU(result)

proc mulSmallU(val: BigUint; factor: uint32): BigUint =
  if val.len == 0 or factor == 0'u32:
    return @[]
  if factor == 1'u32:
    return val
  let valLen = val.len
  let fac64 = uint64(factor)
  result = newSeq[uint32](valLen + 1)
  var carry = 0'u64
  for idx in 0 ..< valLen:
    let prod = uint64(val[idx]) * fac64 + carry
    result[idx] = uint32(prod and 0xFFFFFFFF'u64)
    carry = prod shr 32
  result[valLen] = uint32(carry)
  trimU(result)

proc divSmallU(val: BigUint; divisor: uint32; rem: var uint32): BigUint =
  let valLen = val.len
  result = newSeq[uint32](valLen)
  let div64 = uint64(divisor)
  var carry = 0'u64
  var idx = valLen - 1
  while idx >= 0:
    let curVal = (carry shl 32) or uint64(val[idx])
    result[idx] = uint32(curVal div div64)
    carry = curVal mod div64
    dec idx
  rem = uint32(carry)
  trimU(result)

proc mulSchoolSlice(left: BigUint; leftStart: int; leftLen: int;
                    right: BigUint; rightStart: int; rightLen: int): BigUint =
  if leftLen <= 0 or rightLen <= 0:
    return @[]
  result = newSeq[uint32](leftLen + rightLen)
  for idx in 0 ..< leftLen:
    let leftWord = uint64(left[leftStart + idx])
    if leftWord == 0'u64:
      continue
    var carry = 0'u64
    for pos in 0 ..< rightLen:
      let prod = leftWord * uint64(right[rightStart + pos]) + uint64(result[idx + pos]) + carry
      result[idx + pos] = uint32(prod and 0xFFFFFFFF'u64)
      carry = prod shr 32
    var carryPos = idx + rightLen
    while carry != 0'u64:
      let sumVal = uint64(result[carryPos]) + carry
      result[carryPos] = uint32(sumVal and 0xFFFFFFFF'u64)
      carry = sumVal shr 32
      inc carryPos
  trimU(result)

proc sliceU(val: BigUint; startIdx: int; length: int): BigUint =
  let avail = val.len - startIdx
  if avail <= 0 or length <= 0:
    return @[]
  let take = (if avail < length: avail else: length)
  result = newSeq[uint32](take)
  for idx in 0 ..< take:
    result[idx] = val[startIdx + idx]
  trimU(result)

proc addShiftedU(dest: var BigUint; src: BigUint; wordShift: int) =
  if src.len == 0:
    return
  let need = wordShift + src.len
  if dest.len < need + 1:
    dest.setLen(need + 1)
  var carry = 0'u64
  for idx in 0 ..< src.len:
    let sumVal = uint64(dest[wordShift + idx]) + uint64(src[idx]) + carry
    dest[wordShift + idx] = uint32(sumVal and 0xFFFFFFFF'u64)
    carry = sumVal shr 32
  var carryPos = wordShift + src.len
  while carry != 0'u64:
    if carryPos >= dest.len:
      dest.add(0'u32)
    let sumVal = uint64(dest[carryPos]) + carry
    dest[carryPos] = uint32(sumVal and 0xFFFFFFFF'u64)
    carry = sumVal shr 32
    inc carryPos

proc mulKaraU(left: BigUint; right: BigUint): BigUint =
  let leftLen = left.len
  let rightLen = right.len
  if leftLen == 0 or rightLen == 0:
    return @[]
  if leftLen < KaraCutoff or rightLen < KaraCutoff:
    return mulSchoolSlice(left, 0, leftLen, right, 0, rightLen)
  let maxLen = (if leftLen > rightLen: leftLen else: rightLen)
  let splitLen = (maxLen + 1) shr 1
  let leftLow = sliceU(left, 0, splitLen)
  let leftHigh = sliceU(left, splitLen, leftLen - splitLen)
  let rightLow = sliceU(right, 0, splitLen)
  let rightHigh = sliceU(right, splitLen, rightLen - splitLen)
  if leftHigh.len == 0:
    var outVal = mulKaraU(leftLow, rightLow)
    let highPart = mulKaraU(leftLow, rightHigh)
    addShiftedU(outVal, highPart, splitLen)
    trimU(outVal)
    return outVal
  if rightHigh.len == 0:
    var outVal = mulKaraU(leftLow, rightLow)
    let highPart = mulKaraU(leftHigh, rightLow)
    addShiftedU(outVal, highPart, splitLen)
    trimU(outVal)
    return outVal
  let prodLow = mulKaraU(leftLow, rightLow)
  let prodHigh = mulKaraU(leftHigh, rightHigh)
  let leftSum = addU(leftLow, leftHigh)
  let rightSum = addU(rightLow, rightHigh)
  let prodMidSum = mulKaraU(leftSum, rightSum)
  let prodMidSub = subU(prodMidSum, prodLow)
  let prodMid = subU(prodMidSub, prodHigh)
  var outVal = newSeq[uint32](leftLen + rightLen + 2)
  addShiftedU(outVal, prodLow, 0)
  addShiftedU(outVal, prodMid, splitLen)
  addShiftedU(outVal, prodHigh, splitLen shl 1)
  trimU(outVal)
  return outVal

proc shiftLeftWordsU(val: BigUint; words: int): BigUint =
  if val.len == 0 or words <= 0:
    return val
  result = newSeq[uint32](val.len + words)
  for idx in 0 ..< val.len:
    result[idx + words] = val[idx]

proc shiftLeftBitsU(val: BigUint; shift: int): BigUint =
  if val.len == 0 or shift == 0:
    return val
  let words = shift shr 5
  let bits = shift and 31
  if bits == 0:
    return shiftLeftWordsU(val, words)
  let invBits = 32 - bits
  result = newSeq[uint32](val.len + words + 1)
  var carry = 0'u32
  for idx in 0 ..< val.len:
    let wordVal = val[idx]
    result[idx + words] = (wordVal shl bits) or carry
    carry = wordVal shr invBits
  result[val.len + words] = carry
  trimU(result)

proc bfDiv(left: BigFloat; right: BigFloat; precLimbs: int): BigFloat

proc divModU(dividend: BigUint; divisor: BigUint; remOut: var BigUint): BigUint =
  let cmpRes = cmpU(dividend, divisor)
  if cmpRes < 0:
    remOut = dividend
    return @[]
  if cmpRes == 0:
    remOut = @[]
    return @[1'u32]
  if divisor.len == 1:
    var smallRem = 0'u32
    let quot = divSmallU(dividend, divisor[0], smallRem)
    if smallRem != 0'u32:
      remOut = @[smallRem]
    else:
      remOut = @[]
    return quot
  let prec = dividend.len - divisor.len + 4
  let dFloat = BigFloat(sign: 1, exp: 0, limbs: dividend)
  let vFloat = BigFloat(sign: 1, exp: 0, limbs: divisor)
  let qFloat = bfDiv(dFloat, vFloat, prec)
  var quot: BigUint
  if qFloat.sign <= 0:
    quot = @[]
  elif qFloat.exp >= 0:
    quot = shiftLeftWordsU(qFloat.limbs, qFloat.exp)
  else:
    let drop = -qFloat.exp
    if drop >= qFloat.limbs.len:
      quot = @[]
    else:
      quot = sliceU(qFloat.limbs, drop, qFloat.limbs.len - drop)
  var prodCheck = mulKaraU(quot, divisor)
  while cmpU(prodCheck, dividend) > 0:
    quot = subU(quot, @[1'u32])
    prodCheck = subU(prodCheck, divisor)
  var remVal = subU(dividend, prodCheck)
  while cmpU(remVal, divisor) >= 0:
    remVal = subU(remVal, divisor)
    quot = addU(quot, @[1'u32])
  remOut = remVal
  return quot

proc appendPaddedNine(buf: var string; val: uint32) =
  var digits: array[9, char]
  var rem = val
  var idx = 8
  while idx >= 0:
    digits[idx] = char(AsciiZero + int(rem mod 10'u32))
    rem = rem div 10'u32
    dec idx
  for pos in 0 .. 8:
    buf.add(digits[pos])

proc appendPlainUint(buf: var string; val: uint32) =
  if val == 0'u32:
    buf.add('0')
    return
  var digits: array[12, char]
  var rem = val
  var count = 0
  while rem > 0'u32:
    digits[count] = char(AsciiZero + int(rem mod 10'u32))
    rem = rem div 10'u32
    inc count
  var idx = count - 1
  while idx >= 0:
    buf.add(digits[idx])
    dec idx

proc toDecRec(val: BigUint; pows: seq[BigUint]; level: int; padded: bool; buf: var string) =
  if val.len == 0:
    if padded:
      let chunkDigits = 9 shl (level + 1)
      for i in 0 ..< chunkDigits:
        buf.add('0')
    else:
      buf.add('0')
    return
  if level == 0:
    var remVal = 0'u32
    let quot = divSmallU(val, 1000000000'u32, remVal)
    var remHi = 0'u32
    if quot.len > 0:
      discard divSmallU(quot, 1000000000'u32, remHi)
    if padded:
      appendPaddedNine(buf, remHi)
      appendPaddedNine(buf, remVal)
    elif remHi > 0'u32:
      appendPlainUint(buf, remHi)
      appendPaddedNine(buf, remVal)
    else:
      appendPlainUint(buf, remVal)
    return
  var useLevel = level
  while useLevel > 0 and cmpU(val, pows[useLevel]) < 0:
    dec useLevel
  if useLevel < level and not padded:
    toDecRec(val, pows, useLevel, false, buf)
    return
  if useLevel == 0:
    if padded:
      let totalDigits = 9 shl (level + 1)
      var tmp = ""
      toDecRec(val, pows, 0, false, tmp)
      for i in tmp.len ..< totalDigits:
        buf.add('0')
      buf.add(tmp)
    else:
      toDecRec(val, pows, 0, false, buf)
    return
  var remPart: BigUint
  let highPart = divModU(val, pows[level], remPart)
  if padded or highPart.len > 0:
    toDecRec(highPart, pows, level - 1, padded, buf)
    toDecRec(remPart, pows, level - 1, true, buf)
  else:
    toDecRec(remPart, pows, level - 1, false, buf)

proc toDecString(val: BigUint): string =
  if val.len == 0:
    return "0"
  if val.len <= 80:
    var chunks: seq[uint32] = @[]
    var cur = val
    while cur.len > 0:
      var remVal = 0'u32
      cur = divSmallU(cur, 1000000000'u32, remVal)
      chunks.add(remVal)
    result = ""
    appendPlainUint(result, chunks[chunks.len - 1])
    var idx = chunks.len - 2
    while idx >= 0:
      appendPaddedNine(result, chunks[idx])
      dec idx
    return
  var pows: seq[BigUint] = @[]
  pows.add(fromUintU(1000000000'u64))
  while cmpU(pows[pows.len - 1], val) <= 0:
    let prev = pows[pows.len - 1]
    pows.add(mulKaraU(prev, prev))
  result = ""
  toDecRec(val, pows, pows.len - 1, false, result)

proc bfZero(): BigFloat =
  BigFloat(sign: 0, exp: 0, limbs: @[])

proc bfNormalize(val: var BigFloat; precLimbs: int) =
  trimU(val.limbs)
  if val.limbs.len == 0:
    val.sign = 0
    val.exp = 0
    return
  if val.limbs.len > precLimbs:
    let drop = val.limbs.len - precLimbs
    let newLen = precLimbs
    for idx in 0 ..< newLen:
      val.limbs[idx] = val.limbs[idx + drop]
    val.limbs.setLen(newLen)
    val.exp += drop
  var lowZero = 0
  while lowZero < val.limbs.len and val.limbs[lowZero] == 0'u32:
    inc lowZero
  if lowZero > 0:
    let newLen = val.limbs.len - lowZero
    for idx in 0 ..< newLen:
      val.limbs[idx] = val.limbs[idx + lowZero]
    val.limbs.setLen(newLen)
    val.exp += lowZero

proc bfFromUint(num: uint64): BigFloat =
  if num == 0'u64:
    return bfZero()
  result.sign = 1
  result.exp = 0
  result.limbs = fromUintU(num)

proc bfFromInt(num: int64): BigFloat =
  if num == 0'i64:
    return bfZero()
  if num > 0'i64:
    return bfFromUint(uint64(num))
  result.sign = -1
  result.exp = 0
  result.limbs = fromUintU(uint64(-num))

proc bfFromFloat(val: float64): BigFloat =
  if val == 0.0:
    return bfZero()
  var signVal = 1
  var mag = val
  if mag < 0.0:
    signVal = -1
    mag = -mag
  var expVal = 0
  while mag >= LimbBaseFloat:
    mag *= InvLimbBaseFloat
    inc expVal
  while mag < 1.0:
    mag *= LimbBaseFloat
    dec expVal
  let topWord = uint64(mag)
  let frac = (mag - float64(topWord)) * LimbBaseFloat
  let midWord = uint64(frac)
  let lowWord = uint64((frac - float64(midWord)) * LimbBaseFloat)
  result.sign = signVal
  result.exp = expVal - 2
  result.limbs = @[uint32(lowWord), uint32(midWord), uint32(topWord)]
  bfNormalize(result, 4)

proc bfNeg(val: BigFloat): BigFloat =
  result = val
  result.sign = -result.sign

proc bfShiftBits(val: BigFloat; shift: int; precLimbs: int): BigFloat =
  if val.sign == 0:
    return bfZero()
  if shift >= 0:
    let words = shift shr 5
    let bits = shift and 31
    result.sign = val.sign
    result.exp = val.exp + words
    if bits == 0:
      result.limbs = val.limbs
    else:
      result.limbs = shiftLeftBitsU(val.limbs, bits)
  else:
    let negShift = -shift
    let words = negShift shr 5
    let bits = negShift and 31
    result.sign = val.sign
    result.exp = val.exp - words
    if bits == 0:
      result.limbs = val.limbs
    else:
      result.limbs = shiftLeftBitsU(val.limbs, 32 - bits)
      dec result.exp
  bfNormalize(result, precLimbs)

proc bfTopExp(val: BigFloat): int =
  val.exp + val.limbs.len - 1

proc bfToFloat(val: BigFloat): float64 =
  if val.sign == 0:
    return 0.0
  let topIdx = val.limbs.len - 1
  var mag = float64(val.limbs[topIdx])
  if topIdx >= 1:
    mag += float64(val.limbs[topIdx - 1]) * InvLimbBaseFloat
  if topIdx >= 2:
    mag += float64(val.limbs[topIdx - 2]) * (InvLimbBaseFloat * InvLimbBaseFloat)
  let wordExp = val.exp + topIdx
  if wordExp > 30:
    return (if val.sign > 0: 1e300 else: -1e300)
  if wordExp < -30:
    return 0.0
  var scale = 1.0
  if wordExp > 0:
    for i in 0 ..< wordExp:
      scale *= LimbBaseFloat
    mag *= scale
  elif wordExp < 0:
    for i in 0 ..< -wordExp:
      scale *= InvLimbBaseFloat
    mag *= scale
  return (if val.sign > 0: mag else: -mag)

proc bfTrunc(val: BigFloat; precLimbs: int): BigFloat =
  if val.sign == 0:
    return bfZero()
  result = val
  bfNormalize(result, precLimbs)

proc bfAddMag(left: BigFloat; right: BigFloat; precLimbs: int): BigFloat =
  let leftTop = bfTopExp(left)
  let rightTop = bfTopExp(right)
  let hiTop = (if leftTop > rightTop: leftTop else: rightTop)
  let minExp = hiTop - precLimbs - 1
  let leftLow = (if left.exp < minExp: minExp else: left.exp)
  let rightLow = (if right.exp < minExp: minExp else: right.exp)
  let baseExp = (if leftLow < rightLow: leftLow else: rightLow)
  let outLen = hiTop - baseExp + 2
  if outLen <= 0:
    return bfZero()
  var outLimbs = newSeq[uint32](outLen)
  var carry = 0'u64
  for idx in 0 ..< outLen:
    let wordExp = baseExp + idx
    var sumVal = carry
    let leftIdx = wordExp - left.exp
    if leftIdx >= 0 and leftIdx < left.limbs.len:
      sumVal += uint64(left.limbs[leftIdx])
    let rightIdx = wordExp - right.exp
    if rightIdx >= 0 and rightIdx < right.limbs.len:
      sumVal += uint64(right.limbs[rightIdx])
    outLimbs[idx] = uint32(sumVal and 0xFFFFFFFF'u64)
    carry = sumVal shr 32
  result.sign = 1
  result.exp = baseExp
  result.limbs = outLimbs
  bfNormalize(result, precLimbs)

proc bfCmpMag(left: BigFloat; right: BigFloat): int =
  let leftTop = bfTopExp(left)
  let rightTop = bfTopExp(right)
  if leftTop != rightTop:
    return (if leftTop < rightTop: -1 else: 1)
  var wordExp = leftTop
  let minExp = (if left.exp < right.exp: left.exp else: right.exp)
  while wordExp >= minExp:
    let leftIdx = wordExp - left.exp
    let rightIdx = wordExp - right.exp
    let lw = (if leftIdx >= 0 and leftIdx < left.limbs.len: left.limbs[leftIdx] else: 0'u32)
    let rw = (if rightIdx >= 0 and rightIdx < right.limbs.len: right.limbs[rightIdx] else: 0'u32)
    if lw != rw:
      return (if lw < rw: -1 else: 1)
    dec wordExp
  return 0

proc bfSubMag(left: BigFloat; right: BigFloat; precLimbs: int): BigFloat =
  let leftTop = bfTopExp(left)
  let rightTop = bfTopExp(right)
  let hiTop = (if leftTop > rightTop: leftTop else: rightTop)
  let minExp = (if left.exp < right.exp: left.exp else: right.exp)
  let maxDrop = hiTop - precLimbs - 3
  let baseExp = (if minExp > maxDrop: minExp else: maxDrop)
  let outLen = hiTop - baseExp + 1
  var outLimbs = newSeq[uint32](outLen)
  var borrow = 0'u64
  if baseExp > right.exp:
    let checkExp = baseExp - 1
    let rightIdx = checkExp - right.exp
    if rightIdx >= 0 and rightIdx < right.limbs.len and right.limbs[rightIdx] > 0'u32:
      let leftIdx = checkExp - left.exp
      let lw = (if leftIdx >= 0 and leftIdx < left.limbs.len: left.limbs[leftIdx] else: 0'u32)
      if lw < right.limbs[rightIdx]:
        borrow = 1'u64
  for idx in 0 ..< outLen:
    let wordExp = baseExp + idx
    let leftIdx = wordExp - left.exp
    let rightIdx = wordExp - right.exp
    let lw = (if leftIdx >= 0 and leftIdx < left.limbs.len: uint64(left.limbs[leftIdx]) else: 0'u64)
    let rw = (if rightIdx >= 0 and rightIdx < right.limbs.len: uint64(right.limbs[rightIdx]) else: 0'u64) + borrow
    if lw >= rw:
      outLimbs[idx] = uint32(lw - rw)
      borrow = 0'u64
    else:
      outLimbs[idx] = uint32(lw + (1'u64 shl 32) - rw)
      borrow = 1'u64
  result.sign = 1
  result.exp = baseExp
  result.limbs = outLimbs
  bfNormalize(result, precLimbs)

proc bfAdd(left: BigFloat; right: BigFloat; precLimbs: int): BigFloat =
  if left.sign == 0:
    return bfTrunc(right, precLimbs)
  if right.sign == 0:
    return bfTrunc(left, precLimbs)
  if left.sign == right.sign:
    result = bfAddMag(left, right, precLimbs)
    result.sign = left.sign
    return
  let cmpRes = bfCmpMag(left, right)
  if cmpRes == 0:
    return bfZero()
  if cmpRes > 0:
    result = bfSubMag(left, right, precLimbs)
    result.sign = left.sign
  else:
    result = bfSubMag(right, left, precLimbs)
    result.sign = right.sign

proc bfSub(left: BigFloat; right: BigFloat; precLimbs: int): BigFloat =
  if right.sign == 0:
    return bfTrunc(left, precLimbs)
  bfAdd(left, bfNeg(right), precLimbs)

proc bfMul(left: BigFloat; right: BigFloat; precLimbs: int): BigFloat =
  if left.sign == 0 or right.sign == 0:
    return bfZero()
  let take = precLimbs + 1
  var leftLimbs = left.limbs
  var leftExp = left.exp
  if leftLimbs.len > take:
    let drop = leftLimbs.len - take
    leftLimbs = sliceU(leftLimbs, drop, take)
    leftExp += drop
  var rightLimbs = right.limbs
  var rightExp = right.exp
  if rightLimbs.len > take:
    let drop = rightLimbs.len - take
    rightLimbs = sliceU(rightLimbs, drop, take)
    rightExp += drop
  result.sign = left.sign * right.sign
  result.exp = leftExp + rightExp
  result.limbs = mulKaraU(leftLimbs, rightLimbs)
  bfNormalize(result, precLimbs)

proc bfMulSmall(val: BigFloat; factor: uint32; precLimbs: int): BigFloat =
  if val.sign == 0 or factor == 0'u32:
    return bfZero()
  result.sign = val.sign
  result.exp = val.exp
  result.limbs = mulSmallU(val.limbs, factor)
  bfNormalize(result, precLimbs)

proc bfDivSmall(val: BigFloat; divisor: uint32; precLimbs: int): BigFloat =
  if val.sign == 0:
    return bfZero()
  let take = precLimbs + 2
  var pad = 0
  if val.limbs.len < take:
    pad = take - val.limbs.len
  var padded: BigUint
  if pad > 0:
    padded = shiftLeftWordsU(val.limbs, pad)
  else:
    padded = val.limbs
  var remVal = 0'u32
  result.sign = val.sign
  result.exp = val.exp - pad
  result.limbs = divSmallU(padded, divisor, remVal)
  bfNormalize(result, precLimbs)

proc bfInv(val: BigFloat; precLimbs: int): BigFloat =
  let topExp = bfTopExp(val)
  var norm = val
  norm.sign = 1
  norm.exp = val.exp - topExp
  let seedFloat = 1.0 / bfToFloat(norm)
  var cur = bfFromFloat(seedFloat)
  let twoVal = bfFromUint(2'u64)
  let targetPrec = precLimbs + 2
  var curPrec = 1
  while curPrec < targetPrec:
    var nextPrec = curPrec shl 1
    if nextPrec > targetPrec:
      nextPrec = targetPrec
    let work = nextPrec + 2
    let prod = bfMul(norm, cur, work)
    let diff = bfSub(twoVal, prod, work)
    cur = bfMul(cur, diff, work)
    curPrec = nextPrec
  cur.sign = val.sign
  cur.exp -= topExp
  bfNormalize(cur, precLimbs)
  return cur

proc bfDiv(left: BigFloat; right: BigFloat; precLimbs: int): BigFloat =
  if left.sign == 0:
    return bfZero()
  let invRight = bfInv(right, precLimbs + 2)
  bfMul(left, invRight, precLimbs)

proc bfInvSqrt(val: BigFloat; precLimbs: int): BigFloat =
  let topExp = bfTopExp(val)
  let evenShift = (if (topExp and 1) != 0: topExp - 1 else: topExp)
  var norm = val
  norm.sign = 1
  norm.exp = val.exp - evenShift
  let seedFloat = 1.0 / sqrt(bfToFloat(norm))
  var cur = bfFromFloat(seedFloat)
  let threeVal = bfFromUint(3'u64)
  let targetPrec = precLimbs + 2
  var curPrec = 1
  while curPrec < targetPrec:
    var nextPrec = curPrec shl 1
    if nextPrec > targetPrec:
      nextPrec = targetPrec
    let work = nextPrec + 2
    let curSq = bfMul(cur, cur, work)
    let prod = bfMul(norm, curSq, work)
    let diff = bfSub(threeVal, prod, work)
    let nextVal = bfMul(cur, diff, work)
    cur = bfShiftBits(nextVal, -1, work)
    curPrec = nextPrec
  cur.sign = 1
  cur.exp -= (evenShift shr 1)
  bfNormalize(cur, precLimbs)
  return cur

proc bfSqrt(val: BigFloat; precLimbs: int): BigFloat =
  if val.sign == 0:
    return bfZero()
  let invSq = bfInvSqrt(val, precLimbs + 2)
  bfMul(val, invSq, precLimbs)

proc bfToRoundedBigUint(val: BigFloat): BigUint =
  let half = bfShiftBits(bfFromUint(1'u64), -1, 4)
  let shifted = bfAdd(val, half, val.limbs.len + 4)
  if shifted.sign <= 0:
    return @[]
  if shifted.exp >= 0:
    return shiftLeftWordsU(shifted.limbs, shifted.exp)
  let drop = -shifted.exp
  if drop >= shifted.limbs.len:
    return @[]
  return sliceU(shifted.limbs, drop, shifted.limbs.len - drop)

proc chudSplit(left: int; right: int;
               outP: var BigUint; outQ: var BigUint; outT: var BigUint; outTSign: var int) =
  if right - left == 1:
    if left == 0:
      outP = @[1'u32]
      outQ = @[1'u32]
    else:
      let k64 = uint64(left)
      let f1 = 6'u64 * k64 - 5'u64
      let f2 = 2'u64 * k64 - 1'u64
      let f3 = 6'u64 * k64 - 1'u64
      var pVal = mulSmallU(fromUintU(f1), uint32(f2))
      pVal = mulSmallU(pVal, uint32(f3))
      outP = pVal
      let k3 = k64 * k64 * k64
      outQ = mulKaraU(fromUintU(k3), fromUintU(10939058860032000'u64))
    let linear = 13591409'u64 + 545140134'u64 * uint64(left)
    outT = mulKaraU(outP, fromUintU(linear))
    outTSign = (if (left and 1) != 0: -1 else: 1)
    return
  let mid = (left + right) shr 1
  var pLeft, qLeft, tLeft: BigUint
  var sLeft: int
  chudSplit(left, mid, pLeft, qLeft, tLeft, sLeft)
  var pRight, qRight, tRight: BigUint
  var sRight: int
  chudSplit(mid, right, pRight, qRight, tRight, sRight)
  outP = mulKaraU(pLeft, pRight)
  outQ = mulKaraU(qLeft, qRight)
  let termLeft = mulKaraU(tLeft, qRight)
  let termRight = mulKaraU(pLeft, tRight)
  if sLeft == sRight:
    outT = addU(termLeft, termRight)
    outTSign = sLeft
  else:
    let cmpRes = cmpU(termLeft, termRight)
    if cmpRes == 0:
      outT = @[]
      outTSign = 1
    elif cmpRes > 0:
      outT = subU(termLeft, termRight)
      outTSign = sLeft
    else:
      outT = subU(termRight, termLeft)
      outTSign = sRight

proc computePi(precLimbs: int): BigFloat =
  let work = precLimbs + 4
  let bits = work * LimbBits
  let terms = (bits div 47) + 4
  var pAll, qAll, tAll: BigUint
  var tSign: int
  chudSplit(0, terms, pAll, qAll, tAll, tSign)
  let qFloat = BigFloat(sign: 1, exp: 0, limbs: qAll)
  let tFloat = BigFloat(sign: tSign, exp: 0, limbs: tAll)
  let sq10005 = bfSqrt(bfFromUint(10005'u64), work)
  var num = bfMul(qFloat, sq10005, work)
  num = bfMulSmall(num, 426880'u32, work)
  return bfDiv(num, tFloat, precLimbs)

proc atanhRecipSimple(qVal: uint32; precLimbs: int): BigFloat =
  let work = precLimbs + 4
  let qSq = uint64(qVal) * uint64(qVal)
  let bitsPerTerm = 2.0 * ln(float64(qVal)) / Ln2Float
  let maxTerms = int(ceil(float64(work * LimbBits) / bitsPerTerm)) + 4
  var total = bfZero()
  var term = bfInv(bfFromUint(uint64(qVal)), work)
  let qSqSmall = uint32(qSq)
  for idx in 0 ..< maxTerms:
    let added = bfDivSmall(term, uint32(2 * idx + 1), work)
    total = bfAdd(total, added, work)
    term = bfDivSmall(term, qSqSmall, work)
    if term.sign == 0:
      break
  return bfTrunc(total, precLimbs)

proc computeLn2(precLimbs: int): BigFloat =
  let work = precLimbs + 4
  let t1 = bfMulSmall(atanhRecipSimple(31'u32, work), 14'u32, work)
  let t2 = bfMulSmall(atanhRecipSimple(161'u32, work), 6'u32, work)
  let t3 = bfMulSmall(atanhRecipSimple(49'u32, work), 10'u32, work)
  var sumVal = bfAdd(t1, t2, work)
  sumVal = bfAdd(sumVal, t3, work)
  return bfTrunc(sumVal, precLimbs)

proc bfExp(val: BigFloat; ln2: BigFloat; precLimbs: int): BigFloat =
  if val.sign == 0:
    return bfFromUint(1'u64)
  let work = precLimbs + 4
  let approx = bfToFloat(val)
  let qInt = int64(floor(approx / Ln2Float + 0.5))
  var remVal = val
  if qInt != 0'i64:
    let qLn2 = bfMul(ln2, bfFromInt(qInt), work)
    remVal = bfSub(val, qLn2, work)
  let targetBits = work * LimbBits
  var halveCount = 6
  if targetBits > 1000:
    halveCount = 9
  if targetBits > 4000:
    halveCount = 11
  if targetBits > 16000:
    halveCount = 12
  let smallY = bfShiftBits(remVal, -halveCount, work)
  let logAbsY = float64(halveCount) + 1.5
  var termCount = 4
  var estBits = 0.0
  while estBits < float64(targetBits + 64):
    inc termCount
    estBits += logAbsY + ln(float64(termCount)) / Ln2Float
  var babyStep = int(sqrt(float64(termCount)))
  if babyStep < 4:
    babyStep = 4
  let blockCount = (termCount + babyStep - 1) div babyStep
  var yPows = newSeq[BigFloat](babyStep + 1)
  yPows[0] = bfFromUint(1'u64)
  yPows[1] = smallY
  for idx in 2 .. babyStep:
    yPows[idx] = bfMul(yPows[idx - 1], smallY, work)
  let yStep = yPows[babyStep]
  var total = bfZero()
  var blockIdx = blockCount - 1
  while blockIdx >= 0:
    let baseIdx = blockIdx * babyStep
    var acc = yPows[0]
    for r in 1 ..< babyStep:
      acc = bfMulSmall(acc, uint32(baseIdx + r), work)
      acc = bfAdd(acc, yPows[r], work)
    if total.sign != 0:
      var tail = bfMul(total, yStep, work)
      tail = bfDivSmall(tail, uint32(baseIdx + babyStep), work)
      acc = bfAdd(acc, tail, work)
    var dIdx = babyStep - 1
    while dIdx >= 1:
      acc = bfDivSmall(acc, uint32(baseIdx + dIdx), work)
      dec dIdx
    total = acc
    dec blockIdx
  for i in 0 ..< halveCount:
    total = bfMul(total, total, work)
  total = bfShiftBits(total, int(qInt), precLimbs)
  return total

proc bfCosSinReduced(theta: BigFloat; precLimbs: int; outCos: var BigFloat; outSin: var BigFloat) =
  if theta.sign == 0:
    outCos = bfFromUint(1'u64)
    outSin = bfZero()
    return
  let work = precLimbs + 4
  let targetBits = work * LimbBits
  var halveCount = 6
  if targetBits > 1000:
    halveCount = 8
  if targetBits > 4000:
    halveCount = 10
  let smallY = bfShiftBits(theta, -halveCount, work)
  let negYSq = bfNeg(bfMul(smallY, smallY, work))
  let logAbsZ = 2.0 * (float64(halveCount) + 0.5)
  var termCount = 3
  var estBits = 0.0
  while estBits < float64(targetBits + 64):
    inc termCount
    let idxF = float64(termCount)
    estBits += logAbsZ + (ln(2.0 * idxF) + ln(2.0 * idxF - 1.0)) / Ln2Float
  var babyStep = int(sqrt(float64(termCount)))
  if babyStep < 3:
    babyStep = 3
  let blockCount = (termCount + babyStep - 1) div babyStep
  var zPows = newSeq[BigFloat](babyStep + 1)
  zPows[0] = bfFromUint(1'u64)
  zPows[1] = negYSq
  for idx in 2 .. babyStep:
    zPows[idx] = bfMul(zPows[idx - 1], negYSq, work)
  let zStep = zPows[babyStep]
  var cosTotal = bfZero()
  var sinTotal = bfZero()
  var blockIdx = blockCount - 1
  while blockIdx >= 0:
    let baseIdx = 2 * blockIdx * babyStep
    var cosAcc = zPows[0]
    var sinAcc = zPows[0]
    for r in 1 ..< babyStep:
      let f1 = uint32(baseIdx + 2 * r - 1)
      let f2 = uint32(baseIdx + 2 * r)
      let f3 = uint32(baseIdx + 2 * r + 1)
      cosAcc = bfMulSmall(cosAcc, f1, work)
      cosAcc = bfMulSmall(cosAcc, f2, work)
      cosAcc = bfAdd(cosAcc, zPows[r], work)
      sinAcc = bfMulSmall(sinAcc, f2, work)
      sinAcc = bfMulSmall(sinAcc, f3, work)
      sinAcc = bfAdd(sinAcc, zPows[r], work)
    let end1 = uint32(baseIdx + 2 * babyStep - 1)
    let end2 = uint32(baseIdx + 2 * babyStep)
    let end3 = uint32(baseIdx + 2 * babyStep + 1)
    if cosTotal.sign != 0:
      var cosTail = bfMul(cosTotal, zStep, work)
      cosTail = bfDivSmall(cosTail, end1, work)
      cosTail = bfDivSmall(cosTail, end2, work)
      cosAcc = bfAdd(cosAcc, cosTail, work)
    if sinTotal.sign != 0:
      var sinTail = bfMul(sinTotal, zStep, work)
      sinTail = bfDivSmall(sinTail, end2, work)
      sinTail = bfDivSmall(sinTail, end3, work)
      sinAcc = bfAdd(sinAcc, sinTail, work)
    var dIdx = babyStep - 1
    while dIdx >= 1:
      let df1 = uint32(baseIdx + 2 * dIdx - 1)
      let df2 = uint32(baseIdx + 2 * dIdx)
      let df3 = uint32(baseIdx + 2 * dIdx + 1)
      cosAcc = bfDivSmall(cosAcc, df2, work)
      cosAcc = bfDivSmall(cosAcc, df1, work)
      sinAcc = bfDivSmall(sinAcc, df3, work)
      sinAcc = bfDivSmall(sinAcc, df2, work)
      dec dIdx
    cosTotal = cosAcc
    sinTotal = sinAcc
    dec blockIdx
  var curCos = cosTotal
  var curSin = bfMul(sinTotal, smallY, work)
  let oneVal = bfFromUint(1'u64)
  for i in 0 ..< halveCount:
    let nextSin = bfShiftBits(bfMul(curSin, curCos, work), 1, work)
    let sinSq = bfMul(curSin, curSin, work)
    let nextCos = bfSub(oneVal, bfShiftBits(sinSq, 1, work), work)
    curSin = nextSin
    curCos = nextCos
  outCos = bfTrunc(curCos, precLimbs)
  outSin = bfTrunc(curSin, precLimbs)

proc gcdInt(left: int64; right: int64): int64 =
  var x = left
  var y = right
  while y != 0'i64:
    let rem = x mod y
    x = y
    y = rem
  return x

proc modInvInt(val: int64; modVal: int64): int64 =
  var oldR = modVal
  var curR = val mod modVal
  if curR < 0'i64:
    curR += modVal
  var oldT = 0'i64
  var curT = 1'i64
  while curR != 0'i64:
    let quot = oldR div curR
    let nextR = oldR - quot * curR
    oldR = curR
    curR = nextR
    let nextT = oldT - quot * curT
    oldT = curT
    curT = nextT
  if oldT < 0'i64:
    oldT += modVal
  return oldT

proc modPowInt(baseVal: int64; expVal: int64; modVal: int64): int64 =
  var res = 1'i64 mod modVal
  var cur = baseVal mod modVal
  if cur < 0'i64:
    cur += modVal
  var remExp = expVal
  while remExp > 0'i64:
    if (remExp and 1'i64) != 0'i64:
      res = (res * cur) mod modVal
    cur = (cur * cur) mod modVal
    remExp = remExp shr 1
  return res

proc isQuadRes(val: int64; prime: int64): bool =
  modPowInt(val, (prime - 1'i64) shr 1, prime) == 1'i64

proc tonelliShanks(val: int64; prime: int64): int64 =
  let norm = val mod prime
  if norm == 0'i64:
    return 0'i64
  if (prime and 3'i64) == 3'i64:
    return modPowInt(norm, (prime + 1'i64) shr 2, prime)
  var oddPart = prime - 1'i64
  var twoExp = 0
  while (oddPart and 1'i64) == 0'i64:
    oddPart = oddPart shr 1
    inc twoExp
  var nonRes = 2'i64
  while isQuadRes(nonRes, prime):
    inc nonRes
  var order = twoExp
  var gen = modPowInt(nonRes, oddPart, prime)
  var check = modPowInt(norm, oddPart, prime)
  var root = modPowInt(norm, (oddPart + 1'i64) shr 1, prime)
  while check != 1'i64:
    var idx = 1
    var sq = (check * check) mod prime
    while sq != 1'i64:
      sq = (sq * sq) mod prime
      inc idx
    let factor = modPowInt(gen, 1'i64 shl (order - idx - 1), prime)
    order = idx
    gen = (factor * factor) mod prime
    check = (check * gen) mod prime
    root = (root * factor) mod prime
  return root

proc sqrtModPrimePower(val: int64; prime: int64; expVal: int): int64 =
  if prime == 2'i64:
    var root = 1'i64
    var curMod = 8'i64
    let target = 1'i64 shl expVal
    while curMod < target:
      let nextMod = curMod shl 1
      if ((root * root - val) and (nextMod - 1'i64)) != 0'i64:
        root += curMod shr 1
      curMod = nextMod
    return root mod target
  if prime == 3'i64:
    var root = 1'i64
    var curMod = 3'i64
    var target = 1'i64
    for i in 0 ..< expVal:
      target *= 3'i64
    while curMod < target:
      let diff = (val - root * root) div curMod
      let inv2 = (2'i64 * root) mod 3'i64
      var step = (diff * inv2) mod 3'i64
      if step < 0'i64:
        step += 3'i64
      let nextMod = curMod * 3'i64
      root = (root + step * curMod) mod nextMod
      curMod = nextMod
    return root
  var root = tonelliShanks(val, prime)
  var curMod = prime
  var target = 1'i64
  for i in 0 ..< expVal:
    target *= prime
  while curMod < target:
    var nextMod = curMod * curMod
    if nextMod > target:
      nextMod = target
    let inv2x = modInvInt(2'i64 * root, nextMod)
    var step = ((val - root * root) mod nextMod) * inv2x
    root = (root + step) mod nextMod
    if root < 0'i64:
      root += nextMod
    curMod = nextMod
  return root

proc evalTrigFloat(term: AngleTerm): float64 =
  let angle = PiFloat * float64(term.num) / float64(term.den)
  if term.isSin:
    return sin(angle)
  return cos(angle)

proc evalTrigBf(term: AngleTerm; piVal: BigFloat; precLimbs: int): BigFloat =
  var num = term.num mod (2'i64 * term.den)
  if num < 0'i64:
    num += 2'i64 * term.den
  let den = term.den
  let quad = (2'i64 * num) div den
  var remNum = (2'i64 * num) mod den
  var swapFlag = false
  if 2'i64 * remNum > den:
    remNum = den - remNum
    swapFlag = true
  var outSign = 1
  var useSin = term.isSin
  if quad == 0'i64:
    if swapFlag:
      useSin = not useSin
  elif quad == 1'i64:
    if term.isSin:
      useSin = swapFlag
    else:
      outSign = -1
      useSin = not swapFlag
  elif quad == 2'i64:
    outSign = -1
    if swapFlag:
      useSin = not useSin
  else:
    if term.isSin:
      outSign = -1
      useSin = swapFlag
    else:
      useSin = not swapFlag
  let work = precLimbs + 2
  var cosVal, sinVal: BigFloat
  if remNum == 0'i64:
    cosVal = bfFromUint(1'u64)
    sinVal = bfZero()
  else:
    var theta = bfMul(piVal, bfFromUint(uint64(remNum)), work)
    theta = bfDiv(theta, bfFromUint(uint64(2'i64 * den)), work)
    bfCosSinReduced(theta, work, cosVal, sinVal)
  var chosen = (if useSin: sinVal else: cosVal)
  if chosen.sign != 0:
    chosen.sign = outSign
  return bfTrunc(chosen, precLimbs)

proc buildAkDescClean(nVal: int64; kVal: int; desc: var AkDesc) =
  desc.coeff = 1'i64
  desc.hasSqrt3 = false
  desc.angleCount = 0
  if kVal == 1:
    return
  var factors: array[8, PrimeFactor]
  var factorCount = 0
  var remK = kVal
  var divCand = 2
  while divCand * divCand <= remK:
    if remK mod divCand == 0:
      var expVal = 0
      while remK mod divCand == 0:
        remK = remK div divCand
        inc expVal
      factors[factorCount] = PrimeFactor(prime: divCand, exp: expVal)
      inc factorCount
    inc divCand
  if remK > 1:
    factors[factorCount] = PrimeFactor(prime: remK, exp: 1)
    inc factorCount
  var curN = nVal mod int64(kVal)
  var curK = kVal
  for idx in 0 ..< factorCount:
    let p = factors[idx].prime
    let e = factors[idx].exp
    var k2 = 1
    for i in 0 ..< e:
      k2 *= p
    let k1 = curK div k2
    var n2: int64
    if k1 == 1:
      n2 = curN
    else:
      let k164 = int64(k1)
      let k264 = int64(k2)
      var n1: int64
      if p != 2 or e >= 3:
        let d1 = gcdInt(k164, 24'i64)
        let d2 = gcdInt(k264, 24'i64)
        let ee = 24'i64 div (d1 * d2)
        let inv1 = modInvInt((ee * k264 * k264 * d2) mod k164, k164)
        let inv2 = modInvInt((ee * k164 * k164 * d1) mod k264, k264)
        n1 = (((d2 * ee * curN + (k264 * k264 - 1'i64) div d1) mod k164) * inv1) mod k164
        n2 = (((d1 * ee * curN + (k164 * k164 - 1'i64) div d2) mod k264) * inv2) mod k264
      elif e == 2:
        desc.coeff = -desc.coeff
        let inv1 = modInvInt(128'i64 mod k164, k164)
        n1 = (((8'i64 * curN + 5'i64) mod k164) * inv1) mod k164
        let k1SqMod = (k164 * k164) mod 4'i64
        let k1SqMinus1Div8 = (k164 * k164 - 1'i64) div 8'i64
        n2 = ((curN - 2'i64 - k1SqMinus1Div8) * k1SqMod) mod 4'i64
        if n2 < 0'i64:
          n2 += 4'i64
      else:
        let inv1 = modInvInt(32'i64 mod k164, k164)
        n1 = (((8'i64 * curN + 1'i64) mod k164) * inv1) mod k164
        let k1SqMinus1Div8 = (k164 * k164 - 1'i64) div 8'i64
        n2 = (curN - k1SqMinus1Div8) mod 2'i64
        if n2 < 0'i64:
          n2 += 2'i64
      curN = n1
      curK = k1
    let prime = int64(p)
    let kk = int64(k2)
    let vRaw = 1'i64 - 24'i64 * n2
    if prime == 2'i64:
      let modVal = 8'i64 * kk
      var vv = vRaw mod modVal
      if vv < 0'i64:
        vv += modVal
      vv = (vv * modInvInt(9'i64, modVal)) mod modVal
      let root = sqrtModPrimePower(vv, 2'i64, e + 3)
      let paritySign = (if (e and 1) != 0: -1'i64 else: 1'i64)
      let sg = paritySign * (2'i64 - (root and 3'i64))
      desc.coeff *= sg
      let num = (4'i64 * root) mod (2'i64 * modVal)
      let g = gcdInt(num, modVal)
      desc.angles[desc.angleCount] = AngleTerm(isSin: true, num: num div g, den: modVal div g)
      inc desc.angleCount
    elif prime == 3'i64:
      let modVal = 3'i64 * kk
      var vv = vRaw mod modVal
      if vv < 0'i64:
        vv += modVal
      if e > 1:
        vv = (vv * modInvInt(64'i64, modVal)) mod modVal
      let root = sqrtModPrimePower(vv, 3'i64, e + 1)
      let paritySign = (if (e and 1) != 0: 1'i64 else: -1'i64)
      let sg = 2'i64 * paritySign * (3'i64 - 2'i64 * (root mod 3'i64))
      desc.coeff *= sg
      desc.hasSqrt3 = true
      let num = (4'i64 * root) mod (2'i64 * modVal)
      let g = gcdInt(num, modVal)
      desc.angles[desc.angleCount] = AngleTerm(isSin: true, num: num div g, den: modVal div g)
      inc desc.angleCount
    else:
      var vv = vRaw mod kk
      if vv < 0'i64:
        vv += kk
      let mod12 = kk mod 12'i64
      let jacobi3 = (if mod12 == 5'i64 or mod12 == 7'i64: -1'i64 else: 1'i64)
      if vv mod prime == 0'i64:
        if e == 1:
          desc.coeff *= jacobi3
        else:
          desc.coeff = 0'i64
          return
      elif not isQuadRes(vv, prime):
        desc.coeff = 0'i64
        return
      else:
        vv = (vv * modInvInt(576'i64, kk)) mod kk
        let root = sqrtModPrimePower(vv, prime, e)
        desc.coeff *= 2'i64 * jacobi3
        let num = (4'i64 * root) mod (2'i64 * kk)
        let g = gcdInt(num, kk)
        desc.angles[desc.angleCount] = AngleTerm(isSin: false, num: num div g, den: kk div g)
        inc desc.angleCount

proc rademacherError(nVal: float64; termLimit: int): float64 =
  let nf = float64(termLimit)
  let arg = RadC3 * sqrt(nVal) / nf
  if arg > 700.0:
    return 1e300
  return RadC1 / sqrt(nf) + RadC2 * sqrt(nf / (nVal - 1.0)) * sinh(arg)

proc findTermLimit(nVal: int64): int =
  let nf = float64(nVal)
  var hi = int(ceil(sqrt(nf))) + 16
  if hi < 32:
    hi = 32
  while rademacherError(nf, hi) >= 0.25:
    hi = hi shl 1
  var lo = 1
  while hi - lo > 1:
    let mid = (lo + hi) shr 1
    if rademacherError(nf, mid) < 0.25:
      hi = mid
    else:
      lo = mid
  return hi

proc partitionSmall(nVal: int): uint64 =
  var table: array[401, uint64]
  table[0] = 1'u64
  for idx in 1 .. nVal:
    var total = 0'u64
    var pent = 1
    var step = 1
    var signNeg = false
    while pent <= idx:
      if signNeg:
        total -= table[idx - pent]
      else:
        total += table[idx - pent]
      let second = pent + step
      if second <= idx:
        if signNeg:
          total -= table[idx - second]
        else:
          total += table[idx - second]
      inc step
      pent += 3 * step - 2
      signNeg = not signNeg
    table[idx] = total
  return table[nVal]

proc solvePartition(nVal: int64): string =
  if nVal <= 400'i64:
    let smallAns = partitionSmall(int(nVal))
    return $smallAns
  let mVal = 24'i64 * nVal - 1'i64
  let mf = float64(mVal)
  let x1Float = PiFloat * sqrt(mf) / 6.0
  let maxBits = int(ceil(x1Float / Ln2Float)) + 192
  let maxPrec = ((maxBits + LimbBits - 1) div LimbBits) + GuardLimbs
  let termLimit = findTermLimit(nVal)
  let piVal = computePi(maxPrec)
  let ln2Val = computeLn2(maxPrec)
  let sqrtM = bfSqrt(bfFromUint(uint64(mVal)), maxPrec)
  let x1Val = bfDivSmall(bfMul(piVal, sqrtM, maxPrec), 6'u32, maxPrec)
  let logM = ln(mf)
  let oneVal = bfFromUint(1'u64)
  var sumNo3 = bfZero()
  var sumDiv3 = bfZero()
  var tailNo3 = 0.0
  var tailDiv3 = 0.0
  for kVal in 1 .. termLimit:
    var desc: AkDesc
    buildAkDescClean(nVal, kVal, desc)
    if desc.coeff == 0'i64:
      continue
    let xkFloat = x1Float / float64(kVal)
    let termLog2 = (xkFloat - logM + 1.25) / Ln2Float
    if termLog2 < 20.0:
      var akF = float64(desc.coeff)
      for idx in 0 ..< desc.angleCount:
        akF *= evalTrigFloat(desc.angles[idx])
      var fVal = 0.0
      if xkFloat < 0.05:
        let x2 = xkFloat * xkFloat
        fVal = 2.0 * x2 * (1.0 / 3.0 + x2 * (1.0 / 30.0 + x2 / 840.0))
      else:
        let ex = exp(xkFloat)
        let emx = 1.0 / ex
        fVal = ex * (1.0 - 1.0 / xkFloat) + emx * (1.0 + 1.0 / xkFloat)
      let contrib = akF * fVal
      if desc.hasSqrt3:
        tailDiv3 += contrib
      else:
        tailNo3 += contrib
    else:
      var precBits = int(ceil(termLog2)) + 160
      if precBits < 128:
        precBits = 128
      var precLimbs = ((precBits + LimbBits - 1) div LimbBits) + 4
      if precLimbs > maxPrec:
        precLimbs = maxPrec
      let xkVal = bfDivSmall(x1Val, uint32(kVal), precLimbs)
      let expX = bfExp(xkVal, ln2Val, precLimbs)
      let invX = bfInv(xkVal, precLimbs)
      var fVal = bfMul(expX, bfSub(oneVal, invX, precLimbs), precLimbs)
      if xkFloat < logM + 16.0:
        let invExpX = bfInv(expX, precLimbs)
        let negTerm = bfMul(invExpX, bfAdd(oneVal, invX, precLimbs), precLimbs)
        fVal = bfAdd(fVal, negTerm, precLimbs)
      var akVal = bfFromInt(desc.coeff)
      for idx in 0 ..< desc.angleCount:
        let trigVal = evalTrigBf(desc.angles[idx], piVal, precLimbs)
        akVal = bfMul(akVal, trigVal, precLimbs)
      let contrib = bfMul(akVal, fVal, precLimbs)
      if desc.hasSqrt3:
        sumDiv3 = bfAdd(sumDiv3, contrib, maxPrec)
      else:
        sumNo3 = bfAdd(sumNo3, contrib, maxPrec)
  if tailNo3 > 1e-12 or tailNo3 < -1e-12:
    sumNo3 = bfAdd(sumNo3, bfFromFloat(tailNo3), maxPrec)
  if tailDiv3 > 1e-12 or tailDiv3 < -1e-12:
    sumDiv3 = bfAdd(sumDiv3, bfFromFloat(tailDiv3), maxPrec)
  let sqrt3 = bfSqrt(bfFromUint(3'u64), maxPrec)
  let totalSum = bfAdd(bfMul(sumNo3, sqrt3, maxPrec), sumDiv3, maxPrec)
  let scaled = bfShiftBits(totalSum, 1, maxPrec)
  let answerFloat = bfDiv(scaled, bfFromUint(uint64(mVal)), maxPrec)
  let answerInt = bfToRoundedBigUint(answerFloat)
  return toDecString(answerInt)

var inputData = ""
var chunk: array[InputBufSize, char]
while true:
  let readCount = readBuffer(stdin, addr chunk[0], InputBufSize)
  if readCount <= 0:
    break
  let startLen = inputData.len
  inputData.setLen(startLen + readCount)
  for idx in 0 ..< readCount:
    inputData[startLen + idx] = chunk[idx]

var scanPos = 0
let totalLen = inputData.len
while scanPos < totalLen:
  let code = int(inputData[scanPos])
  if code >= AsciiZero and code <= AsciiNine:
    break
  inc scanPos

var nInput = 0'i64
while scanPos < totalLen:
  let code = int(inputData[scanPos])
  if code < AsciiZero or code > AsciiNine:
    break
  nInput = nInput * 10'i64 + int64(code - AsciiZero)
  inc scanPos

var outputBuffer = ""
outputBuffer.add(solvePartition(nInput))
outputBuffer.add('\n')
if outputBuffer.len >= OutputBufSize:
  stdout.write(outputBuffer)
  outputBuffer.setLen(0)
if outputBuffer.len > 0:
  stdout.write(outputBuffer)
