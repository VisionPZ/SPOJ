{.push checks: off.}
{.passC: "-O3".}

import math

const
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  MaxGateCount = 1005
  FracDigits = 11
  FracScale = 100_000_000_000'i64
  MaxMantissaDigits = 18
  Pow10Table: array[0..18, float64] = [
    1.0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9,
    1e10, 1e11, 1e12, 1e13, 1e14, 1e15, 1e16, 1e17, 1e18
  ]

type
  Point = object
    x: float64
    y: float64

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 64)
  westChain: array[MaxGateCount, Point]
  eastChain: array[MaxGateCount, Point]
  digitScratch: array[32, char]

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc isSpaceByte(ch: char): bool {.inline.} =
  ch <= ' '

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and isSpaceByte(inputData[scanPos]):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var negative = false
  if inputData[scanPos] == '-':
    negative = true
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var parsed = 0
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    parsed = parsed * 10 + (ord(ch) - ord('0'))
    inc scanPos
  if negative:
    value = -parsed
  else:
    value = parsed
  return true

proc scaleByPow10(baseVal: float64, exponent: int): float64 {.inline.} =
  var scaled = baseVal
  var remaining = exponent
  if remaining > 0:
    while remaining >= 18:
      scaled *= Pow10Table[18]
      remaining -= 18
    if remaining > 0:
      scaled *= Pow10Table[remaining]
  elif remaining < 0:
    remaining = -remaining
    while remaining >= 18:
      scaled /= Pow10Table[18]
      remaining -= 18
    if remaining > 0:
      scaled /= Pow10Table[remaining]
  return scaled

proc readNextFloat(value: var float64): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and isSpaceByte(inputData[scanPos]):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var negative = false
  if inputData[scanPos] == '-':
    negative = true
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var mantissa: uint64 = 0
  var sigDigits = 0
  var decimalExp = 0
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    let digit = uint64(ord(ch) - ord('0'))
    if sigDigits == 0 and digit == 0:
      inc scanPos
      continue
    if sigDigits < MaxMantissaDigits:
      mantissa = mantissa * 10'u64 + digit
      inc sigDigits
    else:
      inc decimalExp
    inc scanPos
  if scanPos < dataLen and inputData[scanPos] == '.':
    inc scanPos
    while scanPos < dataLen:
      let ch = inputData[scanPos]
      if ch < '0' or ch > '9':
        break
      let digit = uint64(ord(ch) - ord('0'))
      if sigDigits == 0 and digit == 0:
        dec decimalExp
        inc scanPos
        continue
      if sigDigits < MaxMantissaDigits:
        mantissa = mantissa * 10'u64 + digit
        inc sigDigits
        dec decimalExp
      inc scanPos
  if scanPos < dataLen and (inputData[scanPos] == 'e' or inputData[scanPos] == 'E'):
    inc scanPos
    var expNegative = false
    if scanPos < dataLen and inputData[scanPos] == '-':
      expNegative = true
      inc scanPos
    elif scanPos < dataLen and inputData[scanPos] == '+':
      inc scanPos
    var expValue = 0
    while scanPos < dataLen:
      let ch = inputData[scanPos]
      if ch < '0' or ch > '9':
        break
      if expValue < 10000:
        expValue = expValue * 10 + (ord(ch) - ord('0'))
      inc scanPos
    if expNegative:
      decimalExp -= expValue
    else:
      decimalExp += expValue
  var parsed = scaleByPow10(float64(mantissa), decimalExp)
  if negative:
    parsed = -parsed
  value = parsed
  return true

proc crossProduct(origin, first, second: Point): float64 {.inline.} =
  (first.x - origin.x) * (second.y - origin.y) - (first.y - origin.y) * (second.x - origin.x)

proc pointDistance(first, second: Point): float64 {.inline.} =
  hypot(second.x - first.x, second.y - first.y)

proc appendFixedEleven(value: float64) =
  var clamped = value
  if clamped < 0.0:
    clamped = 0.0
  var intPart = int64(floor(clamped))
  var fracPart = int64(floor((clamped - float64(intPart)) * float64(FracScale) + 0.5))
  if fracPart >= FracScale:
    fracPart -= FracScale
    inc intPart
  if intPart == 0:
    outputBuffer.add('0')
  else:
    var digitCount = 0
    var remaining = intPart
    while remaining > 0:
      digitScratch[digitCount] = char(ord('0') + int(remaining mod 10))
      remaining = remaining div 10
      inc digitCount
    for idx in countdown(digitCount - 1, 0):
      outputBuffer.add(digitScratch[idx])
  outputBuffer.add('.')
  var fracRem = fracPart
  for idx in countdown(FracDigits - 1, 0):
    digitScratch[idx] = char(ord('0') + int(fracRem mod 10))
    fracRem = fracRem div 10
  for idx in 0..<FracDigits:
    outputBuffer.add(digitScratch[idx])
  outputBuffer.add('\n')
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc solveCase(gateCount: int): float64 =
  var startX = 0.0
  var startY = 0.0
  discard readNextFloat(startX)
  discard readNextFloat(startY)
  var apex = Point(x: 0.0, y: 0.0)
  var distToApex = 0.0
  var westHead = 0
  var westTail = 0
  var eastHead = 0
  var eastTail = 0
  westChain[0] = apex
  eastChain[0] = apex
  var lastGateY = 0.0
  for gateIdx in 0..<gateCount:
    var gateY = 0.0
    var leftX = 0.0
    var rightX = 0.0
    discard readNextFloat(gateY)
    discard readNextFloat(leftX)
    discard readNextFloat(rightX)
    let leftPole = Point(x: leftX - startX, y: gateY - startY)
    let rightPole = Point(x: rightX - startX, y: gateY - startY)
    lastGateY = leftPole.y
    while westTail > westHead and crossProduct(westChain[westTail - 1], westChain[westTail], leftPole) >= 0.0:
      dec westTail
    var advancedWest = false
    while eastHead < eastTail and crossProduct(apex, eastChain[eastHead + 1], leftPole) >= 0.0:
      distToApex += pointDistance(apex, eastChain[eastHead + 1])
      inc eastHead
      apex = eastChain[eastHead]
      advancedWest = true
    if advancedWest:
      westHead = 0
      westTail = 0
      westChain[0] = apex
    inc westTail
    westChain[westTail] = leftPole
    while eastTail > eastHead and crossProduct(eastChain[eastTail - 1], eastChain[eastTail], rightPole) <= 0.0:
      dec eastTail
    var advancedEast = false
    while westHead < westTail and crossProduct(apex, westChain[westHead + 1], rightPole) <= 0.0:
      distToApex += pointDistance(apex, westChain[westHead + 1])
      inc westHead
      apex = westChain[westHead]
      advancedEast = true
    if advancedEast:
      eastHead = 0
      eastTail = 0
      eastChain[0] = apex
    inc eastTail
    eastChain[eastTail] = rightPole
  if westHead < westTail and westChain[westHead + 1].x > apex.x:
    while westHead < westTail and westChain[westHead + 1].x > apex.x:
      distToApex += pointDistance(apex, westChain[westHead + 1])
      inc westHead
      apex = westChain[westHead]
  elif eastHead < eastTail and eastChain[eastHead + 1].x < apex.x:
    while eastHead < eastTail and eastChain[eastHead + 1].x < apex.x:
      distToApex += pointDistance(apex, eastChain[eastHead + 1])
      inc eastHead
      apex = eastChain[eastHead]
  return distToApex + (apex.y - lastGateY)

proc main() =
  inputData = readAllStdin()
  var gateCount = 0
  while readNextInt(gateCount) and gateCount > 0:
    appendFixedEleven(solveCase(gateCount))
  flushOutput()

main()
{.pop.}
