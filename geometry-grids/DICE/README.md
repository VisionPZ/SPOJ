# DICE - Three-sided Dice

## Problem

Each test case gives three 3-sided dice and one target die.
Each die lists three integers from 0 to 10000 that sum to 10000.
These integers are 10000 times the outcome probabilities for values 1, 2, and 3.

You pick one given die with strictly positive probability and roll it.
Output `YES` if some strictly positive weights reproduce the target die, and `NO` otherwise.
Test cases stop at a line containing `0 0 0`.

## Idea

Every die has coordinates summing to 10000, so all four points lie on one plane.
Drop the third coordinate and work only with `(x, y)`.
The question becomes whether target `P` lies in the relative interior of convex hull `(A, B, C)`.

There are three geometric cases, all checked with exact 64-bit integer arithmetic.
First, if `A`, `B`, and `C` form a triangle, `P` must lie strictly inside it.
Second, if all three points are equal, `P` must equal that single point.

Third, if the points are collinear and not all equal, they span a segment `[U, V]`.
In that case, `P` must lie on the line through `U` and `V`.
It must also lie strictly between `U` and `V`.

## Why It Works

Because all four triples sum to 10000, matching the first two coordinates matches the third.
Any weights summing to 1 satisfy `w1 * z1 + w2 * z2 + w3 * z3 = z`.
So projecting to `(x, y)` loses no information.

For a non-degenerate triangle, barycentric coordinates `(w1, w2, w3)` are unique.
Each weight equals a signed triangle sub-area divided by the total signed area `area`.
All weights are strictly positive exactly when all three sub-areas share the sign of `area`.

When `area` is zero and `A = B = C`, any positive weights summing to 1 yield `A`.
Choosing `1/3` for each die gives `A`, so `P` is feasible exactly when `P = A`.

When `area` is zero and not all points match, let `U` and `V` be the extreme points.
Sort `(x, y)` lexicographically to find `U` and `V` even on vertical lines.
Any positive mixture puts a point strictly inside `(U, V)`, because extreme dice each carry positive weight.

Conversely, let `s` in `(0,1)` be the parameter of `P` along `[U,V]`, with dice at `0`, `1`, and `c`.
Use `w3=eps`, `w2=s-eps*c`, and `w1=1-s-eps*(1-c)`.
For small enough `eps>0`, all three weights stay positive and sum to 1.

Exact integer products avoid rounding errors on skinny triangles and near-collinear targets.
With coordinates in `[0, 10000]`, every cross product and dot product stays within `200000000`.
Input ends only when all three numbers of a die are zero, never on `0 0 10000`.

## Code

```nim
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
```

## Complexity

Each test case uses a constant number of integer additions and multiplications.
Time complexity is `O(T)` for `T` test cases.
Space complexity is `O(1)` besides the fixed 256 KB input and output buffers.
