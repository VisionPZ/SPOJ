# FBRIDGES — Factory of Bridges (SPOJ)

https://www.spoj.com/problems/FBRIDGES/

## Problem

Two river shores run east to west, each built from alternating semicircles whose centers lie on one horizontal line. The two centerlines sit distance `A` apart, and both shores span the same east-west interval. Find the length of the shortest north-south (vertical) bridge between the shores, rounded to two decimals with half-cents rounded up.

Input contains multiple test cases ending with `-1`. Each case gives integer `A`, then each shore's semicircle count `C`, first orientation (`N` or `S`), and `C` radii `R_i` from west to east. Print one line per case with the shortest vertical distance formatted to exactly two decimal places.

The table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| River width `A` | `3 <= A <= 10000` |
| Semicircles per shore `C` | `1 <= C <= 1000` |
| Semicircle radius `R_i` | `1 <= R_i < A / 2` |
| Test cases | Multiple, ending at `-1` |
| Time limit | `1000 ms` |
| Source limit | `50000 B` |

The sample input and output illustrate three cases.

Input:

```text
5
3 N 1 2 1
2 S 2 2
3
1 N 1
1 S 1
3
1 S 1
1 N 1
-1
```

Output:

```text
1.54
3.00
1.00
```

Each semicircle starts and ends on its shore's centerline, so the distance at `x = 0` is always `A`.

## Idea

Think of opposing river bulges as two curved bumps pressing toward each other between parallel walls. Only an overlap where both bumps stick inward beats the centerline gap `A`. A two-pointer sweep checks each opposing pair in exact integers, beating dense sampling over `10^7` units.

## Why It Works

1. At `x = 0`, both shores sit on their centerlines, so the minimum gap never exceeds `A`.
2. Mark protruding arcs `S` (north) and `N` (south) with `-1`. Mark retreating arcs with `+1`.
3. When both arcs retreat, both stay outside the centerlines, so the gap stays at least `A`.
4. When one arc protrudes and one retreats, no interior point beats `A` as a global minimum.
5. At any retreating edge inside a protruding arc, the adjacent alternating arc protrudes and beats it strictly.
6. When both arcs protrude, the vertical gap `d(x) = A - f_1(x) - f_2(x)` is strictly convex.
7. Setting `d'(x) = 0` yields `(x-c_1)/r_1 = -(x-c_2)/r_2`, giving `x* = (r_2*c_1+r_1*c_2)/(r_1+r_2)` inside the overlap.
8. Substituting `x*` collapses the gap to `A - sqrt((r_1+r_2)^2 - (c_1-c_2)^2)` in exact integer squares.
9. Scaling by `200` gives `floor(sqrt(40000*bestSquare))`; subtract `1` on exact squares before dividing by `2` to round ties up.

The table summarizes each formula term.

| Term | Meaning |
| --- | --- |
| `radiusSum = northRadius + southRadius` | Combined radius of two protruding arcs |
| `centerDiff = northCenter - southCenter` | Horizontal offset between their centers |
| `candidateSquare = radiusSum^2 - centerDiff^2` | Squared vertical reduction at `x*` |
| `scaledTarget = bestSquare * 40000` | Value under the square root for half-cent rounding |
| `adjustedRoot` | `rootFloor - 1` on exact squares, else `rootFloor` |
| `roundedCents` | `(riverWidth * 200 - adjustedRoot) div 2` |

Because `R_i < A / 2` and `A <= 10000`, `scaledTarget <= 4 * 10^12`, which fits safely inside signed 64-bit integers.

The trace below walks through the first sample case (`A = 5`, north `3 N 1 2 1`, south `2 S 2 2`).

| Step `(n, s)` | Overlap | North `(c, r, prot)` | South `(c, r, prot)` | Result |
| --- | --- | --- | --- | --- |
| `(0, 0)` | `[0, 2]` | `(1, 1, false)` | `(2, 2, false)` | skip |
| `(1, 0)` | `[2, 4]` | `(4, 2, true)` | `(2, 2, false)` | skip |
| `(1, 1)` | `[4, 6]` | `(4, 2, true)` | `(6, 2, true)` | `4^2 - 2^2 = 12` |
| `(2, 1)` | `[6, 8]` | `(7, 1, false)` | `(6, 2, true)` | skip |

The winning squared reduction is `12`, giving `scaledTarget = 480000`, `rootFloor = 692`, and `(1000 - 692) div 2 = 154` cents (`1.54`).

## Code

Bulk input reads stdin into one string buffer before parsing begins.

```nim
proc readAllStdin(): string =
  var readChunk = newString(readChunkBytes)
  var inputData = ""
  while true:
    let bytesRead = readBuffer(stdin, addr readChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr readChunk[0], bytesRead)
  inputData
```

Reading in `256 KiB` blocks cuts per-line syscalls and keeps blank lines and missing final newlines intact. Cost is `O(input bytes)`.

The scanner reads signed integers and orientation letters directly from `inputData`.

```nim
proc nextInt(inputData: string, scanPos: var int): int64 {.inline.} =
  skipWhitespace(inputData, scanPos)
  var isNegative = false
  if scanPos < inputData.len and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var parsedValue = 0'i64
  while scanPos < inputData.len:
    let digitCode = int(inputData[scanPos]) - firstDigitValue
    if digitCode < 0 or digitCode > 9:
      break
    parsedValue = parsedValue * 10'i64 + int64(digitCode)
    inc scanPos
  if isNegative:
    return -parsedValue
  parsedValue
```

Checking `'-'` detects the `-1` sentinel without eating the sign. Cost is `O(digits)` with zero heap allocation.

Bit-by-bit integer square root returns `floor(sqrt(value))` without floating point.

```nim
proc integerSqrt(value: int64): int64 =
  if value <= 0'i64:
    return 0'i64
  var bit: int64 = 1'i64 shl 62
  while bit > value:
    bit = bit shr 2
  var remaining = value
  var root = 0'i64
  while bit != 0'i64:
    let trial = root + bit
    if remaining >= trial:
      remaining = remaining - trial
      root = (root shr 1) + bit
    else:
      root = root shr 1
    bit = bit shr 2
  root
```

Starting `bit` at `1 shl 62` covers every positive signed 64-bit value with no overflow. Cost is `O(log value)` (at most 32 steps).

The two-pointer sweep scores every overlapping pair of protruding semicircles.

```nim
  while northIndex < northCount and southIndex < southCount:
    if northProtrudes and southProtrudes:
      let northRadius = northRadii[northIndex]
      let southRadius = southRadii[southIndex]
      let northCenter = northLeft + northRadius
      let southCenter = southLeft + southRadius
      let radiusSum = northRadius + southRadius
      let centerDiff = northCenter - southCenter
      let candidateSquare = radiusSum * radiusSum - centerDiff * centerDiff
      if candidateSquare > bestSquare:
        bestSquare = candidateSquare
    if northRight < southRight:
      inc northIndex
      northProtrudes = not northProtrudes
      if northIndex < northCount:
        northLeft = northRight
        northRight = northLeft + northRadii[northIndex] * 2'i64
    elif southRight < northRight:
      inc southIndex
      southProtrudes = not southProtrudes
      if southIndex < southCount:
        southLeft = southRight
        southRight = southLeft + southRadii[southIndex] * 2'i64
    else:
      inc northIndex
      inc southIndex
      northProtrudes = not northProtrudes
      southProtrudes = not southProtrudes
      if northIndex < northCount:
        northLeft = northRight
        northRight = northLeft + northRadii[northIndex] * 2'i64
      if southIndex < southCount:
        southLeft = southRight
        southRight = southLeft + southRadii[southIndex] * 2'i64
  bestSquare
```

At least one pointer advances per iteration, so the loop runs at most `northCount + southCount` times. Updating `northLeft` and `northRight` on equality advances both shores together and skips zero-width overlaps.

Exact rounding formats the final answer directly into the shared output buffer.

```nim
proc appendRoundedDistance(
  outputBuffer: var string,
  riverWidth: int64,
  bestSquare: int64
) =
  let scaledTarget = bestSquare * roundingScaleFactor
  let rootFloor = integerSqrt(scaledTarget)
  let adjustedRoot = if rootFloor * rootFloor == scaledTarget: rootFloor - 1'i64 else: rootFloor
  let roundedCents = (riverWidth * doubleCentsMultiplier - adjustedRoot) div 2'i64
  let wholePart = roundedCents div centsMultiplier
  let fracPart = roundedCents mod centsMultiplier
  outputBuffer.add($wholePart)
  outputBuffer.add('.')
  if fracPart < 10'i64:
    outputBuffer.add('0')
  outputBuffer.add($fracPart)
  outputBuffer.add('\n')
```

Padding single-digit `fracPart` with `'0'` preserves two trailing digits on values like `3.00` and `1.05`. Cost is `O(1)` per case, flushed in `256 KiB` blocks.

## Complexity

The table reports time and space for each phase, where `C_n` and `C_s` are the semicircle counts per case.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and parse | `O(input bytes)` | `O(input bytes)` |
| Two-pointer sweep (per case) | `O(C_n + C_s)` | `O(C_n + C_s)` reused |
| Integer square root and format (per case) | `O(1)` | `O(flushBlockBytes)` |
| Total per case | `O(C_n + C_s)` | `O(C_n + C_s)` |

Total work is linear in input size, `O(sum(C_n + C_s))`. Checking all shore pairs takes `O(C_n * C_s)`, and numeric sampling adds precision steps.
