{.push checks: off.}
{.passC: "-O3".}

const
  BufSize = 1 shl 18
  FlushLimit = BufSize - 64
  ScaleInt = 100_000_000_000'i64
  ScaleFloat = 100_000_000_000.0
  MaxSigDigits = 18

var
  inBuf: array[BufSize, char]
  inPos: int
  inLen: int
  outBuf: array[BufSize, char]
  outPos: int

proc flushOut() {.inline.} =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc nextByte(): int {.inline.} =
  if inPos >= inLen:
    inLen = stdin.readBuffer(addr inBuf[0], BufSize)
    inPos = 0
    if inLen <= 0:
      return -1
  result = ord(inBuf[inPos])
  inc inPos

proc powTen(expVal: int): float64 {.inline.} =
  result = 1.0
  var base = 10.0
  var rem = expVal
  while rem > 0:
    if (rem and 1) != 0:
      result *= base
    base *= base
    rem = rem shr 1

proc readProbability(prob: var float64): bool =
  var curByte = nextByte()
  while curByte >= 0 and curByte <= 32:
    curByte = nextByte()
  if curByte < 0:
    return false
  var isNeg = false
  if curByte == ord('-'):
    isNeg = true
    curByte = nextByte()
  elif curByte == ord('+'):
    curByte = nextByte()
  var mantissa: uint64 = 0'u64
  var sigDigits = 0
  var fracDigits = 0
  var seenDot = false
  var seenAnyDigit = false
  while true:
    if curByte >= ord('0') and curByte <= ord('9'):
      seenAnyDigit = true
      let digitVal = curByte - ord('0')
      if sigDigits < MaxSigDigits:
        if sigDigits > 0 or digitVal != 0:
          mantissa = mantissa * 10'u64 + uint64(digitVal)
          inc sigDigits
        if seenDot:
          inc fracDigits
      elif not seenDot:
        dec fracDigits
    elif curByte == ord('.') and not seenDot:
      seenDot = true
    else:
      break
    curByte = nextByte()
  if not seenAnyDigit:
    return false
  var expVal = -fracDigits
  if curByte == ord('e') or curByte == ord('E'):
    curByte = nextByte()
    var expNeg = false
    if curByte == ord('-'):
      expNeg = true
      curByte = nextByte()
    elif curByte == ord('+'):
      curByte = nextByte()
    var parsedExp = 0
    while curByte >= ord('0') and curByte <= ord('9'):
      if parsedExp < 10000:
        parsedExp = parsedExp * 10 + (curByte - ord('0'))
      curByte = nextByte()
    if expNeg:
      expVal -= parsedExp
    else:
      expVal += parsedExp
  var value = float64(mantissa)
  if value != 0.0:
    if expVal < -40:
      value = 0.0
    elif expVal > 40:
      value = 1e40
    elif expVal > 0:
      value *= powTen(expVal)
    elif expVal < 0:
      value /= powTen(-expVal)
  if isNeg and value > 0.0:
    return false
  prob = value
  true

proc computeGameProb(p, q: float64): float64 {.inline.} =
  let p2 = p * p
  let q2 = q * q
  let p4 = p2 * p2
  let direct = p4 * (1.0 + q * (4.0 + 10.0 * q))
  let deuce = 20.0 * (p4 * p) * (q2 * q) / (p2 + q2)
  direct + deuce

proc computeTieBreakProb(p, q: float64): float64 {.inline.} =
  let p2 = p * p
  let q2 = q * q
  let p4 = p2 * p2
  let p6 = p4 * p2
  let p7 = p6 * p
  let q4 = q2 * q2
  let q6 = q4 * q2
  let poly = 1.0 + q * (7.0 + q * (28.0 + q * (84.0 + q * (210.0 + 462.0 * q))))
  let deuce = 924.0 * p6 * q6 * p2 / (p2 + q2)
  p7 * poly + deuce

proc computeSetProb(g, h, t: float64): float64 {.inline.} =
  let g2 = g * g
  let g5 = g2 * g2 * g
  let g6 = g5 * g
  let h2 = h * h
  let h4 = h2 * h2
  let h5 = h4 * h
  let poly = 1.0 + h * (6.0 + h * (21.0 + h * (56.0 + 126.0 * h)))
  let fromFiveAll = 252.0 * g5 * h5 * (g2 + 2.0 * g * h * t)
  g6 * poly + fromFiveAll

proc computeMatchProb(s: float64): float64 {.inline.} =
  s * s * (3.0 - 2.0 * s)

proc roundScaled(prob: float64): int64 {.inline.} =
  let scaled = prob * ScaleFloat
  var whole = int64(scaled)
  let rem = scaled - float64(whole)
  if rem > 0.5 or (rem == 0.5 and (whole and 1'i64) != 0'i64):
    inc whole
  whole

proc appendFixed(val: int64) {.inline.} =
  var scaled = val
  if scaled >= ScaleInt:
    outBuf[outPos] = '1'
    outBuf[outPos + 1] = '.'
    for idx in 2 .. 12:
      outBuf[outPos + idx] = '0'
    inc outPos, 13
    return
  if scaled <= 0'i64:
    outBuf[outPos] = '0'
    outBuf[outPos + 1] = '.'
    for idx in 2 .. 12:
      outBuf[outPos + idx] = '0'
    inc outPos, 13
    return
  outBuf[outPos] = '0'
  outBuf[outPos + 1] = '.'
  var pos = outPos + 12
  while pos >= outPos + 2:
    let digit = scaled mod 10'i64
    scaled = scaled div 10'i64
    outBuf[pos] = chr(ord('0') + int(digit))
    dec pos
  inc outPos, 13

proc solve() =
  var prob: float64 = 0.0
  while readProbability(prob):
    if outPos >= FlushLimit:
      flushOut()
    let flip = prob > 0.5
    let lo = if flip: 1.0 - prob else: prob
    let hi = 1.0 - lo
    let gameLo = computeGameProb(lo, hi)
    let tieLo = computeTieBreakProb(lo, hi)
    let setLo = computeSetProb(gameLo, 1.0 - gameLo, tieLo)
    let matchLo = computeMatchProb(setLo)
    var gameScaled = roundScaled(gameLo)
    var setScaled = roundScaled(setLo)
    var matchScaled = roundScaled(matchLo)
    if flip:
      gameScaled = ScaleInt - gameScaled
      setScaled = ScaleInt - setScaled
      matchScaled = ScaleInt - matchScaled
    appendFixed(gameScaled)
    outBuf[outPos] = ' '
    inc outPos
    appendFixed(setScaled)
    outBuf[outPos] = ' '
    inc outPos
    appendFixed(matchScaled)
    outBuf[outPos] = '\n'
    inc outPos
  flushOut()

solve()
