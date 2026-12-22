# CAKE4 — Share the Cakes (SPOJ)

https://www.spoj.com/problems/CAKE4/

## Problem

You are given two convex polygons on an infinite plane.
Find a single straight line `y = k * x + b` that cuts both polygons into two pieces of equal area.

Input starts with `T`, the number of test cases.
Each test case describes two polygons, each with vertex count `n` and `n` integer coordinate pairs in clockwise or counterclockwise order.
No point lies inside or on the boundary of both polygons at the same time.

For each case, output `Case #i: k b` where `k` and `b` are real numbers.
The judge accepts answers within `1e-4` relative or absolute error.

| Item | Value |
| --- | --- |
| Test cases `T` | Up to 100 |
| Vertices per polygon `n` | Up to 20 |
| Coordinates `x, y` | Integer range `[-1000, 1000]` |
| Output bounds `k, b` | Guaranteed in `[-10000, 10000]` |
| Time limit | 2000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
2
3
0 0
1 1
0 2
3
2 1
3 0
3 2
4
0 0
1 0
1 1
0 1
4
2 2
3 2
3 3
2 3
```

Sample output:

```
Case #1: 0 1
Case #2: 1 0
```

## Idea

Pick a normal direction `u = (ux, uy)` and slide a line `u * p = c` across each polygon.
Each polygon has a unique offset `c` where the line splits its area in half.
The two offsets match when the same line bisects both polygons.

Instead of angles and trigonometry, scan two overlapping linear families of normals.
One family tests `u = (s, 1)` for `s` in `[-1.01, 1.01]`, and the other tests `u = (1, s)` for `s` in `[-1.01, 1.01]`.
Because the gap function changes sign across the root, bisection finds `s` quickly without trigonometric rounding.

## Why It Works

1. Two disjoint convex polygons of positive area have a unique common area-bisecting line.
   If two distinct bisecting lines existed, their intersection point would have to lie strictly inside both polygons.
2. Any line perpendicular to `u` sweeps a convex polygon through a chain of trapezoids between vertex projections.
   Walking two pointers from the minimum projection to the maximum projection finds the slab containing half the area in `O(n)` steps.
3. Let a slab have widths `wBot` and `wTop`, height `slabHeight`, and area fraction `alpha`.
   The cut width is `wCut = sqrt(wBot^2 * (1 - alpha) + wTop^2 * alpha)`.
   The cut offset `2 * remaining / (slabHeight * (wBot + wCut))` avoids division by zero on rectangles.
4. Scaling the frame by `|u|` scales both polygon area and trapezoid area by `|u|^2`, so the half-area condition holds without normalizing `u`.
5. Checking `[-1.01, 1.01]` on both `(s, 1)` and `(1, s)` places slopes `1` and `-1` strictly inside each interval.
   That avoids sign-noise failures when the true slope sits on `1` or `-1`.
6. Near-vertical cuts (`|k|` near `10000`) amplify small rounding noise in `s` by roughly `k^2`.
   Using portable double-double arithmetic (`~106` bits of mantissa) keeps `k` and `b` accurate far past the `1e-4` judge tolerance.
7. Shifting each polygon relative to its first vertex keeps local projections small and avoids catastrophic cancellation.
8. Exact integer cross products strip duplicate and collinear vertices and enforce counterclockwise vertex order before sweeping.

| Term | Meaning |
| --- | --- |
| `DoubleDouble` | Unevaluated sum `hi + lo` giving roughly 31 decimal digits |
| `twiceArea` | Twice the polygon area stored as an exact 64-bit integer |
| `bisectorOffset` | Line offset `c` such that `u * p = c` bisects a polygon |
| `evalGap` | Difference between the two polygons' bisector offsets for normal `u` |
| `BisectIters` | Fixed count of 100 bisection steps per test case |

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}
import math

type
  DoubleDouble = object
    hi: float64
    lo: float64

  Polygon = object
    count: int
    xs: array[20, int64]
    ys: array[20, int64]
    twiceArea: int64

const
  OutputFlushSize = 1 shl 18
  SplitFactor = 134217729.0
  ScaleFactor = 10000000000.0
  ScaleInt = 10000000000'i64
  BisectIters = 100

var
  inputData: string
  inputPos: int
  outputBuf: string

proc readAllInput() =
  var chunk = newString(1 shl 16)
  inputData = newStringOfCap(1 shl 16)
  while true:
    let got = stdin.readBuffer(addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLen = inputData.len
    inputData.setLen(oldLen + got)
    copyMem(addr inputData[oldLen], addr chunk[0], got)

proc nextInt(): int64 =
  let totalLen = inputData.len
  while inputPos < totalLen and inputData[inputPos] <= ' ':
    inc(inputPos)
  if inputPos >= totalLen:
    return 0
  var negative = false
  if inputData[inputPos] == '-':
    negative = true
    inc(inputPos)
  elif inputData[inputPos] == '+':
    inc(inputPos)
  var value = 0'i64
  while inputPos < totalLen:
    let ch = inputData[inputPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + int64(ord(ch) - ord('0'))
    inc(inputPos)
  if negative: -value else: value

proc flushOutput() =
  if outputBuf.len > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputBuf.len)
    outputBuf.setLen(0)

proc appendChar(ch: char) =
  outputBuf.add(ch)

proc appendStr(text: string) =
  outputBuf.add(text)

proc appendUint(value: int64) =
  if value == 0:
    outputBuf.add('0')
    return
  var digits: array[24, char]
  var n = 0
  var rem = value
  while rem > 0:
    digits[n] = char(ord('0') + int(rem mod 10))
    rem = rem div 10
    inc(n)
  while n > 0:
    dec(n)
    outputBuf.add(digits[n])

proc ddFromFloat(value: float64): DoubleDouble =
  DoubleDouble(hi: value, lo: 0.0)

proc ddFromInt(value: int64): DoubleDouble =
  let highPart = float64(value)
  let lowPart = float64(value - int64(highPart))
  DoubleDouble(hi: highPart, lo: lowPart)

proc negateDD(a: DoubleDouble): DoubleDouble =
  DoubleDouble(hi: -a.hi, lo: -a.lo)

proc twoSum(a, b: float64): DoubleDouble =
  let sum = a + b
  let virtualB = sum - a
  let err = (a - (sum - virtualB)) + (b - virtualB)
  DoubleDouble(hi: sum, lo: err)

proc splitFloat(a: float64): DoubleDouble =
  let c = SplitFactor * a
  let highPart = c - (c - a)
  let lowPart = a - highPart
  DoubleDouble(hi: highPart, lo: lowPart)

proc twoProd(a, b: float64): DoubleDouble =
  let prod = a * b
  let sa = splitFloat(a)
  let sb = splitFloat(b)
  let err = ((sa.hi * sb.hi - prod) + sa.hi * sb.lo + sa.lo * sb.hi) + sa.lo * sb.lo
  DoubleDouble(hi: prod, lo: err)

proc addDD(a, b: DoubleDouble): DoubleDouble =
  let sumHi = twoSum(a.hi, b.hi)
  let sumLo = twoSum(a.lo, b.lo)
  let mid = twoSum(sumHi.hi, sumHi.lo + sumLo.hi)
  twoSum(mid.hi, mid.lo + sumLo.lo)

proc subDD(a, b: DoubleDouble): DoubleDouble =
  addDD(a, negateDD(b))

proc mulDD(a, b: DoubleDouble): DoubleDouble =
  let prod = twoProd(a.hi, b.hi)
  let cross = prod.lo + (a.hi * b.lo + a.lo * b.hi)
  twoSum(prod.hi, cross)

proc divDD(a, b: DoubleDouble): DoubleDouble =
  let q1 = a.hi / b.hi
  let r1 = subDD(a, mulDD(b, ddFromFloat(q1)))
  let q2 = r1.hi / b.hi
  let r2 = subDD(r1, mulDD(b, ddFromFloat(q2)))
  let q3 = r2.hi / b.hi
  let s = twoSum(q1, q2)
  addDD(s, ddFromFloat(q3))

proc sqrtDD(a: DoubleDouble): DoubleDouble =
  if a.hi < 0.0 or (a.hi == 0.0 and a.lo <= 0.0):
    return ddFromFloat(0.0)
  let seed = 1.0 / sqrt(a.hi)
  var cur = ddFromFloat(a.hi * seed)
  let half = ddFromFloat(0.5)
  cur = mulDD(addDD(cur, divDD(a, cur)), half)
  cur = mulDD(addDD(cur, divDD(a, cur)), half)
  cur

proc signDD(a: DoubleDouble): int =
  if a.hi > 0.0: 1
  elif a.hi < 0.0: -1
  elif a.lo > 0.0: 1
  elif a.lo < 0.0: -1
  else: 0

proc compareDD(a, b: DoubleDouble): int =
  if a.hi < b.hi: -1
  elif a.hi > b.hi: 1
  elif a.lo < b.lo: -1
  elif a.lo > b.lo: 1
  else: 0

proc appendFixedDD(value: DoubleDouble) =
  let negative = signDD(value) < 0
  let magnitude = if negative: negateDD(value) else: value
  let shifted = addDD(mulDD(magnitude, ddFromFloat(ScaleFactor)), ddFromFloat(0.5))
  var scaled = int64(floor(shifted.hi))
  if float64(scaled) == shifted.hi and shifted.lo < 0.0:
    dec(scaled)
  if negative and scaled > 0:
    appendChar('-')
  let whole = scaled div ScaleInt
  var frac = scaled mod ScaleInt
  appendUint(whole)
  if frac > 0:
    appendChar('.')
    var fracDigits: array[10, char]
    for i in countdown(9, 0):
      fracDigits[i] = char(ord('0') + int(frac mod 10))
      frac = frac div 10
    var last = 9
    while last > 0 and fracDigits[last] == '0':
      dec(last)
    for i in 0 .. last:
      appendChar(fracDigits[i])

proc crossInt(ax, ay, bx, by, cx, cy: int64): int64 =
  (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)

proc readPolygon(): Polygon =
  var poly: Polygon
  let rawCount = int(nextInt())
  var rawX: array[20, int64]
  var rawY: array[20, int64]
  var cleanCount = 0
  for i in 0 ..< rawCount:
    let px = nextInt()
    let py = nextInt()
    if cleanCount == 0 or px != rawX[cleanCount - 1] or py != rawY[cleanCount - 1]:
      rawX[cleanCount] = px
      rawY[cleanCount] = py
      inc(cleanCount)
  while cleanCount > 1 and rawX[cleanCount - 1] == rawX[0] and rawY[cleanCount - 1] == rawY[0]:
    dec(cleanCount)
  var reducedCount = 0
  for i in 0 ..< cleanCount:
    let prevIdx = (i + cleanCount - 1) mod cleanCount
    let nextIdx = (i + 1) mod cleanCount
    let c = crossInt(rawX[prevIdx], rawY[prevIdx], rawX[i], rawY[i], rawX[nextIdx], rawY[nextIdx])
    if c != 0:
      poly.xs[reducedCount] = rawX[i]
      poly.ys[reducedCount] = rawY[i]
      inc(reducedCount)
  poly.count = reducedCount
  var signedTwice = 0'i64
  for i in 0 ..< poly.count:
    let nextIdx = (i + 1) mod poly.count
    signedTwice += poly.xs[i] * poly.ys[nextIdx] - poly.xs[nextIdx] * poly.ys[i]
  if signedTwice < 0:
    var lo = 0
    var hi = poly.count - 1
    while lo < hi:
      swap(poly.xs[lo], poly.xs[hi])
      swap(poly.ys[lo], poly.ys[hi])
      inc(lo)
      dec(hi)
    signedTwice = -signedTwice
  poly.twiceArea = signedTwice
  poly

proc interpEdge(
  heights: array[20, DoubleDouble],
  trans: array[20, DoubleDouble],
  curIdx: int,
  nextIdx: int,
  queryH: DoubleDouble
): DoubleDouble =
  if compareDD(queryH, heights[curIdx]) == 0:
    return trans[curIdx]
  if compareDD(queryH, heights[nextIdx]) == 0:
    return trans[nextIdx]
  let dh = subDD(heights[nextIdx], heights[curIdx])
  let frac = divDD(subDD(queryH, heights[curIdx]), dh)
  addDD(trans[curIdx], mulDD(subDD(trans[nextIdx], trans[curIdx]), frac))

proc bisectorOffset(poly: Polygon, dirX, dirY: DoubleDouble): DoubleDouble =
  let zero = ddFromFloat(0.0)
  let half = ddFromFloat(0.5)
  let one = ddFromFloat(1.0)
  let two = ddFromFloat(2.0)
  let n = poly.count
  let ox = poly.xs[0]
  let oy = poly.ys[0]
  let originProj = addDD(mulDD(dirX, ddFromInt(ox)), mulDD(dirY, ddFromInt(oy)))
  var heights: array[20, DoubleDouble]
  var trans: array[20, DoubleDouble]
  let tanX = negateDD(dirY)
  let tanY = dirX
  var minIdx = 0
  var maxIdx = 0
  for i in 0 ..< n:
    let rx = ddFromInt(poly.xs[i] - ox)
    let ry = ddFromInt(poly.ys[i] - oy)
    heights[i] = addDD(mulDD(dirX, rx), mulDD(dirY, ry))
    trans[i] = addDD(mulDD(tanX, rx), mulDD(tanY, ry))
    if compareDD(heights[i], heights[minIdx]) < 0:
      minIdx = i
    if compareDD(heights[i], heights[maxIdx]) > 0:
      maxIdx = i
  let dirNormSq = addDD(mulDD(dirX, dirX), mulDD(dirY, dirY))
  let targetArea = mulDD(mulDD(dirNormSq, ddFromInt(poly.twiceArea)), ddFromFloat(0.25))
  var curHeight = heights[minIdx]
  var leftCur = minIdx
  var rightCur = minIdx
  while leftCur != maxIdx:
    let nextIdx = (leftCur + n - 1) mod n
    if compareDD(heights[nextIdx], curHeight) <= 0:
      leftCur = nextIdx
    else:
      break
  while rightCur != maxIdx:
    let nextIdx = (rightCur + 1) mod n
    if compareDD(heights[nextIdx], curHeight) <= 0:
      rightCur = nextIdx
    else:
      break
  var accumulated = zero
  while leftCur != maxIdx and rightCur != maxIdx:
    let leftNext = (leftCur + n - 1) mod n
    let rightNext = (rightCur + 1) mod n
    let nextHeight =
      if compareDD(heights[leftNext], heights[rightNext]) < 0: heights[leftNext]
      else: heights[rightNext]
    var wBot = subDD(
      interpEdge(heights, trans, leftCur, leftNext, curHeight),
      interpEdge(heights, trans, rightCur, rightNext, curHeight)
    )
    if signDD(wBot) < 0:
      wBot = zero
    var wTop = subDD(
      interpEdge(heights, trans, leftCur, leftNext, nextHeight),
      interpEdge(heights, trans, rightCur, rightNext, nextHeight)
    )
    if signDD(wTop) < 0:
      wTop = zero
    let slabHeight = subDD(nextHeight, curHeight)
    let slabArea = mulDD(mulDD(addDD(wBot, wTop), slabHeight), half)
    let remaining = subDD(targetArea, accumulated)
    if compareDD(remaining, slabArea) <= 0:
      if signDD(slabArea) <= 0:
        return addDD(originProj, curHeight)
      var alpha = divDD(remaining, slabArea)
      if signDD(alpha) < 0:
        alpha = zero
      elif compareDD(alpha, one) > 0:
        alpha = one
      let wSq = addDD(
        mulDD(mulDD(wBot, wBot), subDD(one, alpha)),
        mulDD(mulDD(wTop, wTop), alpha)
      )
      let wCut = sqrtDD(wSq)
      let denom = mulDD(slabHeight, addDD(wBot, wCut))
      let tCut = if signDD(denom) > 0: divDD(mulDD(remaining, two), denom) else: zero
      return addDD(originProj, addDD(curHeight, mulDD(tCut, slabHeight)))
    accumulated = addDD(accumulated, slabArea)
    curHeight = nextHeight
    while leftCur != maxIdx:
      let nextIdx = (leftCur + n - 1) mod n
      if compareDD(heights[nextIdx], curHeight) <= 0:
        leftCur = nextIdx
      else:
        break
    while rightCur != maxIdx:
      let nextIdx = (rightCur + 1) mod n
      if compareDD(heights[nextIdx], curHeight) <= 0:
        rightCur = nextIdx
      else:
        break
  addDD(originProj, heights[maxIdx])

proc evalGap(polyA, polyB: Polygon, s: DoubleDouble, verticalFirst: bool): DoubleDouble =
  let one = ddFromFloat(1.0)
  if verticalFirst:
    subDD(bisectorOffset(polyB, s, one), bisectorOffset(polyA, s, one))
  else:
    subDD(bisectorOffset(polyB, one, s), bisectorOffset(polyA, one, s))

proc bisectRoot(polyA, polyB: Polygon, verticalFirst: bool, initLoSign: int): DoubleDouble =
  var lo = ddFromFloat(-1.01)
  var hi = ddFromFloat(1.01)
  let half = ddFromFloat(0.5)
  for iter in 0 ..< BisectIters:
    let mid = mulDD(addDD(lo, hi), half)
    if compareDD(mid, lo) == 0 or compareDD(mid, hi) == 0:
      return mid
    let midSign = signDD(evalGap(polyA, polyB, mid, verticalFirst))
    if midSign == 0:
      return mid
    if midSign == initLoSign:
      lo = mid
    else:
      hi = mid
  mulDD(addDD(lo, hi), half)

proc solveCase(caseIdx: int) =
  let polyA = readPolygon()
  let polyB = readPolygon()
  let negBound = ddFromFloat(-1.01)
  let posBound = ddFromFloat(1.01)
  let negOne = ddFromFloat(-1.0)
  let one = ddFromFloat(1.0)
  let loGap1 = evalGap(polyA, polyB, negBound, true)
  let hiGap1 = evalGap(polyA, polyB, posBound, true)
  let loSign1 = signDD(loGap1)
  let hiSign1 = signDD(hiGap1)
  var slope: DoubleDouble
  var intercept: DoubleDouble
  if loSign1 == 0:
    slope = negateDD(negBound)
    intercept = bisectorOffset(polyA, negBound, one)
  elif hiSign1 == 0:
    slope = negateDD(posBound)
    intercept = bisectorOffset(polyA, posBound, one)
  elif loSign1 != hiSign1:
    let s = bisectRoot(polyA, polyB, true, loSign1)
    slope = negateDD(s)
    intercept = bisectorOffset(polyA, s, one)
  else:
    let loGap2 = evalGap(polyA, polyB, negBound, false)
    let hiGap2 = evalGap(polyA, polyB, posBound, false)
    let loSign2 = signDD(loGap2)
    let hiSign2 = signDD(hiGap2)
    if loSign2 == 0:
      slope = negateDD(divDD(one, negBound))
      intercept = divDD(bisectorOffset(polyA, one, negBound), negBound)
    elif hiSign2 == 0:
      slope = negateDD(divDD(one, posBound))
      intercept = divDD(bisectorOffset(polyA, one, posBound), posBound)
    elif loSign2 != hiSign2:
      let s = bisectRoot(polyA, polyB, false, loSign2)
      let offset = bisectorOffset(polyA, one, s)
      slope = negateDD(divDD(one, s))
      intercept = divDD(offset, s)
    else:
      let gNeg = evalGap(polyA, polyB, negOne, true)
      let gPos = evalGap(polyA, polyB, one, true)
      if abs(gNeg.hi) <= abs(gPos.hi):
        slope = one
        intercept = bisectorOffset(polyA, negOne, one)
      else:
        slope = negOne
        intercept = bisectorOffset(polyA, one, one)
  appendStr("Case #")
  appendUint(int64(caseIdx))
  appendStr(": ")
  appendFixedDD(slope)
  appendChar(' ')
  appendFixedDD(intercept)
  appendChar('\n')
  if outputBuf.len >= OutputFlushSize:
    flushOutput()

proc main() =
  readAllInput()
  outputBuf = newStringOfCap(OutputFlushSize)
  let totalCases = int(nextInt())
  for caseIdx in 1 .. totalCases:
    solveCase(caseIdx)
  flushOutput()

main()
```

## Complexity

Let `n` be the maximum vertex count per polygon and `B` be the bisection step count.

- Time: `O(T * B * n)` total, where `T <= 100`, `B = 100`, and `n <= 20`.
- Space: `O(n)` working memory plus the input and output buffers.
