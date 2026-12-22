{.push checks: off.}
{.passC: "-O3".}

const
  InputBufSize = 1 shl 16
  OutputBufSize = 1 shl 18
  MaxPoints = 405
  ScaleFactor = 1000000'u64

type
  Point = object
    x, y: int64
  BigUInt = array[6, uint64]
  Candidate = object
    quotSum: int64
    fracApprox: float64
    rems: array[4, uint64]
    dens: array[4, uint64]

var
  inputBuf: array[InputBufSize, char]
  inputPos, inputLen: int
  outputBuf = newStringOfCap(OutputBufSize)
  points: array[MaxPoints, Point]
  sortedVecs: array[MaxPoints, Point]
  scratchVecs: array[MaxPoints, Point]

proc flushOutput() =
  if outputBuf.len > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputBuf.len)
    outputBuf.setLen(0)

proc appendText(text: string) =
  if outputBuf.len + text.len > OutputBufSize:
    flushOutput()
  outputBuf.add(text)

proc readChar(): char =
  if inputPos >= inputLen:
    inputLen = stdin.readBuffer(addr inputBuf[0], InputBufSize)
    inputPos = 0
    if inputLen == 0:
      return '\0'
  result = inputBuf[inputPos]
  inc inputPos

proc nextInt64(hasValue: var bool): int64 =
  var ch = readChar()
  while ch < '0' or ch > '9':
    if ch == '\0':
      hasValue = false
      return 0
    ch = readChar()
  hasValue = true
  var value = 0'i64
  while ch >= '0' and ch <= '9':
    value = value * 10 + int64(ord(ch) - ord('0'))
    ch = readChar()
  result = value

proc mul64(leftVal, rightVal: uint64): tuple[lo, hi: uint64] =
  let leftLo = leftVal and 0xFFFFFFFF'u64
  let leftHi = leftVal shr 32
  let rightLo = rightVal and 0xFFFFFFFF'u64
  let rightHi = rightVal shr 32
  let part00 = leftLo * rightLo
  let part01 = leftLo * rightHi
  let part10 = leftHi * rightLo
  let part11 = leftHi * rightHi
  let midSum = (part00 shr 32) + (part01 and 0xFFFFFFFF'u64) + (part10 and 0xFFFFFFFF'u64)
  result.lo = (part00 and 0xFFFFFFFF'u64) or (midSum shl 32)
  result.hi = part11 + (part01 shr 32) + (part10 shr 32) + (midSum shr 32)

proc mulU64(val: BigUInt, factor: uint64): BigUInt =
  var carry = 0'u64
  for i in 0..5:
    let prod = mul64(val[i], factor)
    let sumLo = prod.lo + carry
    let addCarry = if sumLo < prod.lo: 1'u64 else: 0'u64
    result[i] = sumLo
    carry = prod.hi + addCarry

proc addBig(leftVal, rightVal: BigUInt): BigUInt =
  var carry = 0'u64
  for i in 0..5:
    let sum1 = leftVal[i] + rightVal[i]
    let carry1 = if sum1 < leftVal[i]: 1'u64 else: 0'u64
    let sum2 = sum1 + carry
    let carry2 = if sum2 < sum1: 1'u64 else: 0'u64
    result[i] = sum2
    carry = carry1 + carry2

proc subBig(leftVal, rightVal: BigUInt): BigUInt =
  var borrow = 0'u64
  for i in 0..5:
    let diff1 = leftVal[i] - rightVal[i]
    let borrow1 = if leftVal[i] < rightVal[i]: 1'u64 else: 0'u64
    let diff2 = diff1 - borrow
    let borrow2 = if diff1 < borrow: 1'u64 else: 0'u64
    result[i] = diff2
    borrow = borrow1 + borrow2

proc mulBig(leftVal, rightVal: BigUInt): BigUInt =
  for i in 0..5:
    if leftVal[i] == 0'u64:
      continue
    var carry = 0'u64
    for j in 0..(5 - i):
      let prod = mul64(leftVal[i], rightVal[j])
      let sum1 = result[i + j] + prod.lo
      let carry1 = if sum1 < result[i + j]: 1'u64 else: 0'u64
      let sum2 = sum1 + carry
      let carry2 = if sum2 < sum1: 1'u64 else: 0'u64
      result[i + j] = sum2
      carry = prod.hi + carry1 + carry2

proc cmpBig(leftVal, rightVal: BigUInt): int =
  for i in countdown(5, 0):
    if leftVal[i] < rightVal[i]:
      return -1
    if leftVal[i] > rightVal[i]:
      return 1
  return 0

proc shiftLeftOne(val: var BigUInt, lowBit: uint64) =
  var carry = lowBit
  for i in 0..5:
    let nextCarry = val[i] shr 63
    val[i] = (val[i] shl 1) or carry
    carry = nextCarry

proc divModBig(dividend, divisor: BigUInt): tuple[quot: uint64, rem: BigUInt] =
  var curRem: BigUInt
  var curQuot = 0'u64
  for limb in countdown(5, 0):
    let limbVal = dividend[limb]
    for bitPos in countdown(63, 0):
      let bitVal = (limbVal shr bitPos) and 1'u64
      shiftLeftOne(curRem, bitVal)
      curQuot = curQuot shl 1
      if cmpBig(curRem, divisor) >= 0:
        curRem = subBig(curRem, divisor)
        curQuot = curQuot or 1'u64
  result = (curQuot, curRem)

proc buildFraction(extraQuot: uint64, rems, dens: array[4, uint64]): tuple[num, den: BigUInt] =
  var commonDen: BigUInt
  commonDen[0] = 1'u64
  for i in 0..3:
    commonDen = mulU64(commonDen, dens[i])
  var totalNum: BigUInt
  if extraQuot > 0'u64:
    totalNum = mulU64(commonDen, extraQuot)
  for i in 0..3:
    if rems[i] == 0'u64:
      continue
    var term: BigUInt
    term[0] = rems[i]
    for j in 0..3:
      if j != i:
        term = mulU64(term, dens[j])
    totalNum = addBig(totalNum, term)
  result = (totalNum, commonDen)

proc isBetter(cand, best: Candidate): bool =
  let quotDiff = cand.quotSum - best.quotSum
  if quotDiff <= -4'i64:
    return true
  if quotDiff >= 4'i64:
    return false
  let approxDiff = float64(quotDiff) + (cand.fracApprox - best.fracApprox)
  if approxDiff < -1e-11:
    return true
  if approxDiff > 1e-11:
    return false
  let baseQuot = if cand.quotSum < best.quotSum: cand.quotSum else: best.quotSum
  let candExtra = uint64(cand.quotSum - baseQuot)
  let bestExtra = uint64(best.quotSum - baseQuot)
  let candFrac = buildFraction(candExtra, cand.rems, cand.dens)
  let bestFrac = buildFraction(bestExtra, best.rems, best.dens)
  let leftProd = mulBig(candFrac.num, bestFrac.den)
  let rightProd = mulBig(bestFrac.num, candFrac.den)
  return cmpBig(leftProd, rightProd) < 0

proc formatCandidate(cand: Candidate): string =
  let frac = buildFraction(0'u64, cand.rems, cand.dens)
  let scaledNum = mulU64(frac.num, ScaleFactor)
  let divRes = divModBig(scaledNum, frac.den)
  var scaledQuot = divRes.quot
  let twiceRem = mulU64(divRes.rem, 2'u64)
  let cmpHalf = cmpBig(twiceRem, frac.den)
  if cmpHalf > 0 or (cmpHalf == 0 and (scaledQuot and 1'u64) == 1'u64):
    inc scaledQuot
  let finalInt = cand.quotSum + int64(scaledQuot div ScaleFactor)
  let finalFrac = scaledQuot mod ScaleFactor
  var fracDigits = newString(6)
  var remDigits = finalFrac
  for i in countdown(5, 0):
    fracDigits[i] = char(ord('0') + int(remDigits mod 10'u64))
    remDigits = remDigits div 10'u64
  result = $finalInt & "." & fracDigits & "\n"

proc mergeSortHalf(leftIdx, rightIdx: int) =
  let span = rightIdx - leftIdx
  if span <= 1:
    return
  if span <= 16:
    for i in (leftIdx + 1)..<rightIdx:
      let keyVec = sortedVecs[i]
      var j = i - 1
      while j >= leftIdx:
        let curVec = sortedVecs[j]
        let crossVal = keyVec.x * curVec.y - keyVec.y * curVec.x
        if crossVal > 0'i64:
          sortedVecs[j + 1] = curVec
          dec j
        else:
          break
      sortedVecs[j + 1] = keyVec
    return
  let midIdx = (leftIdx + rightIdx) shr 1
  mergeSortHalf(leftIdx, midIdx)
  mergeSortHalf(midIdx, rightIdx)
  var leftPos = leftIdx
  var rightPos = midIdx
  var writePos = leftIdx
  while leftPos < midIdx and rightPos < rightIdx:
    let leftVec = sortedVecs[leftPos]
    let rightVec = sortedVecs[rightPos]
    if leftVec.x * rightVec.y - leftVec.y * rightVec.x > 0'i64:
      scratchVecs[writePos] = leftVec
      inc leftPos
    else:
      scratchVecs[writePos] = rightVec
      inc rightPos
    inc writePos
  while leftPos < midIdx:
    scratchVecs[writePos] = sortedVecs[leftPos]
    inc leftPos
    inc writePos
  while rightPos < rightIdx:
    scratchVecs[writePos] = sortedVecs[rightPos]
    inc rightPos
    inc writePos
  for i in leftIdx..<rightIdx:
    sortedVecs[i] = scratchVecs[i]

proc solveCase(countK: int) =
  let stepSize = countK + 1
  let totalVecs = 4 * stepSize
  let pointCount = totalVecs + 1
  var hasVal = false
  for i in 0..<pointCount:
    let x = nextInt64(hasVal)
    let y = nextInt64(hasVal)
    points[i] = Point(x: x, y: y)
  var foundAny = false
  var bestCand: Candidate
  for centerIdx in 0..<pointCount:
    let centerPt = points[centerIdx]
    var upperCount = 0
    for i in 0..<pointCount:
      if i == centerIdx:
        continue
      let dx = points[i].x - centerPt.x
      let dy = points[i].y - centerPt.y
      if dy > 0'i64 or (dy == 0'i64 and dx > 0'i64):
        sortedVecs[upperCount] = Point(x: dx, y: dy)
        inc upperCount
    var writeIdx = upperCount
    for i in 0..<pointCount:
      if i == centerIdx:
        continue
      let dx = points[i].x - centerPt.x
      let dy = points[i].y - centerPt.y
      if not (dy > 0'i64 or (dy == 0'i64 and dx > 0'i64)):
        sortedVecs[writeIdx] = Point(x: dx, y: dy)
        inc writeIdx
    mergeSortHalf(0, upperCount)
    mergeSortHalf(upperCount, totalVecs)
    for startIdx in 0..<stepSize:
      let vec0 = sortedVecs[startIdx]
      let vec1 = sortedVecs[startIdx + stepSize]
      let cross0 = vec0.x * vec1.y - vec0.y * vec1.x
      if cross0 <= 0'i64:
        continue
      let vec2 = sortedVecs[startIdx + stepSize + stepSize]
      let cross1 = vec1.x * vec2.y - vec1.y * vec2.x
      if cross1 <= 0'i64:
        continue
      let vec3 = sortedVecs[startIdx + stepSize + stepSize + stepSize]
      let cross2 = vec2.x * vec3.y - vec2.y * vec3.x
      if cross2 <= 0'i64:
        continue
      let cross3 = vec3.x * vec0.y - vec3.y * vec0.x
      if cross3 <= 0'i64:
        continue
      let dot0 = vec0.x * vec1.x + vec0.y * vec1.y
      let dot1 = vec1.x * vec2.x + vec1.y * vec2.y
      let dot2 = vec2.x * vec3.x + vec2.y * vec3.y
      let dot3 = vec3.x * vec0.x + vec3.y * vec0.y
      let num0 = uint64(if dot0 < 0'i64: -dot0 else: dot0)
      let num1 = uint64(if dot1 < 0'i64: -dot1 else: dot1)
      let num2 = uint64(if dot2 < 0'i64: -dot2 else: dot2)
      let num3 = uint64(if dot3 < 0'i64: -dot3 else: dot3)
      let den0 = uint64(cross0)
      let den1 = uint64(cross1)
      let den2 = uint64(cross2)
      let den3 = uint64(cross3)
      let q0 = int64(num0 div den0)
      let q1 = int64(num1 div den1)
      let q2 = int64(num2 div den2)
      let q3 = int64(num3 div den3)
      let r0 = num0 mod den0
      let r1 = num1 mod den1
      let r2 = num2 mod den2
      let r3 = num3 mod den3
      let cand = Candidate(
        quotSum: q0 + q1 + q2 + q3,
        fracApprox: float64(r0) / float64(den0) + float64(r1) / float64(den1) +
          float64(r2) / float64(den2) + float64(r3) / float64(den3),
        rems: [r0, r1, r2, r3],
        dens: [den0, den1, den2, den3]
      )
      if not foundAny or isBetter(cand, bestCand):
        bestCand = cand
        foundAny = true
  if foundAny:
    appendText(formatCandidate(bestCand))
  else:
    appendText("Impossible\n")

proc main() =
  var hasVal = false
  let caseCount = int(nextInt64(hasVal))
  if not hasVal or caseCount <= 0:
    return
  for i in 1..caseCount:
    let countK = int(nextInt64(hasVal))
    if not hasVal:
      break
    solveCase(countK)
  flushOutput()

main()
