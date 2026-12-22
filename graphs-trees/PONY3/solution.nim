{.push checks: off.}
{.passC: "-O3".}

const readChunkSize = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitOrd = 48
const limbBase = 1000000000'u64
const maxLimbs = 40
const maxBoats = 100

type BigUint = object
  len: int
  d: array[maxLimbs, uint32]

proc setSmall(dst: var BigUint, val: uint32) {.inline.} =
  if val == 0'u32:
    dst.len = 0
  else:
    dst.d[0] = val
    dst.len = 1

proc trim(dst: var BigUint) {.inline.} =
  while dst.len > 0 and dst.d[dst.len - 1] == 0'u32:
    dec dst.len

proc cmpBig(firstVal, secondVal: BigUint): int {.inline.} =
  if firstVal.len != secondVal.len:
    return if firstVal.len < secondVal.len: -1 else: 1
  for idx in countdown(firstVal.len - 1, 0):
    if firstVal.d[idx] != secondVal.d[idx]:
      return if firstVal.d[idx] < secondVal.d[idx]: -1 else: 1
  0

proc addBig(dst: var BigUint, src: BigUint) =
  if src.len == 0:
    return
  let maxLen = if dst.len >= src.len: dst.len else: src.len
  for idx in dst.len ..< maxLen:
    dst.d[idx] = 0'u32
  var carry = 0'u64
  var idx = 0
  while idx < maxLen or carry != 0'u64:
    let aLimb = if idx < maxLen: uint64(dst.d[idx]) else: 0'u64
    let bLimb = if idx < src.len: uint64(src.d[idx]) else: 0'u64
    let total = aLimb + bLimb + carry
    if total >= limbBase:
      dst.d[idx] = uint32(total - limbBase)
      carry = 1'u64
    else:
      dst.d[idx] = uint32(total)
      carry = 0'u64
    inc idx
  if idx > dst.len:
    dst.len = idx
  trim(dst)

proc subBig(dst: var BigUint, src: BigUint) =
  var borrow = 0'i64
  for idx in 0 ..< dst.len:
    let bLimb = if idx < src.len: int64(src.d[idx]) else: 0'i64
    var diff = int64(dst.d[idx]) - bLimb - borrow
    if diff < 0'i64:
      diff += int64(limbBase)
      borrow = 1'i64
    else:
      borrow = 0'i64
    dst.d[idx] = uint32(diff)
  trim(dst)

proc mulSmall(dst: var BigUint, factor: uint32) =
  if dst.len == 0 or factor == 0'u32:
    dst.len = 0
    return
  if factor == 1'u32:
    return
  let mul64 = uint64(factor)
  var carry = 0'u64
  for idx in 0 ..< dst.len:
    let prod = uint64(dst.d[idx]) * mul64 + carry
    dst.d[idx] = uint32(prod mod limbBase)
    carry = prod div limbBase
  while carry != 0'u64:
    dst.d[dst.len] = uint32(carry mod limbBase)
    carry = carry div limbBase
    inc dst.len

proc divSmall(src: BigUint, divisor: uint32, dst: var BigUint) =
  if src.len == 0:
    dst.len = 0
    return
  let div64 = uint64(divisor)
  var rem = 0'u64
  dst.len = src.len
  for idx in countdown(src.len - 1, 0):
    let cur = rem * limbBase + uint64(src.d[idx])
    dst.d[idx] = uint32(cur div div64)
    rem = cur mod div64
  trim(dst)

proc modSmall(src: BigUint, modulus: uint32): uint32 =
  let mod64 = uint64(modulus)
  var rem = 0'u64
  for idx in countdown(src.len - 1, 0):
    rem = (rem * limbBase + uint64(src.d[idx])) mod mod64
  uint32(rem)

proc mulBig(firstVal, secondVal: BigUint, dst: var BigUint) =
  if firstVal.len == 0 or secondVal.len == 0:
    dst.len = 0
    return
  let totalLen = firstVal.len + secondVal.len
  for idx in 0 ..< totalLen:
    dst.d[idx] = 0'u32
  for i in 0 ..< firstVal.len:
    let aLimb = uint64(firstVal.d[i])
    if aLimb == 0'u64:
      continue
    var carry = 0'u64
    for j in 0 ..< secondVal.len:
      let cur = aLimb * uint64(secondVal.d[j]) + uint64(dst.d[i + j]) + carry
      dst.d[i + j] = uint32(cur mod limbBase)
      carry = cur div limbBase
    var pos = i + secondVal.len
    while carry != 0'u64:
      let cur = uint64(dst.d[pos]) + carry
      dst.d[pos] = uint32(cur mod limbBase)
      carry = cur div limbBase
      inc pos
  dst.len = totalLen
  trim(dst)

proc gcdUint(firstVal, secondVal: uint32): uint32 {.inline.} =
  var x = firstVal
  var y = secondVal
  while y != 0'u32:
    let r = x mod y
    x = y
    y = r
  x

proc buildLcmTable(lcmTable: var array[maxBoats + 2, BigUint]) =
  setSmall(lcmTable[1], 1'u32)
  for value in 2 .. (maxBoats + 1):
    lcmTable[value] = lcmTable[value - 1]
    let v32 = uint32(value)
    let rem = modSmall(lcmTable[value], v32)
    let g = gcdUint(rem, v32)
    let needed = v32 div g
    if needed > 1'u32:
      mulSmall(lcmTable[value], needed)

proc readAllInput(): string =
  var buffer = newStringOfCap(1 shl 16)
  var chunk = newString(readChunkSize)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkSize)
    if bytesRead <= 0:
      break
    for idx in 0 ..< bytesRead:
      buffer.add(chunk[idx])
  buffer

proc nextInt(inputData: string, scanPos: var int): int {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitOrd or ord(inputData[scanPos]) > firstDigitOrd + 9):
    inc scanPos
  var value = 0
  while scanPos < totalLen:
    let digit = ord(inputData[scanPos]) - firstDigitOrd
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  value

proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendFixed6(outputBuffer: var string, intPart, fracPart: int) =
  var digits: array[16, char]
  var count = 0
  var cur = intPart
  if cur == 0:
    digits[count] = '0'
    inc count
  else:
    while cur > 0:
      digits[count] = chr(firstDigitOrd + (cur mod 10))
      cur = cur div 10
      inc count
  for idx in countdown(count - 1, 0):
    outputBuffer.add(digits[idx])
  outputBuffer.add('.')
  var frac = fracPart
  var divisor = 100000
  for step in 0 ..< 6:
    let digit = frac div divisor
    frac = frac mod divisor
    divisor = divisor div 10
    outputBuffer.add(chr(firstDigitOrd + digit))
  outputBuffer.add('\n')

proc main() =
  var lcmTable: array[maxBoats + 2, BigUint]
  buildLcmTable(lcmTable)

  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)

  var boats: array[maxBoats, int]
  var poly: array[maxBoats + 1, BigUint]
  var denom: BigUint
  var scaledDenom: BigUint
  var totalNum: BigUint
  var minPow: BigUint
  var lcmPart: BigUint
  var termProd: BigUint
  var termScaled: BigUint
  var outputBuffer = newStringOfCap(flushBlockBytes)

  for caseIdx in 0 ..< testCount:
    let boatCount = nextInt(inputData, scanPos)
    var minBoat = 1000000
    for idx in 0 ..< boatCount:
      let arrivalLimit = nextInt(inputData, scanPos)
      boats[idx] = arrivalLimit
      if arrivalLimit < minBoat:
        minBoat = arrivalLimit

    setSmall(poly[0], 1'u32)
    var polyLen = 1
    var minCount = 0
    setSmall(denom, 1'u32)

    for idx in 0 ..< boatCount:
      let arrivalLimit = boats[idx]
      mulSmall(denom, uint32(arrivalLimit))
      let shiftVal = arrivalLimit - minBoat
      if shiftVal == 0:
        inc minCount
      else:
        let s32 = uint32(shiftVal)
        poly[polyLen] = poly[polyLen - 1]
        for k in countdown(polyLen - 1, 1):
          mulSmall(poly[k], s32)
          addBig(poly[k], poly[k - 1])
        mulSmall(poly[0], s32)
        inc polyLen

    let fullLcm = lcmTable[boatCount + 1]
    mulBig(denom, fullLcm, scaledDenom)

    setSmall(minPow, 1'u32)
    let min32 = uint32(minBoat)
    for rep in 0 .. minCount:
      mulSmall(minPow, min32)

    setSmall(totalNum, 0'u32)
    for k in 0 ..< polyLen:
      divSmall(fullLcm, uint32(k + minCount + 1), lcmPart)
      mulBig(poly[k], minPow, termProd)
      mulBig(termProd, lcmPart, termScaled)
      addBig(totalNum, termScaled)
      if k + 1 < polyLen:
        mulSmall(minPow, min32)

    var intPart = 0
    while cmpBig(totalNum, scaledDenom) >= 0:
      subBig(totalNum, scaledDenom)
      inc intPart

    var fracPart = 0
    for step in 0 ..< 6:
      mulSmall(totalNum, 10'u32)
      var digit = 0
      while cmpBig(totalNum, scaledDenom) >= 0:
        subBig(totalNum, scaledDenom)
        inc digit
      fracPart = fracPart * 10 + digit

    mulSmall(totalNum, 2'u32)
    if cmpBig(totalNum, scaledDenom) >= 0:
      inc fracPart
      if fracPart == 1000000:
        fracPart = 0
        inc intPart

    appendFixed6(outputBuffer, intPart, fracPart)
    flushBuffer(outputBuffer, false)

  flushBuffer(outputBuffer, true)

main()
