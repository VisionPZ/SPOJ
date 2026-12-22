# GCOOP — Cooperation in geometry ! (SPOJ)

https://www.spoj.com/problems/GCOOP/

## Problem

An equilateral triangle of side `t1` pairs separately with four shapes. Those shapes are a square (`a`), a rectangle (`l`, `b`), a circle (`r`), and another equilateral triangle (`t2`). For each pair, place the two shapes side by side or edge to edge without overlap, and find the smallest enclosing rectangle area.

The first line holds `t`, the number of cases. Each of the next `t` lines holds six values: `t1`, `a`, `l`, `b`, `t2`, and `r`. Output one line per case with the four minimum areas in order: square, rectangle, circle, and second triangle, each rounded to four decimal places.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `t` | `1 <= t <= 20` |
| Input dimensions | `1 <= t1, a, l, b, t2, r <= 100` |
| Output precision | Four digits after the decimal point |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

All output values stay below `60000`, so scaling by `10000` fits comfortably in a 64-bit integer.

Sample input:

```text
1
2 2 2 3 2 1
```

Sample output:

```text
7.4641 9.4641 7.4641 5.1962
```

## Idea

Each pair packs like two paper cutouts pushed flush against a straight ruler to shrink their bounding box. For the square, rectangle, and circle (diameter `2 * r`), compare base stacking, side-by-side placement, and tucking into the triangle's empty corner. For two triangles, invert the smaller one along a slanted edge of the larger one.

Each case runs in `O(1)` time with constant memory. Searching over continuous angles or grids wastes work when a handful of closed-form candidates already give the answer.

## Why It Works

1. An equilateral triangle of side `t1` has base `t1` and height `triHeight = t1 * sqrt(3) / 2`. Rotating the triangle by 120 degrees maps every edge to the base, so checking one edge covers all three.
2. For a box of width `figWidth` and height `figHeight`, stacking against the base needs area `max(triSide, figWidth) * (triHeight + figHeight)`. Side-by-side placement along the base line needs area `(triSide + figWidth) * max(triHeight, figHeight)`.
3. When `figHeight <= triHeight`, tuck the box into the upper-right empty corner with its top edge at `triHeight`. Its left edge touches the slanted side at `triSide / 2 + figHeight / sqrt(3)`, giving area `max(triSide, triSide / 2 + figWidth + figHeight / sqrt(3)) * triHeight`.
4. A rectangle can rotate by 90 degrees, so try both `(l, b)` and `(b, l)` and take the smaller area. The circle uses its enclosing square of side `2 * r`, matching the sample output `7.4641` for `t1 = 2, r = 1`.
5. For two equilateral triangles, put the larger one (side `bigSide`, height `bigHeight`) upright. Invert the smaller one (side `smallSide`) along the larger triangle's right slanted edge. Place its top base at `bigHeight`.
6. Its union spans height `bigHeight` and width `max(bigSide, bigSide / 2 + smallSide)`. When `smallSide <= bigSide / 2`, it stays inside the larger triangle's box.
7. Scaling each positive area by `10000`, adding `0.5`, and converting to `int64` formats four decimal digits without a float formatter. Parsing values with `readNextFloat64` accepts both integers and decimal inputs.

This table lists the area formulas for each of the four pairs.

| Pair | Formula |
| --- | --- |
| Triangle and square | `pairBox(t1, h1, a, a)` |
| Triangle and rectangle | `min(pairBox(t1, h1, l, b), pairBox(t1, h1, b, l))` |
| Triangle and circle | `pairBox(t1, h1, 2 * r, 2 * r)` |
| Triangle and triangle | `max(big, big / 2 + small) * (big * sqrt(3) / 2)` |

The helper `pairBox` takes the minimum of stacking, side-by-side placement, and corner tucking when `h <= h1`.

Worked example for the sample `t1 = 2, a = 2, l = 2, b = 3, t2 = 2, r = 1`:

```text
h1 = 2 * sqrt(3) / 2 = 1.732051
square(2): stacked = max(2,2)*(1.732051+2) = 7.464102, side = (2+2)*max(1.732051,2) = 8.000000, min = 7.4641
rect(2,3): stacked(2,3) = 2*(1.732051+3) = 9.464102, stacked(3,2) = 3*(1.732051+2) = 11.196152
           side(2,3)    = (2+2)*max(1.732051,3) = 12.000000, side(3,2) = (2+3)*max(1.732051,2) = 10.000000
           min = 9.4641
circle(1): diameter = 2, stacked = 2*(1.732051+2) = 7.464102, side = 4*2 = 8.000000, min = 7.4641
tri(2):    big=2, small=2, width=max(2, 1+2)=3, area=3*1.732051 = 5.196152, out = 5.1962
```

All four rounded numbers match `7.4641 9.4641 7.4641 5.1962` verbatim.

## Code

The top block disables runtime checks, enables C optimization flags, and names all buffer and math constants.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  inputBufferSize = 1 shl 18
  outputBufferSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  scaleInt = 10000'i64
  scaleFactor = 10000.0'f64
  halfStep = 0.5'f64
  sqrtThree = 1.7320508075688772935'f64
```

Naming `flushMargin = 64` reserves space for the longest formatted number before each buffer write, and `sqrtThree` avoids any math import.

The float scanner reads integers and decimal values directly from the 256 KiB input buffer.

```nim
proc readNextFloat64(parsed: var float64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0.0'f64
  while ch >= '0' and ch <= '9':
    acc = acc * 10.0'f64 + float64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      parsed = acc
      return true
  if ch == '.':
    var place = 0.1'f64
    while nextByte(ch):
      if ch < '0' or ch > '9':
        break
      acc = acc + float64(ord(ch) - firstDigitCode) * place
      place = place * 0.1'f64
  parsed = acc
  return true
```

Checking `ch == '.'` parses fractional digits without allocating strings, and integer tokens take the fast loop alone.

The fixed-precision writer rounds to four decimal places with integer math and writes directly into the 256 KiB output buffer.

```nim
proc writeFixedFour(value: float64, trailing: char) =
  if outputPos + flushMargin > outputBufferSize:
    flushOutput()
  let scaled = int64(value * scaleFactor + halfStep)
  let wholePart = scaled div scaleInt
  let fracPart = scaled - wholePart * scaleInt
  writeWholeInt(wholePart)
  outputBuffer[outputPos] = '.'
  inc outputPos
  writeFourDigits(fracPart)
  outputBuffer[outputPos] = trailing
  inc outputPos
```

Zero-padding `fracPart` via `writeFourDigits` keeps trailing and leading fractional zeros intact, such as `.0042` or `.5081`.

The geometry helpers compute the minimum stacked, side-by-side, or corner-tucked area and evaluate all four figures for one case.

```nim
proc pairBox(triSide, triHeight, figWidth, figHeight: float64): float64 =
  let stackedWidth = max(triSide, figWidth)
  let stackedArea = stackedWidth * (triHeight + figHeight)
  let sideHeight = max(triHeight, figHeight)
  let sideArea = (triSide + figWidth) * sideHeight
  result = if stackedArea < sideArea: stackedArea else: sideArea
  if figHeight <= triHeight:
    let tuckedRight = triSide * halfStep + figWidth + figHeight / sqrtThree
    let tuckedArea = max(triSide, tuckedRight) * triHeight
    if tuckedArea < result:
      result = tuckedArea

proc solveCase(firstSide, squareSide, rectLength, rectBreadth, secondSide, circleRadius: float64) =
  let triHeight = firstSide * sqrtThree * halfStep
  let diameter = circleRadius * 2.0'f64

  let squareArea = pairBox(firstSide, triHeight, squareSide, squareSide)
  let rectFirst = pairBox(firstSide, triHeight, rectLength, rectBreadth)
  let rectSecond = pairBox(firstSide, triHeight, rectBreadth, rectLength)
  let rectArea = if rectFirst < rectSecond: rectFirst else: rectSecond
  let circleArea = pairBox(firstSide, triHeight, diameter, diameter)

  let bigSide = max(firstSide, secondSide)
  let smallSide = min(firstSide, secondSide)
  let triWidth = max(bigSide, bigSide * halfStep + smallSide)
  let triArea = triWidth * (bigSide * sqrtThree * halfStep)

  writeFixedFour(squareArea, ' ')
  writeFixedFour(rectArea, ' ')
  writeFixedFour(circleArea, ' ')
  writeFixedFour(triArea, '\n')
```

Testing both `(rectLength, rectBreadth)` and `(rectBreadth, rectLength)` covers both 90-degree orientations of the rectangle. Checking `figHeight <= triHeight` tucks smaller boxes into the upper-right empty corner without overlap.

The driver reads the case count, processes each six-value tuple, and flushes the remaining output bytes once.

```nim
proc main() =
  var caseCount = 0'i64
  if not readNextInt64(caseCount):
    return
  var firstSide = 0.0'f64
  var squareSide = 0.0'f64
  var rectLength = 0.0'f64
  var rectBreadth = 0.0'f64
  var secondSide = 0.0'f64
  var circleRadius = 0.0'f64
  var remaining = caseCount
  while remaining > 0'i64:
    dec remaining
    if not readNextFloat64(firstSide):
      break
    if not readNextFloat64(squareSide):
      break
    if not readNextFloat64(rectLength):
      break
    if not readNextFloat64(rectBreadth):
      break
    if not readNextFloat64(secondSide):
      break
    if not readNextFloat64(circleRadius):
      break
    solveCase(firstSide, squareSide, rectLength, rectBreadth, secondSide, circleRadius)
  flushOutput()

main()
```

No mutable state carries across cases, so repeated or mixed inputs never interfere with one another.

## Complexity

Let `t` be the number of cases and `B` be the total input byte count.

This table breaks down time and space across every phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(B)` | `O(1)` (`256 KiB` buffer) |
| Compute four areas | `O(1)` per case | `O(1)` |
| Format and flush output | `O(1)` per case | `O(1)` (`256 KiB` buffer) |
| Total | `O(B + t)` | `O(1)` |

A brute-force angle and shift sweep scales with grid resolution. These closed-form candidates finish in a fixed number of arithmetic steps per case.
