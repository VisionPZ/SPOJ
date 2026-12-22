{.push checks: off.}
{.passC: "-O3".}

const
  BufCap = 1 shl 18

var
  inBuf: array[BufCap, char]
  inPos: int = 0
  inLen: int = 0
  outBuf: array[BufCap, char]
  outPos: int = 0
  digitBuf: array[24, char]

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

proc appendInt(val: int) =
  var x = val
  var idx = 0
  if x == 0:
    digitBuf[0] = '0'
    idx = 1
  else:
    while x > 0:
      digitBuf[idx] = char(ord('0') + (x mod 10))
      x = x div 10
      inc idx
  while idx > 0:
    dec idx
    outBuf[outPos] = digitBuf[idx]
    inc outPos

proc emitOp(leftStart, leftEnd, rightEnd: int) =
  if outPos > BufCap - 48:
    flushOutput()
  appendInt(leftStart)
  outBuf[outPos] = ' '
  inc outPos
  appendInt(leftEnd)
  outBuf[outPos] = ' '
  inc outPos
  appendInt(rightEnd)
  outBuf[outPos] = '\n'
  inc outPos

proc solveSequence(length: int) =
  if length == 2:
    emitOp(1, 1, 2)
    return
  var oddLen = length
  if (length and 1) == 0:
    emitOp(1, 1, length)
    oddLen = length - 1
  let half = oddLen shr 1
  emitOp(half, 2 * half - 1, oddLen)
  emitOp(1, half, oddLen - 1)
  var pos = half
  while pos >= 2:
    emitOp(pos, pos + 1, pos + half + 1)
    dec pos

var length: int
if readInt(length):
  solveSequence(length)
  flushOutput()
