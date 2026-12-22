{.push checks: off.}
{.passC: "-O3".}

const
  BufCap = 1 shl 18
  MaxN = 1000
  MaxFact = 45
  SmallCount = 14
  MaxTerms = 64
  SmallPrimes: array[SmallCount, int] = [
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43
  ]

type
  ExpVec = array[SmallCount, int]

var
  inBuf: array[BufCap, char]
  inPos: int = 0
  inLen: int = 0
  outBuf: array[BufCap, char]
  outPos: int = 0
  digitBuf: array[24, char]
  isComp: array[MaxN + 1, bool]
  factExp: array[MaxFact + 1, ExpVec]
  bestLen: int = MaxTerms + 1
  bestTerms: array[MaxTerms, int]
  curTerms: array[MaxTerms, int]

proc refillInput(): bool =
  inPos = 0
  inLen = stdin.readBuffer(addr inBuf[0], BufCap)
  return inLen > 0

proc nextByte(ch: var char): bool =
  if inPos >= inLen:
    if not refillInput():
      return false
  ch = inBuf[inPos]
  inc inPos
  return true

proc readInt(val: var int): bool =
  var ch: char
  while true:
    if not nextByte(ch):
      return false
    if ch >= '0' and ch <= '9':
      break
  var acc = ord(ch) - ord('0')
  while true:
    if not nextByte(ch):
      break
    if ch < '0' or ch > '9':
      break
    acc = acc * 10 + (ord(ch) - ord('0'))
  val = acc
  return true

proc flushOutput() =
  if outPos > 0:
    var written = 0
    while written < outPos:
      let sent = stdout.writeBuffer(addr outBuf[written], outPos - written)
      if sent <= 0:
        break
      written += sent
    outPos = 0

proc writeChar(ch: char) =
  if outPos >= BufCap:
    flushOutput()
  outBuf[outPos] = ch
  inc outPos

proc writeText(text: string) =
  for i in 0 ..< text.len:
    writeChar(text[i])

proc writeNumber(x: int) =
  var v = x
  var idx = 0
  if v == 0:
    digitBuf[0] = '0'
    idx = 1
  else:
    while v > 0:
      digitBuf[idx] = char(ord('0') + (v mod 10))
      v = v div 10
      inc idx
  while idx > 0:
    dec idx
    writeChar(digitBuf[idx])

proc initTables(limit: int) =
  isComp[0] = true
  isComp[1] = true
  var i = 2
  while i * i <= limit:
    if not isComp[i]:
      var j = i * i
      while j <= limit:
        isComp[j] = true
        j += i
    inc i
  for a in 2 .. MaxFact:
    for idx in 0 ..< SmallCount:
      let p = SmallPrimes[idx]
      var t = a
      var count = 0
      while t > 0:
        t = t div p
        count += t
      factExp[a][idx] = count

proc addFactorization(x: int, vec: var ExpVec): bool =
  var rem = x
  for idx in 0 ..< SmallCount:
    let p = SmallPrimes[idx]
    while rem mod p == 0:
      rem = rem div p
      inc vec[idx]
  return rem == 1

proc isMonotone(vec: ExpVec): bool =
  for idx in 0 ..< SmallCount - 1:
    if vec[idx] < vec[idx + 1]:
      return false
  return true

proc searchTerms(rem: ExpVec, maxAllowed: int, curLen: int) =
  var topIdx = SmallCount - 1
  while topIdx >= 0 and rem[topIdx] == 0:
    dec topIdx
  if topIdx < 0:
    if curLen < bestLen:
      bestLen = curLen
      for i in 0 ..< curLen:
        bestTerms[i] = curTerms[curLen - 1 - i]
    return
  if curLen + 1 >= bestLen:
    return
  let topPrime = SmallPrimes[topIdx]
  if topPrime > maxAllowed:
    return
  var upper = maxAllowed
  if topIdx + 1 < SmallCount and upper >= SmallPrimes[topIdx + 1]:
    upper = SmallPrimes[topIdx + 1] - 1
  let capPerTerm = factExp[upper][topIdx]
  if capPerTerm == 0:
    return
  let minNeed = (rem[topIdx] + capPerTerm - 1) div capPerTerm
  if curLen + minNeed >= bestLen:
    return
  var nextRem: ExpVec
  for cand in countdown(upper, topPrime):
    var fits = true
    for idx in 0 .. topIdx:
      let diff = rem[idx] - factExp[cand][idx]
      if diff < 0:
        fits = false
        break
      nextRem[idx] = diff
    if not fits:
      continue
    for idx in topIdx + 1 ..< SmallCount:
      nextRem[idx] = 0
    if not isMonotone(nextRem):
      continue
    curTerms[curLen] = cand
    searchTerms(nextRem, cand, curLen + 1)

proc solve(n: int) =
  initTables(n)
  if not isComp[n]:
    writeText("No solution\n")
    return
  var prevPrime = n - 1
  while prevPrime >= 2 and isComp[prevPrime]:
    dec prevPrime
  var maxSmall = prevPrime - 1
  if maxSmall > MaxFact:
    maxSmall = MaxFact
  var curExp: ExpVec
  bestLen = MaxTerms + 1
  for largest in countdown(n - 1, prevPrime):
    if not addFactorization(largest + 1, curExp):
      break
    if not isMonotone(curExp):
      continue
    curTerms[0] = largest
    searchTerms(curExp, maxSmall, 1)
    if bestLen == 2:
      break
  if bestLen > MaxTerms:
    writeText("No solution\n")
    return
  writeNumber(n)
  writeText("! = ")
  for i in 0 ..< bestLen:
    if i > 0:
      writeText(" * ")
    writeNumber(bestTerms[i])
    writeChar('!')
  writeChar('\n')

var n = 0
if readInt(n):
  solve(n)
flushOutput()
