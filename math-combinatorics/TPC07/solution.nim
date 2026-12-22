{.push checks: off.}
{.passC: "-O3".}

const
  baseUnit = 1_000_000_000'i64
  divisor = 6'i64
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  remainderCount = 10
  polyCoeffs: array[remainderCount, array[5, int64]] = [
    [6'i64, 55'i64, 119'i64, 95'i64, 25'i64],
    [12'i64, 81'i64, 149'i64, 105'i64, 25'i64],
    [24'i64, 116'i64, 182'i64, 115'i64, 25'i64],
    [36'i64, 154'i64, 218'i64, 125'i64, 25'i64],
    [54'i64, 201'i64, 257'i64, 135'i64, 25'i64],
    [78'i64, 257'i64, 299'i64, 145'i64, 25'i64],
    [108'i64, 322'i64, 344'i64, 155'i64, 25'i64],
    [144'i64, 396'i64, 392'i64, 165'i64, 25'i64],
    [186'i64, 479'i64, 443'i64, 175'i64, 25'i64],
    [234'i64, 571'i64, 497'i64, 185'i64, 25'i64]
  ]

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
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
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writePlainInt(value: int64) =
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var revDigits: array[12, char]
  var digitCount = 0
  var rem = value
  while rem > 0'i64:
    let quot = rem div 10'i64
    revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeNineDigits(value: int64) =
  var digits: array[9, char]
  var rem = value
  for idx in countdown(8, 0):
    let quot = rem div 10'i64
    digits[idx] = char(firstDigitCode + int(rem - quot * 10'i64))
    rem = quot
  for idx in 0 .. 8:
    outputBuf[outputPos] = digits[idx]
    inc outputPos

proc writeAnswer(limb3, limb2, limb1, limb0: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if limb3 > 0'i64:
    writePlainInt(limb3)
    writeNineDigits(limb2)
    writeNineDigits(limb1)
    writeNineDigits(limb0)
  elif limb2 > 0'i64:
    writePlainInt(limb2)
    writeNineDigits(limb1)
    writeNineDigits(limb0)
  elif limb1 > 0'i64:
    writePlainInt(limb1)
    writeNineDigits(limb0)
  else:
    writePlainInt(limb0)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solveAndWrite(cents: int64) =
  let reduced = cents div 5'i64
  let blockIdx = reduced div 10'i64
  let remIdx = int(reduced - blockIdx * 10'i64)
  let c0 = polyCoeffs[remIdx][0]
  let c1 = polyCoeffs[remIdx][1]
  let c2 = polyCoeffs[remIdx][2]
  let c3 = polyCoeffs[remIdx][3]
  let c4 = polyCoeffs[remIdx][4]

  let topAcc = (c4 * blockIdx + c3) * blockIdx + c2
  var limb0 = topAcc mod baseUnit
  var limb1 = topAcc div baseUnit

  var prod = limb0 * blockIdx + c1
  limb0 = prod mod baseUnit
  var carry = prod div baseUnit
  prod = limb1 * blockIdx + carry
  limb1 = prod mod baseUnit
  var limb2 = prod div baseUnit

  prod = limb0 * blockIdx + c0
  limb0 = prod mod baseUnit
  carry = prod div baseUnit
  prod = limb1 * blockIdx + carry
  limb1 = prod mod baseUnit
  carry = prod div baseUnit
  prod = limb2 * blockIdx + carry
  limb2 = prod mod baseUnit
  var limb3 = prod div baseUnit

  var q3 = limb3 div divisor
  var rem = limb3 - q3 * divisor
  var combined = rem * baseUnit + limb2
  var q2 = combined div divisor
  rem = combined - q2 * divisor
  combined = rem * baseUnit + limb1
  var q1 = combined div divisor
  rem = combined - q1 * divisor
  combined = rem * baseUnit + limb0
  var q0 = combined div divisor

  writeAnswer(q3, q2, q1, q0)

proc main() =
  var cents = 0'i64
  while readNextInt64(cents):
    solveAndWrite(cents)
  flushOutput()

main()
