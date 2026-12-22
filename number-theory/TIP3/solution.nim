{.push checks: off.}
{.passC: "-O3".}

const
  ExactSieveLimit = 1000000
  OutputBufSize = 1 shl 18
  BaseLo = 1000000000000000'u64
  SievePrimeLimit = 4000
  SieveChunk = 131072
  MaxActive = 2048

type
  U128 = object
    lo: uint64
    hi: uint64

  U192 = object
    w0: uint64
    w1: uint64
    w2: uint64

var
  outputBuf: array[OutputBufSize, char]
  outputPos: int
  hist1000: array[1000, uint64]
  sievePrimes: array[600, uint64]
  sieveInv6: array[600, uint64]
  sievePrimeCount: int
  sieveBuf: array[SieveChunk, uint8]
  activeU: array[MaxActive, uint64]
  activeD: array[MaxActive, uint64]
  activeU2: array[MaxActive, U128]
  activeNextT: array[MaxActive, uint64]
  activeMaxT: array[MaxActive, uint64]
  activeCount: int

proc makeU128(loVal, hiVal: uint64): U128 {.inline.} =
  result.lo = loVal
  result.hi = hiVal

proc cmp128(first, second: U128): int {.inline.} =
  if first.hi != second.hi:
    return (if first.hi < second.hi: -1 else: 1)
  if first.lo != second.lo:
    return (if first.lo < second.lo: -1 else: 1)
  result = 0

proc add128(first, second: U128): U128 {.inline.} =
  let sumLo = first.lo + second.lo
  let carry = (if sumLo < first.lo: 1'u64 else: 0'u64)
  result.lo = sumLo
  result.hi = first.hi + second.hi + carry

proc sub128(first, second: U128): U128 {.inline.} =
  let borrow = (if first.lo < second.lo: 1'u64 else: 0'u64)
  result.lo = first.lo - second.lo
  result.hi = first.hi - second.hi - borrow

proc mul64x64(first, second: uint64): U128 {.inline.} =
  let firstLo = first and 0xFFFFFFFF'u64
  let firstHi = first shr 32
  let secondLo = second and 0xFFFFFFFF'u64
  let secondHi = second shr 32
  let prodLL = firstLo * secondLo
  let prodLH = firstLo * secondHi
  let prodHL = firstHi * secondLo
  let prodHH = firstHi * secondHi
  let mid1 = prodLH + (prodLL shr 32)
  let mid2 = (mid1 and 0xFFFFFFFF'u64) + prodHL
  result.lo = (prodLL and 0xFFFFFFFF'u64) or (mid2 shl 32)
  result.hi = prodHH + (mid1 shr 32) + (mid2 shr 32)

proc mul64x128(scalar: uint64; wide: U128): U192 {.inline.} =
  let partLo = mul64x64(scalar, wide.lo)
  let partHi = mul64x64(scalar, wide.hi)
  let sum1 = partLo.hi + partHi.lo
  let carry = (if sum1 < partLo.hi: 1'u64 else: 0'u64)
  result.w0 = partLo.lo
  result.w1 = sum1
  result.w2 = partHi.hi + carry

proc cmp192(first, second: U192): int {.inline.} =
  if first.w2 != second.w2:
    return (if first.w2 < second.w2: -1 else: 1)
  if first.w1 != second.w1:
    return (if first.w1 < second.w1: -1 else: 1)
  if first.w0 != second.w0:
    return (if first.w0 < second.w0: -1 else: 1)
  result = 0

proc cmpRatio(numerA: uint64; denomA: U128; numerB: uint64; denomB: U128): int {.inline.} =
  cmp192(mul64x128(numerA, denomB), mul64x128(numerB, denomA))

proc div192By64(numer: U192; denom: uint64; remOut: var uint64): U128 =
  var remHi = 0'u64
  var remLo = 0'u64
  var quotHi = 0'u64
  var quotLo = 0'u64
  var bitIdx = 191
  while bitIdx >= 0:
    let nextCarry = (if (remLo and 0x8000000000000000'u64) != 0'u64: 1'u64 else: 0'u64)
    remHi = (remHi shl 1) or nextCarry
    remLo = remLo shl 1
    var curBit = 0'u64
    if bitIdx >= 128:
      curBit = (numer.w2 shr (bitIdx - 128)) and 1'u64
    elif bitIdx >= 64:
      curBit = (numer.w1 shr (bitIdx - 64)) and 1'u64
    else:
      curBit = (numer.w0 shr bitIdx) and 1'u64
    remLo = remLo or curBit
    let qCarry = (if (quotLo and 0x8000000000000000'u64) != 0'u64: 1'u64 else: 0'u64)
    quotHi = (quotHi shl 1) or qCarry
    quotLo = quotLo shl 1
    if remHi > 0'u64 or remLo >= denom:
      let borrow = (if remLo < denom: 1'u64 else: 0'u64)
      remLo = remLo - denom
      remHi = remHi - borrow
      quotLo = quotLo or 1'u64
    dec bitIdx
  remOut = remLo
  result = makeU128(quotLo, quotHi)

proc mulDivCeil192(numerA: uint64; numerB: U128; denom: uint64): U128 =
  let product = mul64x128(numerA, numerB)
  var rem = 0'u64
  result = div192By64(product, denom, rem)
  if rem != 0'u64:
    result = add128(result, makeU128(1'u64, 0'u64))

proc divBase10p15(value: U128; remOut: var uint64): uint64 =
  var remHi = 0'u64
  var remLo = 0'u64
  var quot = 0'u64
  var bitIdx = 127
  while bitIdx >= 0:
    let nextCarry = (if (remLo and 0x8000000000000000'u64) != 0'u64: 1'u64 else: 0'u64)
    remHi = (remHi shl 1) or nextCarry
    remLo = remLo shl 1
    let curBit = (if bitIdx >= 64: (value.hi shr (bitIdx - 64)) and 1'u64 else: (value.lo shr bitIdx) and 1'u64)
    remLo = remLo or curBit
    quot = quot shl 1
    if remHi > 0'u64 or remLo >= BaseLo:
      let borrow = (if remLo < BaseLo: 1'u64 else: 0'u64)
      remLo = remLo - BaseLo
      remHi = remHi - borrow
      quot = quot or 1'u64
    dec bitIdx
  remOut = remLo
  result = quot

proc div10U128(value: U128; remOut: var int): U128 =
  var rem = 0'u64
  var quotHi = 0'u64
  var quotLo = 0'u64
  var bitIdx = 127
  while bitIdx >= 0:
    rem = rem shl 1
    let curBit = (if bitIdx >= 64: (value.hi shr (bitIdx - 64)) and 1'u64 else: (value.lo shr bitIdx) and 1'u64)
    rem = rem or curBit
    let qCarry = (if (quotLo and 0x8000000000000000'u64) != 0'u64: 1'u64 else: 0'u64)
    quotHi = (quotHi shl 1) or qCarry
    quotLo = quotLo shl 1
    if rem >= 10'u64:
      rem -= 10'u64
      quotLo = quotLo or 1'u64
    dec bitIdx
  remOut = int(rem)
  result = makeU128(quotLo, quotHi)

proc mul10Add(value: U128; digit: uint64): U128 {.inline.} =
  let lo0 = value.lo and 0xFFFFFFFF'u64
  let lo1 = value.lo shr 32
  let hi0 = value.hi and 0xFFFFFFFF'u64
  let hi1 = value.hi shr 32
  let p0 = lo0 * 10'u64 + digit
  let p1 = lo1 * 10'u64 + (p0 shr 32)
  let p2 = hi0 * 10'u64 + (p1 shr 32)
  let p3 = hi1 * 10'u64 + (p2 shr 32)
  result.lo = (p0 and 0xFFFFFFFF'u64) or (p1 shl 32)
  result.hi = (p2 and 0xFFFFFFFF'u64) or (p3 shl 32)

proc isqrt128(value: U128): uint64 =
  if value.hi == 0'u64 and value.lo == 0'u64:
    return 0'u64
  var low = 0'u64
  var high = 0'u64
  if value.hi == 0'u64:
    high = 4294967295'u64
    if value.lo < high:
      high = value.lo
  else:
    high = 1'u64 shl 46
  while low < high:
    let mid = low + ((high - low + 1'u64) shr 1)
    let sq = mul64x64(mid, mid)
    if cmp128(sq, value) <= 0:
      low = mid
    else:
      high = mid - 1'u64
  result = low

proc readNextU128(parsed: var U128): bool =
  var line = ""
  while readLine(stdin, line):
    var idx = 0
    while idx < line.len and line[idx] <= ' ':
      inc idx
    if idx < line.len and line[idx] >= '0' and line[idx] <= '9':
      var acc = makeU128(0'u64, 0'u64)
      while idx < line.len and line[idx] >= '0' and line[idx] <= '9':
        acc = mul10Add(acc, uint64(ord(line[idx]) - ord('0')))
        inc idx
      parsed = acc
      return true
  result = false

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    flushFile(stdout)
    outputPos = 0

proc writeLineText(text: string) =
  for idx in 0 ..< text.len:
    if outputPos >= OutputBufSize:
      flushOutput()
    outputBuf[outputPos] = text[idx]
    inc outputPos
  if outputPos >= OutputBufSize:
    flushOutput()
  outputBuf[outputPos] = '\n'
  inc outputPos

proc writeU128Line(value: U128) =
  var digits: array[44, char]
  var count = 0
  var cur = value
  if cur.hi == 0'u64 and cur.lo == 0'u64:
    digits[0] = '0'
    count = 1
  else:
    while cur.hi != 0'u64 or cur.lo != 0'u64:
      var rem = 0
      cur = div10U128(cur, rem)
      digits[count] = char(ord('0') + rem)
      inc count
  while count > 0:
    dec count
    if outputPos >= OutputBufSize:
      flushOutput()
    outputBuf[outputPos] = digits[count]
    inc outputPos
  if outputPos >= OutputBufSize:
    flushOutput()
  outputBuf[outputPos] = '\n'
  inc outputPos

proc modU128By64(numer: U128; modulus: uint64): uint64 =
  var remHi = 0'u64
  var remLo = 0'u64
  var bitIdx = 127
  while bitIdx >= 0:
    let nextCarry = (if (remLo and 0x8000000000000000'u64) != 0'u64: 1'u64 else: 0'u64)
    remHi = (remHi shl 1) or nextCarry
    remLo = remLo shl 1
    let curBit = (if bitIdx >= 64: (numer.hi shr (bitIdx - 64)) and 1'u64 else: (numer.lo shr bitIdx) and 1'u64)
    remLo = remLo or curBit
    if remHi > 0'u64 or remLo >= modulus:
      let borrow = (if remLo < modulus: 1'u64 else: 0'u64)
      remLo = remLo - modulus
      remHi = remHi - borrow
    dec bitIdx
  result = remLo

proc mulMod64(first, second, modulus: uint64): uint64 {.inline.} =
  modU128By64(mul64x64(first, second), modulus)

proc powMod64(baseVal, expVal, modulus: uint64): uint64 =
  var acc = 1'u64
  var curBase = baseVal mod modulus
  var curExp = expVal
  while curExp > 0'u64:
    if (curExp and 1'u64) != 0'u64:
      acc = mulMod64(acc, curBase, modulus)
    curBase = mulMod64(curBase, curBase, modulus)
    curExp = curExp shr 1
  result = acc

proc isPrime64(candidate: uint64): bool =
  if candidate < 2'u64:
    return false
  const smallPrimes = [2'u64, 3'u64, 5'u64, 7'u64, 11'u64, 13'u64, 17'u64, 19'u64, 23'u64, 29'u64, 31'u64, 37'u64]
  for idx in 0 ..< smallPrimes.len:
    let prime = smallPrimes[idx]
    if candidate == prime:
      return true
    if (candidate mod prime) == 0'u64:
      return false
  var oddPart = candidate - 1'u64
  var shiftCount = 0
  while (oddPart and 1'u64) == 0'u64:
    oddPart = oddPart shr 1
    inc shiftCount
  for idx in 0 ..< smallPrimes.len:
    let witness = smallPrimes[idx]
    if witness >= candidate:
      break
    var power = powMod64(witness, oddPart, candidate)
    if power == 1'u64 or power == candidate - 1'u64:
      continue
    var passed = false
    for step in 1 ..< shiftCount:
      power = mulMod64(power, power, candidate)
      if power == candidate - 1'u64:
        passed = true
        break
    if not passed:
      return false
  result = true

proc initHistAndSieve() =
  for idx in 0 ..< 1000:
    let d0 = idx mod 10
    let d1 = (idx div 10) mod 10
    let d2 = idx div 100
    hist1000[idx] = (1'u64 shl (d0 * 5)) + (1'u64 shl (d1 * 5)) + (1'u64 shl (d2 * 5))

  var isComposite: array[SievePrimeLimit + 1, bool]
  sievePrimeCount = 0
  for value in 2 .. SievePrimeLimit:
    if not isComposite[value]:
      if value >= 5:
        let primeVal = uint64(value)
        sievePrimes[sievePrimeCount] = primeVal
        if (primeVal mod 6'u64) == 5'u64:
          sieveInv6[sievePrimeCount] = (primeVal + 1'u64) div 6'u64
        else:
          sieveInv6[sievePrimeCount] = (5'u64 * primeVal + 1'u64) div 6'u64
        inc sievePrimeCount
      var mult = value * value
      while mult <= SievePrimeLimit:
        isComposite[mult] = true
        mult += value

proc hist15(value: uint64): uint64 {.inline.} =
  let c0 = value div 1000'u64
  let r0 = value - c0 * 1000'u64
  let c1 = c0 div 1000'u64
  let r1 = c0 - c1 * 1000'u64
  let c2 = c1 div 1000'u64
  let r2 = c1 - c2 * 1000'u64
  let c3 = c2 div 1000'u64
  let r3 = c2 - c3 * 1000'u64
  result = hist1000[int(r0)] + hist1000[int(r1)] + hist1000[int(r2)] + hist1000[int(r3)] + hist1000[int(c3)]

proc histExact(value: uint64): uint64 {.inline.} =
  var cur = value
  var acc = 0'u64
  while cur > 0'u64:
    let quot = cur div 10'u64
    let digit = cur - quot * 10'u64
    acc += 1'u64 shl (int(digit) * 5)
    cur = quot
  result = acc

proc isPermSmall(first, second: int): bool {.inline.} =
  histExact(uint64(first)) == histExact(uint64(second))

proc solveSmall(limitVal: int) =
  if limitVal <= 21:
    writeLineText("No solution.")
    return
  var phi = newSeq[int](limitVal)
  var composite = newSeq[bool](limitVal)
  var primes = newSeqOfCap[int](limitVal div 10)
  phi[1] = 1
  var bestN = 0
  var bestPhi = 0
  for value in 2 ..< limitVal:
    if not composite[value]:
      primes.add(value)
      phi[value] = value - 1
    for prime in primes:
      let nextVal = value * prime
      if nextVal >= limitVal:
        break
      composite[nextVal] = true
      if (value mod prime) == 0:
        phi[nextVal] = phi[value] * prime
        break
      phi[nextVal] = phi[value] * (prime - 1)
    let curPhi = phi[value]
    if ((value - curPhi) mod 9) == 0 and isPermSmall(value, curPhi):
      if bestN == 0 or int64(value) * int64(bestPhi) <= int64(bestN) * int64(curPhi):
        bestN = value
        bestPhi = curPhi
  if bestN == 0:
    writeLineText("No solution.")
  else:
    writeU128Line(makeU128(uint64(bestN), 0'u64))

proc alignStartT(uVal, minT: uint64): uint64 {.inline.} =
  var cur = minT
  if cur == 0'u64:
    cur = 1'u64
  while (cur mod 3'u64) != 0'u64 or ((cur and 1'u64) == (uVal and 1'u64)):
    inc cur
  result = cur

proc solveLarge(limitM: U128) =
  initHistAndSieve()
  let limitMinusOne = sub128(limitM, makeU128(1'u64, 0'u64))
  let rootVal = isqrt128(limitMinusOne)
  var nextLo = rootVal
  while (nextLo mod 9'u64) != 5'u64:
    dec nextLo
  var nextHi = rootVal + 1'u64
  while (nextHi mod 9'u64) != 5'u64:
    inc nextHi

  var hasBest = false
  var bestN = makeU128(0'u64, 0'u64)
  var bestD = 0'u64
  activeCount = 0

  while true:
    let loValid = nextLo >= 5'u64
    let lo2 = (if loValid: mul64x64(nextLo, nextLo) else: makeU128(0'u64, 0'u64))
    let loD = (if loValid: 2'u64 * nextLo - 1'u64 else: 0'u64)
    let hiD = 2'u64 * nextHi - 1'u64
    let pickLo = loValid and cmpRatio(loD, lo2, hiD, limitMinusOne) <= 0
    let candU = (if pickLo: nextLo else: nextHi)
    let candD = (if pickLo: loD else: hiD)
    let candU2 = (if pickLo: lo2 else: mul64x64(nextHi, nextHi))
    let candNmax = (if pickLo: lo2 else: limitMinusOne)
    if pickLo:
      if nextLo >= 9'u64:
        nextLo -= 9'u64
      else:
        nextLo = 0'u64
    else:
      nextHi += 9'u64

    if hasBest and cmpRatio(candD, candNmax, bestD, bestN) > 0:
      break

    var minT = 1'u64
    if cmp128(candU2, limitMinusOne) > 0:
      let excess = sub128(candU2, limitMinusOne)
      minT = isqrt128(excess)
      if cmp128(mul64x64(minT, minT), excess) < 0:
        inc minT
    let startT = alignStartT(candU, minT)
    let maxT = (if candU > 5'u64: candU - 5'u64 else: 0'u64)

    if activeCount < MaxActive and startT <= maxT:
      activeU[activeCount] = candU
      activeD[activeCount] = candD
      activeU2[activeCount] = candU2
      activeNextT[activeCount] = startT
      activeMaxT[activeCount] = maxT
      inc activeCount

    let nextLoValid = nextLo >= 5'u64
    let nextLo2 = (if nextLoValid: mul64x64(nextLo, nextLo) else: makeU128(0'u64, 0'u64))
    let nextLoD = (if nextLoValid: 2'u64 * nextLo - 1'u64 else: 0'u64)
    let nextHiD = 2'u64 * nextHi - 1'u64
    let peekLo = nextLoValid and cmpRatio(nextLoD, nextLo2, nextHiD, limitMinusOne) <= 0
    var ceilD = (if peekLo: nextLoD else: nextHiD)
    var ceilN = (if peekLo: nextLo2 else: limitMinusOne)
    if hasBest and cmpRatio(bestD, bestN, ceilD, ceilN) <= 0:
      ceilD = bestD
      ceilN = bestN

    var idx = 0
    while idx < activeCount:
      let curU = activeU[idx]
      let curD = activeD[idx]
      let curU2 = activeU2[idx]
      var curT = activeNextT[idx]
      let curMaxT = activeMaxT[idx]
      if curT > curMaxT:
        inc idx
        continue
      let minN = mulDivCeil192(curD, ceilN, ceilD)
      if cmp128(minN, curU2) > 0:
        inc idx
        continue
      var limitT = isqrt128(sub128(curU2, minN))
      if limitT > curMaxT:
        limitT = curMaxT
      if curT > limitT:
        inc idx
        continue

      let curDHi = curD div BaseLo
      let curDLo = curD - curDHi * BaseLo

      while curT <= limitT:
        let remSteps = (limitT - curT) div 6'u64 + 1'u64
        let chunkLen = (if remSteps > uint64(SieveChunk): SieveChunk else: int(remSteps))
        let chunkEndT = curT + uint64(chunkLen - 1) * 6'u64
        let safePrimeBound = (if curU > chunkEndT: curU - chunkEndT else: 0'u64)

        zeroMem(addr sieveBuf[0], chunkLen)
        if chunkLen >= 16:
          let uMod = curU
          for pIdx in 0 ..< sievePrimeCount:
            let prime = sievePrimes[pIdx]
            if prime >= safePrimeBound:
              break
            let inv6 = sieveInv6[pIdx]
            let uR = uMod mod prime
            let tR = curT mod prime
            let diff1 = (if uR >= tR: uR - tR else: uR + prime - tR)
            var pos1 = int((diff1 * inv6) mod prime)
            while pos1 < chunkLen:
              sieveBuf[pos1] = 1'u8
              pos1 += int(prime)
            let negU = (if uR == 0'u64: 0'u64 else: prime - uR)
            let diff2 = (if negU >= tR: negU - tR else: negU + prime - tR)
            var pos2 = int((diff2 * inv6) mod prime)
            while pos2 < chunkLen:
              sieveBuf[pos2] = 1'u8
              pos2 += int(prime)

        var curN = sub128(curU2, mul64x64(curT, curT))
        var nLo = 0'u64
        var nHi = divBase10p15(curN, nLo)
        var pLo = 0'u64
        var pHi = 0'u64
        if nLo >= curDLo:
          pLo = nLo - curDLo
          pHi = nHi - curDHi
        else:
          pLo = nLo + BaseLo - curDLo
          pHi = nHi - curDHi - 1'u64
        var prevT = curT
        var cachedNHi = 0xFFFFFFFFFFFFFFFF'u64
        var cachedPHi = 0xFFFFFFFFFFFFFFFF'u64
        var cachedHistNHi = 0'u64
        var cachedHistPHi = 0'u64
        var useSmallDelta = chunkEndT <= 100000000000'u64

        for off in 0 ..< chunkLen:
          if sieveBuf[off] == 0'u8:
            let testT = curT + uint64(off) * 6'u64
            if testT > limitT:
              break
            if testT > prevT:
              if useSmallDelta:
                let delta = (testT - prevT) * (testT + prevT)
                if delta < BaseLo:
                  if nLo >= delta:
                    nLo -= delta
                  else:
                    nLo = nLo + BaseLo - delta
                    dec nHi
                  if pLo >= delta:
                    pLo -= delta
                  else:
                    pLo = pLo + BaseLo - delta
                    dec pHi
                else:
                  let dHi = delta div BaseLo
                  let dLo = delta - dHi * BaseLo
                  if nLo >= dLo:
                    nLo -= dLo
                    nHi -= dHi
                  else:
                    nLo = nLo + BaseLo - dLo
                    nHi = nHi - dHi - 1'u64
                  if pLo >= dLo:
                    pLo -= dLo
                    pHi -= dHi
                  else:
                    pLo = pLo + BaseLo - dLo
                    pHi = pHi - dHi - 1'u64
              else:
                let fullN = sub128(curU2, mul64x64(testT, testT))
                nHi = divBase10p15(fullN, nLo)
                if nLo >= curDLo:
                  pLo = nLo - curDLo
                  pHi = nHi - curDHi
                else:
                  pLo = nLo + BaseLo - curDLo
                  pHi = nHi - curDHi - 1'u64
              prevT = testT

            var isMatch = false
            if nHi == pHi:
              if nHi > 0'u64:
                isMatch = hist15(nLo) == hist15(pLo)
              else:
                isMatch = histExact(nLo) == histExact(pLo)
            elif pHi > 0'u64:
              if nHi != cachedNHi:
                cachedNHi = nHi
                cachedHistNHi = histExact(nHi)
              if pHi != cachedPHi:
                cachedPHi = pHi
                cachedHistPHi = histExact(pHi)
              isMatch = (cachedHistNHi + hist15(nLo)) == (cachedHistPHi + hist15(pLo))

            if isMatch:
              let primeLow = curU - testT
              let primeHigh = curU + testT
              if isPrime64(primeLow) and isPrime64(primeHigh):
                let candN = sub128(curU2, mul64x64(testT, testT))
                let cmpVal = (if hasBest: cmpRatio(curD, candN, bestD, bestN) else: -1)
                if not hasBest or cmpVal < 0 or (cmpVal == 0 and cmp128(candN, bestN) > 0):
                  hasBest = true
                  bestN = candN
                  bestD = curD
                  if cmpRatio(bestD, bestN, ceilD, ceilN) <= 0:
                    ceilD = bestD
                    ceilN = bestN
                    let newMinN = mulDivCeil192(curD, ceilN, ceilD)
                    if cmp128(newMinN, curU2) > 0:
                      limitT = 0'u64
                      break
                    let newLimitT = isqrt128(sub128(curU2, newMinN))
                    if newLimitT < limitT:
                      limitT = newLimitT

        curT = chunkEndT + 6'u64
      activeNextT[idx] = curT
      inc idx

  if hasBest:
    writeU128Line(bestN)
  else:
    writeLineText("No solution.")

proc solveAll() =
  var limitM = makeU128(0'u64, 0'u64)
  if readNextU128(limitM):
    if limitM.hi == 0'u64 and limitM.lo <= uint64(ExactSieveLimit):
      solveSmall(int(limitM.lo))
    else:
      solveLarge(limitM)
  flushOutput()

solveAll()
