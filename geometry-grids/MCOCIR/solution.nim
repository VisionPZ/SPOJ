{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxPoints = 100
const maxTriples = maxPoints * (maxPoints - 1) * (maxPoints - 2) div 6
const maxSlots = 1 shl 18

const P = 0x7FFFFFFF'u64

proc mm(a, b: uint64): uint64 {.inline.} =
  let t = a * b
  var r = (t and P) + (t shr 31)
  r = (r and P) + (r shr 31)
  if r >= P: r -= P
  r

type U128 = object
  lo, hi: uint64
  neg: bool

proc mul128(a, b: int): U128 {.inline.} =
  result.neg = (a < 0) xor (b < 0)
  let ua = uint64(abs a)
  let ub = uint64(abs b)
  let a0 = ua and 0xFFFFFFFF'u64
  let a1 = ua shr 32
  let b0 = ub and 0xFFFFFFFF'u64
  let b1 = ub shr 32
  let p00 = a0 * b0
  let p01 = a0 * b1
  let p10 = a1 * b0
  let p11 = a1 * b1
  let mid = (p00 shr 32) + (p01 and 0xFFFFFFFF'u64) + (p10 and 0xFFFFFFFF'u64)
  result.lo = (p00 and 0xFFFFFFFF'u64) or (mid shl 32)
  result.hi = p11 + (p01 shr 32) + (p10 shr 32) + (mid shr 32)

proc same(a, b: U128): bool {.inline.} =
  a.neg == b.neg and a.lo == b.lo and a.hi == b.hi

proc normMod(x: int): uint64 {.inline.} =
  var r = x mod int(P)
  if r < 0: r += int(P)
  uint64(r)

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] != '-' and
      (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  sign * value

proc inputLeft(): bool =
  while scanPos < inputData.len and inputData[scanPos] != '-' and
      (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  scanPos < inputData.len

var pointX: array[maxPoints, int]
var pointY: array[maxPoints, int]
var squaredNorm: array[maxPoints, int]

var pointsForTripleCount = newSeq[int](maxTriples + 1)
for circleSize in 3..maxPoints:
  pointsForTripleCount[circleSize * (circleSize - 1) * (circleSize - 2) div 6] = circleSize

var slotMaskForCount: array[maxPoints + 1, int]
for n in 0..maxPoints:
  let triples = n * (n - 1) * (n - 2) div 6
  var wanted = 3 * triples div 2
  var slots = 4
  while slots < wanted:
    slots = slots shl 1
  slotMaskForCount[n] = slots - 1

var keyRep: array[maxSlots, uint32]
var keyHash: array[maxSlots, uint64]
var keyCount: array[maxSlots, int32]
var keyStamp: array[maxSlots, int32]
var generation: int32 = 0

var rawDen: array[maxTriples, int]
var rawCx: array[maxTriples, int]
var rawCy: array[maxTriples, int]
var rawConst: array[maxTriples, int]
var rawRep: array[maxTriples, uint32]
var prefix: array[maxTriples + 1, uint64]

proc modinv(a0: uint64): uint64 =
  var a = int64(a0)
  var b = int64(P)
  var x0 = 1'i64
  var x1 = 0'i64
  while b != 0:
    let q = a div b
    let na = b
    b = a - q * b
    a = na
    let nx = x1
    x1 = x0 - q * x1
    x0 = nx
  var r = x0 mod int64(P)
  if r < 0: r += int64(P)
  uint64(r)

var outputBuffer = ""

while inputLeft():
  let pointCount = nextInt()
  if pointCount == 0:
    break
  for index in 0..<pointCount:
    pointX[index] = nextInt()
    pointY[index] = nextInt()
    squaredNorm[index] = pointX[index] * pointX[index] + pointY[index] * pointY[index]
  var bestCount = 1
  if pointCount >= 2:
    bestCount = 2
  inc generation
  let mask = slotMaskForCount[pointCount]
  var rawLen = 0
  for first in 0..<pointCount - 2:
    let x1 = pointX[first]
    let y1 = pointY[first]
    let n1 = squaredNorm[first]
    for second in first + 1..<pointCount - 1:
      let x2 = pointX[second]
      let y2 = pointY[second]
      let n2 = squaredNorm[second]
      let dx12 = x2 - x1
      let dy12 = y2 - y1
      for third in second + 1..<pointCount:
        let x3 = pointX[third]
        let y3 = pointY[third]
        let n3 = squaredNorm[third]
        let dx23 = x3 - x2
        let dy23 = y3 - y2
        let dx13 = x3 - x1
        let dy13 = y3 - y1
        var denominator = 2 * (x1 * dy23 - x2 * dy13 + x3 * dy12)
        if denominator == 0:
          continue
        var centerX = n1 * dy23 - n2 * dy13 + n3 * dy12
        var centerY = -n1 * dx23 + n2 * dx13 - n3 * dx12
        if denominator < 0:
          denominator = -denominator
          centerX = -centerX
          centerY = -centerY
        rawDen[rawLen] = denominator
        rawCx[rawLen] = centerX
        rawCy[rawLen] = centerY
        rawConst[rawLen] = -(denominator * n1 - 2 * centerX * x1 - 2 * centerY * y1)
        rawRep[rawLen] = uint32(first * 10000 + second * 100 + third)
        inc rawLen
  if rawLen > 0:
    prefix[0] = 1
    for index in 0..<rawLen:
      prefix[index + 1] = mm(prefix[index], uint64(rawDen[index]))
    var invAll = modinv(prefix[rawLen])
    for index in countdown(rawLen - 1, 0):
      let invDen = mm(invAll, prefix[index])
      invAll = mm(invAll, uint64(rawDen[index]))
      let kx = mm(normMod(rawCx[index]), invDen)
      let ky = mm(normMod(rawCy[index]), invDen)
      let kc = mm(normMod(rawConst[index]), invDen)
      var h = kx + (ky shl 31) + kc * 0x9E3779B97F4A7C15'u64
      h = h xor (h shr 32)
      let cx = rawCx[index]
      let cy = rawCy[index]
      let den = rawDen[index]
      let con = rawConst[index]
      var slot = int(h) and mask
      while true:
        if keyStamp[slot] != generation:
          keyStamp[slot] = generation
          keyRep[slot] = rawRep[index]
          keyHash[slot] = h
          keyCount[slot] = 1
          if bestCount < 3:
            bestCount = 3
          break
        elif keyHash[slot] == h:
          let rep = int(keyRep[slot])
          let ri = rep div 10000
          let rj = (rep div 100) mod 100
          let rk = rep mod 100
          let rx1 = pointX[ri]
          let ry1 = pointY[ri]
          let rn1 = squaredNorm[ri]
          let rdx12 = pointX[rj] - rx1
          let rdy12 = pointY[rj] - ry1
          let rdx23 = pointX[rk] - pointX[rj]
          let rdy23 = pointY[rk] - pointY[rj]
          let rdx13 = pointX[rk] - rx1
          let rdy13 = pointY[rk] - ry1
          let rden = 2 * (rx1 * rdy23 - pointX[rj] * rdy13 + pointX[rk] * rdy12)
          var rcx = rn1 * rdy23 - squaredNorm[rj] * rdy13 + squaredNorm[rk] * rdy12
          var rcy = -rn1 * rdx23 + squaredNorm[rj] * rdx13 - squaredNorm[rk] * rdx12
          var rden2 = rden
          if rden2 < 0:
            rden2 = -rden2
            rcx = -rcx
            rcy = -rcy
          let rcon = -(rden2 * rn1 - 2 * rcx * rx1 - 2 * rcy * ry1)
          if same(mul128(rcx, den), mul128(cx, rden2)) and
              same(mul128(rcy, den), mul128(cy, rden2)) and
              same(mul128(rcon, den), mul128(con, rden2)):
            let tripleCount = int(keyCount[slot]) + 1
            keyCount[slot] = int32(tripleCount)
            let circleSize = pointsForTripleCount[tripleCount]
            if circleSize > bestCount:
              bestCount = circleSize
            break
        slot = (slot + 1) and mask
  outputBuffer.add $bestCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
outputBuffer.setLen 0
