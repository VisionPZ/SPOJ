{.push checks: off.}
{.passC: "-O3".}

const
  SieveLim = 1200000
  MaxPrimes = 100000
  SmallLim = 25000
  BufSize = 1 shl 18
  FlushGap = 32
  NoSol = "No solution.\n"

var
  comp: array[SieveLim + 1, uint8]
  primes: array[MaxPrimes, uint32]
  pCount: int
  sBestN, sBestP: array[SmallLim + 1, uint32]
  inBuf, outBuf: array[BufSize, char]
  inPos, inLen, outPos: int

proc isPerm(leftNum, rightNum: uint64): bool =
  var counts: array[10, int]
  var leftVal = leftNum
  var rightVal = rightNum
  while leftVal > 0'u64 and rightVal > 0'u64:
    let nextL = leftVal div 10'u64
    let nextR = rightVal div 10'u64
    inc counts[int(leftVal - nextL * 10'u64)]
    dec counts[int(rightVal - nextR * 10'u64)]
    leftVal = nextL
    rightVal = nextR
  if leftVal != rightVal: return false
  for digit in 0 .. 9:
    if counts[digit] != 0: return false
  true

proc mul128(valA, valB: uint64): tuple[hi, lo: uint64] =
  let aLo = valA and 0xFFFFFFFF'u64
  let aHi = valA shr 32
  let bLo = valB and 0xFFFFFFFF'u64
  let bHi = valB shr 32
  let pLo = aLo * bLo
  let mA = aHi * bLo
  let mB = aLo * bHi
  let carry = (pLo shr 32) + (mA and 0xFFFFFFFF'u64) + (mB and 0xFFFFFFFF'u64)
  (aHi * bHi + (mA shr 32) + (mB shr 32) + (carry shr 32), (pLo and 0xFFFFFFFF'u64) or (carry shl 32))

proc cmpMul(a1, b1, a2, b2: uint64): int =
  let prodL = mul128(a1, b1)
  let prodR = mul128(a2, b2)
  if prodL.hi != prodR.hi: return if prodL.hi < prodR.hi: -1 else: 1
  if prodL.lo != prodR.lo: return if prodL.lo < prodR.lo: -1 else: 1
  0

proc mulMod(valA, valB, modulus: uint64): uint64 =
  var acc = 0'u64
  var addend = valA mod modulus
  var mult = valB
  while mult > 0'u64:
    let room = modulus - addend
    if (mult and 1'u64) != 0'u64: acc = if acc >= room: acc - room else: acc + addend
    mult = mult shr 1
    if mult > 0'u64: addend = if addend >= room: addend - room else: addend + addend
  acc

proc powMod(baseVal, expVal, modulus: uint64): uint64 =
  var acc = 1'u64
  var curBase = baseVal mod modulus
  var curExp = expVal
  while curExp > 0'u64:
    if (curExp and 1'u64) != 0'u64: acc = mulMod(acc, curBase, modulus)
    curExp = curExp shr 1
    if curExp > 0'u64: curBase = mulMod(curBase, curBase, modulus)
  acc

proc isPrime64(cand: uint64): bool =
  if cand < 2'u64: return false
  if cand <= uint64(SieveLim): return comp[int(cand)] == 0'u8
  const bases = [2'u64, 3'u64, 5'u64, 7'u64, 11'u64, 13'u64, 17'u64]
  for base in bases:
    if cand mod base == 0'u64: return false
  var oddPart = cand - 1'u64
  var shifts = 0
  while (oddPart and 1'u64) == 0'u64:
    oddPart = oddPart shr 1
    inc shifts
  for base in bases:
    var w = powMod(base, oddPart, cand)
    if w == 1'u64 or w == cand - 1'u64: continue
    var ok = false
    for s in 1 ..< shifts:
      w = mulMod(w, w, cand)
      if w == cand - 1'u64:
        ok = true
        break
    if not ok: return false
  true

proc intSqrt(value: uint64): uint64 =
  if value < 2'u64: return value
  var lo = 1'u64
  var hi = if value < 1000000000'u64: value else: 1000001'u64
  while lo <= hi:
    let mid = (lo + hi) shr 1
    if mid <= value div mid: lo = mid + 1'u64 else: hi = mid - 1'u64
  hi

proc intCbrt(value: uint64): uint64 =
  var lo = 0'u64
  var hi = 10000'u64
  while lo <= hi:
    let mid = (lo + hi) shr 1
    if mid * mid * mid <= value: lo = mid + 1'u64 else: hi = mid - 1'u64
  hi

proc buildPrimes() =
  comp[0] = 1'u8
  comp[1] = 1'u8
  var num = 2
  while num * num <= SieveLim:
    if comp[num] == 0'u8:
      var mult = num * num
      while mult <= SieveLim:
        comp[mult] = 1'u8
        mult += num
    inc num
  for idx in 2 .. SieveLim:
    if comp[idx] == 0'u8:
      primes[pCount] = uint32(idx)
      inc pCount

proc scanTotients(lim: int; savePrefix: bool): uint64 =
  var phiTab = newSeq[uint32](lim + 1)
  for idx in 0 .. lim: phiTab[idx] = uint32(idx)
  for idx in 2 .. lim:
    if phiTab[idx] == uint32(idx):
      var mult = idx
      while mult <= lim:
        phiTab[mult] -= phiTab[mult] div uint32(idx)
        mult += idx
  var bestN = 0'u64
  var bestP = 0'u64
  var bestD = 0'u64
  for idx in 2 .. lim:
    let curN = uint64(idx)
    let curP = uint64(phiTab[idx])
    if curN mod 9'u64 == curP mod 9'u64 and isPerm(curN, curP):
      let curD = curN - curP
      if bestN == 0'u64 or cmpMul(curD, bestP, bestD, curP) <= 0:
        bestN = curN; bestP = curP; bestD = curD
    if savePrefix:
      sBestN[idx] = uint32(bestN); sBestP[idx] = uint32(bestP)
  bestN

proc upperPrime(target: uint64): int =
  var lo = 0
  var hi = pCount - 1
  var found = -1
  while lo <= hi:
    let mid = (lo + hi) shr 1
    if uint64(primes[mid]) <= target:
      found = mid; lo = mid + 1
    else: hi = mid - 1
  found

proc tryPair(pVal, qVal: uint64; bestN, bestP, bestD: var uint64): bool =
  let candN = pVal * qVal
  let candP = (pVal - 1'u64) * (qVal - 1'u64)
  if not isPerm(candN, candP): return false
  let candD = pVal + qVal - 1'u64
  let ordVal = cmpMul(candD, bestP, bestD, candP)
  if ordVal < 0 or (ordVal == 0 and candN > bestN):
    bestN = candN; bestP = candP; bestD = candD
  true

proc solveQuery(lim: uint64): uint64 =
  if lim <= 21'u64: return 0'u64
  let maxCand = lim - 1'u64
  if maxCand <= uint64(SmallLim): return uint64(sBestN[int(maxCand)])
  var bestN = uint64(sBestN[SmallLim])
  var bestP = uint64(sBestP[SmallLim])
  var bestD = bestN - bestP
  var pIdx = upperPrime(intSqrt(maxCand))
  while pIdx >= 0:
    let pVal = uint64(primes[pIdx])
    if pVal < 3'u64: break
    let numVal = bestN * (pVal - 1'u64)
    let denVal = bestP * pVal
    if numVal <= denVal: break
    let gapVal = numVal - denVal
    if cmpMul(maxCand, gapVal, pVal, numVal) < 0: break
    var qMin = (numVal - 1'u64) div gapVal + 1'u64
    if qMin <= pVal: qMin = pVal + 1'u64
    let qMax = maxCand div pVal
    if qMin > qMax:
      dec pIdx; continue
    let mod9 = (10'u64 - (pVal mod 9'u64)) mod 9'u64
    var hit = false
    if qMax > uint64(SieveLim):
      let mod18 = if (mod9 and 1'u64) == 1'u64: mod9 else: mod9 + 9'u64
      var qVal = qMax
      let rem18 = qVal mod 18'u64
      qVal -= (if rem18 >= mod18: rem18 - mod18 else: rem18 + 18'u64 - mod18)
      let stopQ = if qMin > uint64(SieveLim): qMin else: uint64(SieveLim) + 1'u64
      while qVal >= stopQ:
        if isPrime64(qVal) and tryPair(pVal, qVal, bestN, bestP, bestD):
          hit = true; break
        if qVal < 18'u64: break
        qVal -= 18'u64
    if not hit and qMin <= uint64(SieveLim):
      var qIdx = upperPrime(if qMax < uint64(SieveLim): qMax else: uint64(SieveLim))
      while qIdx > pIdx:
        let qVal = uint64(primes[qIdx])
        if qVal < qMin: break
        if qVal mod 9'u64 == mod9 and tryPair(pVal, qVal, bestN, bestP, bestD): break
        dec qIdx
    dec pIdx
  if intCbrt(maxCand) * bestD > bestN: return scanTotients(int(maxCand), false)
  bestN

proc refill(): bool =
  inPos = 0
  inLen = readBuffer(stdin, addr inBuf[0], BufSize)
  inLen > 0

proc readUint64(parsed: var uint64): bool =
  var ch = '\0'
  while true:
    if inPos >= inLen and not refill(): return false
    ch = inBuf[inPos]; inc inPos
    if ch > ' ': break
  var acc = 0'u64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'u64 + uint64(ord(ch) - ord('0'))
    if inPos >= inLen and not refill(): break
    ch = inBuf[inPos]; inc inPos
  parsed = acc
  true

proc flushOut() =
  if outPos > 0:
    discard writeBuffer(stdout, addr outBuf[0], outPos)
    outPos = 0

proc writeUint64Line(value: uint64) =
  var digits: array[24, char]
  var count = 0
  var cur = value
  if cur == 0'u64:
    outBuf[outPos] = '0'; inc outPos
  else:
    while cur > 0'u64:
      let nextCur = cur div 10'u64
      digits[count] = char(ord('0') + int(cur - nextCur * 10'u64))
      inc count; cur = nextCur
    while count > 0:
      dec count; outBuf[outPos] = digits[count]; inc outPos
  outBuf[outPos] = '\n'; inc outPos

proc solveAll() =
  buildPrimes()
  discard scanTotients(SmallLim, true)
  var totalU = 0'u64
  if not readUint64(totalU): return
  let total = int(totalU)
  var queries = newSeq[uint64](total)
  var order = newSeq[int](total)
  var answers = newSeq[uint64](total)
  for idx in 0 ..< total:
    var lim = 0'u64
    if not readUint64(lim): break
    queries[idx] = lim; order[idx] = idx
  for idx in 1 ..< total:
    let keyIdx = order[idx]
    let keyVal = queries[keyIdx]
    var pos = idx - 1
    while pos >= 0 and queries[order[pos]] < keyVal:
      order[pos + 1] = order[pos]; dec pos
    order[pos + 1] = keyIdx
  var lastBest = 0'u64
  for idx in 0 ..< total:
    let qIdx = order[idx]
    let lim = queries[qIdx]
    if lastBest > 0'u64 and lastBest < lim: answers[qIdx] = lastBest
    else:
      lastBest = solveQuery(lim); answers[qIdx] = lastBest
  for idx in 0 ..< total:
    if outPos + FlushGap >= BufSize: flushOut()
    if answers[idx] == 0'u64:
      for pos in 0 ..< NoSol.len:
        outBuf[outPos] = NoSol[pos]; inc outPos
    else: writeUint64Line(answers[idx])
  flushOut()

solveAll()
