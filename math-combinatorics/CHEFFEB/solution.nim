{.push checks: off.}
{.passC: "-O3".}

const
  maxInputN = 175
  maxOddValue = 2 * maxInputN - 3
  limbBase = 1000000000'i64
  limbDigits = 9
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18

type
  BigUint = object
    limbs: seq[int64]

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLength = inputData.len
  while scanPos < totalLength and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc makeBig(value: int64): BigUint =
  result.limbs = newSeq[int64](1)
  result.limbs[0] = value

proc copyBig(source: BigUint): BigUint =
  let limbCount = source.limbs.len
  result.limbs = newSeq[int64](limbCount)
  for i in 0 ..< limbCount:
    result.limbs[i] = source.limbs[i]

proc trimBig(value: var BigUint) =
  var topIndex = value.limbs.len - 1
  while topIndex > 0 and value.limbs[topIndex] == 0'i64:
    dec topIndex
  value.limbs.setLen(topIndex + 1)

proc mulSmallBig(source: BigUint, factor: int64): BigUint =
  let limbCount = source.limbs.len
  result.limbs = newSeq[int64](limbCount)
  var carry = 0'i64
  for i in 0 ..< limbCount:
    let prod = source.limbs[i] * factor + carry
    result.limbs[i] = prod mod limbBase
    carry = prod div limbBase
  while carry > 0'i64:
    result.limbs.add(carry mod limbBase)
    carry = carry div limbBase

proc subAddBig(positiveA, negativeB, positiveC: BigUint): BigUint =
  var maxLen = positiveA.limbs.len
  if negativeB.limbs.len > maxLen:
    maxLen = negativeB.limbs.len
  if positiveC.limbs.len > maxLen:
    maxLen = positiveC.limbs.len
  result.limbs = newSeq[int64](maxLen)
  var borrow = 0'i64
  var carry = 0'i64
  for i in 0 ..< maxLen:
    let limbA = if i < positiveA.limbs.len: positiveA.limbs[i] else: 0'i64
    let limbB = if i < negativeB.limbs.len: negativeB.limbs[i] else: 0'i64
    let limbC = if i < positiveC.limbs.len: positiveC.limbs[i] else: 0'i64
    var diff = limbA - limbB - borrow
    if diff < 0'i64:
      diff = diff + limbBase
      borrow = 1'i64
    else:
      borrow = 0'i64
    let total = diff + limbC + carry
    if total >= limbBase:
      result.limbs[i] = total - limbBase
      carry = 1'i64
    else:
      result.limbs[i] = total
      carry = 0'i64
  if carry > 0'i64:
    result.limbs.add(carry)
  trimBig(result)

proc modSmallBig(value: BigUint, divisor: int64): int64 =
  var rem = 0'i64
  var idx = value.limbs.len - 1
  while idx >= 0:
    rem = (rem * limbBase + value.limbs[idx]) mod divisor
    dec idx
  result = rem

proc divSmallInPlace(value: var BigUint, divisor: int64) =
  var rem = 0'i64
  var idx = value.limbs.len - 1
  while idx >= 0:
    let cur = rem * limbBase + value.limbs[idx]
    value.limbs[idx] = cur div divisor
    rem = cur mod divisor
    dec idx
  trimBig(value)

proc isOneBig(value: BigUint): bool =
  result = value.limbs.len == 1 and value.limbs[0] == 1'i64

proc formatBig(value: BigUint): string =
  let topIndex = value.limbs.len - 1
  result = $value.limbs[topIndex]
  var idx = topIndex - 1
  while idx >= 0:
    let part = $value.limbs[idx]
    var padCount = limbDigits - part.len
    while padCount > 0:
      result.add('0')
      dec padCount
    result.add(part)
    dec idx

proc collectOddPrimes(limitValue: int): seq[int] =
  var isComposite = newSeq[bool](limitValue + 1)
  var candidate = 3
  while candidate <= limitValue:
    if not isComposite[candidate]:
      result.add(candidate)
      var multiple = candidate * candidate
      while multiple <= limitValue:
        isComposite[multiple] = true
        multiple = multiple + candidate * 2
    candidate = candidate + 2

proc reduceAndFormat(numerator, denominator: BigUint, oddPrimes: seq[int],
                     primeExponents: array[0 .. maxOddValue, int],
                     upperFactor: int): string =
  var reducedNum = copyBig(numerator)
  var reducedDen = copyBig(denominator)
  for idx in 0 ..< oddPrimes.len:
    let prime = oddPrimes[idx]
    if prime > upperFactor:
      break
    var remaining = primeExponents[prime]
    let prime64 = int64(prime)
    while remaining > 0 and modSmallBig(reducedNum, prime64) == 0'i64:
      divSmallInPlace(reducedNum, prime64)
      divSmallInPlace(reducedDen, prime64)
      dec remaining
  result = formatBig(reducedNum)
  if not isOneBig(reducedDen):
    result.add('/')
    result.add(formatBig(reducedDen))

proc addFactorExponents(factorValue: int, oddPrimes: seq[int],
                        primeExponents: var array[0 .. maxOddValue, int]) =
  var remaining = factorValue
  for idx in 0 ..< oddPrimes.len:
    let prime = oddPrimes[idx]
    if prime * prime > remaining:
      break
    while remaining mod prime == 0:
      inc primeExponents[prime]
      remaining = remaining div prime
  if remaining > 1:
    inc primeExponents[remaining]

proc solve() =
  var inputData = newStringOfCap(4096)
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add(inputLine)
    inputData.add('\n')
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var queries = newSeq[int](caseCount)
  var needed: array[0 .. maxInputN, bool]
  var highestN = 2
  for i in 0 ..< caseCount:
    let sizeValue = nextInt(inputData, scanPos)
    queries[i] = sizeValue
    if sizeValue >= 2 and sizeValue <= maxInputN:
      needed[sizeValue] = true
      if sizeValue > highestN:
        highestN = sizeValue
  let oddPrimes = collectOddPrimes(2 * highestN - 3)
  var primeExponents: array[0 .. maxOddValue, int]
  var answers: array[0 .. maxInputN, string]
  var prevTwoNum = makeBig(2'i64)
  var prevOneNum = makeBig(10'i64)
  var doubleFact = makeBig(1'i64)
  if needed[2]:
    answers[2] = "2"
  if highestN >= 3:
    doubleFact = makeBig(3'i64)
    addFactorExponents(3, oddPrimes, primeExponents)
    if needed[3]:
      answers[3] = reduceAndFormat(prevOneNum, doubleFact, oddPrimes, primeExponents, 3)
  for sizeValue in 4 .. highestN:
    let termA = mulSmallBig(prevOneNum, int64(2 * (sizeValue - 1)))
    let termB = mulSmallBig(prevTwoNum, int64(2 * sizeValue - 5))
    let polyCoeff = int64(sizeValue * sizeValue - 3 * sizeValue + 3)
    let termC = mulSmallBig(doubleFact, polyCoeff)
    let currentNum = subAddBig(termA, termB, termC)
    let oddFactor = 2 * sizeValue - 3
    doubleFact = mulSmallBig(doubleFact, int64(oddFactor))
    addFactorExponents(oddFactor, oddPrimes, primeExponents)
    if needed[sizeValue]:
      answers[sizeValue] = reduceAndFormat(currentNum, doubleFact, oddPrimes,
                                           primeExponents, oddFactor)
    prevTwoNum = prevOneNum
    prevOneNum = currentNum
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for i in 0 ..< caseCount:
    let sizeValue = queries[i]
    outputBuffer.add(answers[sizeValue])
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
