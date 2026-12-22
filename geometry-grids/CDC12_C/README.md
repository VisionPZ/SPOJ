# CDC12_C — Collision Issue (SPOJ)

https://www.spoj.com/problems/CDC12_C/

## Problem

Each test case gives three 2D points that form a triangle. The program classifies the triangle by its side lengths and by its interior angles, comparing rounded hundredths (two decimal places).

Input starts with an integer `T`, the number of test cases. Each case has three lines, each holding coordinates `x` and `y`. Output prints `Scenario #i: <side> <angle>` on one line for each case, starting at `i = 1`.

These limits define the input range and judge budget.

| Limit | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 100` |
| Coordinate `X`, `Y` | `-1,000,000 <= X, Y <= 1,000,000` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Values within `10^-2` after rounding to two decimal places count as equal.

Sample input and output match verbatim.

```text
Input:
4
0 0
0 3
3 0
0 0
0 4
3.464 2
1 1
5 5
4 0
1252 1322
1904 1950
1700 1700

Output:
Scenario #1: Isosceles Right Triangle
Scenario #2: Equilateral Equiangular
Scenario #3: Scalene Acute
Scenario #4: Scalene Obtuse
```

## Idea

Think of measuring a wooden frame with a ruler and a carpenter's square, then rounding every reading to the nearest hundredth. The program reads each triple of points into a fixed buffer, computes three edge lengths with `hypot`, and computes three corner angles with `arctan2` from the vector cross product and dot product. Each triangle takes constant work, avoiding repeated square-root-of-law-of-cosines divisions and loss of precision near `0°`, `90°`, and `180°`.

This reduces every case to six integer hundredths and a few comparisons.

## Why It Works

1. The statement's formula simplifies identically to the Law of Cosines: `(8 * A^3 * B^3)^(1/3) = 2 * A * B`, and `sin^3(θ) * cot^3(θ) * sec^2(θ) = cos(θ)`.
2. For two edge vectors `u` and `v` leaving a corner, `|u × v| = |u||v| sin(θ)` and `u · v = |u||v| cos(θ)`. Therefore `arctan2(|u × v|, u · v)` returns the exact interior angle `θ` in `[0, π]`.
3. Converting each non-negative length or degree value to integer hundredths via `floor(value * 100.0 + 0.5)` turns "equal after rounding to two decimal places" into exact `int64` equality.
4. Side labels check whether all three rounded lengths match (`Equilateral`), any two match (`Isosceles`), or none match (`Scalene`).
5. Angle labels check whether all three rounded angles match (`Equiangular`), exactly one equals `9000` (`Right Triangle`), any exceeds `9000` (`Obtuse`), or all stay below `9000` (`Acute`).
6. Rounding `90.00` before counting ensures a tall thin triangle with two angles rounding to `90.00°` does not print `Right Triangle`.

Each formula maps directly to one line in the solver.

| Quantity | Formula | Role |
| --- | --- | --- |
| Edge length | `hypot(dx, dy)` | Euclidean side length |
| Cross magnitude | `abs(ux * vy - uy * vx)` | Proportional to `sin(θ)` |
| Dot product | `ux * vx + uy * vy` | Proportional to `cos(θ)` |
| Corner angle | `arctan2(crossAbs, dotValue) * (180 / PI)` | Angle in degrees |
| Rounded value | `int64(floor(value * 100.0 + 0.5))` | Exact hundredths key |

Every corner angle stays accurate even when a triangle is nearly flat or close to a right angle.

Sample case 2 uses points `(0, 0)`, `(0, 4)`, and `(3.464, 2)`.

| Item | Raw value | Hundredths |
| --- | --- | --- |
| Side `0-1` | `4.000000` | `400` |
| Side `1-2` | `3.999912` | `400` |
| Side `2-0` | `3.999912` | `400` |
| Angle at `0` | `59.999272°` (`cross = 13.856`, `dot = 8.000`) | `6000` |
| Angle at `1` | `59.999272°` (`cross = 13.856`, `dot = 8.000`) | `6000` |
| Angle at `2` | `60.001456°` (`cross = 13.856`, `dot = 7.999`) | `6000` |

All three rounded sides equal `400` and all three rounded angles equal `6000`, so the output is `Scenario #2: Equilateral Equiangular`.

## Code

Bulk input and output keep each syscall large across the entire file.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0
```

`readBuffer` fills a `256 KiB` array once per chunk instead of reading line by line.

`readNextFloat` parses signed integers, decimals, and optional scientific exponents without allocating strings.

```nim
  var mantissa = 0'i64
  var sigDigits = 0
  var expShift = 0
  var hasDigit = false
  var atEof = false

  while ch >= '0' and ch <= '9':
    hasDigit = true
    let digit = ord(ch) - ZeroCharCode
    if sigDigits < MaxSigDigits:
      if digit != 0 or sigDigits > 0:
        mantissa = mantissa * 10'i64 + int64(digit)
        inc sigDigits
    else:
      inc expShift
    if not readByte(ch):
      atEof = true
      break
```

Capping `sigDigits` at `17` keeps `mantissa` inside `int64` while shifting extra integer digits into `expShift`.

Angle calculation uses `arctan2` instead of dividing and calling `arccos`.

```nim
proc toHundredths(value: float): int64 =
  result = int64(floor(value * DecimalScale + 0.5))

proc angleDegrees(firstDx, firstDy, secondDx, secondDy: float): float =
  let crossAbs = abs(firstDx * secondDy - firstDy * secondDx)
  let dotValue = firstDx * secondDx + firstDy * secondDy
  result = arctan2(crossAbs, dotValue) * RadToDeg
```

When two edges are perpendicular, `dotValue` is `0` and `arctan2` returns `PI / 2` with no division. When edges are nearly parallel, `crossAbs` stays accurate with no cancellation.

Classification compares exact integer hundredths and appends the formatted line to the `256 KiB` output buffer.

```nim
  var sideLabel = "Scalene"
  if sideA == sideB and sideB == sideC:
    sideLabel = "Equilateral"
  elif sideA == sideB or sideB == sideC or sideA == sideC:
    sideLabel = "Isosceles"

  var rightCount = 0
  var obtuseCount = 0
  if angle0 == RightAngleHundredths:
    inc rightCount
  elif angle0 > RightAngleHundredths:
    inc obtuseCount
  if angle1 == RightAngleHundredths:
    inc rightCount
  elif angle1 > RightAngleHundredths:
    inc obtuseCount
  if angle2 == RightAngleHundredths:
    inc rightCount
  elif angle2 > RightAngleHundredths:
    inc obtuseCount

  var angleLabel = "Acute"
  if angle0 == angle1 and angle1 == angle2:
    angleLabel = "Equiangular"
  elif rightCount == 1:
    angleLabel = "Right Triangle"
  elif obtuseCount > 0:
    angleLabel = "Obtuse"
```

Counting `rightCount` checks that one and only one rounded angle equals `9000` before returning `Right Triangle`. `solveAll` flushes the remaining bytes after the final test case.

## Complexity

Each phase runs in constant time per triangle with fixed buffer memory.

| Phase | Time | Space |
| --- | --- | --- |
| Parse `T` and `6T` coordinates | `O(input bytes)` | `O(1)` (`256 KiB` buffer) |
| Side lengths and angles | `O(T)` | `O(1)` |
| Classify and buffer output | `O(output bytes)` | `O(1)` (`256 KiB` buffer) |
| Total | `O(T + input bytes)` | `O(1)` (`512 KiB` buffers) |

A per-token string splitter would allocate six temporary strings per triangle, while the byte scanner allocates nothing.
