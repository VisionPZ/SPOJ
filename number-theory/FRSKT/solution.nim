{.push checks: off.}
{.passC: "-O3".}

type
  PrimePower = object
    prime: uint64
    exponent: uint32

  CacheEntry = object
    primeKey: uint64
    startIdx: int32
    factorCount: int32

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  fastMulLimit = 4294967295'u64
  hashMask = (1 shl 16) - 1
  hashSize = 1 shl 16
  hashProbeLimit = 1024
  smallPrimes = [
    2'u64, 3'u64, 5'u64, 7'u64, 11'u64, 13'u64, 17'u64, 19'u64, 23'u64,
    29'u64, 31'u64, 37'u64, 41'u64, 43'u64, 47'u64, 53'u64, 59'u64, 61'u64,
    67'u64, 71'u64, 73'u64, 79'u64, 83'u64, 89'u64, 97'u64
  ]
  millerBases = [
    2'u64, 3'u64, 5'u64, 7'u64, 11'u64, 13'u64,
    17'u64, 19'u64, 23'u64, 29'u64, 31'u64, 37'u64
  ]

var
  pisanoCache: seq[CacheEntry]
  cachedFactors: seq[PrimePower]

proc mulMod(firstVal, secondVal, modulus: uint64): uint64 {.inline.} =
  if modulus <= fastMulLimit:
    return (firstVal * secondVal) mod modulus
  let quotient = uint64((float64(firstVal) * float64(secondVal)) / float64(modulus))
  var diff = cast[int64](firstVal * secondVal - quotient * modulus)
  if diff < 0'i64:
    diff = diff + int64(modulus)
  elif uint64(diff) >= modulus:
    diff = diff - int64(modulus)
  uint64(diff)

proc powModFast(baseVal, expVal, modulus: uint64): uint64 {.inline.} =
  var resultVal = 1'u64
  var powerBase = baseVal mod modulus
  var remaining = expVal
  while remaining > 0'u64:
    if (remaining and 1'u64) != 0'u64:
      resultVal = (resultVal * powerBase) mod modulus
    powerBase = (powerBase * powerBase) mod modulus
    remaining = remaining shr 1
  resultVal

proc gcdUint64(firstVal, secondVal: uint64): uint64 {.inline.} =
  var leftVal = firstVal
  var rightVal = secondVal
  while rightVal != 0'u64:
    let rem = leftVal mod rightVal
    leftVal = rightVal
    rightVal = rem
  leftVal

proc isPrimeSmall(candidate: uint64): bool =
  if candidate < 2'u64:
    return false
  for smallPrime in smallPrimes:
    if candidate == smallPrime:
      return true
    if candidate mod smallPrime == 0'u64:
      return false
  var oddPart = candidate - 1'u64
  var twoExp = 0
  while (oddPart and 1'u64) == 0'u64:
    oddPart = oddPart shr 1
    inc twoExp
  for base in millerBases:
    if base >= candidate:
      continue
    var witness = powModFast(base, oddPart, candidate)
    if witness == 1'u64 or witness == candidate - 1'u64:
      continue
    var passed = false
    for roundIdx in 1 ..< twoExp:
      witness = (witness * witness) mod candidate
      if witness == candidate - 1'u64:
        passed = true
        break
    if not passed:
      return false
  true

proc pollardBrent(targetVal: uint64): uint64 =
  if (targetVal and 1'u64) == 0'u64:
    return 2'u64
  var addConst = 1'u64
  while true:
    var yVal = 2'u64
    var xVal = 2'u64
    var ySaved = 2'u64
    var stepLimit = 1'u64
    var accum = 1'u64
    var divisor = 1'u64
    while divisor == 1'u64:
      xVal = yVal
      var stepIdx = 0'u64
      while stepIdx < stepLimit:
        yVal = (yVal * yVal + addConst) mod targetVal
        inc stepIdx
      var kVal = 0'u64
      while kVal < stepLimit and divisor == 1'u64:
        ySaved = yVal
        let batch = if stepLimit - kVal < 128'u64: stepLimit - kVal else: 128'u64
        var batchIdx = 0'u64
        while batchIdx < batch:
          yVal = (yVal * yVal + addConst) mod targetVal
          let gap = if xVal > yVal: xVal - yVal else: yVal - xVal
          accum = (accum * gap) mod targetVal
          inc batchIdx
        divisor = gcdUint64(accum, targetVal)
        kVal = kVal + batch
      stepLimit = stepLimit shl 1
    if divisor == targetVal:
      divisor = 1'u64
      var scanY = ySaved
      while divisor == 1'u64:
        scanY = (scanY * scanY + addConst) mod targetVal
        let gap = if xVal > scanY: xVal - scanY else: scanY - xVal
        divisor = gcdUint64(gap, targetVal)
    if divisor < targetVal:
      return divisor
    inc addConst

proc collectPrimeFactors(value: uint64, rawPrimes: var seq[uint64]) =
  if value <= 1'u64:
    return
  if isPrimeSmall(value):
    rawPrimes.add value
    return
  let factor = pollardBrent(value)
  collectPrimeFactors(factor, rawPrimes)
  collectPrimeFactors(value div factor, rawPrimes)

proc factorizeValue(value: uint64, factorList: var seq[PrimePower]) =
  factorList.setLen 0
  var remaining = value
  for smallPrime in smallPrimes:
    if smallPrime * smallPrime > remaining:
      break
    if remaining mod smallPrime == 0'u64:
      var count = 0'u32
      while remaining mod smallPrime == 0'u64:
        remaining = remaining div smallPrime
        inc count
      factorList.add PrimePower(prime: smallPrime, exponent: count)
  if remaining <= 1'u64:
    return
  if isPrimeSmall(remaining):
    factorList.add PrimePower(prime: remaining, exponent: 1'u32)
    return
  var rawPrimes: seq[uint64]
  collectPrimeFactors(remaining, rawPrimes)
  for insertIdx in 1 ..< rawPrimes.len:
    let keyPrime = rawPrimes[insertIdx]
    var shiftIdx = insertIdx - 1
    while shiftIdx >= 0 and rawPrimes[shiftIdx] > keyPrime:
      rawPrimes[shiftIdx + 1] = rawPrimes[shiftIdx]
      dec shiftIdx
    rawPrimes[shiftIdx + 1] = keyPrime
  var idx = 0
  while idx < rawPrimes.len:
    let currentPrime = rawPrimes[idx]
    var count = 0'u32
    while idx < rawPrimes.len and rawPrimes[idx] == currentPrime:
      inc count
      inc idx
    factorList.add PrimePower(prime: currentPrime, exponent: count)

proc mergeLcm(target: var seq[PrimePower], primeVal: uint64, expVal: uint32) =
  for entryIdx in 0 ..< target.len:
    if target[entryIdx].prime == primeVal:
      if expVal > target[entryIdx].exponent:
        target[entryIdx].exponent = expVal
      return
  target.add PrimePower(prime: primeVal, exponent: expVal)

proc fibPairMod(indexVal, modulus: uint64): tuple[fibCur, fibNext: uint64] =
  if modulus == 1'u64:
    return (0'u64, 0'u64)
  if indexVal == 0'u64:
    return (0'u64, 1'u64)
  var fibA = 0'u64
  var fibB = 1'u64
  var bitPos = 63
  while bitPos >= 0 and ((indexVal shr bitPos) and 1'u64) == 0'u64:
    dec bitPos
  while bitPos >= 0:
    var twiceB = fibB + fibB
    if twiceB >= modulus:
      twiceB = twiceB - modulus
    var diff = twiceB + modulus - fibA
    if diff >= modulus:
      diff = diff - modulus
    let fib2k = mulMod(fibA, diff, modulus)
    let sqA = mulMod(fibA, fibA, modulus)
    let sqB = mulMod(fibB, fibB, modulus)
    var fib2k1 = sqA + sqB
    if fib2k1 >= modulus:
      fib2k1 = fib2k1 - modulus
    if ((indexVal shr bitPos) and 1'u64) != 0'u64:
      fibA = fib2k1
      var sumVal = fib2k + fib2k1
      if sumVal >= modulus:
        sumVal = sumVal - modulus
      fibB = sumVal
    else:
      fibA = fib2k
      fibB = fib2k1
    dec bitPos
  (fibA, fibB)

proc hashPrime(primeVal: uint64): int {.inline.} =
  var mixed = primeVal
  mixed = (mixed xor (mixed shr 30)) * 0xbf58476d1ce4e5b9'u64
  mixed = (mixed xor (mixed shr 27)) * 0x94d049bb133111eb'u64
  mixed = mixed xor (mixed shr 31)
  int(mixed and uint64(hashMask))

proc getPisanoPrimeFactors(primeVal: uint64, outFactors: var seq[PrimePower]) =
  outFactors.setLen 0
  if primeVal == 2'u64:
    outFactors.add PrimePower(prime: 3'u64, exponent: 1'u32)
    return
  if primeVal == 3'u64:
    outFactors.add PrimePower(prime: 2'u64, exponent: 3'u32)
    return
  if primeVal == 5'u64:
    outFactors.add PrimePower(prime: 2'u64, exponent: 2'u32)
    outFactors.add PrimePower(prime: 5'u64, exponent: 1'u32)
    return
  let startSlot = hashPrime(primeVal)
  var emptySlot = -1
  for offset in 0 ..< hashProbeLimit:
    let slot = (startSlot + offset) and hashMask
    if pisanoCache[slot].primeKey == primeVal:
      let baseIdx = int(pisanoCache[slot].startIdx)
      let count = int(pisanoCache[slot].factorCount)
      for idx in 0 ..< count:
        outFactors.add cachedFactors[baseIdx + idx]
      return
    if pisanoCache[slot].primeKey == 0'u64:
      emptySlot = slot
      break
  let mod5 = primeVal mod 5'u64
  let boundPeriod = if mod5 == 1'u64 or mod5 == 4'u64: primeVal - 1'u64 else: (primeVal + 1'u64) shl 1
  var boundFactors: seq[PrimePower]
  factorizeValue(boundPeriod, boundFactors)
  var period = boundPeriod
  for factorIdx in 0 ..< boundFactors.len:
    let divisorPrime = boundFactors[factorIdx].prime
    while period mod divisorPrime == 0'u64:
      let reducedPeriod = period div divisorPrime
      let pair = fibPairMod(reducedPeriod, primeVal)
      if pair.fibCur == 0'u64 and pair.fibNext == 1'u64:
        period = reducedPeriod
      else:
        break
  var remaining = period
  for factorIdx in 0 ..< boundFactors.len:
    let divisorPrime = boundFactors[factorIdx].prime
    var count = 0'u32
    while remaining mod divisorPrime == 0'u64:
      remaining = remaining div divisorPrime
      inc count
    if count > 0'u32:
      outFactors.add PrimePower(prime: divisorPrime, exponent: count)
  if emptySlot >= 0 and cachedFactors.len + outFactors.len <= high(int32):
    pisanoCache[emptySlot].primeKey = primeVal
    pisanoCache[emptySlot].startIdx = int32(cachedFactors.len)
    pisanoCache[emptySlot].factorCount = int32(outFactors.len)
    for factorIdx in 0 ..< outFactors.len:
      cachedFactors.add outFactors[factorIdx]

proc computeNextPisanoFactors(currentFactors: seq[PrimePower], nextFactors: var seq[PrimePower]) =
  nextFactors.setLen 0
  var primePeriodFactors: seq[PrimePower]
  for entryIdx in 0 ..< currentFactors.len:
    let basePrime = currentFactors[entryIdx].prime
    let baseExp = currentFactors[entryIdx].exponent
    getPisanoPrimeFactors(basePrime, primePeriodFactors)
    var boosted = false
    for periodIdx in 0 ..< primePeriodFactors.len:
      let factorPrime = primePeriodFactors[periodIdx].prime
      var factorExp = primePeriodFactors[periodIdx].exponent
      if factorPrime == basePrime and baseExp > 1'u32:
        factorExp = factorExp + (baseExp - 1'u32)
        boosted = true
      mergeLcm(nextFactors, factorPrime, factorExp)
    if not boosted and baseExp > 1'u32:
      mergeLcm(nextFactors, basePrime, baseExp - 1'u32)

proc evalFactorProduct(factors: seq[PrimePower]): uint64 =
  var product = 1'u64
  for entryIdx in 0 ..< factors.len:
    let factorPrime = factors[entryIdx].prime
    var remaining = factors[entryIdx].exponent
    while remaining > 0'u32:
      product = product * factorPrime
      dec remaining
  product

proc nextUint64(inputData: string, scanPos: var int): uint64 {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let byteVal = int(inputData[scanPos])
    if byteVal >= firstDigitValue and byteVal <= lastDigitValue:
      break
    inc scanPos
  var parsed = 0'u64
  while scanPos < totalLen:
    let byteVal = int(inputData[scanPos])
    if byteVal < firstDigitValue or byteVal > lastDigitValue:
      break
    parsed = parsed * 10'u64 + uint64(byteVal - firstDigitValue)
    inc scanPos
  parsed

proc solveCase(stepCount, startVal, modulusVal: uint64): uint64 =
  if modulusVal == 1'u64:
    return 0'u64
  if stepCount == 0'u64:
    return startVal mod modulusVal
  if startVal <= 1'u64:
    return startVal
  if startVal == 5'u64:
    return 5'u64 mod modulusVal
  let steps = int(stepCount)
  var modChain = newSeq[uint64](steps + 1)
  modChain[0] = modulusVal
  var curFactors: seq[PrimePower]
  var nextFactors: seq[PrimePower]
  factorizeValue(modulusVal, curFactors)
  var chainIdx = 1
  while chainIdx <= steps:
    computeNextPisanoFactors(curFactors, nextFactors)
    let nextMod = evalFactorProduct(nextFactors)
    modChain[chainIdx] = nextMod
    if nextMod == modChain[chainIdx - 1]:
      inc chainIdx
      while chainIdx <= steps:
        modChain[chainIdx] = nextMod
        inc chainIdx
      break
    swap(curFactors, nextFactors)
    inc chainIdx
  var currentVal = startVal mod modChain[steps]
  var revIdx = steps - 1
  while revIdx >= 0:
    if currentVal <= 1'u64:
      return currentVal
    let pair = fibPairMod(currentVal, modChain[revIdx])
    currentVal = pair.fibCur
    dec revIdx
  currentVal

proc main() =
  pisanoCache.setLen hashSize
  var inputData = ""
  var line = ""
  while readLine(stdin, line):
    inputData.add line
    inputData.add ' '
  var scanPos = 0
  let testCount = nextUint64(inputData, scanPos)
  var outputBuffer = ""
  for caseIdx in 0'u64 ..< testCount:
    let stepCount = nextUint64(inputData, scanPos)
    let startVal = nextUint64(inputData, scanPos)
    let modulusVal = nextUint64(inputData, scanPos)
    let answer = solveCase(stepCount, startVal, modulusVal)
    outputBuffer.add $answer
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

main()
