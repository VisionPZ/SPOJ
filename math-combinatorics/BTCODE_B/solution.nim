{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  limbBits = 32
  limbMask = 0xFFFFFFFF'u64
  limbScaleFloat = 4294967296.0
  intLimbs = 2
  baseFracLimbs = 24
  maxFracLimbs = 192
  guardBits = 96
  expSquareSteps = 8
  decChunkBase = 1000000000'u64
  sqrtTwoApprox = 1.4142135623730951
  lnTwoApprox = 0.6931471805599453
  maxCoeffValue = 20

type
  BigFixed = object
    negative: bool
    limbs: seq[uint32]

  PrecisionCache = object
    fracLimbs: int
    lnTwo: BigFixed
    lnSmall: array[1 .. maxCoeffValue, BigFixed]

proc nextInt(buffer: string, scanPos: var int): int =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLength and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + (int(buffer[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc initBig(fracLimbs: int): BigFixed =
  result.negative = false
  result.limbs = newSeq[uint32](fracLimbs + intLimbs)

proc isZero(value: BigFixed): bool =
  for i in 0 ..< value.limbs.len:
    if value.limbs[i] != 0'u32:
      return false
  result = true

proc fromUint64(raw: uint64, fracLimbs: int): BigFixed =
  result = initBig(fracLimbs)
  result.limbs[fracLimbs] = uint32(raw and limbMask)
  result.limbs[fracLimbs + 1] = uint32(raw shr limbBits)

proc fromFloat64(raw: float64, fracLimbs: int): BigFixed =
  result = initBig(fracLimbs)
  var rem = raw
  if rem < 0.0:
    result.negative = true
    rem = -rem
  let intPart = uint64(rem)
  result.limbs[fracLimbs] = uint32(intPart and limbMask)
  result.limbs[fracLimbs + 1] = uint32(intPart shr limbBits)
  rem = rem - float64(intPart)
  var limbIdx = fracLimbs - 1
  while limbIdx >= 0 and rem > 0.0:
    rem = rem * limbScaleFloat
    let digit = uint64(rem)
    result.limbs[limbIdx] = uint32(digit and limbMask)
    rem = rem - float64(digit)
    dec limbIdx

proc toFloat64(value: BigFixed, fracLimbs: int): float64 =
  let totalLimbs = value.limbs.len
  var topIdx = totalLimbs - 1
  while topIdx >= 0 and value.limbs[topIdx] == 0'u32:
    dec topIdx
  if topIdx < 0:
    return 0.0
  var acc = float64(value.limbs[topIdx])
  if topIdx >= 1:
    acc = acc + float64(value.limbs[topIdx - 1]) / limbScaleFloat
  if topIdx >= 2:
    acc = acc + float64(value.limbs[topIdx - 2]) / (limbScaleFloat * limbScaleFloat)
  var diff = topIdx - fracLimbs
  while diff > 0:
    acc = acc * limbScaleFloat
    dec diff
  while diff < 0:
    acc = acc / limbScaleFloat
    inc diff
  if value.negative:
    acc = -acc
  result = acc

proc cmpMag(left, right: BigFixed): int =
  for i in countdown(left.limbs.len - 1, 0):
    if left.limbs[i] != right.limbs[i]:
      if left.limbs[i] < right.limbs[i]:
        return -1
      return 1
  result = 0

proc addMag(left, right: BigFixed): BigFixed =
  let totalLimbs = left.limbs.len
  result.negative = false
  result.limbs = newSeq[uint32](totalLimbs)
  var carry = 0'u64
  for i in 0 ..< totalLimbs:
    let total = uint64(left.limbs[i]) + uint64(right.limbs[i]) + carry
    result.limbs[i] = uint32(total and limbMask)
    carry = total shr limbBits

proc subMag(left, right: BigFixed): BigFixed =
  let totalLimbs = left.limbs.len
  result.negative = false
  result.limbs = newSeq[uint32](totalLimbs)
  var borrow = 0'i64
  for i in 0 ..< totalLimbs:
    var diff = int64(left.limbs[i]) - int64(right.limbs[i]) - borrow
    if diff < 0:
      diff = diff + (1'i64 shl limbBits)
      borrow = 1
    else:
      borrow = 0
    result.limbs[i] = uint32(diff)

proc addBig(left, right: BigFixed): BigFixed =
  if left.negative == right.negative:
    result = addMag(left, right)
    result.negative = left.negative
  else:
    let order = cmpMag(left, right)
    if order == 0:
      result.negative = false
      result.limbs = newSeq[uint32](left.limbs.len)
    elif order > 0:
      result = subMag(left, right)
      result.negative = left.negative
    else:
      result = subMag(right, left)
      result.negative = right.negative

proc subBig(left, right: BigFixed): BigFixed =
  var negated = right
  negated.negative = not negated.negative
  result = addBig(left, negated)

proc highestSetBit(value: BigFixed): int =
  for i in countdown(value.limbs.len - 1, 0):
    let limb = value.limbs[i]
    if limb != 0'u32:
      var bitIdx = limbBits - 1
      while bitIdx >= 0 and (limb and (1'u32 shl bitIdx)) == 0'u32:
        dec bitIdx
      return i * limbBits + bitIdx
  result = -1

proc shiftRightBits(value: BigFixed, shiftCount: int): BigFixed =
  let totalLimbs = value.limbs.len
  result.negative = value.negative
  result.limbs = newSeq[uint32](totalLimbs)
  if shiftCount <= 0:
    result.limbs = value.limbs
    return
  let limbShift = shiftCount div limbBits
  let bitShift = shiftCount mod limbBits
  if limbShift >= totalLimbs:
    result.negative = false
    return
  if bitShift == 0:
    for i in 0 ..< totalLimbs - limbShift:
      result.limbs[i] = value.limbs[i + limbShift]
  else:
    let compShift = limbBits - bitShift
    for i in 0 ..< totalLimbs - limbShift:
      var part = value.limbs[i + limbShift] shr bitShift
      if i + limbShift + 1 < totalLimbs:
        part = part or (value.limbs[i + limbShift + 1] shl compShift)
      result.limbs[i] = part
  if isZero(result):
    result.negative = false

proc shiftLeftBits(value: BigFixed, shiftCount: int): BigFixed =
  let totalLimbs = value.limbs.len
  result.negative = value.negative
  result.limbs = newSeq[uint32](totalLimbs)
  if shiftCount <= 0:
    result.limbs = value.limbs
    return
  let limbShift = shiftCount div limbBits
  let bitShift = shiftCount mod limbBits
  if limbShift >= totalLimbs:
    result.negative = false
    return
  if bitShift == 0:
    for i in countdown(totalLimbs - 1, limbShift):
      result.limbs[i] = value.limbs[i - limbShift]
  else:
    let compShift = limbBits - bitShift
    for i in countdown(totalLimbs - 1, limbShift):
      var part = value.limbs[i - limbShift] shl bitShift
      if i - limbShift - 1 >= 0:
        part = part or (value.limbs[i - limbShift - 1] shr compShift)
      result.limbs[i] = part
  if isZero(result):
    result.negative = false

proc mulBig(left, right: BigFixed, fracLimbs: int): BigFixed =
  let totalLimbs = left.limbs.len
  var acc = newSeq[uint64](totalLimbs * 2)
  for i in 0 ..< totalLimbs:
    let leftLimb = uint64(left.limbs[i])
    if leftLimb == 0'u64:
      continue
    var carry = 0'u64
    for j in 0 ..< totalLimbs:
      let prod = leftLimb * uint64(right.limbs[j]) + acc[i + j] + carry
      acc[i + j] = prod and limbMask
      carry = prod shr limbBits
    var carryIdx = i + totalLimbs
    while carry != 0'u64 and carryIdx < acc.len:
      let total = acc[carryIdx] + carry
      acc[carryIdx] = total and limbMask
      carry = total shr limbBits
      inc carryIdx
  result.limbs = newSeq[uint32](totalLimbs)
  for i in 0 ..< totalLimbs:
    result.limbs[i] = uint32(acc[fracLimbs + i])
  if fracLimbs > 0 and (acc[fracLimbs - 1] and (1'u64 shl (limbBits - 1))) != 0'u64:
    var carry = 1'u64
    var roundIdx = 0
    while carry != 0'u64 and roundIdx < totalLimbs:
      let total = uint64(result.limbs[roundIdx]) + carry
      result.limbs[roundIdx] = uint32(total and limbMask)
      carry = total shr limbBits
      inc roundIdx
  result.negative = left.negative != right.negative
  if isZero(result):
    result.negative = false

proc mulUint64(value: BigFixed, factor: uint64): BigFixed =
  let totalLimbs = value.limbs.len
  result.negative = value.negative
  result.limbs = newSeq[uint32](totalLimbs)
  if factor == 0'u64:
    result.negative = false
    return
  let factorLo = factor and limbMask
  let factorHi = factor shr limbBits
  var carry = 0'u64
  for i in 0 ..< totalLimbs:
    let prod = uint64(value.limbs[i]) * factorLo + carry
    result.limbs[i] = uint32(prod and limbMask)
    carry = prod shr limbBits
  if factorHi != 0'u64:
    var hiCarry = 0'u64
    for i in 0 ..< totalLimbs - 1:
      let prod = uint64(value.limbs[i]) * factorHi + uint64(result.limbs[i + 1]) + hiCarry
      result.limbs[i + 1] = uint32(prod and limbMask)
      hiCarry = prod shr limbBits
  if isZero(result):
    result.negative = false

proc divSmall(value: BigFixed, divisor: uint32): BigFixed =
  let totalLimbs = value.limbs.len
  result.negative = value.negative
  result.limbs = newSeq[uint32](totalLimbs)
  var rem = 0'u64
  let divWide = uint64(divisor)
  for i in countdown(totalLimbs - 1, 0):
    let combined = (rem shl limbBits) or uint64(value.limbs[i])
    result.limbs[i] = uint32(combined div divWide)
    rem = combined mod divWide
  if isZero(result):
    result.negative = false

proc divBig(numerator, denominator: BigFixed, fracLimbs: int): BigFixed =
  let fracBits = fracLimbs * limbBits
  var denomPos = denominator
  denomPos.negative = false
  let topBit = highestSetBit(denomPos)
  let shiftAmount = topBit - (fracBits - 1)
  var normDenom: BigFixed
  if shiftAmount > 0:
    normDenom = shiftRightBits(denomPos, shiftAmount)
  elif shiftAmount < 0:
    normDenom = shiftLeftBits(denomPos, -shiftAmount)
  else:
    normDenom = denomPos
  let twoValue = fromUint64(2'u64, fracLimbs)
  var invNorm = fromFloat64(1.0 / toFloat64(normDenom, fracLimbs), fracLimbs)
  var accurateBits = 48
  while accurateBits < fracBits + 64:
    let product = mulBig(normDenom, invNorm, fracLimbs)
    let correction = subBig(twoValue, product)
    invNorm = mulBig(invNorm, correction, fracLimbs)
    accurateBits = accurateBits * 2
  let scaledQuotient = mulBig(numerator, invNorm, fracLimbs)
  if shiftAmount > 0:
    result = shiftRightBits(scaledQuotient, shiftAmount)
  elif shiftAmount < 0:
    result = shiftLeftBits(scaledQuotient, -shiftAmount)
  else:
    result = scaledQuotient
  result.negative = numerator.negative != denominator.negative
  if isZero(result):
    result.negative = false

proc computeLnTwo(fracLimbs: int): BigFixed =
  let oneValue = fromUint64(1'u64, fracLimbs)
  var term = divSmall(oneValue, 3'u32)
  var acc = term
  var oddDivisor = 3'u32
  while true:
    term = divSmall(term, 9'u32)
    if isZero(term):
      break
    acc = addMag(acc, divSmall(term, oddDivisor))
    oddDivisor = oddDivisor + 2'u32
  result = shiftLeftBits(acc, 1)

proc computeLnUint(raw: uint64, lnTwo: BigFixed, fracLimbs: int): BigFixed =
  if raw == 1'u64:
    return initBig(fracLimbs)
  var copy = raw
  var expTwo = 0
  while copy > 1'u64:
    copy = copy shr 1
    inc expTwo
  var reduced = shiftRightBits(fromUint64(raw, fracLimbs), expTwo)
  if toFloat64(reduced, fracLimbs) > sqrtTwoApprox:
    reduced = shiftRightBits(reduced, 1)
    inc expTwo
  let oneValue = fromUint64(1'u64, fracLimbs)
  var ratio = divBig(subBig(reduced, oneValue), addBig(reduced, oneValue), fracLimbs)
  let ratioNeg = ratio.negative
  ratio.negative = false
  let ratioSq = mulBig(ratio, ratio, fracLimbs)
  var term = ratio
  var acc = ratio
  var oddDivisor = 3'u32
  while true:
    term = mulBig(term, ratioSq, fracLimbs)
    if isZero(term):
      break
    acc = addMag(acc, divSmall(term, oddDivisor))
    oddDivisor = oddDivisor + 2'u32
  acc = shiftLeftBits(acc, 1)
  acc.negative = ratioNeg
  if isZero(acc):
    acc.negative = false
  result = addBig(acc, mulUint64(lnTwo, uint64(expTwo)))

proc computeExpSmall(exponent: BigFixed, fracLimbs: int): BigFixed =
  let scaled = shiftRightBits(exponent, expSquareSteps)
  let isNeg = scaled.negative
  var scaledAbs = scaled
  scaledAbs.negative = false
  let oneValue = fromUint64(1'u64, fracLimbs)
  var term = oneValue
  var acc = oneValue
  var step = 1'u32
  while true:
    term = divSmall(mulBig(term, scaledAbs, fracLimbs), step)
    if isZero(term):
      break
    if isNeg and (step and 1'u32) == 1'u32:
      acc = subBig(acc, term)
    else:
      acc = addBig(acc, term)
    inc step
  for i in 0 ..< expSquareSteps:
    acc = mulBig(acc, acc, fracLimbs)
  result = acc

proc buildCache(fracLimbs: int): PrecisionCache =
  result.fracLimbs = fracLimbs
  result.lnTwo = computeLnTwo(fracLimbs)
  result.lnSmall[1] = initBig(fracLimbs)
  for value in 2 .. maxCoeffValue:
    result.lnSmall[value] = computeLnUint(uint64(value), result.lnTwo, fracLimbs)

proc gcdUint64(left, right: uint64): uint64 =
  var firstVal = left
  var secondVal = right
  while secondVal != 0'u64:
    let rem = firstVal mod secondVal
    firstVal = secondVal
    secondVal = rem
  result = firstVal

proc getBit(value: BigFixed, bitPos: int): bool =
  let limbIdx = bitPos shr 5
  let bitOffset = bitPos and 31
  result = (value.limbs[limbIdx] and (1'u32 shl bitOffset)) != 0'u32

proc formatIntLimbs(limbs: seq[uint32]): string =
  var work = limbs
  var topIdx = work.len - 1
  while topIdx >= 0 and work[topIdx] == 0'u32:
    dec topIdx
  if topIdx < 0:
    return "0"
  var chunks: seq[uint32] = @[]
  while topIdx >= 0:
    var rem = 0'u64
    for i in countdown(topIdx, 0):
      let combined = (rem shl limbBits) or uint64(work[i])
      work[i] = uint32(combined div decChunkBase)
      rem = combined mod decChunkBase
    chunks.add uint32(rem)
    while topIdx >= 0 and work[topIdx] == 0'u32:
      dec topIdx
  result = $chunks[chunks.len - 1]
  for i in countdown(chunks.len - 2, 0):
    let chunkText = $chunks[i]
    for pad in 0 ..< 9 - chunkText.len:
      result.add '0'
    result.add chunkText

proc formatRounded(expPart: BigFixed, shiftTwo: int, fracLimbs: int, forceRound: bool): string =
  let fracBits = fracLimbs * limbBits
  let pointBit = fracBits - shiftTwo
  let halfBit = pointBit - 1
  if halfBit < guardBits:
    return ""
  let halfSet = getBit(expPart, halfBit)
  if not forceRound:
    var nearHalf = true
    for offset in 1 .. guardBits:
      if getBit(expPart, halfBit - offset) == halfSet:
        nearHalf = false
        break
    if nearHalf:
      return ""
  var intVal = shiftRightBits(expPart, pointBit)
  if halfSet:
    var carry = 1'u64
    var roundIdx = 0
    while carry != 0'u64 and roundIdx < intVal.limbs.len:
      let total = uint64(intVal.limbs[roundIdx]) + carry
      intVal.limbs[roundIdx] = uint32(total and limbMask)
      carry = total shr limbBits
      inc roundIdx
  result = formatIntLimbs(intVal.limbs)

proc solveCaseWithCache(targetX: uint64, ks, coeffs, ys: seq[int], cache: PrecisionCache, forceRound: bool): string =
  let fracLimbs = cache.fracLimbs
  var commonDenom = 1'u64
  for i in 0 ..< ys.len:
    let yVal = uint64(ys[i])
    commonDenom = (commonDenom div gcdUint64(commonDenom, yVal)) * yVal
  var weightTotal = 0'u64
  var netPower: array[1 .. maxCoeffValue, int64]
  for i in 0 ..< ks.len:
    let termWeight = uint64(ks[i]) * (commonDenom div uint64(ys[i]))
    weightTotal = weightTotal + termWeight
    netPower[coeffs[i]] = netPower[coeffs[i]] + int64(termWeight)
    netPower[ys[i]] = netPower[ys[i]] + int64(termWeight)
    netPower[ks[i]] = netPower[ks[i]] - int64(termWeight)
  let lnX = computeLnUint(targetX, cache.lnTwo, fracLimbs)
  var numeratorSum = mulUint64(lnX, commonDenom)
  for value in 2 .. maxCoeffValue:
    let powerCount = netPower[value]
    if powerCount == 0:
      continue
    var absCount: uint64
    if powerCount < 0:
      absCount = uint64(-powerCount)
    else:
      absCount = uint64(powerCount)
    var term = mulUint64(cache.lnSmall[value], absCount)
    if powerCount < 0:
      term.negative = true
    numeratorSum = addBig(numeratorSum, term)
  let lnWeightTotal = computeLnUint(weightTotal, cache.lnTwo, fracLimbs)
  let lnCommonDenom = computeLnUint(commonDenom, cache.lnTwo, fracLimbs)
  let scaledNumerator = divBig(numeratorSum, fromUint64(weightTotal, fracLimbs), fracLimbs)
  let lnAnswer = addBig(subBig(lnWeightTotal, lnCommonDenom), scaledNumerator)
  let approxRatio = toFloat64(lnAnswer, fracLimbs) / lnTwoApprox
  var shiftTwo = int(approxRatio)
  if approxRatio >= 0.0 and approxRatio - float64(shiftTwo) >= 0.5:
    inc shiftTwo
  elif approxRatio < 0.0 and float64(shiftTwo) - approxRatio >= 0.5:
    dec shiftTwo
  var shiftBig: BigFixed
  if shiftTwo >= 0:
    shiftBig = mulUint64(cache.lnTwo, uint64(shiftTwo))
  else:
    shiftBig = mulUint64(cache.lnTwo, uint64(-shiftTwo))
    shiftBig.negative = true
  let remainder = subBig(lnAnswer, shiftBig)
  let expPart = computeExpSmall(remainder, fracLimbs)
  result = formatRounded(expPart, shiftTwo, fracLimbs, forceRound)

proc main() =
  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add ' '
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var caches: seq[PrecisionCache] = @[buildCache(baseFracLimbs)]
  var outputBuffer = ""
  for caseIdx in 0 ..< testCount:
    let varCount = nextInt(inputData, scanPos)
    let targetX = uint64(nextInt(inputData, scanPos))
    var ks = newSeq[int](varCount)
    var coeffs = newSeq[int](varCount)
    var ys = newSeq[int](varCount)
    for i in 0 ..< varCount:
      ks[i] = nextInt(inputData, scanPos)
    for i in 0 ..< varCount:
      coeffs[i] = nextInt(inputData, scanPos)
    for i in 0 ..< varCount:
      ys[i] = nextInt(inputData, scanPos)
    var answerText = ""
    var levelIdx = 0
    while answerText.len == 0:
      if levelIdx >= caches.len:
        let nextLimbs = caches[caches.len - 1].fracLimbs * 2
        if nextLimbs > maxFracLimbs:
          break
        caches.add buildCache(nextLimbs)
      let forceRound = caches[levelIdx].fracLimbs >= maxFracLimbs
      answerText = solveCaseWithCache(targetX, ks, coeffs, ys, caches[levelIdx], forceRound)
      inc levelIdx
    outputBuffer.add answerText
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
