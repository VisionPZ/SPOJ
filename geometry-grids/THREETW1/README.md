# THREETW1 — Connecting three towns (variation) (SPOJ)

<https://www.spoj.com/problems/THREETW1/>

## Problem

You receive `T` test cases (`T < 100`).
Each line holds six integers `x1 y1 x2 y2 x3 y3` (`0 <= x, y <= 100`) giving three towns.

Find the point `P = (x, y)` that minimizes the sum of Euclidean distances from `P` to all three towns.
Print `x` and `y` on one line, separated by a space, accurate within `10^-6`.

## Idea

The minimizing point is the Fermat-Torricelli point (the geometric median) of the three towns.
It falls into two cases based on the interior angles of triangle `ABC`.

| Case | Condition | Minimizing point |
| --- | --- | --- |
| Vertex case | An angle is at least `120` degrees, or points coincide | That vertex (exact integers) |
| Interior case | All three angles are strictly under `120` degrees | Unique interior point `F` |

Test the `120`-degree condition using exact `int64` arithmetic so rounding errors never pick the wrong branch.
For the interior case, compute the barycentric coordinates of `F` in closed form with zero cancellation.

## Why It Works

Let `d_A = dot(B - A, C - A)`, `s_b = |C - A|^2`, and `s_c = |B - A|^2`.
Angle `A` is at least `120` degrees when `cos(A) <= -1/2`.
That holds if and only if `d_A <= 0` and `4 * d_A^2 >= s_b * s_c`.

This single integer test also catches duplicate points and collinear triples.
When two towns coincide, their shared point gives `d = 0` and `s = 0`, so the test selects it.
When three distinct towns are collinear, the middle town has angle `180` degrees, so the test selects it.

When all three angles are strictly under `120` degrees, `F` sees every side at `120` degrees.
Its barycentric weights are `w_A=1/D_A`, `w_B=1/D_B`, and `w_C=1/D_C`, where `D_A=S_2+sqrt(3)*d_A`.
Here `S_2 = |(B - A) x (C - A)|` is twice the triangle area.

When `d_A < 0`, subtracting `sqrt(3) * d_A` from `S_2` can lose precision near `120` degrees.
Multiplying numerator and denominator by `S_2-sqrt(3)*d_A` yields `D_A=(s_b*s_c-4*d_A^2)/(S_2-sqrt(3)*d_A)`.
The numerator is a positive integer, and the denominator adds two positive numbers.

Clearing denominators gives `coeffA = D_B * D_C`, `coeffB = D_C * D_A`, and `coeffC = D_A * D_B`.
Then `F = (coeffA * A + coeffB * B + coeffC * C) / (coeffA + coeffB + coeffC)`.
Rounding to nine decimal places keeps coordinates far inside the `10^-6` limit.

Because coordinates lie in `[0, 100]`, `4 * d_A^2 <= 1.6 * 10^9` fits inside signed `int64` with wide headroom.
Trailing fractional zeros are stripped, so integer answers print cleanly like `1 0`.

## Code

The Nim program uses zero imports, reads stdin in bulk, parses integers directly, and buffers output.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  InputChunk = 1 shl 16
  OutputChunk = 1 shl 18
  Sqrt3 = 1.7320508075688772935'f64
  Scale9 = 1000000000'i64
  Scale9F = 1000000000.0'f64

var
  rawInput: string
  inputLen: int
  cursor: int
  outputBuf: string

proc loadStdin() =
  rawInput = newString(InputChunk)
  inputLen = 0
  while true:
    if inputLen == rawInput.len:
      rawInput.setLen(rawInput.len * 2)
    let bytesRead = stdin.readBuffer(addr rawInput[inputLen], rawInput.len - inputLen)
    if bytesRead <= 0:
      break
    inputLen += bytesRead
  cursor = 0

proc nextInt(value: var int64): bool =
  while cursor < inputLen and ord(rawInput[cursor]) <= 32:
    inc cursor
  if cursor >= inputLen:
    return false
  var negative = false
  if rawInput[cursor] == '-':
    negative = true
    inc cursor
  elif rawInput[cursor] == '+':
    inc cursor
  var parsed: int64 = 0
  var hasDigit = false
  while cursor < inputLen:
    let ch = rawInput[cursor]
    if ch < '0' or ch > '9':
      break
    parsed = parsed * 10'i64 + int64(ord(ch) - ord('0'))
    hasDigit = true
    inc cursor
  if not hasDigit:
    return false
  if negative:
    value = -parsed
  else:
    value = parsed
  return true

proc flushOutput() {.inline.} =
  if outputBuf.len > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputBuf.len)
    outputBuf.setLen(0)

proc appendInt64(value: int64) =
  if value == 0:
    outputBuf.add('0')
    return
  var current = value
  if current < 0:
    outputBuf.add('-')
    current = -current
  var digits: array[24, char]
  var count = 0
  while current > 0:
    digits[count] = chr(ord('0') + int(current mod 10'i64))
    current = current div 10'i64
    inc count
  for idx in countdown(count - 1, 0):
    outputBuf.add(digits[idx])

proc appendCoord(value: float64) =
  var scaled: int64
  if value >= 0.0:
    scaled = int64(value * Scale9F + 0.5)
  else:
    scaled = int64(value * Scale9F - 0.5)
  if scaled == 0:
    outputBuf.add('0')
    return
  if scaled < 0:
    outputBuf.add('-')
    scaled = -scaled
  let intPart = scaled div Scale9
  let fracPart = scaled mod Scale9
  appendInt64(intPart)
  if fracPart == 0:
    return
  outputBuf.add('.')
  var digits: array[9, char]
  var rem = fracPart
  for idx in countdown(8, 0):
    digits[idx] = chr(ord('0') + int(rem mod 10'i64))
    rem = rem div 10'i64
  var last = 8
  while last > 0 and digits[last] == '0':
    dec last
  for idx in 0 .. last:
    outputBuf.add(digits[idx])

proc vertexDenom(twiceArea: float64, dotVal: int64, prodSq: int64): float64 {.inline.} =
  if dotVal >= 0:
    return twiceArea + Sqrt3 * float64(dotVal)
  let gap = prodSq - 4'i64 * dotVal * dotVal
  return float64(gap) / (twiceArea - Sqrt3 * float64(dotVal))

proc isAtLeast120(dotVal: int64, prodSq: int64): bool {.inline.} =
  if dotVal > 0:
    return false
  return 4'i64 * dotVal * dotVal >= prodSq

proc solveTriangle(ax, ay, bx, by, cx, cy: int64) =
  if outputBuf.len >= OutputChunk:
    flushOutput()
  let abx = bx - ax
  let aby = by - ay
  let acx = cx - ax
  let acy = cy - ay
  let bcx = cx - bx
  let bcy = cy - by
  let sideC2 = abx * abx + aby * aby
  let sideB2 = acx * acx + acy * acy
  let sideA2 = bcx * bcx + bcy * bcy
  let dotA = abx * acx + aby * acy
  let dotB = (-abx) * bcx + (-aby) * bcy
  let dotC = acx * bcx + acy * bcy
  if isAtLeast120(dotA, sideB2 * sideC2):
    appendInt64(ax)
    outputBuf.add(' ')
    appendInt64(ay)
    outputBuf.add('\n')
    return
  if isAtLeast120(dotB, sideA2 * sideC2):
    appendInt64(bx)
    outputBuf.add(' ')
    appendInt64(by)
    outputBuf.add('\n')
    return
  if isAtLeast120(dotC, sideA2 * sideB2):
    appendInt64(cx)
    outputBuf.add(' ')
    appendInt64(cy)
    outputBuf.add('\n')
    return
  var twiceArea = abx * acy - aby * acx
  if twiceArea < 0:
    twiceArea = -twiceArea
  let areaF = float64(twiceArea)
  let denA = vertexDenom(areaF, dotA, sideB2 * sideC2)
  let denB = vertexDenom(areaF, dotB, sideA2 * sideC2)
  let denC = vertexDenom(areaF, dotC, sideA2 * sideB2)
  let coeffA = denB * denC
  let coeffB = denC * denA
  let coeffC = denA * denB
  let totalCoeff = coeffA + coeffB + coeffC
  let ansX = (coeffA * float64(ax) + coeffB * float64(bx) + coeffC * float64(cx)) / totalCoeff
  let ansY = (coeffA * float64(ay) + coeffB * float64(by) + coeffC * float64(cy)) / totalCoeff
  appendCoord(ansX)
  outputBuf.add(' ')
  appendCoord(ansY)
  outputBuf.add('\n')

proc main() =
  loadStdin()
  outputBuf = newStringOfCap(OutputChunk + 256)
  var testCount: int64
  if not nextInt(testCount):
    return
  for caseIdx in 0'i64 ..< testCount:
    var ax, ay, bx, by, cx, cy: int64
    if not nextInt(ax):
      break
    if not nextInt(ay):
      break
    if not nextInt(bx):
      break
    if not nextInt(by):
      break
    if not nextInt(cx):
      break
    if not nextInt(cy):
      break
    solveTriangle(ax, ay, bx, by, cx, cy)
  flushOutput()

main()
```

## Complexity

Each test case runs a constant number of arithmetic operations.
Time complexity is `O(T)` overall, plus linear input and output scanning.
Space complexity is `O(T)` for the buffered input string, with `O(1)` working memory per test case.
