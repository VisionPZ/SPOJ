{.push checks: off.}
{.passC: "-O3".}
import math
const flushBytes = 1 shl 17
proc nextInt(buf: string, pos: var int): int =
  while pos < buf.len and (buf[pos] < '0' or buf[pos] > '9'):
    inc pos
  while pos < buf.len and buf[pos] >= '0' and buf[pos] <= '9':
    result = result * 10 + int(buf[pos]) - 48
    inc pos
var inp, line, ob: string
while readLine(stdin, line):
  inp.add line
  inp.add ' '
var pos = 0
for i in 1..nextInt(inp, pos):
  let limit = nextInt(inp, pos)
  var bestP, bestX, bestY = 0
  for k in 1..7:
    let root = int(sqrt(float(limit div k)))
    let prod = k * root * (root - 1)
    if prod >= bestP:
      bestP = prod
      bestX = k * (root - 1) * (root - 1)
      bestY = k * root * root
  ob.add $bestX
  ob.add '*'
  ob.add $bestY
  ob.add '\n'
  if ob.len >= flushBytes:
    stdout.write ob
    ob.setLen 0
stdout.write ob
