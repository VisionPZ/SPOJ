{.push checks: off.}
{.passC: "-O3".}

const
  ChunkBytes = 1 shl 18
  ZeroCode = ord('0')

var
  inputChunk = newString(ChunkBytes)
  outputBuf = ""
  digitBuf = ""

proc gcd(first, second: int): int =
  var leftVal = first
  var rightVal = second
  while rightVal != 0:
    let nextRem = leftVal mod rightVal
    leftVal = rightVal
    rightVal = nextRem
  result = leftVal

proc flushOut() =
  if outputBuf.len > 0:
    stdout.write(outputBuf)
    outputBuf.setLen(0)

proc emitAnswer() =
  if digitBuf.len == 0:
    return
  let firstDigit = ord(digitBuf[0]) - ZeroCode
  var digitDiff = 0
  var seenMask = 1 shl firstDigit
  for idx in 1..<digitBuf.len:
    let digitVal = ord(digitBuf[idx]) - ZeroCode
    let bit = 1 shl digitVal
    if (seenMask and bit) == 0:
      seenMask = seenMask or bit
      digitDiff = gcd(digitDiff, abs(digitVal - firstDigit))
  if digitDiff == 0:
    if digitBuf[0] == '0':
      outputBuf.add('0')
    else:
      outputBuf.add(digitBuf)
  else:
    let modulus = 9 * digitDiff
    var remainder = 0
    for idx in 0..<digitBuf.len:
      remainder = (remainder * 10 + (ord(digitBuf[idx]) - ZeroCode)) mod modulus
    let answer = gcd(remainder, modulus)
    if answer >= 10:
      outputBuf.add(char(ZeroCode + answer div 10))
    outputBuf.add(char(ZeroCode + answer mod 10))
  outputBuf.add('\n')
  digitBuf.setLen(0)
  if outputBuf.len >= ChunkBytes:
    flushOut()

var readLen = stdin.readBuffer(addr inputChunk[0], ChunkBytes)
while readLen > 0:
  for idx in 0..<readLen:
    let ch = inputChunk[idx]
    if ch >= '0' and ch <= '9':
      digitBuf.add(ch)
    else:
      emitAnswer()
  readLen = stdin.readBuffer(addr inputChunk[0], ChunkBytes)
emitAnswer()
flushOut()
