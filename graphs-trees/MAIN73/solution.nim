{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunk = 1 shl 16
  FlushChunk = 1 shl 18

var
  inBuf: array[ReadChunk, char]
  inPos = 0
  inLen = 0
  outBuf = ""

proc refill(): bool =
  inLen = readBuffer(stdin, addr inBuf[0], ReadChunk)
  inPos = 0
  inLen > 0

proc nextChar(): int =
  if inPos >= inLen:
    if not refill():
      return -1
  let ch = ord(inBuf[inPos])
  inc inPos
  ch

proc nextNonSpace(): int =
  while true:
    let ch = nextChar()
    if ch < 0 or ch > ord(' '):
      return ch

proc nextInt(target: var int): bool =
  var ch = nextNonSpace()
  if ch < 0:
    return false
  var sign = 1
  if ch == ord('-'):
    sign = -1
    ch = nextChar()
  elif ch == ord('+'):
    ch = nextChar()
  var value = 0
  while ch >= ord('0') and ch <= ord('9'):
    value = value * 10 + (ch - ord('0'))
    ch = nextChar()
  target = sign * value
  true

proc emitLine(lineText: string) =
  outBuf.add lineText
  if outBuf.len >= FlushChunk:
    stdout.write(outBuf)
    outBuf.setLen(0)

var rowCount = 0
var colCount = 0

while nextInt(rowCount) and nextInt(colCount):
  if rowCount == 0 and colCount == 0:
    break
  var nimSum = 0
  for rowIdx in 0 ..< rowCount:
    var diff = 0
    var sign = if (colCount and 1) == 1: 1 else: -1
    for colIdx in 0 ..< colCount:
      let cell = nextNonSpace()
      if cell < 0:
        break
      if cell == ord('*'):
        diff += sign
      sign = -sign
    var rowGrundy = diff mod 3
    if rowGrundy < 0:
      rowGrundy += 3
    nimSum = nimSum xor rowGrundy
  if nimSum != 0:
    emitLine("Manoj\n")
  else:
    emitLine("Pankaj\n")

if outBuf.len > 0:
  stdout.write(outBuf)
