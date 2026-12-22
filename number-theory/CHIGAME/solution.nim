{.push checks: off.}
{.passC: "-O3".}

const
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FlushMargin = 64
  ChunkBase = 1_000_000_000'i64
  FirstDigitCode = 48
  MaxPlayers = 10
  MaxLimbs = 4

type
  SmallBig = object
    limbs: array[MaxLimbs, int64]
    count: int

var
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int
  rawA: array[MaxPlayers, int64]
  rawB: array[MaxPlayers, int64]
  startVal: array[MaxPlayers, int64]
  stepVal: array[MaxPlayers, int64]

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

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc trimBig(num: var SmallBig) =
  while num.count > 0 and num.limbs[num.count - 1] == 0:
    dec num.count

proc setSmall(dst: var SmallBig; val: int64) =
  if val == 0:
    dst.count = 0
    return
  dst.limbs[0] = val
  dst.count = 1

proc cmpBig(left: SmallBig; right: SmallBig): int =
  if left.count != right.count:
    return (if left.count < right.count: -1 else: 1)
  var idx = left.count - 1
  while idx >= 0:
    if left.limbs[idx] != right.limbs[idx]:
      return (if left.limbs[idx] < right.limbs[idx]: -1 else: 1)
    dec idx
  return 0

proc modSmall(num: SmallBig; divisor: int64): int64 =
  var rem = 0'i64
  var idx = num.count - 1
  while idx >= 0:
    rem = (rem * ChunkBase + num.limbs[idx]) mod divisor
    dec idx
  return rem

proc mulSmall(num: var SmallBig; factor: int64) =
  if num.count == 0 or factor == 1'i64:
    return
  if factor == 0'i64:
    num.count = 0
    return
  var carry = 0'i64
  for idx in 0 ..< num.count:
    let prod = num.limbs[idx] * factor + carry
    num.limbs[idx] = prod mod ChunkBase
    carry = prod div ChunkBase
  while carry > 0:
    num.limbs[num.count] = carry mod ChunkBase
    inc num.count
    carry = carry div ChunkBase

proc addScaled(dst: var SmallBig; term: SmallBig; factor: int64) =
  if term.count == 0 or factor == 0'i64:
    return
  var carry = 0'i64
  var idx = 0
  let limit = (if dst.count > term.count: dst.count else: term.count)
  while idx < limit or carry > 0:
    let cur = (if idx < dst.count: dst.limbs[idx] else: 0'i64)
    let add = (if idx < term.count: term.limbs[idx] else: 0'i64)
    let sum = cur + add * factor + carry
    dst.limbs[idx] = sum mod ChunkBase
    carry = sum div ChunkBase
    inc idx
  if idx > dst.count:
    dst.count = idx
  trimBig(dst)

proc addBig(dst: var SmallBig; other: SmallBig) =
  addScaled(dst, other, 1'i64)

proc subSmall(src: SmallBig; val: int64; dst: var SmallBig) =
  var borrow = val
  dst.count = src.count
  for idx in 0 ..< src.count:
    let cur = src.limbs[idx] - borrow
    if cur >= 0:
      dst.limbs[idx] = cur
      borrow = 0
    else:
      dst.limbs[idx] = cur + ChunkBase
      borrow = 1
  trimBig(dst)

proc divSmall(src: SmallBig; divisor: int64; dst: var SmallBig) =
  var rem = 0'i64
  dst.count = src.count
  var idx = src.count - 1
  while idx >= 0:
    let combined = rem * ChunkBase + src.limbs[idx]
    dst.limbs[idx] = combined div divisor
    rem = combined mod divisor
    dec idx
  trimBig(dst)

proc appendBigLine(num: SmallBig) =
  if outputPos + FlushMargin > OutputBufSize:
    flushOutput()
  if num.count == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
  var revDigits: array[12, char]
  var rem = num.limbs[num.count - 1]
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

proc gcdVal(a: int64; b: int64): int64 =
  var x = a
  var y = b
  while y != 0'i64:
    let r = x mod y
    x = y
    y = r
  return x

proc modInv(a: int64; m: int64): int64 =
  var oldR = a mod m
  var r = m
  var oldS = 1'i64
  var s = 0'i64
  while r != 0'i64:
    let q = oldR div r
    let nextR = oldR - q * r
    oldR = r
    r = nextR
    let nextS = oldS - q * s
    oldS = s
    s = nextS
  var res = oldS mod m
  if res < 0'i64:
    res += m
  return res

proc solveCase(n: int) =
  for idx in 0 ..< n:
    discard readNextInt64(rawA[idx])
    discard readNextInt64(rawB[idx])

  var maxStart = 0'i64
  for idx in 0 ..< n:
    let rightIdx = (if idx + 1 == n: 0 else: idx + 1)
    let leftIdx = (if idx == 0: n - 1 else: idx - 1)
    let sVal = rawA[rightIdx]
    startVal[idx] = sVal
    stepVal[idx] = rawB[leftIdx]
    if sVal > maxStart:
      maxStart = sVal

  var rem: SmallBig
  var modulus: SmallBig
  setSmall(rem, 0'i64)
  setSmall(modulus, 1'i64)

  for idx in 0 ..< n:
    let b = stepVal[idx]
    let a = startVal[idx] mod b
    let mMod = modSmall(modulus, b)
    let rMod = modSmall(rem, b)
    var diff = a - rMod
    if diff < 0'i64:
      diff += b
    let g = gcdVal(mMod, b)
    if g == 1'i64:
      let inv = modInv(mMod, b)
      let t = (diff * inv) mod b
      addScaled(rem, modulus, t)
      mulSmall(modulus, b)
    else:
      let bRed = b div g
      if bRed > 1'i64:
        let inv = modInv(mMod div g, bRed)
        let t = ((diff div g) * inv) mod bRed
        addScaled(rem, modulus, t)
        mulSmall(modulus, bRed)

  var common = rem
  if modulus.count > 1 or modulus.limbs[0] > maxStart:
    let remVal = (if rem.count == 0: 0'i64 else: rem.limbs[0])
    if rem.count <= 1 and remVal < maxStart:
      addBig(common, modulus)
  else:
    let mVal = modulus.limbs[0]
    let rVal = (if rem.count == 0: 0'i64 else: rem.limbs[0])
    var gap = (maxStart - rVal) mod mVal
    if gap < 0'i64:
      gap += mVal
    let target = (if gap == 0'i64: maxStart else: maxStart + (mVal - gap))
    setSmall(common, target)

  var best: SmallBig
  var diffBig: SmallBig
  var rounds: SmallBig
  setSmall(best, 0'i64)
  for idx in 0 ..< n:
    subSmall(common, startVal[idx], diffBig)
    divSmall(diffBig, stepVal[idx], rounds)
    if cmpBig(rounds, best) > 0:
      best = rounds

  appendBigLine(best)

proc main() =
  var nVal = 0'i64
  while readNextInt64(nVal):
    if nVal == 0'i64:
      break
    solveCase(int(nVal))
  flushOutput()

main()
