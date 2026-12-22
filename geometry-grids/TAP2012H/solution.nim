{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitCode = 48
const minusSignCode = 45
const lowMask32 = 0xFFFFFFFF'u64
const halfBit64 = 0x8000000000000000'u64

type
  U128 = object
    hi: uint64
    lo: uint64

  I128 = object
    neg: bool
    mag: U128

  U256 = array[4, uint64]

  BigU = seq[uint32]

  BigFrac = object
    num: BigU
    den: BigU

  Rat = object
    num: int64
    den: int64

  Seg = object
    xLeft: int32
    xRight: int32
    slopeNum: int64
    interceptNum: int64
    slopeDen: int64

  EnvPiece = object
    leftX: Rat
    rightX: Rat
    segIdx: int32

var outputBuffer = newStringOfCap(flushBlockBytes + 256)

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc readAllInput(): string =
  var chunkBuf = newString(flushBlockBytes)
  var inputData = newStringOfCap(flushBlockBytes)
  while true:
    let readCount = stdin.readBuffer(addr chunkBuf[0], flushBlockBytes)
    if readCount <= 0:
      break
    let oldLen = inputData.len
    inputData.setLen(oldLen + readCount)
    copyMem(addr inputData[oldLen], addr chunkBuf[0], readCount)
  return inputData

proc readNextInt(data: string, scanPos: var int): int64 =
  let dataLen = data.len
  while scanPos < dataLen:
    let code = int(data[scanPos])
    if (code >= firstDigitCode and code <= firstDigitCode + 9) or code == minusSignCode:
      break
    inc scanPos
  if scanPos >= dataLen:
    return -1'i64
  var isNeg = false
  if int(data[scanPos]) == minusSignCode:
    isNeg = true
    inc scanPos
  var value = 0'i64
  while scanPos < dataLen:
    let digit = int(data[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10'i64 + int64(digit)
    inc scanPos
  if isNeg:
    return -value
  return value

proc writeCents(cents: uint64) =
  let wholePart = cents div 100'u64
  let fracPart = cents mod 100'u64
  outputBuffer.add($wholePart)
  outputBuffer.add('.')
  outputBuffer.add(char(firstDigitCode + int(fracPart div 10'u64)))
  outputBuffer.add(char(firstDigitCode + int(fracPart mod 10'u64)))
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc mulU64(leftVal, rightVal: uint64): U128 =
  let leftLo = leftVal and lowMask32
  let leftHi = leftVal shr 32
  let rightLo = rightVal and lowMask32
  let rightHi = rightVal shr 32
  let prod0 = leftLo * rightLo
  let prod1 = leftLo * rightHi
  let prod2 = leftHi * rightLo
  let prod3 = leftHi * rightHi
  let mid = (prod0 shr 32) + (prod1 and lowMask32) + (prod2 and lowMask32)
  result.lo = (prod0 and lowMask32) or (mid shl 32)
  result.hi = prod3 + (prod1 shr 32) + (prod2 shr 32) + (mid shr 32)

proc cmpU128(leftVal, rightVal: U128): int =
  if leftVal.hi < rightVal.hi: return -1
  if leftVal.hi > rightVal.hi: return 1
  if leftVal.lo < rightVal.lo: return -1
  if leftVal.lo > rightVal.lo: return 1
  return 0

proc addU128(leftVal, rightVal: U128): U128 =
  let loSum = leftVal.lo + rightVal.lo
  let carry = if loSum < leftVal.lo: 1'u64 else: 0'u64
  result.lo = loSum
  result.hi = leftVal.hi + rightVal.hi + carry

proc subU128(leftVal, rightVal: U128): U128 =
  let loDiff = leftVal.lo - rightVal.lo
  let borrow = if leftVal.lo < rightVal.lo: 1'u64 else: 0'u64
  result.lo = loDiff
  result.hi = leftVal.hi - rightVal.hi - borrow

proc mulU128ByU64(leftVal: U128, rightVal: uint64): U128 =
  let loProd = mulU64(leftVal.lo, rightVal)
  let hiProd = leftVal.hi * rightVal
  result.lo = loProd.lo
  result.hi = loProd.hi + hiProd

proc absToU64(val: int64): uint64 =
  if val < 0'i64:
    return uint64(-(val + 1'i64)) + 1'u64
  return uint64(val)

proc mulI64(leftVal, rightVal: int64): I128 =
  let mag = mulU64(absToU64(leftVal), absToU64(rightVal))
  if mag.hi == 0'u64 and mag.lo == 0'u64:
    return I128(neg: false, mag: mag)
  return I128(neg: (leftVal < 0'i64) xor (rightVal < 0'i64), mag: mag)

proc addI128(leftVal, rightVal: I128): I128 =
  if leftVal.neg == rightVal.neg:
    let sumMag = addU128(leftVal.mag, rightVal.mag)
    if sumMag.hi == 0'u64 and sumMag.lo == 0'u64:
      return I128(neg: false, mag: sumMag)
    return I128(neg: leftVal.neg, mag: sumMag)
  let cmpMag = cmpU128(leftVal.mag, rightVal.mag)
  if cmpMag == 0:
    return I128(neg: false, mag: U128(hi: 0'u64, lo: 0'u64))
  if cmpMag > 0:
    return I128(neg: leftVal.neg, mag: subU128(leftVal.mag, rightVal.mag))
  return I128(neg: rightVal.neg, mag: subU128(rightVal.mag, leftVal.mag))

proc mulI128ByU64(leftVal: I128, rightVal: uint64): I128 =
  if rightVal == 0'u64 or (leftVal.mag.hi == 0'u64 and leftVal.mag.lo == 0'u64):
    return I128(neg: false, mag: U128(hi: 0'u64, lo: 0'u64))
  return I128(neg: leftVal.neg, mag: mulU128ByU64(leftVal.mag, rightVal))

proc cmpI128(leftVal, rightVal: I128): int =
  if leftVal.neg != rightVal.neg:
    return if leftVal.neg: -1 else: 1
  let magCmp = cmpU128(leftVal.mag, rightVal.mag)
  if leftVal.neg:
    return -magCmp
  return magCmp

proc gcdU64(firstVal, secondVal: uint64): uint64 =
  var curA = firstVal
  var curB = secondVal
  while curB != 0'u64:
    let rem = curA mod curB
    curA = curB
    curB = rem
  return curA

proc makeRat(numer, denom: int64): Rat =
  var curNum = numer
  var curDen = denom
  if curDen < 0'i64:
    curNum = -curNum
    curDen = -curDen
  if curNum == 0'i64:
    return Rat(num: 0'i64, den: 1'i64)
  let divisor = int64(gcdU64(uint64(curNum), uint64(curDen)))
  return Rat(num: curNum div divisor, den: curDen div divisor)

proc cmpRat(leftRat, rightRat: Rat): int =
  let lhs = mulU64(uint64(leftRat.num), uint64(rightRat.den))
  let rhs = mulU64(uint64(rightRat.num), uint64(leftRat.den))
  return cmpU128(lhs, rhs)

proc cmpSlope(firstSeg, secondSeg: Seg): int =
  let lhs = firstSeg.slopeNum * secondSeg.slopeDen
  let rhs = secondSeg.slopeNum * firstSeg.slopeDen
  if lhs < rhs: return -1
  if lhs > rhs: return 1
  return 0

proc cmpHeightAt(firstSeg, secondSeg: Seg, pos: Rat): int =
  let firstVal = addI128(mulI64(firstSeg.slopeNum, pos.num), mulI64(firstSeg.interceptNum, pos.den))
  let secondVal = addI128(mulI64(secondSeg.slopeNum, pos.num), mulI64(secondSeg.interceptNum, pos.den))
  let lhs = mulI128ByU64(firstVal, uint64(secondSeg.slopeDen))
  let rhs = mulI128ByU64(secondVal, uint64(firstSeg.slopeDen))
  return cmpI128(lhs, rhs)

proc intersectSegs(firstSeg, secondSeg: Seg, crossRat: var Rat): bool =
  var denom = firstSeg.slopeNum * secondSeg.slopeDen - secondSeg.slopeNum * firstSeg.slopeDen
  if denom == 0'i64:
    return false
  var numer = secondSeg.interceptNum * firstSeg.slopeDen - firstSeg.interceptNum * secondSeg.slopeDen
  if denom < 0'i64:
    denom = -denom
    numer = -numer
  if numer < 0'i64:
    return false
  crossRat = makeRat(numer, denom)
  return true

proc chooseHigherSegment(segs: seq[Seg], firstIdx, secondIdx: int32, pos: Rat): int32 =
  if firstIdx == secondIdx:
    return firstIdx
  let heightCmp = cmpHeightAt(segs[firstIdx], segs[secondIdx], pos)
  if heightCmp > 0:
    return firstIdx
  if heightCmp < 0:
    return secondIdx
  let slopeCmp = cmpSlope(segs[firstIdx], segs[secondIdx])
  if slopeCmp > 0:
    return firstIdx
  if slopeCmp < 0:
    return secondIdx
  if segs[firstIdx].xRight >= segs[secondIdx].xRight:
    return firstIdx
  return secondIdx

proc emitPiece(target: var seq[EnvPiece], leftX, rightX: Rat, segIdx: int32) =
  if cmpRat(leftX, rightX) >= 0:
    return
  if target.len > 0 and target[target.high].segIdx == segIdx and cmpRat(target[target.high].rightX, leftX) == 0:
    target[target.high].rightX = rightX
  else:
    target.add(EnvPiece(leftX: leftX, rightX: rightX, segIdx: segIdx))

proc mergeEnvelopes(segs: seq[Seg], leftEnv, rightEnv: seq[EnvPiece], target: var seq[EnvPiece]) =
  target.setLen(0)
  var leftIdx = 0
  var rightIdx = 0
  if leftEnv.len == 0:
    target = rightEnv
    return
  if rightEnv.len == 0:
    target = leftEnv
    return
  var curLeftA = leftEnv[0].leftX
  var curLeftB = rightEnv[0].leftX
  var crossPos = Rat(num: 0'i64, den: 1'i64)
  while leftIdx < leftEnv.len and rightIdx < rightEnv.len:
    let startCmp = cmpRat(curLeftA, curLeftB)
    if startCmp < 0:
      let endX = if cmpRat(leftEnv[leftIdx].rightX, curLeftB) <= 0: leftEnv[leftIdx].rightX else: curLeftB
      emitPiece(target, curLeftA, endX, leftEnv[leftIdx].segIdx)
      curLeftA = endX
      if cmpRat(curLeftA, leftEnv[leftIdx].rightX) == 0:
        inc leftIdx
        if leftIdx < leftEnv.len:
          curLeftA = leftEnv[leftIdx].leftX
    elif startCmp > 0:
      let endX = if cmpRat(rightEnv[rightIdx].rightX, curLeftA) <= 0: rightEnv[rightIdx].rightX else: curLeftA
      emitPiece(target, curLeftB, endX, rightEnv[rightIdx].segIdx)
      curLeftB = endX
      if cmpRat(curLeftB, rightEnv[rightIdx].rightX) == 0:
        inc rightIdx
        if rightIdx < rightEnv.len:
          curLeftB = rightEnv[rightIdx].leftX
    else:
      let endX = if cmpRat(leftEnv[leftIdx].rightX, rightEnv[rightIdx].rightX) <= 0: leftEnv[leftIdx].rightX else: rightEnv[rightIdx].rightX
      let segA = leftEnv[leftIdx].segIdx
      let segB = rightEnv[rightIdx].segIdx
      if segA != segB and intersectSegs(segs[segA], segs[segB], crossPos) and cmpRat(curLeftA, crossPos) < 0 and cmpRat(crossPos, endX) < 0:
        let firstWinner = chooseHigherSegment(segs, segA, segB, curLeftA)
        let secondWinner = if firstWinner == segA: segB else: segA
        emitPiece(target, curLeftA, crossPos, firstWinner)
        emitPiece(target, crossPos, endX, secondWinner)
      else:
        let winner = chooseHigherSegment(segs, segA, segB, curLeftA)
        emitPiece(target, curLeftA, endX, winner)
      curLeftA = endX
      curLeftB = endX
      if cmpRat(curLeftA, leftEnv[leftIdx].rightX) == 0:
        inc leftIdx
        if leftIdx < leftEnv.len:
          curLeftA = leftEnv[leftIdx].leftX
      if cmpRat(curLeftB, rightEnv[rightIdx].rightX) == 0:
        inc rightIdx
        if rightIdx < rightEnv.len:
          curLeftB = rightEnv[rightIdx].leftX
  while leftIdx < leftEnv.len:
    emitPiece(target, curLeftA, leftEnv[leftIdx].rightX, leftEnv[leftIdx].segIdx)
    inc leftIdx
    if leftIdx < leftEnv.len:
      curLeftA = leftEnv[leftIdx].leftX
  while rightIdx < rightEnv.len:
    emitPiece(target, curLeftB, rightEnv[rightIdx].rightX, rightEnv[rightIdx].segIdx)
    inc rightIdx
    if rightIdx < rightEnv.len:
      curLeftB = rightEnv[rightIdx].leftX

proc buildEnvelope(segs: seq[Seg], loIdx, hiIdx: int, target: var seq[EnvPiece]) =
  if loIdx == hiIdx:
    target.setLen(0)
    target.add(EnvPiece(
      leftX: Rat(num: int64(segs[loIdx].xLeft), den: 1'i64),
      rightX: Rat(num: int64(segs[loIdx].xRight), den: 1'i64),
      segIdx: int32(loIdx)
    ))
    return
  let midIdx = (loIdx + hiIdx) shr 1
  var leftEnv: seq[EnvPiece] = @[]
  var rightEnv: seq[EnvPiece] = @[]
  buildEnvelope(segs, loIdx, midIdx, leftEnv)
  buildEnvelope(segs, midIdx + 1, hiIdx, rightEnv)
  mergeEnvelopes(segs, leftEnv, rightEnv, target)

proc addLimbAt(target: var U256, startIdx: int, val: uint64) =
  var carry = val
  var idx = startIdx
  while carry != 0'u64 and idx < 4:
    let nextVal = target[idx] + carry
    carry = if nextVal < target[idx]: 1'u64 else: 0'u64
    target[idx] = nextVal
    inc idx

proc mulU128ToU256(leftVal, rightVal: U128): U256 =
  let p00 = mulU64(leftVal.lo, rightVal.lo)
  let p01 = mulU64(leftVal.lo, rightVal.hi)
  let p10 = mulU64(leftVal.hi, rightVal.lo)
  let p11 = mulU64(leftVal.hi, rightVal.hi)
  addLimbAt(result, 0, p00.lo)
  addLimbAt(result, 1, p00.hi)
  addLimbAt(result, 1, p01.lo)
  addLimbAt(result, 2, p01.hi)
  addLimbAt(result, 1, p10.lo)
  addLimbAt(result, 2, p10.hi)
  addLimbAt(result, 2, p11.lo)
  addLimbAt(result, 3, p11.hi)

proc mulU256ByU64(leftVal: U256, factor: uint64): U256 =
  for limbIdx in 0..3:
    let prod = mulU64(leftVal[limbIdx], factor)
    addLimbAt(result, limbIdx, prod.lo)
    if limbIdx + 1 < 4:
      addLimbAt(result, limbIdx + 1, prod.hi)

proc cmpU256(leftVal, rightVal: U256): int =
  for limbIdx in countdown(3, 0):
    if leftVal[limbIdx] < rightVal[limbIdx]: return -1
    if leftVal[limbIdx] > rightVal[limbIdx]: return 1
  return 0

proc isZeroU256(val: U256): bool =
  return val[0] == 0'u64 and val[1] == 0'u64 and val[2] == 0'u64 and val[3] == 0'u64

proc subU256InPlace(target: var U256, amount: U256) =
  var borrow = 0'u64
  for limbIdx in 0..3:
    let cur = target[limbIdx]
    let subVal = amount[limbIdx]
    let diff1 = cur - subVal
    let borrow1 = if cur < subVal: 1'u64 else: 0'u64
    let diff2 = diff1 - borrow
    let borrow2 = if diff1 < borrow: 1'u64 else: 0'u64
    target[limbIdx] = diff2
    borrow = borrow1 or borrow2

proc shiftLeft1U256(val: var U256) =
  var carry = 0'u64
  for limbIdx in 0..3:
    let nextCarry = val[limbIdx] shr 63
    val[limbIdx] = (val[limbIdx] shl 1) or carry
    carry = nextCarry

proc shiftLeftKU256(val: U256, shift: int): U256 =
  let wordShift = shift shr 6
  let bitShift = shift and 63
  if bitShift == 0:
    for limbIdx in countdown(3, wordShift):
      result[limbIdx] = val[limbIdx - wordShift]
  else:
    for limbIdx in countdown(3, wordShift):
      var part = val[limbIdx - wordShift] shl bitShift
      if limbIdx > wordShift:
        part = part or (val[limbIdx - wordShift - 1] shr (64 - bitShift))
      result[limbIdx] = part

proc bitLenU256(val: U256): int =
  for limbIdx in countdown(3, 0):
    let limb = val[limbIdx]
    if limb != 0'u64:
      var bitIdx = 63
      while bitIdx >= 0 and (limb and (1'u64 shl bitIdx)) == 0'u64:
        dec bitIdx
      return limbIdx * 64 + bitIdx + 1
  return 0

proc computePieceFraction(seg: Seg, piece: EnvPiece, numerOut, denomOut: var U256) =
  let scaledLeft = mulU64(uint64(piece.leftX.num), uint64(piece.rightX.den))
  let scaledRight = mulU64(uint64(piece.rightX.num), uint64(piece.leftX.den))
  let commonDen = mulU64(uint64(piece.leftX.den), uint64(piece.rightX.den))
  let dxNum = subU128(scaledRight, scaledLeft)
  let sumX = addU128(scaledLeft, scaledRight)
  let slopeMag = absToU64(seg.slopeNum)
  let interceptMag = absToU64(seg.interceptNum)
  let slopeTerm = mulU128ByU64(sumX, slopeMag)
  let interceptTerm = mulU128ByU64(commonDen, interceptMag * 2'u64)
  let sumYNum =
    if seg.slopeNum >= 0'i64:
      subU128(slopeTerm, interceptTerm)
    else:
      subU128(interceptTerm, slopeTerm)
  let prodNum = mulU128ToU256(sumYNum, dxNum)
  numerOut = mulU256ByU64(prodNum, 25'u64)
  let denSq = mulU128ToU256(commonDen, commonDen)
  denomOut = mulU256ByU64(denSq, uint64(seg.slopeDen))

proc divModU256ToInt(numer, denom: U256, quot: var uint64, rem: var U256) =
  quot = 0'u64
  rem = numer
  let numBits = bitLenU256(numer)
  let denBits = bitLenU256(denom)
  if numBits < denBits:
    return
  for shift in countdown(numBits - denBits, 0):
    let shifted = shiftLeftKU256(denom, shift)
    if cmpU256(rem, shifted) >= 0:
      subU256InPlace(rem, shifted)
      quot = quot or (1'u64 shl shift)

proc trimBig(val: var BigU) =
  while val.len > 0 and val[val.high] == 0'u32:
    val.setLen(val.len - 1)

proc fromU256(val: U256): BigU =
  result.setLen(0)
  for limbIdx in 0..3:
    result.add(uint32(val[limbIdx] and lowMask32))
    result.add(uint32(val[limbIdx] shr 32))
  trimBig(result)

proc fromU64Big(val: uint64): BigU =
  result.setLen(0)
  if val != 0'u64:
    result.add(uint32(val and lowMask32))
    let hiPart = uint32(val shr 32)
    if hiPart != 0'u32:
      result.add(hiPart)

proc cmpBig(leftVal, rightVal: BigU): int =
  if leftVal.len < rightVal.len: return -1
  if leftVal.len > rightVal.len: return 1
  for limbIdx in countdown(leftVal.high, 0):
    if leftVal[limbIdx] < rightVal[limbIdx]: return -1
    if leftVal[limbIdx] > rightVal[limbIdx]: return 1
  return 0

proc addBig(leftVal, rightVal: BigU): BigU =
  let maxLen = if leftVal.len > rightVal.len: leftVal.len else: rightVal.len
  result.setLen(maxLen)
  var carry = 0'u64
  for limbIdx in 0..<maxLen:
    let aLimb = if limbIdx < leftVal.len: uint64(leftVal[limbIdx]) else: 0'u64
    let bLimb = if limbIdx < rightVal.len: uint64(rightVal[limbIdx]) else: 0'u64
    let total = aLimb + bLimb + carry
    result[limbIdx] = uint32(total and lowMask32)
    carry = total shr 32
  if carry != 0'u64:
    result.add(uint32(carry))

proc subBigInPlace(target: var BigU, amount: BigU) =
  var borrow = 0'u64
  for limbIdx in 0..<target.len:
    let cur = uint64(target[limbIdx])
    let subVal = (if limbIdx < amount.len: uint64(amount[limbIdx]) else: 0'u64) + borrow
    if cur < subVal:
      target[limbIdx] = uint32((cur + (1'u64 shl 32)) - subVal)
      borrow = 1'u64
    else:
      target[limbIdx] = uint32(cur - subVal)
      borrow = 0'u64
  trimBig(target)

proc mulBig(leftVal, rightVal: BigU): BigU =
  if leftVal.len == 0 or rightVal.len == 0:
    return @[]
  result = newSeq[uint32](leftVal.len + rightVal.len)
  for leftIdx in 0..<leftVal.len:
    let aLimb = uint64(leftVal[leftIdx])
    var carry = 0'u64
    for rightIdx in 0..<rightVal.len:
      let total = uint64(result[leftIdx + rightIdx]) + aLimb * uint64(rightVal[rightIdx]) + carry
      result[leftIdx + rightIdx] = uint32(total and lowMask32)
      carry = total shr 32
    var carryIdx = leftIdx + rightVal.len
    while carry != 0'u64:
      let total = uint64(result[carryIdx]) + carry
      result[carryIdx] = uint32(total and lowMask32)
      carry = total shr 32
      inc carryIdx
  trimBig(result)

proc shiftLeft1Big(val: var BigU) =
  var carry = 0'u32
  for limbIdx in 0..<val.len:
    let nextCarry = val[limbIdx] shr 31
    val[limbIdx] = (val[limbIdx] shl 1) or carry
    carry = nextCarry
  if carry != 0'u32:
    val.add(carry)

proc shiftLeftKBig(val: BigU, shift: int): BigU =
  if val.len == 0:
    return @[]
  let wordShift = shift shr 5
  let bitShift = shift and 31
  result = newSeq[uint32](val.len + wordShift + (if bitShift == 0: 0 else: 1))
  if bitShift == 0:
    for limbIdx in 0..<val.len:
      result[limbIdx + wordShift] = val[limbIdx]
  else:
    var carry = 0'u32
    for limbIdx in 0..<val.len:
      result[limbIdx + wordShift] = (val[limbIdx] shl bitShift) or carry
      carry = val[limbIdx] shr (32 - bitShift)
    if carry != 0'u32:
      result[val.len + wordShift] = carry
  trimBig(result)

proc bitLenBig(val: BigU): int =
  if val.len == 0:
    return 0
  let top = val[val.high]
  var bitIdx = 31
  while bitIdx >= 0 and (top and (1'u32 shl bitIdx)) == 0'u32:
    dec bitIdx
  return val.high * 32 + bitIdx + 1

proc divModBig(numer, denom: BigU, quotOut, remOut: var BigU) =
  quotOut.setLen(0)
  remOut = numer
  let numBits = bitLenBig(numer)
  let denBits = bitLenBig(denom)
  if numBits < denBits:
    return
  let maxShift = numBits - denBits
  quotOut = newSeq[uint32]((maxShift shr 5) + 1)
  var shifted = shiftLeftKBig(denom, maxShift)
  for shift in countdown(maxShift, 0):
    if cmpBig(remOut, shifted) >= 0:
      subBigInPlace(remOut, shifted)
      quotOut[shift shr 5] = quotOut[shift shr 5] or (1'u32 shl (shift and 31))
    if shift > 0:
      var borrow = 0'u32
      for limbIdx in countdown(shifted.high, 0):
        let nextBorrow = shifted[limbIdx] and 1'u32
        shifted[limbIdx] = (shifted[limbIdx] shr 1) or (borrow shl 31)
        borrow = nextBorrow
      trimBig(shifted)
  trimBig(quotOut)

proc gcdBig(firstVal, secondVal: BigU): BigU =
  var curA = firstVal
  var curB = secondVal
  var quot: BigU = @[]
  var rem: BigU = @[]
  while curB.len > 0:
    divModBig(curA, curB, quot, rem)
    curA = curB
    curB = rem
  return curA

proc addBigFracs(leftFrac, rightFrac: BigFrac): BigFrac =
  if leftFrac.num.len == 0:
    return rightFrac
  if rightFrac.num.len == 0:
    return leftFrac
  let commonGcd = gcdBig(leftFrac.den, rightFrac.den)
  var leftReducedDen: BigU = @[]
  var rightReducedDen: BigU = @[]
  var dummyRem: BigU = @[]
  divModBig(leftFrac.den, commonGcd, leftReducedDen, dummyRem)
  divModBig(rightFrac.den, commonGcd, rightReducedDen, dummyRem)
  var sumNum = addBig(mulBig(leftFrac.num, rightReducedDen), mulBig(rightFrac.num, leftReducedDen))
  if sumNum.len == 0:
    return BigFrac(num: @[], den: fromU64Big(1'u64))
  var sumDen = mulBig(leftReducedDen, rightFrac.den)
  let reduceGcd = gcdBig(sumNum, sumDen)
  if reduceGcd.len > 1 or reduceGcd[0] != 1'u32:
    var newNum: BigU = @[]
    var newDen: BigU = @[]
    divModBig(sumNum, reduceGcd, newNum, dummyRem)
    divModBig(sumDen, reduceGcd, newDen, dummyRem)
    sumNum = newNum
    sumDen = newDen
  return BigFrac(num: sumNum, den: sumDen)

proc sumBigFracs(fracs: seq[BigFrac], loIdx, hiIdx: int): BigFrac =
  if loIdx == hiIdx:
    return fracs[loIdx]
  let midIdx = (loIdx + hiIdx) shr 1
  return addBigFracs(sumBigFracs(fracs, loIdx, midIdx), sumBigFracs(fracs, midIdx + 1, hiIdx))

proc solveExactFallback(segs: seq[Seg], env: seq[EnvPiece]): uint64 =
  var exactInt = 0'u64
  var fracs: seq[BigFrac] = @[]
  var numer: U256
  var denom: U256
  var rem: U256
  var quotInt = 0'u64
  for piece in env:
    computePieceFraction(segs[piece.segIdx], piece, numer, denom)
    divModU256ToInt(numer, denom, quotInt, rem)
    exactInt += quotInt
    if not isZeroU256(rem):
      var bigRem = fromU256(rem)
      var bigDen = fromU256(denom)
      let g = gcdBig(bigRem, bigDen)
      if g.len > 1 or g[0] != 1'u32:
        var rNum: BigU = @[]
        var rDen: BigU = @[]
        var dummy: BigU = @[]
        divModBig(bigRem, g, rNum, dummy)
        divModBig(bigDen, g, rDen, dummy)
        bigRem = rNum
        bigDen = rDen
      fracs.add(BigFrac(num: bigRem, den: bigDen))
  if fracs.len == 0:
    return exactInt
  let totalFrac = sumBigFracs(fracs, 0, fracs.high)
  var wholeCarry: BigU = @[]
  var finalRem: BigU = @[]
  divModBig(totalFrac.num, totalFrac.den, wholeCarry, finalRem)
  if wholeCarry.len > 0:
    var addVal = uint64(wholeCarry[0])
    if wholeCarry.len > 1:
      addVal = addVal or (uint64(wholeCarry[1]) shl 32)
    exactInt += addVal
  shiftLeft1Big(finalRem)
  if cmpBig(finalRem, totalFrac.den) >= 0:
    inc exactInt
  return exactInt

proc solveCaseArea(segs: seq[Seg]): uint64 =
  var env: seq[EnvPiece] = @[]
  buildEnvelope(segs, 0, segs.high, env)
  var sumInt = 0'u64
  var sumFracHi = 0'u64
  var sumFracLo = 0'u64
  var inexactCount = 0'u64
  var numer: U256
  var denom: U256
  var rem: U256
  var quotInt = 0'u64
  for piece in env:
    computePieceFraction(segs[piece.segIdx], piece, numer, denom)
    divModU256ToInt(numer, denom, quotInt, rem)
    var fracHi = 0'u64
    var fracLo = 0'u64
    for bitIdx in countdown(63, 0):
      shiftLeft1U256(rem)
      if cmpU256(rem, denom) >= 0:
        subU256InPlace(rem, denom)
        fracHi = fracHi or (1'u64 shl bitIdx)
    for bitIdx in countdown(63, 0):
      shiftLeft1U256(rem)
      if cmpU256(rem, denom) >= 0:
        subU256InPlace(rem, denom)
        fracLo = fracLo or (1'u64 shl bitIdx)
    if not isZeroU256(rem):
      inc inexactCount
    let newLo = sumFracLo + fracLo
    let carryLo = if newLo < sumFracLo: 1'u64 else: 0'u64
    sumFracLo = newLo
    let hi1 = sumFracHi + fracHi
    let c1 = if hi1 < sumFracHi: 1'u64 else: 0'u64
    let newHi = hi1 + carryLo
    let c2 = if newHi < hi1: 1'u64 else: 0'u64
    sumFracHi = newHi
    sumInt += quotInt + c1 + c2
  let upLo = sumFracLo + inexactCount
  let carryUpLo = if upLo < sumFracLo: 1'u64 else: 0'u64
  let upHi = sumFracHi + carryUpLo
  let carryUpHi = if upHi < sumFracHi: 1'u64 else: 0'u64
  let upInt = sumInt + carryUpHi
  let loRounded = sumInt + (if sumFracHi >= halfBit64: 1'u64 else: 0'u64)
  let upRounded = upInt + (if upHi >= halfBit64: 1'u64 else: 0'u64)
  if loRounded == upRounded:
    return loRounded
  return solveExactFallback(segs, env)

proc solveAll() =
  let inputData = readAllInput()
  var scanPos = 0
  var segs: seq[Seg] = @[]
  while true:
    let mountainCount = int(readNextInt(inputData, scanPos))
    if mountainCount < 0:
      break
    segs.setLen(0)
    for i in 0..<mountainCount:
      let leftBase = readNextInt(inputData, scanPos)
      let rightBase = readNextInt(inputData, scanPos)
      let height = readNextInt(inputData, scanPos)
      let span = rightBase - leftBase
      let doubleLeft = leftBase shl 1
      let doubleApex = leftBase + rightBase
      let doubleRight = rightBase shl 1
      segs.add(Seg(
        xLeft: int32(doubleLeft),
        xRight: int32(doubleApex),
        slopeNum: height,
        interceptNum: -doubleLeft * height,
        slopeDen: span
      ))
      segs.add(Seg(
        xLeft: int32(doubleApex),
        xRight: int32(doubleRight),
        slopeNum: -height,
        interceptNum: doubleRight * height,
        slopeDen: span
      ))
    writeCents(solveCaseArea(segs))
  flushOutput()

solveAll()
