{.push checks: off.}
{.passC: "-O3".}

var inBuf: array[1 shl 18, char]
var inPos = 0
var inLen = 0
var outBuf: array[1 shl 18, char]
var outLen = 0

proc nextByte(): int {.inline.} =
  if inPos >= inLen:
    inLen = stdin.readBuffer(addr inBuf[0], inBuf.len)
    inPos = 0
    if inLen == 0:
      return -1
  result = ord(inBuf[inPos])
  inc inPos

proc readInt(value: var int64): bool {.inline.} =
  var ch = nextByte()
  while ch >= 0 and ch <= 32:
    ch = nextByte()
  if ch < 0:
    return false
  var acc: int64 = 0
  while ch >= ord('0') and ch <= ord('9'):
    acc = acc * 10 + int64(ch - ord('0'))
    ch = nextByte()
  value = acc
  return true

proc flushOut() =
  if outLen > 0:
    discard stdout.writeBuffer(addr outBuf[0], outLen)
    outLen = 0

proc writeYes() {.inline.} =
  if outLen + 4 > outBuf.len:
    flushOut()
  outBuf[outLen] = 'Y'
  outBuf[outLen + 1] = 'E'
  outBuf[outLen + 2] = 'S'
  outBuf[outLen + 3] = '\n'
  inc(outLen, 4)

proc writeNo() {.inline.} =
  if outLen + 3 > outBuf.len:
    flushOut()
  outBuf[outLen] = 'N'
  outBuf[outLen + 1] = 'O'
  outBuf[outLen + 2] = '\n'
  inc(outLen, 3)

proc cross(ax, ay, bx, by: int64): int64 {.inline.} =
  ax * by - ay * bx

proc dot(ax, ay, bx, by: int64): int64 {.inline.} =
  ax * bx + ay * by

proc isFeasible(ax, ay, bx, by, cx, cy, px, py: int64): bool {.inline.} =
  let area = cross(bx - ax, by - ay, cx - ax, cy - ay)
  if area != 0:
    let d1 = cross(bx - px, by - py, cx - px, cy - py)
    let d2 = cross(cx - px, cy - py, ax - px, ay - py)
    let d3 = cross(ax - px, ay - py, bx - px, by - py)
    if area > 0:
      return d1 > 0 and d2 > 0 and d3 > 0
    return d1 < 0 and d2 < 0 and d3 < 0
  if ax == bx and ay == by and ax == cx and ay == cy:
    return px == ax and py == ay
  var minX = ax
  var minY = ay
  var maxX = ax
  var maxY = ay
  if bx < minX or (bx == minX and by < minY):
    minX = bx
    minY = by
  if cx < minX or (cx == minX and cy < minY):
    minX = cx
    minY = cy
  if bx > maxX or (bx == maxX and by > maxY):
    maxX = bx
    maxY = by
  if cx > maxX or (cx == maxX and cy > maxY):
    maxX = cx
    maxY = cy
  let dx = maxX - minX
  let dy = maxY - minY
  if cross(dx, dy, px - minX, py - minY) != 0:
    return false
  let proj = dot(px - minX, py - minY, dx, dy)
  let segLenSq = dot(dx, dy, dx, dy)
  return proj > 0 and proj < segLenSq

proc solve() =
  var a1, a2, a3: int64
  var b1, b2, b3: int64
  var c1, c2, c3: int64
  var p1, p2, p3: int64
  while readInt(a1) and readInt(a2) and readInt(a3):
    if a1 == 0 and a2 == 0 and a3 == 0:
      break
    if not (readInt(b1) and readInt(b2) and readInt(b3)):
      break
    if not (readInt(c1) and readInt(c2) and readInt(c3)):
      break
    if not (readInt(p1) and readInt(p2) and readInt(p3)):
      break
    if isFeasible(a1, a2, b1, b2, c1, c2, p1, p2):
      writeYes()
    else:
      writeNo()
  flushOut()

solve()
