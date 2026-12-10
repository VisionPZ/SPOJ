{.push checks: off.}
{.passC: "-O3".}

import std/algorithm

type
  Point = tuple[x, y: int; ch: char]
  Quilt = object
    vs: seq[Point]
    h, w: int

const
  chTab: array[6, char] = ['/', '\\', '-', '|', '+', '+']
  flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextToken(data: string; pos: var int): char =
  while pos < data.len:
    case data[pos]
    of 'A', 'B':
      let c = data[pos]
      pos += 1
      return c
    of 's', 'S':
      pos += 1
      return 'S'
    of 't', 'T':
      pos += 1
      return 'T'
    of ';':
      return ';'
    else:
      pos += 1
  return '\0'

proc initQuiltA: Quilt =
  result.vs = @[(0, 0, '/'), (0, 1, '/'), (1, 0, '/'), (1, 1, '+')]
  result.h = 2
  result.w = 2

proc initQuiltB: Quilt =
  result.vs = @[(0, 0, '-'), (0, 1, '-'), (1, 0, '-'), (1, 1, '-')]
  result.h = 2
  result.w = 2

proc turn(q: var Quilt) =
  swap(q.h, q.w)
  for i in 0..<q.vs.len:
    swap(q.vs[i].x, q.vs[i].y)
    q.vs[i].y = q.w - q.vs[i].y - 1
    let idx = chTab.find(q.vs[i].ch)
    q.vs[i].ch = chTab[idx xor 1]

proc sew(q1: var Quilt; q2: Quilt): bool =
  if q1.h != q2.h:
    return false
  for p in q2.vs:
    q1.vs.add (p.x, p.y + q1.w, p.ch)
  q1.w += q2.w
  return true

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc parse(s: string; pos: var int): Quilt =
  let tok = nextToken(s, pos)
  case tok
  of 'A':
    result = initQuiltA()
  of 'B':
    result = initQuiltB()
  of 'T':
    result = parse(s, pos)
    result.turn()
  of 'S':
    result = parse(s, pos)
    let q2 = parse(s, pos)
    if not result.sew(q2):
      result.h = 0
      result.w = 0
  else:
    discard

var quiltNum = 0
while scanPos < inputData.len:
  let tok = nextToken(inputData, scanPos)
  if tok == '\0':
    break
  if tok == ';':
    continue
  dec scanPos
  quiltNum += 1
  appendOutput("Quilt " & $quiltNum & ":\n")
  let q = parse(inputData, scanPos)
  if q.h == 0 or q.w == 0:
    appendOutput("error\n")
  else:
    var pts = q.vs
    sort(pts, proc(a, b: Point): int =
      result = cmp(a.x, b.x)
      if result == 0: result = cmp(a.y, b.y))
    var cur = 0
    for i in 0..<pts.len:
      appendOutput($pts[i].ch)
      cur += 1
      if cur == q.w:
        cur = 0
        appendOutput("\n")
  # Skip past ';'
  while scanPos < inputData.len and inputData[scanPos] != ';':
    scanPos += 1
  if scanPos < inputData.len:
    scanPos += 1

stdout.write outputBuffer