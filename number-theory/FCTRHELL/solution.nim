{.push checks: off.}
{.passC: "-O3".}

const
  ChunkBase = 1_000_000_000'i64
  MaxBigBase = 9_000_000_000'i64
  MaxPrimeLimit = 31622
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FlushMargin = 1100
  FirstDigitCode = 48

type
  BigNum = object
    limbs: array[120, int64]
    count: int

  Factor = object
    prime: int64
    exp: int64
    weight: int64

var
  smallPrimes: array[3500, int32]
  smallPrimeCount: int
  isComposite: array[MaxPrimeLimit + 1, bool]
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int
  digitChars: array[1050, char]

proc initTables() =
  var cand = 2
  while cand * cand <= MaxPrimeLimit:
    if not isComposite[cand]:
      var mult = cand * cand
      while mult <= MaxPrimeLimit:
        isComposite[mult] = true
        mult += cand
    inc cand
  for candVal in 2 .. MaxPrimeLimit:
    if not isComposite[candVal]:
      smallPrimes[smallPrimeCount] = int32(candVal)
      inc smallPrimeCount

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - FirstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc readBigNumber(num: var BigNum; decimalDigits: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var digitLen = 0
  while ch == '0':
    if not nextByte(ch):
      ch = '\0'
      break
  while ch >= '0' and ch <= '9':
    digitChars[digitLen] = ch
    inc digitLen
    if not nextByte(ch):
      break
  if digitLen == 0:
    num.count = 0
    decimalDigits = 1
    return true
  decimalDigits = digitLen
  var chunkIdx = 0
  var endPos = digitLen
  while endPos > 0:
    var startPos = endPos - 9
    if startPos < 0:
      startPos = 0
    var chunkVal = 0'i64
    for pos in startPos ..< endPos:
      chunkVal = chunkVal * 10'i64 + int64(ord(digitChars[pos]) - FirstDigitCode)
    num.limbs[chunkIdx] = chunkVal
    inc chunkIdx
    endPos = startPos
  num.count = chunkIdx
  while num.count > 0 and num.limbs[num.count - 1] == 0:
    dec num.count
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendInt64Line(value: int64) =
  if outputPos + FlushMargin > OutputBufSize:
    flushOutput()
  if value == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
  var revDigits: array[24, char]
  var count = 0
  var rem = value
  while rem > 0:
    let quot = rem div 10'i64
    revDigits[count] = char(FirstDigitCode + int(rem - quot * 10'i64))
    inc count
    rem = quot
  while count > 0:
    dec count
    outputBuf[outputPos] = revDigits[count]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc appendBigLine(num: BigNum) =
  if outputPos + FlushMargin > OutputBufSize:
    flushOutput()
  if num.count == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
  var revDigits: array[12, char]
  let topLimb = num.limbs[num.count - 1]
  var rem = topLimb
  var count = 0
  while rem > 0:
    let quot = rem div 10'i64
    revDigits[count] = char(FirstDigitCode + int(rem - quot * 10'i64))
    inc count
    rem = quot
  while count > 0:
    dec count
    outputBuf[outputPos] = revDigits[count]
    inc outputPos
  var idx = num.count - 2
  while idx >= 0:
    var limb = num.limbs[idx]
    for off in 0 .. 8:
      let quot = limb div 10'i64
      revDigits[off] = char(FirstDigitCode + int(limb - quot * 10'i64))
      limb = quot
    var off = 8
    while off >= 0:
      outputBuf[outputPos] = revDigits[off]
      inc outputPos
      dec off
    dec idx
  outputBuf[outputPos] = '\n'
  inc outputPos

proc trimBig(num: var BigNum) =
  while num.count > 0 and num.limbs[num.count - 1] == 0:
    dec num.count

proc compareBig(left: BigNum; right: BigNum): int =
  if left.count != right.count:
    return (if left.count < right.count: -1 else: 1)
  var idx = left.count - 1
  while idx >= 0:
    if left.limbs[idx] != right.limbs[idx]:
      return (if left.limbs[idx] < right.limbs[idx]: -1 else: 1)
    dec idx
  return 0

proc subSmall(src: BigNum; val: int64; dst: var BigNum): bool =
  var borrow = val
  dst.count = src.count
  for idx in 0 ..< src.count:
    let cur = src.limbs[idx] - borrow
    if cur >= 0:
      dst.limbs[idx] = cur
      borrow = 0
    else:
      let need = (-cur + ChunkBase - 1'i64) div ChunkBase
      dst.limbs[idx] = cur + need * ChunkBase
      borrow = need
  if borrow > 0:
    dst.count = 0
    return false
  trimBig(dst)
  return true

proc divSmall(src: BigNum; divisor: int64; dst: var BigNum) =
  var rem = 0'i64
  dst.count = src.count
  var idx = src.count - 1
  while idx >= 0:
    let combined = rem * ChunkBase + src.limbs[idx]
    dst.limbs[idx] = combined div divisor
    rem = combined mod divisor
    dec idx
  trimBig(dst)

proc digitSumBaseP(num: BigNum; prime: int64): int64 =
  if prime == 2'i64:
    var binLimbs: array[128, int64]
    var binCount = 0
    var idx = num.count - 1
    while idx >= 0:
      var carry = num.limbs[idx]
      for pos in 0 ..< binCount:
        let combined = binLimbs[pos] * ChunkBase + carry
        binLimbs[pos] = combined and 0xFFFFFFFF'i64
        carry = combined shr 32
      while carry > 0:
        binLimbs[binCount] = carry and 0xFFFFFFFF'i64
        inc binCount
        carry = carry shr 32
      dec idx
    var total = 0'i64
    for pos in 0 ..< binCount:
      var word = uint32(binLimbs[pos])
      while word != 0'u32:
        word = word and (word - 1'u32)
        inc total
    return total

  var bigBase = prime
  var groupSize = 1
  let limit = MaxBigBase div prime
  while bigBase <= limit:
    bigBase = bigBase * prime
    inc groupSize

  var baseLimbs: array[256, int64]
  var baseCount = 0
  var idx = num.count - 1
  while idx >= 0:
    var carry = num.limbs[idx]
    for pos in 0 ..< baseCount:
      let combined = baseLimbs[pos] * ChunkBase + carry
      baseLimbs[pos] = combined mod bigBase
      carry = combined div bigBase
    while carry > 0:
      baseLimbs[baseCount] = carry mod bigBase
      inc baseCount
      carry = carry div bigBase
    dec idx

  var total = 0'i64
  if groupSize == 1:
    for pos in 0 ..< baseCount:
      total += baseLimbs[pos]
  else:
    for pos in 0 ..< baseCount:
      var limb = baseLimbs[pos]
      while limb > 0:
        total += limb mod prime
        limb = limb div prime
  return total

proc factorBase(basePart: int64; expTen: int64; factors: var array[12, Factor]; factorCount: var int) =
  factorCount = 0
  var remBase = basePart
  var expTwo = expTen
  while (remBase and 1'i64) == 0:
    remBase = remBase shr 1
    inc expTwo
  if expTwo > 0:
    factors[factorCount] = Factor(prime: 2'i64, exp: expTwo, weight: expTwo)
    inc factorCount
  var expFive = expTen
  while remBase mod 5'i64 == 0:
    remBase = remBase div 5'i64
    inc expFive
  if expFive > 0:
    factors[factorCount] = Factor(prime: 5'i64, exp: expFive, weight: expFive * 4'i64)
    inc factorCount
  var rem32 = int32(remBase)
  var pIdx = 0
  while pIdx < smallPrimeCount:
    let prime32 = smallPrimes[pIdx]
    if prime32 == 2'i32 or prime32 == 5'i32:
      inc pIdx
      continue
    if int64(prime32) * int64(prime32) > int64(rem32):
      break
    if rem32 mod prime32 == 0'i32:
      var expVal = 0'i64
      while rem32 mod prime32 == 0'i32:
        rem32 = rem32 div prime32
        inc expVal
      let prime64 = int64(prime32)
      factors[factorCount] = Factor(prime: prime64, exp: expVal, weight: (prime64 - 1'i64) * expVal)
      inc factorCount
    inc pIdx
  if rem32 > 1'i32:
    let prime64 = int64(rem32)
    factors[factorCount] = Factor(prime: prime64, exp: 1'i64, weight: prime64 - 1'i64)
    inc factorCount
  for idx in 1 ..< factorCount:
    let key = factors[idx]
    var pos = idx - 1
    while pos >= 0 and factors[pos].weight < key.weight:
      factors[pos + 1] = factors[pos]
      dec pos
    factors[pos + 1] = key

proc solveCase() =
  var num: BigNum
  var decimalDigits = 0
  var basePart = 0'i64
  var expTen = 0'i64
  if not readBigNumber(num, decimalDigits):
    return
  discard readNextInt64(basePart)
  discard readNextInt64(expTen)

  if num.count == 0:
    appendInt64Line(0'i64)
    return

  var factors: array[12, Factor]
  var factorCount = 0
  factorBase(basePart, expTen, factors, factorCount)

  if num.count <= 2:
    var nVal = num.limbs[0]
    if num.count == 2:
      nVal += num.limbs[1] * ChunkBase
    var hasBest = false
    var bestSmall = 0'i64
    for idx in 0 ..< factorCount:
      let prime = factors[idx].prime
      let expVal = factors[idx].exp
      var rem = nVal
      var vpVal = 0'i64
      while rem >= prime:
        rem = rem div prime
        vpVal += rem
      let cand = vpVal div expVal
      if not hasBest or cand < bestSmall:
        bestSmall = cand
        hasBest = true
      if bestSmall == 0:
        break
    appendInt64Line(bestSmall)
    return

  var best: BigNum
  var temp: BigNum
  var quot: BigNum
  var cand: BigNum
  var lowerQuot: BigNum
  var lowerVal: BigNum

  let firstPrime = factors[0].prime
  let firstExp = factors[0].exp
  let firstSum = digitSumBaseP(num, firstPrime)
  discard subSmall(num, firstSum, temp)
  divSmall(temp, firstPrime - 1'i64, quot)
  divSmall(quot, firstExp, best)

  for idx in 1 ..< factorCount:
    let prime = factors[idx].prime
    let expVal = factors[idx].exp
    let digitBound = (if prime >= 10'i64: int64(decimalDigits) else: int64(decimalDigits) * 4'i64)
    discard subSmall(num, 1'i64, temp)
    divSmall(temp, prime - 1'i64, quot)
    if subSmall(quot, digitBound, lowerQuot):
      divSmall(lowerQuot, expVal, lowerVal)
      if compareBig(lowerVal, best) >= 0:
        continue
    let digitSum = digitSumBaseP(num, prime)
    discard subSmall(num, digitSum, temp)
    divSmall(temp, prime - 1'i64, quot)
    divSmall(quot, expVal, cand)
    if compareBig(cand, best) < 0:
      best = cand

  appendBigLine(best)

proc main() =
  initTables()
  var caseCount = 0'i64
  if not readNextInt64(caseCount):
    return
  for idx in 0'i64 ..< caseCount:
    solveCase()
  flushOutput()

main()
