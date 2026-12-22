{.push checks: off.}
{.passC: "-O3".}

const
  MaxPower = 50
  MaxAbsRatio = 1000
  MaxModulus = MaxAbsRatio + 1
  EulerLimbs = 8
  BigLimbs = 28
  LimbBase = 1_000_000_000'i64
  LimbBase32 = 1_000_000_000'i32
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FractionMargin = 400
  MaxPrimeFactors = 4
  ZeroDigitCode = 48

type
  EulerNum = object
    limbs: array[EulerLimbs, int32]
    length: int

  BigNum = object
    limbs: array[BigLimbs, int32]
    length: int

var
  eulerTable: array[MaxPower + 1, array[MaxPower, EulerNum]]
  factorPrime: array[MaxModulus + 1, array[MaxPrimeFactors, int]]
  factorExp: array[MaxModulus + 1, array[MaxPrimeFactors, int]]
  factorCount: array[MaxModulus + 1, int]
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int
  evenSum: BigNum
  oddSum: BigNum
  numFirst: BigNum
  numSecond: BigNum
  denominator: BigNum

proc initEulerTable() =
  eulerTable[1][0].limbs[0] = 1'i32
  eulerTable[1][0].length = 1
  for row in 2 .. MaxPower:
    for col in 0 ..< row:
      var carry = 0'i64
      var maxLen = 0
      if col < row - 1 and eulerTable[row - 1][col].length > maxLen:
        maxLen = eulerTable[row - 1][col].length
      if col > 0 and eulerTable[row - 1][col - 1].length > maxLen:
        maxLen = eulerTable[row - 1][col - 1].length
      let leftMult = int64(col + 1)
      let rightMult = int64(row - col)
      var outLen = 0
      for idx in 0 ..< maxLen:
        var total = carry
        if col < row - 1 and idx < eulerTable[row - 1][col].length:
          total += leftMult * int64(eulerTable[row - 1][col].limbs[idx])
        if col > 0 and idx < eulerTable[row - 1][col - 1].length:
          total += rightMult * int64(eulerTable[row - 1][col - 1].limbs[idx])
        let quot = total div LimbBase
        eulerTable[row][col].limbs[idx] = int32(total - quot * LimbBase)
        carry = quot
        outLen = idx + 1
      while carry > 0'i64:
        let quot = carry div LimbBase
        eulerTable[row][col].limbs[outLen] = int32(carry - quot * LimbBase)
        carry = quot
        inc outLen
      eulerTable[row][col].length = outLen

proc initFactorTable() =
  for modulus in 2 .. MaxModulus:
    var rem = modulus
    var count = 0
    var divisor = 2
    while divisor * divisor <= rem:
      if rem mod divisor == 0:
        var expVal = 0
        while rem mod divisor == 0:
          rem = rem div divisor
          inc expVal
        factorPrime[modulus][count] = divisor
        factorExp[modulus][count] = expVal
        inc count
      inc divisor
    if rem > 1:
      factorPrime[modulus][count] = rem
      factorExp[modulus][count] = 1
      inc count
    factorCount[modulus] = count

proc setOne(target: var BigNum) =
  target.limbs[0] = 1'i32
  target.length = 1

proc setZero(target: var BigNum) =
  target.length = 0

proc mulSmall(target: var BigNum; multiplier: int64) =
  if target.length == 0:
    return
  if multiplier == 0'i64:
    target.length = 0
    return
  if multiplier == 1'i64:
    return
  var carry = 0'i64
  for idx in 0 ..< target.length:
    let total = int64(target.limbs[idx]) * multiplier + carry
    let quot = total div LimbBase
    target.limbs[idx] = int32(total - quot * LimbBase)
    carry = quot
  while carry > 0'i64:
    let quot = carry div LimbBase
    target.limbs[target.length] = int32(carry - quot * LimbBase)
    carry = quot
    inc target.length

proc mulAddEuler(target: var BigNum; multiplier: int64; addend: EulerNum) =
  if target.length == 0:
    for idx in 0 ..< addend.length:
      target.limbs[idx] = addend.limbs[idx]
    target.length = addend.length
    return
  var carry = 0'i64
  let limit = if target.length > addend.length: target.length else: addend.length
  for idx in 0 ..< limit:
    var total = carry
    if idx < target.length:
      total += int64(target.limbs[idx]) * multiplier
    if idx < addend.length:
      total += int64(addend.limbs[idx])
    let quot = total div LimbBase
    target.limbs[idx] = int32(total - quot * LimbBase)
    carry = quot
  var outLen = limit
  while carry > 0'i64:
    let quot = carry div LimbBase
    target.limbs[outLen] = int32(carry - quot * LimbBase)
    carry = quot
    inc outLen
  target.length = outLen

proc compareBig(left: BigNum; right: BigNum): int =
  if left.length != right.length:
    return if left.length < right.length: -1 else: 1
  var idx = left.length - 1
  while idx >= 0:
    if left.limbs[idx] != right.limbs[idx]:
      return if left.limbs[idx] < right.limbs[idx]: -1 else: 1
    dec idx
  result = 0

proc addBig(left: BigNum; right: BigNum; dest: var BigNum) =
  let maxLen = if left.length > right.length: left.length else: right.length
  var carry = 0'i32
  for idx in 0 ..< maxLen:
    var total = carry
    if idx < left.length:
      total += left.limbs[idx]
    if idx < right.length:
      total += right.limbs[idx]
    if total >= LimbBase32:
      dest.limbs[idx] = total - LimbBase32
      carry = 1'i32
    else:
      dest.limbs[idx] = total
      carry = 0'i32
  var outLen = maxLen
  if carry > 0'i32:
    dest.limbs[outLen] = carry
    inc outLen
  dest.length = outLen

proc subBig(larger: BigNum; smaller: BigNum; dest: var BigNum) =
  var borrow = 0'i32
  for idx in 0 ..< larger.length:
    var diff = larger.limbs[idx] - borrow
    if idx < smaller.length:
      diff -= smaller.limbs[idx]
    if diff < 0'i32:
      dest.limbs[idx] = diff + LimbBase32
      borrow = 1'i32
    else:
      dest.limbs[idx] = diff
      borrow = 0'i32
  var outLen = larger.length
  while outLen > 0 and dest.limbs[outLen - 1] == 0'i32:
    dec outLen
  dest.length = outLen

proc tryDivSmall(src: BigNum; divisor: int64; dest: var BigNum): bool =
  if src.length == 0:
    dest.length = 0
    return true
  if divisor == 2'i64 and (src.limbs[0] and 1'i32) != 0'i32:
    return false
  if divisor == 5'i64 and (src.limbs[0] mod 5'i32) != 0'i32:
    return false
  var rem = 0'i64
  var idx = src.length - 1
  while idx >= 0:
    let cur = rem * LimbBase + int64(src.limbs[idx])
    let quot = cur div divisor
    rem = cur - quot * divisor
    dest.limbs[idx] = int32(quot)
    dec idx
  if rem != 0'i64:
    return false
  var outLen = src.length
  while outLen > 0 and dest.limbs[outLen - 1] == 0'i32:
    dec outLen
  dest.length = outLen
  result = true

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc streamLabelAndSpace(): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break
  while true:
    if outputPos >= OutputBufSize:
      flushOutput()
    outputBuf[outputPos] = ch
    inc outputPos
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
    if ch <= ' ':
      break
  if outputPos + 1 + FractionMargin >= OutputBufSize:
    flushOutput()
  outputBuf[outputPos] = ' '
  inc outputPos
  result = true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break
  var sign = 1
  if ch == '-':
    sign = -1
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
  elif ch == '+':
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - ZeroDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
  parsed = sign * acc
  result = true

proc writeBigNum(value: BigNum) =
  if value.length == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var digits: array[9, char]
  var topVal = value.limbs[value.length - 1]
  var topCount = 0
  while topVal > 0'i32:
    let quot = topVal div 10'i32
    digits[topCount] = char(ZeroDigitCode + (topVal - quot * 10'i32))
    topVal = quot
    inc topCount
  while topCount > 0:
    dec topCount
    outputBuf[outputPos] = digits[topCount]
    inc outputPos
  var limbIdx = value.length - 2
  while limbIdx >= 0:
    var chunk = value.limbs[limbIdx]
    var pos = 8
    while pos >= 0:
      let quot = chunk div 10'i32
      digits[pos] = char(ZeroDigitCode + (chunk - quot * 10'i32))
      chunk = quot
      dec pos
    for idx in 0 ..< 9:
      outputBuf[outputPos] = digits[idx]
      inc outputPos
    dec limbIdx

proc writeSeparator() =
  outputBuf[outputPos] = ' '
  outputBuf[outputPos + 1] = '/'
  outputBuf[outputPos + 2] = ' '
  outputPos += 3

proc writeCaseResult(power: int; ratio: int) =
  if outputPos + FractionMargin >= OutputBufSize:
    flushOutput()
  if power == 0:
    if ratio < 0:
      outputBuf[outputPos] = '-'
      inc outputPos
    outputBuf[outputPos] = '1'
    inc outputPos
    writeSeparator()
    let modulus = if ratio < 0: 1 - ratio else: ratio - 1
    setZero(denominator)
    denominator.limbs[0] = int32(modulus)
    denominator.length = 1
    writeBigNum(denominator)
    outputBuf[outputPos] = '\n'
    inc outputPos
    return

  let absRatio = if ratio < 0: -ratio else: ratio
  let absRatioSq = int64(absRatio) * int64(absRatio)
  setZero(evenSum)
  setZero(oddSum)
  var termIdx = power - 1
  while termIdx >= 0:
    if (termIdx and 1) == 0:
      mulAddEuler(evenSum, absRatioSq, eulerTable[power][termIdx])
    else:
      mulAddEuler(oddSum, absRatioSq, eulerTable[power][termIdx])
    dec termIdx
  mulSmall(oddSum, int64(absRatio))

  var isNegative = false
  if ratio > 0:
    addBig(evenSum, oddSum, numFirst)
  else:
    let cmp = compareBig(evenSum, oddSum)
    if cmp == 0:
      setZero(numFirst)
    elif cmp > 0:
      subBig(evenSum, oddSum, numFirst)
      isNegative = (power and 1) == 1
    else:
      subBig(oddSum, evenSum, numFirst)
      isNegative = (power and 1) == 0

  var useFirst = true
  if numFirst.length == 0:
    isNegative = false
    setOne(denominator)
  else:
    mulSmall(numFirst, int64(absRatio))
    let modulus = if ratio < 0: 1 - ratio else: ratio - 1
    setOne(denominator)
    var batch = 1'i64
    let fCount = factorCount[modulus]
    for fIdx in 0 ..< fCount:
      let prime = factorPrime[modulus][fIdx]
      let prime64 = int64(prime)
      var remExp = factorExp[modulus][fIdx] * (power + 1)
      if prime <= power:
        while remExp > 0:
          if useFirst:
            if not tryDivSmall(numFirst, prime64, numSecond):
              break
            useFirst = false
          else:
            if not tryDivSmall(numSecond, prime64, numFirst):
              break
            useFirst = true
          dec remExp
      while remExp > 0:
        if batch * prime64 > LimbBase:
          mulSmall(denominator, batch)
          batch = 1'i64
        batch *= prime64
        dec remExp
    if batch > 1'i64:
      mulSmall(denominator, batch)

  if isNegative:
    outputBuf[outputPos] = '-'
    inc outputPos
  if useFirst:
    writeBigNum(numFirst)
  else:
    writeBigNum(numSecond)
  writeSeparator()
  writeBigNum(denominator)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solveAll() =
  initEulerTable()
  initFactorTable()
  var caseCount = 0
  if not readNextInt(caseCount):
    return
  for caseIdx in 0 ..< caseCount:
    if not streamLabelAndSpace():
      break
    var power = 0
    var ratio = 0
    if not readNextInt(power):
      break
    if not readNextInt(ratio):
      break
    writeCaseResult(power, ratio)
  flushOutput()

solveAll()
{.pop.}
