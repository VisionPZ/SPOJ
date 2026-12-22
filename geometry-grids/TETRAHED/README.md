# TETRAHED — Point in tetrahedron (SPOJ)

Problem URL: https://www.spoj.com/problems/TETRAHED/

## Problem

You receive five 3D integer points in arbitrary order. Four points form a tetrahedron (a four-cornered pyramid), and one point sits inside it.

Print the 1-based index (`1` to `5`) of that interior point for each test case.

### Input

- Line 1 holds the integer test case count `T` (`T < 1000`).
- Each test case has five lines with three space-separated integers `x`, `y`, and `z` (`0 <= x, y, z < 100`).

### Output

Print one line per test case containing the 1-based index of the point inside the other four.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `T < 1000` |
| Coordinates `x, y, z` | Integers `0 <= x, y, z < 100` |
| Time limit | `1944 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

Every valid case contains one unique interior point and four vertices of a non-degenerate tetrahedron.

### Sample

Input:

```text
1
5 72 66
92 23 68
60 60 49
74 78 33
67 76 27
```

Output:

```text
3
```

## Idea

Think of five weights balancing on a tray in space: the center point must pull against all four corners together. For any five 3D points, the alternating signed volumes of the five 4-point groups satisfy one exact balance equation.

The program uses the 5-cofactor sign rule (exact integer determinants) to find the lone unbalanced sign. Each test case evaluates five 3×3 determinants in constant time with zero floating-point math.

A naive solver computes four sub-volumes per candidate point (twenty determinants) or solves a linear system with fractions. Checking five signed volumes cuts the work by four and avoids every rounding error.

Exact integer signs solve every case in `O(1)` time without division or tolerance tuning.

## Why It Works

1. Place the five points as columns of a `4 x 5` matrix with a top row of ones.
2. Repeat any row on top to form a `5 x 5` matrix with determinant `0`.
3. Expanding along that repeated row defines `cofactor[k] = (-1)^k * signedVolume(others)`.
4. Those five integers satisfy `sum(cofactor[k]) = 0` and `sum(cofactor[k] * point[k]) = (0, 0, 0)`.
5. Suppose `cofactor[m]` is nonzero and every other nonzero cofactor has the opposite sign.
6. Moving `cofactor[m] * point[m]` to the other side writes `point[m]` as a non-negative weighted average of the other four points.
7. Therefore `point[m]` lies inside the closed tetrahedron formed by the remaining four vertices.
8. If `point[m]` lies strictly inside a face or edge, one or two outer cofactors equal `0`, and `point[m]` still holds the lone opposite sign.
9. With coordinates in `0..99`, edge differences lie in `-99..99`, so `|signedVolume| <= 5821794`, which fits easily in `int64`.

This table defines the key terms used in the proof and program.

| Term | Meaning |
| --- | --- |
| `signedVolume` | Six times the oriented volume of four 3D points, computed as a 3×3 determinant |
| `omittedQuadruples` | The five ascending 4-index lists obtained by dropping one point |
| `cofactor` | `signedVolume` with alternating sign `+1, -1, +1, -1, +1` |
| `positiveCount`, `negativeCount` | Counts of strictly positive and strictly negative cofactors |
| `positiveIndex`, `negativeIndex` | Last 1-based index seen with a positive or negative cofactor |

Every term maps directly to one variable or constant in the source file.

### Worked Example

Consider the sample input with points `P1=(5,72,66)`, `P2=(92,23,68)`, `P3=(60,60,49)`, `P4=(74,78,33)`, and `P5=(67,76,27)`.

This table shows the five omitted quadruples, raw signed volumes, and alternating cofactors.

| Dropped point | Quadruple (0-based) | `rawVolume` | Sign | `cofactor` |
| --- | --- | --- | --- | --- |
| `1` | `(1, 2, 3, 4)` | `9870` | `+` | `9870` |
| `2` | `(0, 2, 3, 4)` | `-11718` | `-` | `11718` |
| `3` | `(0, 1, 3, 4)` | `-40671` | `+` | `-40671` |
| `4` | `(0, 1, 2, 4)` | `-4899` | `-` | `4899` |
| `5` | `(0, 1, 2, 3)` | `14184` | `+` | `14184` |

The five cofactors sum to `9870 + 11718 - 40671 + 4899 + 14184 = 0`.

Four cofactors are positive and only one cofactor (`-40671`) is negative. Thus `negativeCount = 1`, `positiveCount = 4`, and the program prints `3`.

## Code

Compiler pragmas and constants disable runtime checks, enable C `-O3`, and fix the five omitted index tuples.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  pointCount = 5
  firstDigitCode = 48
  lastDigitCode = 57
  omittedQuadruples: array[pointCount, array[4, int]] = [
    [1, 2, 3, 4],
    [0, 2, 3, 4],
    [0, 1, 3, 4],
    [0, 1, 2, 4],
    [0, 1, 2, 3]
  ]
```

- `omittedQuadruples` keeps each 4-point tuple in ascending order, so the alternating sign rule stays exact.
- `firstDigitCode` and `lastDigitCode` avoid magic ASCII numbers inside the scanner and output digit writer.
- Cost: `O(1)` compile-time setup.

Bulk input reading loads stdin in `256 KiB` chunks into one flat string buffer.

```nim
proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData
```

- The loop ends as soon as `readBuffer` returns `0` or less, so inputs without a trailing newline work.
- One contiguous string avoids line-by-line allocation and handles blank separator lines naturally.
- Cost: `O(B)` time and `O(B)` space for `B` input bytes.

The hand scanner reads non-negative integers directly from `inputData` using `scanPos`.

```nim
proc nextInt(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + int64(ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value
```

- Skipping non-digits accepts spaces, tabs, blank lines, and CRLF endings without branching per separator.
- Only non-negative integers are legal under `0 <= x, y, z < 100`, so no minus branch is needed.
- Cost: `O(1)` amortized per digit and zero heap allocations.

The determinant helper computes six times the signed volume of four points in exact `int64` arithmetic.

```nim
proc signedVolume(
  originX, originY, originZ,
  firstX, firstY, firstZ,
  secondX, secondY, secondZ,
  thirdX, thirdY, thirdZ: int64
): int64 =
  let edgeOneX = firstX - originX
  let edgeOneY = firstY - originY
  let edgeOneZ = firstZ - originZ
  let edgeTwoX = secondX - originX
  let edgeTwoY = secondY - originY
  let edgeTwoZ = secondZ - originZ
  let edgeThreeX = thirdX - originX
  let edgeThreeY = thirdY - originY
  let edgeThreeZ = thirdZ - originZ
  result =
    edgeOneX * (edgeTwoY * edgeThreeZ - edgeTwoZ * edgeThreeY) -
    edgeOneY * (edgeTwoX * edgeThreeZ - edgeTwoZ * edgeThreeX) +
    edgeOneZ * (edgeTwoX * edgeThreeY - edgeTwoY * edgeThreeX)
```

- Shifting all points by `origin` reduces the 4×4 affine determinant to one exact 3×3 determinant.
- Using `int64` avoids overflow across coordinates far larger than the stated `0..99` range.
- Cost: `O(1)` (nine subtractions, nine multiplications, five additions or subtractions).

The classifier loops over the five omitted quadruples and finds the lone opposite-sign cofactor.

```nim
proc findInteriorPoint(
  coordX, coordY, coordZ: array[pointCount, int64]
): int =
  var positiveCount = 0
  var negativeCount = 0
  var positiveIndex = 0
  var negativeIndex = 0
  for skipIdx in 0 ..< pointCount:
    let firstIdx = omittedQuadruples[skipIdx][0]
    let secondIdx = omittedQuadruples[skipIdx][1]
    let thirdIdx = omittedQuadruples[skipIdx][2]
    let fourthIdx = omittedQuadruples[skipIdx][3]
    let rawVolume = signedVolume(
      coordX[firstIdx], coordY[firstIdx], coordZ[firstIdx],
      coordX[secondIdx], coordY[secondIdx], coordZ[secondIdx],
      coordX[thirdIdx], coordY[thirdIdx], coordZ[thirdIdx],
      coordX[fourthIdx], coordY[fourthIdx], coordZ[fourthIdx]
    )
    let cofactor = if (skipIdx and 1) == 0: rawVolume else: -rawVolume
    if cofactor > 0:
      inc positiveCount
      positiveIndex = skipIdx + 1
    elif cofactor < 0:
      inc negativeCount
      negativeIndex = skipIdx + 1
  if positiveCount == 1 and negativeCount >= 2:
    return positiveIndex
  if negativeCount == 1 and positiveCount >= 2:
    return negativeIndex
  result = 0
```

- Requiring at least two opposite-sign cofactors handles strict interior, face interior, and edge interior cases without multiplying cofactors.
- `positiveIndex` and `negativeIndex` already store 1-based positions, so no final offset is needed.
- Cost: `O(1)` per test case (five `signedVolume` calls).

The driver reads every case into fixed 5-element arrays and writes answers through a block-buffered string.

```nim
proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = int(nextInt(inputData, scanPos))
  var outputBuffer = newStringOfCap(caseCount * 2 + 16)
  var coordX: array[pointCount, int64]
  var coordY: array[pointCount, int64]
  var coordZ: array[pointCount, int64]
  for caseIdx in 0 ..< caseCount:
    for pointIdx in 0 ..< pointCount:
      coordX[pointIdx] = nextInt(inputData, scanPos)
      coordY[pointIdx] = nextInt(inputData, scanPos)
      coordZ[pointIdx] = nextInt(inputData, scanPos)
    let answerIndex = findInteriorPoint(coordX, coordY, coordZ)
    outputBuffer.add(chr(firstDigitCode + answerIndex))
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

solve()
```

- Pre-sizing `outputBuffer` and flushing at `256 KiB` avoids per-line syscalls and keeps output memory bounded.
- Reusing stack-allocated `coordX`, `coordY`, and `coordZ` prevents any state leak or heap allocation across cases.
- Cost: `O(T)` time and `O(T)` buffer space (capped at `flushBlockBytes`).

## Complexity

Let `T` be the number of test cases and `B` be the total input byte length (`B <= 44959` for `T = 999`).

This table summarizes time and space cost by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input read | `O(B)` | `O(B)` |
| Parsing `15 * T` integers | `O(B)` | `O(1)` |
| Five cofactors per case | `O(T)` | `O(1)` |
| Buffered output write | `O(T)` | `O(min(T, 256 KiB))` |
| Total | `O(B + T)` | `O(B)` |

For `T = 999`, the algorithm runs `4995` small integer determinants and stays well inside `1944 ms`.

The naive 20-determinant method does four times the geometry work in `O(T)` time. Exact rational Gaussian elimination adds fraction overhead on every case.

This solution keeps constant work per case, exact integer math, and single-pass bulk I/O.
