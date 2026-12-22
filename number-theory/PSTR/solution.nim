{.push checks: off.}
{.passC: "-O3".}

const
  Modulus: int64 = 1_000_000_007
  BlockShift = 10
  BlockSize = 1 shl BlockShift
  BlockMask = BlockSize - 1
  MaxAlpha = 26
  MaxHighBlocks = (1_000_000 shr BlockShift) + 1
  OutCap = 1 shl 18

var
  powLow: array[MaxAlpha + 1, array[BlockSize, int32]]
  powHigh: array[MaxAlpha + 1, array[MaxHighBlocks, int32]]
  alphaReady: array[MaxAlpha + 1, bool]
  outBuf = newString(OutCap)
  outLen = 0
  inputBuf: string
  inputPos = 0

proc loadStdin(): string =
  var data = newString(0)
  var chunk = newString(1 shl 18)
  while true:
    let got = stdin.readBuffer(addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLen = data.len
    data.setLen(oldLen + got)
    copyMem(addr data[oldLen], addr chunk[0], got)
  result = data

proc nextInt(value: var int): bool =
  let total = inputBuf.len
  while inputPos < total and ord(inputBuf[inputPos]) <= 32:
    inc inputPos
  if inputPos >= total:
    return false
  var parsed = 0
  while inputPos < total:
    let code = ord(inputBuf[inputPos])
    if code < ord('0') or code > ord('9'):
      break
    parsed = parsed * 10 + (code - ord('0'))
    inc inputPos
  value = parsed
  true

proc flushOut() =
  if outLen > 0:
    discard stdout.writeBuffer(addr outBuf[0], outLen)
    outLen = 0

proc writeIntLine(value: int64) =
  if outLen + 24 > OutCap:
    flushOut()
  var digits: array[24, char]
  var count = 0
  var temp = value
  if temp == 0:
    digits[0] = '0'
    count = 1
  else:
    while temp > 0:
      let nextTemp = temp div 10
      digits[count] = char(ord('0') + int(temp - nextTemp * 10))
      inc count
      temp = nextTemp
  var idx = count - 1
  while idx >= 0:
    outBuf[outLen] = digits[idx]
    inc outLen
    dec idx
  outBuf[outLen] = '\n'
  inc outLen

proc buildSpf(limit: int): seq[int32] =
  var spf = newSeq[int32](limit + 1)
  var primes = newSeq[int32](0)
  var i = 2
  while i <= limit:
    if spf[i] == 0:
      spf[i] = int32(i)
      primes.add(int32(i))
    let curSpf = int(spf[i])
    var j = 0
    while j < primes.len:
      let prime = int(primes[j])
      if prime > curSpf:
        break
      if int64(i) * int64(prime) > int64(limit):
        break
      spf[i * prime] = int32(prime)
      inc j
    inc i
  result = spf

proc buildPowerTable(alpha: int; maxHigh: int) =
  let base = int64(alpha)
  powLow[alpha][0] = 1
  for i in 1 ..< BlockSize:
    powLow[alpha][i] = int32((int64(powLow[alpha][i - 1]) * base) mod Modulus)
  let stepPower = (int64(powLow[alpha][BlockMask]) * base) mod Modulus
  powHigh[alpha][0] = 1
  for i in 1 .. maxHigh:
    powHigh[alpha][i] = int32((int64(powHigh[alpha][i - 1]) * stepPower) mod Modulus)
  alphaReady[alpha] = true

proc countPrimeStrings(alpha: int; length: int; spf: seq[int32]): int64 =
  if length == 1:
    return int64(alpha)
  if alpha == 1:
    return 0
  var factors: array[8, int]
  var factorCount = 0
  var temp = length
  while temp > 1:
    let prime = int(spf[temp])
    factors[factorCount] = prime
    inc factorCount
    while temp mod prime == 0:
      temp = temp div prime
  var posTerms: array[64, int32]
  var negTerms: array[64, int32]
  posTerms[0] = int32(length)
  var posCount = 1
  var negCount = 0
  for i in 0 ..< factorCount:
    let prime = factors[i]
    let prevPos = posCount
    let prevNeg = negCount
    for j in 0 ..< prevNeg:
      posTerms[posCount] = int32(int(negTerms[j]) div prime)
      inc posCount
    for j in 0 ..< prevPos:
      negTerms[negCount] = int32(int(posTerms[j]) div prime)
      inc negCount
  var posSum: int64 = 0
  for i in 0 ..< posCount:
    let exponent = int(posTerms[i])
    posSum += (int64(powHigh[alpha][exponent shr BlockShift]) *
               int64(powLow[alpha][exponent and BlockMask])) mod Modulus
  var negSum: int64 = 0
  for i in 0 ..< negCount:
    let exponent = int(negTerms[i])
    negSum += (int64(powHigh[alpha][exponent shr BlockShift]) *
               int64(powLow[alpha][exponent and BlockMask])) mod Modulus
  var answer = (posSum - negSum) mod Modulus
  if answer < 0:
    answer += Modulus
  result = answer

proc main() =
  inputBuf = loadStdin()
  var caseCount = 0
  if not nextInt(caseCount):
    return
  var queryAlpha = newSeq[int8](caseCount)
  var queryLen = newSeq[int32](caseCount)
  var actual = 0
  var maxLength = 1
  while actual < caseCount:
    var alpha = 0
    var length = 0
    if not nextInt(alpha) or not nextInt(length):
      break
    queryAlpha[actual] = int8(alpha)
    queryLen[actual] = int32(length)
    if length > maxLength:
      maxLength = length
    inc actual
  let spf = buildSpf(maxLength)
  let maxHigh = maxLength shr BlockShift
  for i in 0 ..< actual:
    let alpha = int(queryAlpha[i])
    let length = int(queryLen[i])
    if alpha >= 2 and length > 1 and not alphaReady[alpha]:
      buildPowerTable(alpha, maxHigh)
    writeIntLine(countPrimeStrings(alpha, length, spf))
  flushOut()

main()
{.pop.}
