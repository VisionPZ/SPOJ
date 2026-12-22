{.push checks: off.}
{.passC: "-O3".}

const
  OutChunkCap = 1 shl 18
  SieveLimit = 320
  MaxFactorCount = 12
  MaxQueryCount = 128

var
  rawInput = newString(1 shl 16)
  inputLen = 0
  inputPos = 0
  outBuf = newString(OutChunkCap)
  outPos = 0
  smallPrimes: array[80, int]
  smallPrimeCount = 0

proc loadInput() =
  while true:
    if inputLen == rawInput.len:
      rawInput.setLen(rawInput.len shl 1)
    let got = stdin.readBuffer(addr rawInput[inputLen], rawInput.len - inputLen)
    if got == 0:
      break
    inputLen += got
  rawInput.setLen(inputLen)

proc readInt64(val: var int64): bool =
  while inputPos < inputLen and rawInput[inputPos] <= ' ':
    inc inputPos
  if inputPos >= inputLen:
    return false
  var neg = false
  if rawInput[inputPos] == '-':
    neg = true
    inc inputPos
  var acc: int64 = 0
  while inputPos < inputLen:
    let ch = rawInput[inputPos]
    if ch < '0' or ch > '9':
      break
    acc = acc * 10 + int64(ord(ch) - ord('0'))
    inc inputPos
  val = if neg: -acc else: acc
  return true

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc ensureOut(need: int) =
  if outPos + need > OutChunkCap:
    flushOut()

proc writeText(text: string) =
  ensureOut(text.len)
  for i in 0 ..< text.len:
    outBuf[outPos] = text[i]
    inc outPos

proc writeU64(num: uint64) =
  ensureOut(24)
  if num == 0'u64:
    outBuf[outPos] = '0'
    inc outPos
    return
  var digits: array[24, char]
  var cnt = 0
  var cur = num
  while cur > 0'u64:
    digits[cnt] = char(ord('0') + int(cur mod 10'u64))
    cur = cur div 10'u64
    inc cnt
  while cnt > 0:
    dec cnt
    outBuf[outPos] = digits[cnt]
    inc outPos

proc writeChar(ch: char) =
  ensureOut(1)
  outBuf[outPos] = ch
  inc outPos

proc initSmallPrimes() =
  var composite: array[SieveLimit + 1, bool]
  for i in 2 .. SieveLimit:
    if not composite[i]:
      smallPrimes[smallPrimeCount] = i
      inc smallPrimeCount
      var mult = i * i
      while mult <= SieveLimit:
        composite[mult] = true
        mult += i

proc modInverse(value: uint64; modulus: uint64): uint64 =
  var a = int64(value mod modulus)
  var b = int64(modulus)
  var x0: int64 = 1
  var x1: int64 = 0
  while b != 0:
    let q = a div b
    let rem = a - q * b
    a = b
    b = rem
    let nx = x0 - q * x1
    x0 = x1
    x1 = nx
  if x0 < 0:
    x0 += int64(modulus)
  return uint64(x0)

proc countPrimeInFact(num: uint64; prime: uint64): int =
  var acc = 0
  var cur = num
  while cur >= prime:
    cur = cur div prime
    acc += int(cur)
  return acc

proc derangeModPe(remTotal: uint64; pe: uint64): uint64 =
  let fullCycles = remTotal div pe
  let tail = remTotal - fullCycles * pe
  var d: uint64 = 1
  var i: uint64 = 1
  let peMinusOne = pe - 1
  while i + 1'u64 <= tail:
    d = (d * (i * (i + 1'u64)) + (pe - i)) mod pe
    i += 2'u64
  if i == tail:
    d = (d * i + peMinusOne) mod pe
  if ((fullCycles and 1'u64) != 0'u64) and ((pe and 1'u64) != 0'u64):
    if d != 0'u64:
      d = pe - d
  return d

proc sortQueries(qRem: var array[MaxQueryCount, int]; qKind: var array[MaxQueryCount, int8]; count: int) =
  for i in 1 ..< count:
    let keyRem = qRem[i]
    let keyKind = qKind[i]
    var j = i - 1
    while j >= 0 and qRem[j] > keyRem:
      qRem[j + 1] = qRem[j]
      qKind[j + 1] = qKind[j]
      dec j
    qRem[j + 1] = keyRem
    qKind[j + 1] = keyKind

proc ncrModPrime(totalN: uint64; fixedCount: uint64; prime: uint64): uint64 =
  var curN = totalN
  var curK = fixedCount
  var qRem: array[MaxQueryCount, int]
  var qKind: array[MaxQueryCount, int8]
  var qCount = 0
  var negSign = false
  let halfP = prime shr 1
  while curN > 0'u64:
    let dn = curN mod prime
    let dk = curK mod prime
    if dk > dn:
      return 0'u64
    let dr = dn - dk
    if dn > halfP:
      let fold = prime - 1'u64 - dn
      if ((fold + 1'u64) and 1'u64) != 0'u64:
        negSign = not negSign
      if fold > 0'u64:
        qRem[qCount] = int(fold)
        qKind[qCount] = -1
        inc qCount
    elif dn > 0'u64:
      qRem[qCount] = int(dn)
      qKind[qCount] = 1
      inc qCount
    if dk > halfP:
      let fold = prime - 1'u64 - dk
      if ((fold + 1'u64) and 1'u64) != 0'u64:
        negSign = not negSign
      if fold > 0'u64:
        qRem[qCount] = int(fold)
        qKind[qCount] = 1
        inc qCount
    elif dk > 0'u64:
      qRem[qCount] = int(dk)
      qKind[qCount] = -1
      inc qCount
    if dr > halfP:
      let fold = prime - 1'u64 - dr
      if ((fold + 1'u64) and 1'u64) != 0'u64:
        negSign = not negSign
      if fold > 0'u64:
        qRem[qCount] = int(fold)
        qKind[qCount] = 1
        inc qCount
    elif dr > 0'u64:
      qRem[qCount] = int(dr)
      qKind[qCount] = -1
      inc qCount
    curN = curN div prime
    curK = curK div prime
  if qCount == 0:
    return if negSign: prime - 1'u64 else: 1'u64
  sortQueries(qRem, qKind, qCount)
  var numAcc: uint64 = 1
  var denAcc: uint64 = 1
  var fact: uint64 = 1
  var pos: uint64 = 1
  var qIdx = 0
  while qIdx < qCount:
    let target = uint64(qRem[qIdx])
    while pos + 1'u64 <= target:
      fact = (fact * (pos * (pos + 1'u64))) mod prime
      pos += 2'u64
    if pos == target:
      fact = (fact * pos) mod prime
      inc pos
    while qIdx < qCount and uint64(qRem[qIdx]) == target:
      if qKind[qIdx] > 0:
        numAcc = (numAcc * fact) mod prime
      else:
        denAcc = (denAcc * fact) mod prime
      inc qIdx
  var res = (numAcc * modInverse(denAcc, prime)) mod prime
  if negSign and res != 0'u64:
    res = prime - res
  return res

proc ncrModPrimePower(totalN: uint64; fixedCount: uint64; prime: uint64; expP: int; pe: uint64): uint64 =
  let remCount = totalN - fixedCount
  let vpDiff = countPrimeInFact(totalN, prime) - countPrimeInFact(fixedCount, prime) - countPrimeInFact(remCount, prime)
  if vpDiff >= expP:
    return 0
  let fullIsMinusOne = not (prime == 2'u64 and expP >= 3)
  var qRem: array[MaxQueryCount, int]
  var qKind: array[MaxQueryCount, int8]
  var qCount = 0
  var negSign = false
  var cur = totalN
  while cur > 0'u64:
    let blocks = cur div pe
    if fullIsMinusOne and (blocks and 1'u64) != 0'u64:
      negSign = not negSign
    let rem = cur - blocks * pe
    if rem > 0'u64:
      qRem[qCount] = int(rem)
      qKind[qCount] = 1
      inc qCount
    cur = cur div prime
  cur = fixedCount
  while cur > 0'u64:
    let blocks = cur div pe
    if fullIsMinusOne and (blocks and 1'u64) != 0'u64:
      negSign = not negSign
    let rem = cur - blocks * pe
    if rem > 0'u64:
      qRem[qCount] = int(rem)
      qKind[qCount] = -1
      inc qCount
    cur = cur div prime
  cur = remCount
  while cur > 0'u64:
    let blocks = cur div pe
    if fullIsMinusOne and (blocks and 1'u64) != 0'u64:
      negSign = not negSign
    let rem = cur - blocks * pe
    if rem > 0'u64:
      qRem[qCount] = int(rem)
      qKind[qCount] = -1
      inc qCount
    cur = cur div prime
  var numAcc: uint64 = 1
  var denAcc: uint64 = 1
  if qCount > 0:
    sortQueries(qRem, qKind, qCount)
    let maxRem = qRem[qCount - 1]
    let pInt = int(prime)
    var sinceP = 0
    var fact: uint64 = 1
    var qIdx = 0
    for i in 1 .. maxRem:
      inc sinceP
      if sinceP == pInt:
        sinceP = 0
      else:
        fact = (fact * uint64(i)) mod pe
      while qIdx < qCount and qRem[qIdx] == i:
        if qKind[qIdx] > 0:
          numAcc = (numAcc * fact) mod pe
        else:
          denAcc = (denAcc * fact) mod pe
        inc qIdx
  var res = (numAcc * modInverse(denAcc, pe)) mod pe
  if negSign and res != 0'u64:
    res = pe - res
  var multP: uint64 = 1
  for i in 0 ..< vpDiff:
    multP *= prime
  return (res * multP) mod pe

proc solveCase(totalN: uint64; fixedCount: uint64; modulus: uint64): uint64 =
  if modulus == 1'u64:
    return 0'u64
  let remCount = totalN - fixedCount
  if remCount == 0'u64:
    return 1'u64
  if remCount == 1'u64:
    return 0'u64
  var primes: array[MaxFactorCount, uint64]
  var exps: array[MaxFactorCount, int]
  var factorCount = 0
  var remMod = int(modulus)
  for i in 0 ..< smallPrimeCount:
    let p = smallPrimes[i]
    if p * p > remMod:
      break
    if remMod mod p == 0:
      var e = 0
      while remMod mod p == 0:
        remMod = remMod div p
        inc e
      primes[factorCount] = uint64(p)
      exps[factorCount] = e
      inc factorCount
  if remMod > 1:
    primes[factorCount] = uint64(remMod)
    exps[factorCount] = 1
    inc factorCount
  var ans: uint64 = 0
  var curMod: uint64 = 1
  for i in 0 ..< factorCount:
    let p = primes[i]
    let e = exps[i]
    var pe: uint64 = 1
    for j in 0 ..< e:
      pe *= p
    let cVal = if e == 1: ncrModPrime(totalN, fixedCount, p) else: ncrModPrimePower(totalN, fixedCount, p, e, pe)
    var residue: uint64 = 0
    if cVal != 0'u64:
      residue = (cVal * derangeModPe(remCount, pe)) mod pe
    if i == 0:
      ans = residue
      curMod = pe
    else:
      let curModRem = ans mod pe
      let diff = if residue >= curModRem: residue - curModRem else: residue + pe - curModRem
      let step = (diff * modInverse(curMod mod pe, pe)) mod pe
      ans = ans + curMod * step
      curMod = curMod * pe
  return ans

proc main() =
  initSmallPrimes()
  loadInput()
  var caseTotal: int64 = 0
  if not readInt64(caseTotal):
    return
  for caseIdx in 1 .. int(caseTotal):
    var rawN: int64 = 0
    var rawK: int64 = 0
    var rawM: int64 = 0
    if not readInt64(rawN) or not readInt64(rawK) or not readInt64(rawM):
      break
    let ans = solveCase(uint64(rawN), uint64(rawK), uint64(rawM))
    writeText("Case ")
    writeU64(uint64(caseIdx))
    writeText(": ")
    writeU64(ans)
    writeChar('\n')
  flushOut()

main()
