{.push checks: off.}
{.passC: "-O3".}

const
  InChunk = 1 shl 16
  OutChunk = 1 shl 18

var
  inBuf = newString(InChunk)
  outBuf = newString(OutChunk)
  outPos = 0

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeResult(val: int64) =
  if outPos + 32 > OutChunk:
    flushOut()
  if val == 0'i64:
    outBuf[outPos] = '0'
    inc outPos
    outBuf[outPos] = '\n'
    inc outPos
    return
  var num = val
  var digits: array[24, char]
  var count = 0
  while num > 0'i64:
    let nextNum = num div 10'i64
    digits[count] = char(ord('0') + int(num - nextNum * 10'i64))
    inc count
    num = nextNum
  var idx = count - 1
  while idx >= 0:
    outBuf[outPos] = digits[idx]
    inc outPos
    dec idx
  outBuf[outPos] = '\n'
  inc outPos

proc emitAnswer(odd3, odd7: bool; count5: int64) {.inline.} =
  if odd3 or odd7:
    writeResult(0'i64)
  else:
    writeResult((count5 shr 1) + 1'i64)

proc solve() =
  var inToken = false
  var odd3 = false
  var odd7 = false
  var count5 = 0'i64
  while true:
    let got = stdin.readBuffer(addr inBuf[0], InChunk)
    if got <= 0:
      break
    var idx = 0
    while idx < got:
      let ch = inBuf[idx]
      if ch >= '0' and ch <= '9':
        inToken = true
        case ch
        of '3', '6':
          odd3 = not odd3
        of '5':
          inc count5
        of '7':
          odd7 = not odd7
        else:
          discard
      elif inToken:
        emitAnswer(odd3, odd7, count5)
        inToken = false
        odd3 = false
        odd7 = false
        count5 = 0'i64
      inc idx
  if inToken:
    emitAnswer(odd3, odd7, count5)
  flushOut()

solve()
