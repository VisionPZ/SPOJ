{.push checks: off.}
{.push stackTrace: off.}
{.push lineTrace: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

type Pair64 = object
  x: int64
  y: int64

var inputData = ""
var readChunk = newString(1 shl 17)
while true:
  let got = readBuffer(stdin, addr readChunk[0], readChunk.len)
  if got <= 0:
    break
  let oldLen = inputData.len
  inputData.setLen(oldLen + got)
  copyMem(addr inputData[oldLen], addr readChunk[0], got)

var scanPos = 0

proc nextInt64(data: string, pos: var int): int64 {.inline.} =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(ord(data[pos]) - 48)
    pos += 1
  return value

var outBuf: array[0 .. flushBlockBytes + 64, char]
var outLen = 0

proc flushOut() {.inline.} =
  if outLen > 0:
    discard writeBuffer(stdout, addr outBuf[0], outLen)
    outLen = 0

proc writeUInt64(v: uint64) {.inline.} =
  var digits: array[0 .. 23, char]
  var n = v
  var k = 0
  if n == 0'u64:
    digits[0] = '0'
    k = 1
  else:
    while n > 0'u64:
      digits[k] = char(48 + int(n mod 10'u64))
      n = n div 10'u64
      k += 1
  while k > 0:
    k -= 1
    outBuf[outLen] = digits[k]
    outLen += 1

proc writeTriple(a, b, c: uint64) {.inline.} =
  writeUInt64(a)
  outBuf[outLen] = ' '
  outLen += 1
  writeUInt64(b)
  outBuf[outLen] = ' '
  outLen += 1
  writeUInt64(c)
  outBuf[outLen] = '\n'
  outLen += 1
  if outLen >= flushBlockBytes:
    flushOut()

proc powMod(baseVal, expVal, modVal: int64): int64 {.inline.} =
  var res: int64 = 1
  var b = baseVal mod modVal
  var e = expVal
  while e > 0:
    if (e and 1) != 0:
      res = (res * b) mod modVal
    b = (b * b) mod modVal
    e = e shr 1
  return res

proc sqrtTwoMod(p: int64): int64 =
  if (p and 7) == 7:
    return powMod(2, (p + 1) shr 2, p)
  var q = p - 1
  var s = 0
  while (q and 1) == 0:
    q = q shr 1
    s += 1
  var z: int64 = 3
  while powMod(z, (p - 1) shr 1, p) != p - 1:
    z += 1
  var m = s
  var c = powMod(z, q, p)
  var t = powMod(2, q, p)
  var r = powMod(2, (q + 1) shr 1, p)
  while t != 1:
    var i = 1
    var tmp = (t * t) mod p
    while tmp != 1:
      tmp = (tmp * tmp) mod p
      i += 1
    let b = powMod(c, 1'i64 shl (m - i - 1), p)
    m = i
    c = (b * b) mod p
    t = (t * c) mod p
    r = (r * b) mod p
  return r

proc reducePair(p: Pair64): Pair64 {.inline.} =
  var x = p.x
  var y = p.y
  while true:
    let curCost = abs(x) + abs(y)
    let ax = 3 * x - 4 * y
    let ay = 3 * y - 2 * x
    if abs(ax) + abs(ay) < curCost:
      x = ax
      y = ay
      continue
    let bx = 3 * x + 4 * y
    let by = 3 * y + 2 * x
    if abs(bx) + abs(by) < curCost:
      x = bx
      y = by
      continue
    break
  return Pair64(x: x, y: y)

proc primeRepresentation(p: int64): Pair64 =
  let r = sqrtTwoMod(p)
  var u0 = p
  var v0: int64 = 0
  var u1 = r
  var v1: int64 = 1
  while u1 > 0:
    let val = u1 * u1 - 2 * v1 * v1
    if val == p:
      return reducePair(Pair64(x: abs(u1), y: abs(v1)))
    if val == -p:
      let ax = abs(u1)
      let ay = abs(v1)
      return reducePair(Pair64(x: ax + 2 * ay, y: ax + ay))
    let q = u0 div u1
    let nu = u0 - q * u1
    let nv = v0 - q * v1
    u0 = u1
    v0 = v1
    u1 = nu
    v1 = nv
  return Pair64(x: 0, y: 0)

proc mulReduced(a, b: Pair64): Pair64 {.inline.} =
  return reducePair(Pair64(x: a.x * b.x + 2 * a.y * b.y, y: a.x * b.y + a.y * b.x))

proc sortOrbits(arr: var seq[Pair64], leftBound, rightBound: int) =
  var stackL: array[0 .. 63, int]
  var stackR: array[0 .. 63, int]
  var top = 0
  stackL[0] = leftBound
  stackR[0] = rightBound
  while top >= 0:
    let lo = stackL[top]
    let hi = stackR[top]
    top -= 1
    if hi - lo <= 16:
      for i in lo + 1 .. hi:
        let cur = arr[i]
        var j = i - 1
        while j >= lo and arr[j].x > cur.x:
          arr[j + 1] = arr[j]
          j -= 1
        arr[j + 1] = cur
      continue
    let mid = (lo + hi) shr 1
    if arr[mid].x < arr[lo].x:
      swap(arr[mid], arr[lo])
    if arr[hi].x < arr[lo].x:
      swap(arr[hi], arr[lo])
    if arr[mid].x < arr[hi].x:
      swap(arr[mid], arr[hi])
    let pivot = arr[hi].x
    var i = lo
    var j = hi
    while true:
      while arr[i].x < pivot:
        i += 1
      j -= 1
      while j > lo and arr[j].x > pivot:
        j -= 1
      if i >= j:
        break
      swap(arr[i], arr[j])
      i += 1
    swap(arr[i], arr[hi])
    if i - 1 - lo > hi - (i + 1):
      if lo < i - 1:
        top += 1
        stackL[top] = lo
        stackR[top] = i - 1
      if i + 1 < hi:
        top += 1
        stackL[top] = i + 1
        stackR[top] = hi
    else:
      if i + 1 < hi:
        top += 1
        stackL[top] = i + 1
        stackR[top] = hi
      if lo < i - 1:
        top += 1
        stackL[top] = lo
        stackR[top] = i - 1

proc advancePair(x0, y0, steps, modVal: uint64): tuple[x, y: uint64] {.inline.} =
  var a00 = 1'u64 mod modVal
  var a01 = 0'u64
  var a10 = 0'u64
  var a11 = 1'u64 mod modVal
  var b00 = 3'u64 mod modVal
  var b01 = 4'u64 mod modVal
  var b10 = 2'u64 mod modVal
  var b11 = 3'u64 mod modVal
  var e = steps
  while e > 0'u64:
    if (e and 1'u64) != 0'u64:
      let c00 = (a00 * b00 + a01 * b10) mod modVal
      let c01 = (a00 * b01 + a01 * b11) mod modVal
      let c10 = (a10 * b00 + a11 * b10) mod modVal
      let c11 = (a10 * b01 + a11 * b11) mod modVal
      a00 = c00
      a01 = c01
      a10 = c10
      a11 = c11
    let d00 = (b00 * b00 + b01 * b10) mod modVal
    let d01 = (b00 * b01 + b01 * b11) mod modVal
    let d10 = (b10 * b00 + b11 * b10) mod modVal
    let d11 = (b10 * b01 + b11 * b11) mod modVal
    b00 = d00
    b01 = d01
    b10 = d10
    b11 = d11
    e = e shr 1
  result.x = (a00 * x0 + a01 * y0) mod modVal
  result.y = (a10 * x0 + a11 * y0) mod modVal

var choices = newSeqOfCap[Pair64](4096)
var nextChoices = newSeqOfCap[Pair64](4096)
var posPowers: array[0 .. 64, Pair64]
var negPowers: array[0 .. 64, Pair64]
var splitFactors: array[0 .. 64, Pair64]

let caseCount = int(nextInt64(inputData, scanPos))
for tc in 0 ..< caseCount:
  let targetIndex = nextInt64(inputData, scanPos)
  let differenceValue = nextInt64(inputData, scanPos)
  let modulusValue = uint64(nextInt64(inputData, scanPos))
  let doubleModulus = 2'u64 * modulusValue
  let factorCount = int(nextInt64(inputData, scanPos))
  choices.setLen 1
  choices[0] = Pair64(x: 1, y: 1)
  var inertScale: uint64 = 1'u64 mod doubleModulus
  var splitProduct: int64 = 1
  for fi in 0 ..< factorCount:
    let p = nextInt64(inputData, scanPos)
    let e = int(nextInt64(inputData, scanPos))
    let rem = p and 7
    if p == 2 or rem == 3 or rem == 5:
      let pMod = uint64(p) mod doubleModulus
      for rep in 0 ..< e:
        inertScale = (inertScale * pMod) mod doubleModulus
    else:
      for rep in 0 ..< e:
        splitProduct *= p
      let repPos = primeRepresentation(p)
      let repNeg = Pair64(x: repPos.x, y: -repPos.y)
      let totalExp = 2 * e
      posPowers[0] = Pair64(x: 1, y: 0)
      negPowers[0] = Pair64(x: 1, y: 0)
      for k in 1 .. totalExp:
        posPowers[k] = mulReduced(posPowers[k - 1], repPos)
        negPowers[k] = mulReduced(negPowers[k - 1], repNeg)
      for k in 0 .. totalExp:
        splitFactors[k] = mulReduced(posPowers[k], negPowers[totalExp - k])
      nextChoices.setLen 0
      for ci in 0 ..< choices.len:
        let cur = choices[ci]
        for k in 0 .. totalExp:
          nextChoices.add(mulReduced(cur, splitFactors[k]))
      swap(choices, nextChoices)
  for ci in 0 ..< choices.len:
    var x = choices[ci].x
    var y = choices[ci].y
    if y < 0:
      x = -x
      y = -y
    while x <= splitProduct:
      let nx = 3 * x + 4 * y
      let ny = 2 * x + 3 * y
      x = nx
      y = ny
    while true:
      let px = 3 * x - 4 * y
      let py = 3 * y - 2 * x
      if px > splitProduct and py > 0:
        x = px
        y = py
      else:
        break
    choices[ci] = Pair64(x: x, y: y)
  if choices.len > 1:
    sortOrbits(choices, 0, choices.len - 1)
  var uniqueLen = 0
  for ci in 0 ..< choices.len:
    if uniqueLen == 0 or choices[ci].x != choices[uniqueLen - 1].x:
      choices[uniqueLen] = choices[ci]
      uniqueLen += 1
  let orbitCount = int64(uniqueLen)
  let zeroBased = targetIndex - 1
  let qSteps = uint64(zeroBased div orbitCount)
  let remIdx = int(zeroBased mod orbitCount)
  let basePair = choices[remIdx]
  let x0 = ((uint64(basePair.x) mod doubleModulus) * inertScale) mod doubleModulus
  let y0 = ((uint64(basePair.y) mod doubleModulus) * inertScale) mod doubleModulus
  let advanced = advancePair(x0, y0, qSteps, doubleModulus)
  let dMod2m = uint64(differenceValue) mod doubleModulus
  let diffMod2m = if advanced.x >= dMod2m: advanced.x - dMod2m else: advanced.x + doubleModulus - dMod2m
  let sideA = (diffMod2m shr 1) mod modulusValue
  let sideB = (sideA + (uint64(differenceValue) mod modulusValue)) mod modulusValue
  let sideC = advanced.y mod modulusValue
  writeTriple(sideA, sideB, sideC)

flushOut()
