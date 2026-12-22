{.push checks: off.}
{.passC: "-O3".}

import math

const
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FlushMargin = 64
  MaxSigDigits = 17
  DecimalScale = 100.0
  RadToDeg = 180.0 / PI
  RightAngleHundredths = 9000'i64
  ZeroCharCode = ord('0')
  PrefixText = "Scenario #"
  SeparatorText = ": "

var
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc readByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  result = true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not readByte(ch):
      return false
    if ch > ' ':
      break

  var isNeg = false
  if ch == '-':
    isNeg = true
    if not readByte(ch):
      return false
  elif ch == '+':
    if not readByte(ch):
      return false

  var acc = 0
  var hasDigit = false
  while ch >= '0' and ch <= '9':
    hasDigit = true
    acc = acc * 10 + (ord(ch) - ZeroCharCode)
    if not readByte(ch):
      break

  if not hasDigit:
    return false
  if isNeg:
    parsed = -acc
  else:
    parsed = acc
  result = true

proc readNextFloat(parsed: var float): bool =
  var ch = '\0'
  while true:
    if not readByte(ch):
      return false
    if ch > ' ':
      break

  var isNeg = false
  if ch == '-':
    isNeg = true
    if not readByte(ch):
      return false
  elif ch == '+':
    if not readByte(ch):
      return false

  var mantissa = 0'i64
  var sigDigits = 0
  var expShift = 0
  var hasDigit = false
  var atEof = false

  while ch >= '0' and ch <= '9':
    hasDigit = true
    let digit = ord(ch) - ZeroCharCode
    if sigDigits < MaxSigDigits:
      if digit != 0 or sigDigits > 0:
        mantissa = mantissa * 10'i64 + int64(digit)
        inc sigDigits
    else:
      inc expShift
    if not readByte(ch):
      atEof = true
      break

  if not atEof and ch == '.':
    if not readByte(ch):
      atEof = true
    while not atEof and ch >= '0' and ch <= '9':
      hasDigit = true
      let digit = ord(ch) - ZeroCharCode
      if sigDigits < MaxSigDigits:
        if digit != 0 or sigDigits > 0:
          mantissa = mantissa * 10'i64 + int64(digit)
          inc sigDigits
        dec expShift
      if not readByte(ch):
        atEof = true
        break

  if not hasDigit:
    return false

  var extraExp = 0
  if not atEof and (ch == 'e' or ch == 'E'):
    if readByte(ch):
      var expNeg = false
      if ch == '-':
        expNeg = true
        atEof = not readByte(ch)
      elif ch == '+':
        atEof = not readByte(ch)
      while not atEof and ch >= '0' and ch <= '9':
        extraExp = extraExp * 10 + (ord(ch) - ZeroCharCode)
        atEof = not readByte(ch)
      if expNeg:
        extraExp = -extraExp

  if mantissa == 0'i64:
    parsed = 0.0
    return true

  let totalExp = expShift + extraExp
  var value = float(mantissa)
  if totalExp != 0:
    if totalExp < -324:
      value = 0.0
    else:
      value = value * pow(10.0, float(totalExp))

  if isNeg:
    parsed = -value
  else:
    parsed = value
  result = true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeText(text: string) =
  for i in 0 ..< text.len:
    outputBuf[outputPos] = text[i]
    inc outputPos

proc writeInt(value: int) =
  var digits: array[12, char]
  var digitCount = 0
  var current = value
  if current == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  while current > 0:
    let quotient = current div 10
    digits[digitCount] = char(ZeroCharCode + (current - quotient * 10))
    inc digitCount
    current = quotient
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = digits[digitCount]
    inc outputPos

proc toHundredths(value: float): int64 =
  result = int64(floor(value * DecimalScale + 0.5))

proc angleDegrees(firstDx, firstDy, secondDx, secondDy: float): float =
  let crossAbs = abs(firstDx * secondDy - firstDy * secondDx)
  let dotValue = firstDx * secondDx + firstDy * secondDy
  result = arctan2(crossAbs, dotValue) * RadToDeg

proc solveCase(caseIndex: int) =
  var x0, y0, x1, y1, x2, y2: float
  if not readNextFloat(x0): return
  if not readNextFloat(y0): return
  if not readNextFloat(x1): return
  if not readNextFloat(y1): return
  if not readNextFloat(x2): return
  if not readNextFloat(y2): return

  let dx01 = x1 - x0
  let dy01 = y1 - y0
  let dx12 = x2 - x1
  let dy12 = y2 - y1
  let dx20 = x0 - x2
  let dy20 = y0 - y2

  let sideA = toHundredths(hypot(dx01, dy01))
  let sideB = toHundredths(hypot(dx12, dy12))
  let sideC = toHundredths(hypot(dx20, dy20))

  let angle0 = toHundredths(angleDegrees(dx01, dy01, -dx20, -dy20))
  let angle1 = toHundredths(angleDegrees(dx12, dy12, -dx01, -dy01))
  let angle2 = toHundredths(angleDegrees(dx20, dy20, -dx12, -dy12))

  var sideLabel = "Scalene"
  if sideA == sideB and sideB == sideC:
    sideLabel = "Equilateral"
  elif sideA == sideB or sideB == sideC or sideA == sideC:
    sideLabel = "Isosceles"

  var rightCount = 0
  var obtuseCount = 0
  if angle0 == RightAngleHundredths:
    inc rightCount
  elif angle0 > RightAngleHundredths:
    inc obtuseCount
  if angle1 == RightAngleHundredths:
    inc rightCount
  elif angle1 > RightAngleHundredths:
    inc obtuseCount
  if angle2 == RightAngleHundredths:
    inc rightCount
  elif angle2 > RightAngleHundredths:
    inc obtuseCount

  var angleLabel = "Acute"
  if angle0 == angle1 and angle1 == angle2:
    angleLabel = "Equiangular"
  elif rightCount == 1:
    angleLabel = "Right Triangle"
  elif obtuseCount > 0:
    angleLabel = "Obtuse"

  if outputPos + FlushMargin >= OutputBufSize:
    flushOutput()

  writeText(PrefixText)
  writeInt(caseIndex)
  writeText(SeparatorText)
  writeText(sideLabel)
  outputBuf[outputPos] = ' '
  inc outputPos
  writeText(angleLabel)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solveAll() =
  var caseCount = 0
  if not readNextInt(caseCount):
    return
  for caseIndex in 1 .. caseCount:
    solveCase(caseIndex)
  flushOutput()

solveAll()
