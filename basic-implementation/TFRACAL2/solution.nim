{.push checks: off.}
{.passC: "-O3".}

const
  FlushBlockBytes = 1 shl 18
  ReadChunkBytes = 1 shl 16
  FirstDigitValue = 48
  LimbBaseU64 = 1000000000'u64
  LimbDigits = 9
  KaratsubaThreshold = 32
  MaxSignedLimbRatio = 1000000000'u64

type
  BigInt = seq[uint32]
  Fraction = object
    num: BigInt
    den: BigInt
  Equation = object
    nameStart: int
    nameLen: int
    exprStart: int
    exprEnd: int
    varId: int
  TrieNode = object
    children: array[4, int]
    varId: int

var
  inputData: string
  outputBuffer: string
  trieNodes: seq[TrieNode]
  equations: seq[Equation]
  values: seq[Fraction]
  evalStack: seq[Fraction]
  dfsStack: seq[tuple[nodeIdx: int, nextBranch: int]]

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc maybeFlush() =
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc readAllInput() =
  var chunk = newString(ReadChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], ReadChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = inputData.len
    inputData.setLen(prevLen + bytesRead)
    copyMem(addr inputData[prevLen], addr chunk[0], bytesRead)

proc trimBig(value: var BigInt) =
  var newLen = value.len
  while newLen > 0 and value[newLen - 1] == 0'u32:
    dec newLen
  value.setLen(newLen)

proc makeZero(): BigInt =
  result = @[]

proc makeOne(): BigInt =
  result = @[1'u32]

proc makeFromU64(number: uint64): BigInt =
  if number == 0'u64:
    return makeZero()
  var remaining = number
  while remaining > 0'u64:
    let nextVal = remaining div LimbBaseU64
    result.add(uint32(remaining - nextVal * LimbBaseU64))
    remaining = nextVal

proc isOne(value: BigInt): bool =
  value.len == 1 and value[0] == 1'u32

proc isZero(value: BigInt): bool =
  value.len == 0

proc toU64(value: BigInt): uint64 =
  if value.len == 0:
    return 0'u64
  if value.len == 1:
    return uint64(value[0])
  return uint64(value[1]) * LimbBaseU64 + uint64(value[0])

proc cmpBig(left: BigInt, right: BigInt): int =
  if left.len != right.len:
    return (if left.len < right.len: -1 else: 1)
  for idx in countdown(left.len - 1, 0):
    if left[idx] != right[idx]:
      return (if left[idx] < right[idx]: -1 else: 1)
  return 0

proc sameBig(left: BigInt, right: BigInt): bool =
  if left.len != right.len:
    return false
  for idx in 0 ..< left.len:
    if left[idx] != right[idx]:
      return false
  return true

proc parseBigSlice(startPos: int, endPos: int): BigInt =
  var firstNonZero = startPos
  while firstNonZero < endPos and inputData[firstNonZero] == '0':
    inc firstNonZero
  if firstNonZero >= endPos:
    return makeZero()
  let digitCount = endPos - firstNonZero
  let limbCount = (digitCount + LimbDigits - 1) div LimbDigits
  result.setLen(limbCount)
  var pos = endPos
  var limbIdx = 0
  while pos > firstNonZero:
    var chunkStart = pos - LimbDigits
    if chunkStart < firstNonZero:
      chunkStart = firstNonZero
    var limbVal = 0'u32
    for idx in chunkStart ..< pos:
      limbVal = limbVal * 10'u32 + uint32(int(inputData[idx]) - FirstDigitValue)
    result[limbIdx] = limbVal
    inc limbIdx
    pos = chunkStart
  trimBig(result)

proc bigAdd(left: BigInt, right: BigInt): BigInt =
  let maxLen = (if left.len >= right.len: left.len else: right.len)
  if maxLen == 0:
    return makeZero()
  result.setLen(maxLen)
  var carry = 0'u64
  for idx in 0 ..< maxLen:
    var total = carry
    if idx < left.len:
      total = total + uint64(left[idx])
    if idx < right.len:
      total = total + uint64(right[idx])
    if total >= LimbBaseU64:
      result[idx] = uint32(total - LimbBaseU64)
      carry = 1'u64
    else:
      result[idx] = uint32(total)
      carry = 0'u64
  if carry > 0'u64:
    result.add(uint32(carry))

proc bigSub(left: BigInt, right: BigInt): BigInt =
  let leftLen = left.len
  let rightLen = right.len
  if leftLen == 0:
    return makeZero()
  result.setLen(leftLen)
  var borrow = 0'i64
  for idx in 0 ..< leftLen:
    var diff = int64(left[idx]) - borrow
    if idx < rightLen:
      diff = diff - int64(right[idx])
    if diff < 0'i64:
      result[idx] = uint32(diff + int64(LimbBaseU64))
      borrow = 1'i64
    else:
      result[idx] = uint32(diff)
      borrow = 0'i64
  trimBig(result)

proc bigMulSmall(left: BigInt, factor: uint32): BigInt =
  if factor == 0'u32 or left.len == 0:
    return makeZero()
  if factor == 1'u32:
    return left
  let leftLen = left.len
  let factor64 = uint64(factor)
  result.setLen(leftLen)
  var carry = 0'u64
  for idx in 0 ..< leftLen:
    let prod = uint64(left[idx]) * factor64 + carry
    let nextCarry = prod div LimbBaseU64
    result[idx] = uint32(prod - nextCarry * LimbBaseU64)
    carry = nextCarry
  if carry > 0'u64:
    result.add(uint32(carry))

proc bigMulU64(left: BigInt, factor: uint64): BigInt =
  if factor == 0'u64 or left.len == 0:
    return makeZero()
  if factor == 1'u64:
    return left
  if factor < LimbBaseU64:
    return bigMulSmall(left, uint32(factor))
  let lowPart = factor mod LimbBaseU64
  let highPart = factor div LimbBaseU64
  let leftLen = left.len
  result.setLen(leftLen + 2)
  var carry = 0'u64
  for idx in 0 ..< leftLen:
    let limb = uint64(left[idx])
    let prodLow = limb * lowPart + uint64(result[idx]) + carry
    let nextCarryLow = prodLow div LimbBaseU64
    result[idx] = uint32(prodLow - nextCarryLow * LimbBaseU64)
    carry = nextCarryLow
    let prodHigh = limb * highPart + uint64(result[idx + 1])
    let nextCarryHigh = prodHigh div LimbBaseU64
    result[idx + 1] = uint32(prodHigh - nextCarryHigh * LimbBaseU64)
    if nextCarryHigh > 0'u64:
      var propIdx = idx + 2
      var propCarry = nextCarryHigh
      while propCarry > 0'u64:
        if propIdx >= result.len:
          result.add(0'u32)
        let propSum = uint64(result[propIdx]) + propCarry
        let propNext = propSum div LimbBaseU64
        result[propIdx] = uint32(propSum - propNext * LimbBaseU64)
        propCarry = propNext
        inc propIdx
  var carryIdx = leftLen
  while carry > 0'u64:
    if carryIdx >= result.len:
      result.add(0'u32)
    let propSum = uint64(result[carryIdx]) + carry
    let propNext = propSum div LimbBaseU64
    result[carryIdx] = uint32(propSum - propNext * LimbBaseU64)
    carry = propNext
    inc carryIdx
  trimBig(result)

proc bigMulSchool(left: BigInt, right: BigInt): BigInt =
  let leftLen = left.len
  let rightLen = right.len
  if leftLen == 0 or rightLen == 0:
    return makeZero()
  result.setLen(leftLen + rightLen)
  for leftIdx in 0 ..< leftLen:
    let leftLimb = uint64(left[leftIdx])
    if leftLimb == 0'u64:
      continue
    var carry = 0'u64
    for rightIdx in 0 ..< rightLen:
      let targetIdx = leftIdx + rightIdx
      let total = uint64(result[targetIdx]) + leftLimb * uint64(right[rightIdx]) + carry
      let nextCarry = total div LimbBaseU64
      result[targetIdx] = uint32(total - nextCarry * LimbBaseU64)
      carry = nextCarry
    var carryIdx = leftIdx + rightLen
    while carry > 0'u64:
      let total = uint64(result[carryIdx]) + carry
      let nextCarry = total div LimbBaseU64
      result[carryIdx] = uint32(total - nextCarry * LimbBaseU64)
      carry = nextCarry
      inc carryIdx
  trimBig(result)

proc sliceBig(value: BigInt, startIdx: int, endIdx: int): BigInt =
  if startIdx >= value.len or startIdx >= endIdx:
    return makeZero()
  let clampedEnd = (if endIdx < value.len: endIdx else: value.len)
  let length = clampedEnd - startIdx
  result.setLen(length)
  for idx in 0 ..< length:
    result[idx] = value[startIdx + idx]
  trimBig(result)

proc addShifted(target: var BigInt, addend: BigInt, shiftLimbs: int) =
  if addend.len == 0:
    return
  let neededLen = addend.len + shiftLimbs
  if target.len < neededLen:
    target.setLen(neededLen)
  var carry = 0'u64
  for idx in 0 ..< addend.len:
    let targetIdx = idx + shiftLimbs
    let total = uint64(target[targetIdx]) + uint64(addend[idx]) + carry
    if total >= LimbBaseU64:
      target[targetIdx] = uint32(total - LimbBaseU64)
      carry = 1'u64
    else:
      target[targetIdx] = uint32(total)
      carry = 0'u64
  var carryIdx = addend.len + shiftLimbs
  while carry > 0'u64:
    if carryIdx >= target.len:
      target.add(0'u32)
    let total = uint64(target[carryIdx]) + carry
    if total >= LimbBaseU64:
      target[carryIdx] = uint32(total - LimbBaseU64)
      carry = 1'u64
    else:
      target[carryIdx] = uint32(total)
      carry = 0'u64
    inc carryIdx

proc bigMul(left: BigInt, right: BigInt): BigInt =
  let leftLen = left.len
  let rightLen = right.len
  if leftLen == 0 or rightLen == 0:
    return makeZero()
  if leftLen == 1:
    return bigMulSmall(right, left[0])
  if rightLen == 1:
    return bigMulSmall(left, right[0])
  if leftLen < KaratsubaThreshold or rightLen < KaratsubaThreshold:
    return bigMulSchool(left, right)
  if leftLen * 2 < rightLen:
    var chunkPos = 0
    while chunkPos < rightLen:
      let chunk = sliceBig(right, chunkPos, chunkPos + leftLen)
      let partProd = bigMul(left, chunk)
      addShifted(result, partProd, chunkPos)
      chunkPos = chunkPos + leftLen
    trimBig(result)
    return
  if rightLen * 2 < leftLen:
    return bigMul(right, left)
  let maxLen = (if leftLen >= rightLen: leftLen else: rightLen)
  let halfLen = (maxLen + 1) div 2
  let leftLow = sliceBig(left, 0, halfLen)
  let leftHigh = sliceBig(left, halfLen, leftLen)
  let rightLow = sliceBig(right, 0, halfLen)
  let rightHigh = sliceBig(right, halfLen, rightLen)
  let lowProd = bigMul(leftLow, rightLow)
  let highProd = bigMul(leftHigh, rightHigh)
  let leftSum = bigAdd(leftLow, leftHigh)
  let rightSum = bigAdd(rightLow, rightHigh)
  let crossProd = bigMul(leftSum, rightSum)
  let middleTemp = bigSub(crossProd, lowProd)
  let middleProd = bigSub(middleTemp, highProd)
  result = lowProd
  addShifted(result, middleProd, halfLen)
  addShifted(result, highProd, halfLen * 2)
  trimBig(result)

proc bigDivModSmall(dividend: BigInt, divisor: uint32): tuple[quot: BigInt, rem: uint32] =
  let length = dividend.len
  if length == 0:
    return (makeZero(), 0'u32)
  if divisor == 1'u32:
    return (dividend, 0'u32)
  var quot: BigInt
  quot.setLen(length)
  var rem = 0'u64
  let divisor64 = uint64(divisor)
  for idx in countdown(length - 1, 0):
    let current = rem * LimbBaseU64 + uint64(dividend[idx])
    let limbQuot = current div divisor64
    quot[idx] = uint32(limbQuot)
    rem = current - limbQuot * divisor64
  trimBig(quot)
  return (quot, uint32(rem))

proc bigDivMod(dividend: BigInt, divisor: BigInt): tuple[quot: BigInt, rem: BigInt] =
  let cmpVal = cmpBig(dividend, divisor)
  if cmpVal < 0:
    return (makeZero(), dividend)
  if cmpVal == 0:
    return (makeOne(), makeZero())
  if divisor.len == 1:
    let smallRes = bigDivModSmall(dividend, divisor[0])
    var remVal: BigInt
    if smallRes.rem != 0'u32:
      remVal = @[smallRes.rem]
    return (smallRes.quot, remVal)
  let divLen = divisor.len
  let quotLen = dividend.len - divLen
  let normFactor = uint32(LimbBaseU64 div (uint64(divisor[divLen - 1]) + 1'u64))
  var normU = bigMulSmall(dividend, normFactor)
  let normV = bigMulSmall(divisor, normFactor)
  normU.setLen(dividend.len + 1)
  var quot: BigInt
  quot.setLen(quotLen + 1)
  let topDivisor = uint64(normV[divLen - 1])
  let secondDivisor = uint64(normV[divLen - 2])
  for j in countdown(quotLen, 0):
    let topPair = uint64(normU[j + divLen]) * LimbBaseU64 + uint64(normU[j + divLen - 1])
    var qHat = topPair div topDivisor
    var rHat = topPair - qHat * topDivisor
    while qHat >= LimbBaseU64 or (qHat * secondDivisor > rHat * LimbBaseU64 + uint64(normU[j + divLen - 2])):
      dec qHat
      rHat = rHat + topDivisor
      if rHat >= LimbBaseU64:
        break
    var carry = 0'u64
    for i in 0 ..< divLen:
      let prod = qHat * uint64(normV[i]) + carry
      let subCarry = prod div LimbBaseU64
      let subLimb = prod - subCarry * LimbBaseU64
      carry = subCarry
      if uint64(normU[j + i]) >= subLimb:
        normU[j + i] = uint32(uint64(normU[j + i]) - subLimb)
      else:
        normU[j + i] = uint32(uint64(normU[j + i]) + LimbBaseU64 - subLimb)
        inc carry
    if uint64(normU[j + divLen]) < carry:
      dec qHat
      var addCarry = 0'u64
      for i in 0 ..< divLen:
        let sumVal = uint64(normU[j + i]) + uint64(normV[i]) + addCarry
        if sumVal >= LimbBaseU64:
          normU[j + i] = uint32(sumVal - LimbBaseU64)
          addCarry = 1'u64
        else:
          normU[j + i] = uint32(sumVal)
          addCarry = 0'u64
      normU[j + divLen] = uint32(uint64(normU[j + divLen]) + addCarry - carry)
    else:
      normU[j + divLen] = uint32(uint64(normU[j + divLen]) - carry)
    quot[j] = uint32(qHat)
  trimBig(quot)
  normU.setLen(divLen)
  trimBig(normU)
  let unnormRem = bigDivModSmall(normU, normFactor).quot
  return (quot, unnormRem)

proc bigDivExact(dividend: BigInt, divisor: BigInt): BigInt =
  if isOne(divisor):
    return dividend
  if sameBig(dividend, divisor):
    return makeOne()
  if divisor.len == 1:
    return bigDivModSmall(dividend, divisor[0]).quot
  return bigDivMod(dividend, divisor).quot

proc gcdU64(first: uint64, second: uint64): uint64 =
  var xVal = first
  var yVal = second
  while yVal != 0'u64:
    let nextVal = xVal mod yVal
    xVal = yVal
    yVal = nextVal
  return xVal

proc linearCombSigned(left: BigInt, right: BigInt, coeffLeft: int64, coeffRight: int64): BigInt =
  let leftNeg = coeffLeft < 0'i64
  let rightNeg = coeffRight < 0'i64
  let absLeft = uint64(if leftNeg: -coeffLeft else: coeffLeft)
  let absRight = uint64(if rightNeg: -coeffRight else: coeffRight)
  let termLeft = bigMulU64(left, absLeft)
  let termRight = bigMulU64(right, absRight)
  if leftNeg == rightNeg:
    return bigAdd(termLeft, termRight)
  if leftNeg:
    return bigSub(termRight, termLeft)
  return bigSub(termLeft, termRight)

proc bigGcd(first: BigInt, second: BigInt): BigInt =
  var uVal = first
  var vVal = second
  if cmpBig(uVal, vVal) < 0:
    swap(uVal, vVal)
  while not isZero(vVal):
    if isOne(vVal):
      return makeOne()
    if uVal.len <= 2:
      return makeFromU64(gcdU64(toU64(uVal), toU64(vVal)))
    if uVal.len != vVal.len:
      let rem = bigDivMod(uVal, vVal).rem
      uVal = vVal
      vVal = rem
      continue
    let topU = int64(uint64(uVal[uVal.len - 1]) * LimbBaseU64 + uint64(uVal[uVal.len - 2]))
    let topV = int64(uint64(vVal[vVal.len - 1]) * LimbBaseU64 + uint64(vVal[vVal.len - 2]))
    var xVal = topU
    var yVal = topV
    var matA = 1'i64
    var matB = 0'i64
    var matC = 0'i64
    var matD = 1'i64
    while true:
      let den1 = yVal + matC
      let den2 = yVal + matD
      if den1 <= 0'i64 or den2 <= 0'i64:
        break
      let quot1 = (xVal + matA) div den1
      let quot2 = (xVal + matB) div den2
      if quot1 != quot2 or quot1 < 0'i64 or uint64(quot1) > MaxSignedLimbRatio:
        break
      let nextMatA = matC
      let nextMatB = matD
      let nextMatC = matA - quot1 * matC
      let nextMatD = matB - quot1 * matD
      matA = nextMatA
      matB = nextMatB
      matC = nextMatC
      matD = nextMatD
      let nextX = yVal
      let nextY = xVal - quot1 * yVal
      xVal = nextX
      yVal = nextY
    if matB == 0'i64:
      let rem = bigDivMod(uVal, vVal).rem
      uVal = vVal
      vVal = rem
    else:
      let nextU = linearCombSigned(uVal, vVal, matA, matB)
      let nextV = linearCombSigned(uVal, vVal, matC, matD)
      uVal = nextU
      vVal = nextV
  return uVal

proc sameFrac(left: Fraction, right: Fraction): bool =
  sameBig(left.num, right.num) and sameBig(left.den, right.den)

proc makeReducedFrac(num: BigInt, den: BigInt): Fraction =
  if isZero(num):
    return Fraction(num: makeZero(), den: makeOne())
  if sameBig(num, den):
    return Fraction(num: makeOne(), den: makeOne())
  let factor = bigGcd(num, den)
  if isOne(factor):
    return Fraction(num: num, den: den)
  return Fraction(num: bigDivExact(num, factor), den: bigDivExact(den, factor))

proc fracAdd(left: Fraction, right: Fraction): Fraction =
  if isZero(left.num):
    return right
  if isZero(right.num):
    return left
  if sameBig(left.den, right.den):
    let sumNum = bigAdd(left.num, right.num)
    return makeReducedFrac(sumNum, left.den)
  let denGcd = bigGcd(left.den, right.den)
  if isOne(denGcd):
    let sumNum = bigAdd(bigMul(left.num, right.den), bigMul(right.num, left.den))
    let newDen = bigMul(left.den, right.den)
    return Fraction(num: sumNum, den: newDen)
  let leftDenPart = bigDivExact(left.den, denGcd)
  let rightDenPart = bigDivExact(right.den, denGcd)
  let sumNum = bigAdd(bigMul(left.num, rightDenPart), bigMul(right.num, leftDenPart))
  let cancelGcd = bigGcd(sumNum, denGcd)
  if isOne(cancelGcd):
    return Fraction(num: sumNum, den: bigMul(leftDenPart, right.den))
  let finalNum = bigDivExact(sumNum, cancelGcd)
  let reducedGcd = bigDivExact(denGcd, cancelGcd)
  let finalDen = bigMul(bigMul(leftDenPart, rightDenPart), reducedGcd)
  return Fraction(num: finalNum, den: finalDen)

proc fracMul(left: Fraction, right: Fraction): Fraction =
  if isZero(left.num) or isZero(right.num):
    return Fraction(num: makeZero(), den: makeOne())
  if sameFrac(left, Fraction(num: makeOne(), den: makeOne())):
    return right
  if sameFrac(right, Fraction(num: makeOne(), den: makeOne())):
    return left
  let crossOne = bigGcd(left.num, right.den)
  let crossTwo = bigGcd(right.num, left.den)
  let leftNum = bigDivExact(left.num, crossOne)
  let rightDen = bigDivExact(right.den, crossOne)
  let rightNum = bigDivExact(right.num, crossTwo)
  let leftDen = bigDivExact(left.den, crossTwo)
  return Fraction(num: bigMul(leftNum, rightNum), den: bigMul(leftDen, rightDen))

proc fracDiv(left: Fraction, right: Fraction): Fraction =
  if isZero(left.num):
    return Fraction(num: makeZero(), den: makeOne())
  if sameFrac(left, right):
    return Fraction(num: makeOne(), den: makeOne())
  let invRight = Fraction(num: right.den, den: right.num)
  return fracMul(left, invRight)

proc charToBranch(ch: char): int =
  case ch
  of 'a': 0
  of 'c': 1
  of 'g': 2
  of 't': 3
  else: -1

proc newTrieNode(): int =
  result = trieNodes.len
  trieNodes.add(TrieNode(children: [-1, -1, -1, -1], varId: -1))

proc insertTrieVar(startPos: int, nameLen: int, varId: int) =
  var nodeIdx = 0
  for offset in 0 ..< nameLen:
    let branch = charToBranch(inputData[startPos + offset])
    var nextIdx = trieNodes[nodeIdx].children[branch]
    if nextIdx < 0:
      nextIdx = newTrieNode()
      trieNodes[nodeIdx].children[branch] = nextIdx
    nodeIdx = nextIdx
  trieNodes[nodeIdx].varId = varId

proc lookupTrieVar(startPos: int, nameLen: int): int =
  var nodeIdx = 0
  for offset in 0 ..< nameLen:
    let branch = charToBranch(inputData[startPos + offset])
    nodeIdx = trieNodes[nodeIdx].children[branch]
  return trieNodes[nodeIdx].varId

proc appendBigInt(value: BigInt) =
  if value.len == 0:
    outputBuffer.add('0')
    return
  outputBuffer.add($value[value.len - 1])
  var digits: array[LimbDigits, char]
  for idx in countdown(value.len - 2, 0):
    var rem = value[idx]
    for digitIdx in countdown(LimbDigits - 1, 0):
      let nextVal = rem div 10'u32
      digits[digitIdx] = char(FirstDigitValue + int(rem - nextVal * 10'u32))
      rem = nextVal
    for digitIdx in 0 ..< LimbDigits:
      outputBuffer.add(digits[digitIdx])

proc emitTrieSorted(rootIdx: int) =
  dfsStack.setLen(0)
  dfsStack.add((rootIdx, 0))
  while dfsStack.len > 0:
    let frameIdx = dfsStack.len - 1
    let nodeIdx = dfsStack[frameIdx].nodeIdx
    let branch = dfsStack[frameIdx].nextBranch
    if branch == 0:
      let varId = trieNodes[nodeIdx].varId
      if varId >= 0:
        let eq = equations[varId]
        for offset in 0 ..< eq.nameLen:
          outputBuffer.add(inputData[eq.nameStart + offset])
        outputBuffer.add(' ')
        appendBigInt(values[varId].num)
        outputBuffer.add(' ')
        appendBigInt(values[varId].den)
        outputBuffer.add('\n')
        maybeFlush()
    if branch >= 4:
      dfsStack.setLen(frameIdx)
    else:
      dfsStack[frameIdx].nextBranch = branch + 1
      let childIdx = trieNodes[nodeIdx].children[branch]
      if childIdx >= 0:
        dfsStack.add((childIdx, 0))

proc evalEquation(eq: Equation): Fraction =
  let exprStart = eq.exprStart
  let exprEnd = eq.exprEnd
  if inputData[exprStart] != '_':
    var slashPos = exprStart
    while slashPos < exprEnd and inputData[slashPos] != '/':
      inc slashPos
    let numVal = parseBigSlice(exprStart, slashPos)
    let denVal = parseBigSlice(slashPos + 1, exprEnd)
    return makeReducedFrac(numVal, denVal)
  evalStack.setLen(0)
  var pos = exprStart
  while pos < exprEnd:
    let ch = inputData[pos]
    if ch == '_':
      inc pos
      let nameStart = pos
      while pos < exprEnd and inputData[pos] != '_' and inputData[pos] != '+' and inputData[pos] != '*' and inputData[pos] != '/':
        inc pos
      let varId = lookupTrieVar(nameStart, pos - nameStart)
      evalStack.add(values[varId])
    else:
      let topIdx = evalStack.len - 1
      let rhsVal = evalStack[topIdx]
      let lhsVal = evalStack[topIdx - 1]
      if ch == '+':
        evalStack[topIdx - 1] = fracAdd(lhsVal, rhsVal)
      elif ch == '*':
        evalStack[topIdx - 1] = fracMul(lhsVal, rhsVal)
      else:
        evalStack[topIdx - 1] = fracDiv(lhsVal, rhsVal)
      evalStack.setLen(topIdx)
      inc pos
  return evalStack[0]

proc solveCase(caseIdStart: int, caseIdEnd: int) =
  let eqCount = equations.len
  values.setLen(eqCount)
  for eqIdx in countdown(eqCount - 1, 0):
    values[eqIdx] = evalEquation(equations[eqIdx])
  outputBuffer.add("case ")
  for pos in caseIdStart ..< caseIdEnd:
    outputBuffer.add(inputData[pos])
  outputBuffer.add(" Y\n")
  emitTrieSorted(0)
  maybeFlush()

proc isSpaceChar(ch: char): bool =
  ch == ' ' or ch == '\t' or ch == '\r'

proc main() =
  readAllInput()
  let totalLen = inputData.len
  var scanPos = 0
  var hasCase = false
  var caseIdStart = 0
  var caseIdEnd = 0
  trieNodes.setLen(0)
  discard newTrieNode()
  while scanPos < totalLen:
    var lineEnd = scanPos
    while lineEnd < totalLen and inputData[lineEnd] != '\n':
      inc lineEnd
    var lineStart = scanPos
    var trimmedEnd = lineEnd
    while lineStart < trimmedEnd and isSpaceChar(inputData[lineStart]):
      inc lineStart
    while trimmedEnd > lineStart and isSpaceChar(inputData[trimmedEnd - 1]):
      dec trimmedEnd
    if lineStart < trimmedEnd:
      if trimmedEnd - lineStart >= 4 and inputData[lineStart] == 'c' and inputData[lineStart + 1] == 'a' and inputData[lineStart + 2] == 's' and inputData[lineStart + 3] == 'e' and (lineStart + 4 == trimmedEnd or isSpaceChar(inputData[lineStart + 4])):
        if hasCase:
          solveCase(caseIdStart, caseIdEnd)
        var idStart = lineStart + 4
        while idStart < trimmedEnd and isSpaceChar(inputData[idStart]):
          inc idStart
        var idEnd = idStart
        while idEnd < trimmedEnd and not isSpaceChar(inputData[idEnd]):
          inc idEnd
        caseIdStart = idStart
        caseIdEnd = idEnd
        hasCase = true
        equations.setLen(0)
        trieNodes.setLen(0)
        discard newTrieNode()
      else:
        var equalPos = lineStart
        while equalPos < trimmedEnd and inputData[equalPos] != '=':
          inc equalPos
        if equalPos < trimmedEnd:
          var nameEnd = equalPos
          while nameEnd > lineStart and isSpaceChar(inputData[nameEnd - 1]):
            dec nameEnd
          var exprStart = equalPos + 1
          while exprStart < trimmedEnd and isSpaceChar(inputData[exprStart]):
            inc exprStart
          let varId = equations.len
          let nameLen = nameEnd - lineStart
          equations.add(Equation(nameStart: lineStart, nameLen: nameLen, exprStart: exprStart, exprEnd: trimmedEnd, varId: varId))
          insertTrieVar(lineStart, nameLen, varId)
    scanPos = lineEnd + 1
  if hasCase:
    solveCase(caseIdStart, caseIdEnd)
  flushOutput()

main()
