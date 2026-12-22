# MAXRAD — Maximum Radius (SPOJ)

https://www.spoj.com/problems/MAXRAD/

## Problem

You receive `N` integer points on the 2D plane and must place a circle of radius at least `1` at each point. No two circles can overlap or contain each other, though touching at one boundary point is allowed. Find the largest radius any single circle can reach, or print `-1.000000` when no valid layout exists.

Input starts with `T`, the number of test cases. Each case gives `N`, then `N` lines holding two integers `xi` and `yi`. Points can repeat. Print one line per case with the maximum radius or `-1.000000`. Errors under `10^-6` are ignored.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 50` |
| Points per case `N` | `2 <= N <= 1000` |
| Coordinates `xi, yi` | `-10000 <= xi, yi <= 10000` |
| Tolerance | `< 10^-6` |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every pairwise squared distance stays at most `800,000,000`, which fits in signed 64-bit integer math with wide room.

Sample input:

```text
2
2
1 1
3 1
2
1 1
2 1
```

Sample output:

```text
1.000000
-1.000000
```

## Idea

Shrink every other circle to radius `1` and grow the one with the widest open margin, like giving one person a big umbrella while everyone else holds a compact one. Scan all point pairs once using squared integer distances to reject pairs closer than `2` and record each point's nearest neighbor. Take the largest nearest-neighbor distance, call `sqrt` once, and subtract `1`.

Each test case checks `N * (N - 1) / 2` pairs in `O(N^2)` integer work and `O(N)` memory. Searching radii continuously with binary search or building a Voronoi diagram (a plane partition by nearest point) adds complexity without lowering worst-case work for `N <= 1000`.

## Why It Works

1. Two circles centered at `i` and `j` stay disjoint (except at a tangent point) if and only if `r_i + r_j <= dist(i, j)`.
2. Because every radius satisfies `r_i >= 1`, any valid layout requires `dist(i, j) >= 2` for every pair `(i, j)`.
3. Comparing squared integer distances `diffX^2 + diffY^2 < 4` avoids floating-point error during feasibility checks and handles duplicate points (`diffX^2 + diffY^2 = 0`).
4. When every pair satisfies `dist(i, j) >= 2`, picking one point `k` to maximize `r_k` leaves all other circles valid at `r_j = 1`.
5. Under `r_j = 1`, point `k` reaches at most `min_{j != k} dist(k, j) - 1`, which is at least `1` because every distance is at least `2`.
6. Therefore the maximum achievable radius equals `max_k (min_{j != k} dist(k, j)) - 1`, and only one square root is needed per test case.

This table defines each term used in the proof and code.

| Term | Meaning |
| --- | --- |
| `coordX[idx]`, `coordY[idx]` | Integer coordinates of point `idx` |
| `diffX`, `diffY` | Axis gaps between two points |
| `distSq` | Exact integer squared distance `diffX^2 + diffY^2` |
| `minAllowedDistSq` | Constant `4`, the square of minimum allowed distance `2` |
| `nearestDistSq[idx]` | Smallest squared distance from point `idx` to any other point |
| `bestNearestSq` | Maximum value across `nearestDistSq[0 .. pointCount - 1]` |
| `scaledMicros` | Final radius multiplied by `1,000,000` and rounded to an integer |

Working in squared integers defers every floating-point operation until the single output line.

Worked example for five cases:

```text
Sample 1:     points = [(1, 1), (3, 1)]
  nearest_sq = [4, 4]
  best_sq = 4 -> sqrt(4) - 1 = 1.000000

Sample 2:     points = [(1, 1), (2, 1)]
  pair (0, 1) has distSq = 1 < 4
  answer = -1.000000

Three points: points = [(0, 0), (2, 0), (10, 0)]
  nearest_sq = [4, 4, 64]
  best_sq = 64 -> sqrt(64) - 1 = 7.000000

Trap case:    points = [(0, 0), (2, 0), (100, 0), (102, 0)]
  nearest_sq = [4, 4, 4, 4]
  best_sq = 4 -> sqrt(4) - 1 = 1.000000

Max corners:  points = [(-10000, -10000), (10000, 10000)]
  nearest_sq = [800000000, 800000000]
  best_sq = 800000000 -> sqrt(800000000) - 1 = 28283.271247
```

In the trap case, the farthest pair sits at distance `102`, yet every point has a neighbor at distance `2`.

IEEE 754 `float64` holds all integers up to `2^53` exactly, so `800,000,000` converts with zero rounding loss. Its square root stays accurate to roughly `10^-12`, six orders of magnitude tighter than `10^-6`. For any integer `d`, `sqrt(d) * 10^6` is never an exact half-integer because `(2k + 1)^2` is odd while `4 * 10^12` is even.

## Code

Compiler pragmas, constants, and flat global arrays fix memory at startup and keep arithmetic in 64-bit integers.

```nim
{.push checks: off.}
{.passC: "-O3".}

import math

const
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 32
  firstDigitCode = 48
  maxPoints = 1005
  minAllowedDistSq = 4'i64
  largeDistSq = 1_000_000_000_000_000_000'i64
  microScale = 1_000_000'i64
  microScaleFloat = 1_000_000.0
  impossibleLine = "-1.000000\n"

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  coordX: array[maxPoints, int64]
  coordY: array[maxPoints, int64]
  nearestDistSq: array[maxPoints, int64]
```

Both I/O buffers allocate `256 KiB` once and never grow per test case. Point arrays hold `1005` entries, matching `N <= 1000` with small padding.

Bulk input refills `inputBuf` in one call and parses signed 64-bit integers directly from bytes.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var isNegative = false
  if ch == '-':
    isNegative = true
    if not nextByte(ch):
      return false
  elif ch == '+':
    if not nextByte(ch):
      return false
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  if isNegative:
    parsed = -acc
  else:
    parsed = acc
  return true
```

Checking `'-'` and `'+'` handles negative coordinates, while skipping bytes `<= ' '` ignores blank lines, tabs, and `CRLF`. If input ends immediately after a digit with no newline, the loop exits and still returns `parsed`. Total scan cost is `O(input bytes)`.

Buffered output writes fixed six-decimal numbers into `outputBuf` and flushes before the margin fills.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeImpossible() =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  for idx in 0 ..< impossibleLine.len:
    outputBuf[outputPos] = impossibleLine[idx]
    inc outputPos

proc writePlainInt(value: int64) =
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var revDigits: array[20, char]
  var digitCount = 0
  var rem = value
  while rem > 0'i64:
    let quot = rem div 10'i64
    revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeSixDigits(value: int64) =
  var digits: array[6, char]
  var rem = value
  for idx in countdown(5, 0):
    let quot = rem div 10'i64
    digits[idx] = char(firstDigitCode + int(rem - quot * 10'i64))
    rem = quot
  for idx in 0 .. 5:
    outputBuf[outputPos] = digits[idx]
    inc outputPos

proc writeRadius(bestNearestSq: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  let radius = sqrt(float64(bestNearestSq)) - 1.0
  let scaledMicros = int64(radius * microScaleFloat + 0.5)
  let wholePart = scaledMicros div microScale
  let fracPart = scaledMicros - wholePart * microScale
  writePlainInt(wholePart)
  outputBuf[outputPos] = '.'
  inc outputPos
  writeSixDigits(fracPart)
  outputBuf[outputPos] = '\n'
  inc outputPos
```

Integer scaling avoids locale or formatter differences while printing exactly six digits after the decimal point. Each output line takes `O(1)` time.

The solver reads all points of one case, scans every unordered pair once, and emits either `-1.000000` or the best radius.

```nim
proc solveCase() =
  var pointCountRaw = 0'i64
  if not readNextInt64(pointCountRaw):
    return
  let pointCount = int(pointCountRaw)
  for idx in 0 ..< pointCount:
    discard readNextInt64(coordX[idx])
    discard readNextInt64(coordY[idx])
    nearestDistSq[idx] = largeDistSq
  var impossible = false
  for firstIdx in 0 ..< pointCount:
    let baseX = coordX[firstIdx]
    let baseY = coordY[firstIdx]
    var bestFirst = nearestDistSq[firstIdx]
    for secondIdx in firstIdx + 1 ..< pointCount:
      let diffX = baseX - coordX[secondIdx]
      let diffY = baseY - coordY[secondIdx]
      let distSq = diffX * diffX + diffY * diffY
      if distSq < minAllowedDistSq:
        impossible = true
        break
      if distSq < bestFirst:
        bestFirst = distSq
      if distSq < nearestDistSq[secondIdx]:
        nearestDistSq[secondIdx] = distSq
    if impossible:
      break
    nearestDistSq[firstIdx] = bestFirst
  if impossible:
    writeImpossible()
    return
  var bestNearestSq = 0'i64
  for idx in 0 ..< pointCount:
    if nearestDistSq[idx] > bestNearestSq:
      bestNearestSq = nearestDistSq[idx]
  writeRadius(bestNearestSq)
```

Reading all `pointCount` points before checking pairs keeps the input stream aligned when an early pair fails. `firstIdx` and `secondIdx` visit `pointCount * (pointCount - 1) / 2` pairs total, updating both endpoints' nearest distance in one pass. Holding `baseX`, `baseY`, and `bestFirst` in locals avoids repeated array lookups inside the inner loop.

The entry point reads `T`, calls `solveCase` for each case, and flushes the remaining output once.

```nim
proc main() =
  var caseCountRaw = 0'i64
  if not readNextInt64(caseCountRaw):
    return
  let caseCount = int(caseCountRaw)
  for idx in 0 ..< caseCount:
    solveCase()
  flushOutput()

main()
```

Skipping the final `flushOutput()` call drops every line still sitting inside `outputBuf`.

## Complexity

This table summarizes time and space cost per phase and across the whole run.

| Phase | Time | Space |
| --- | --- | --- |
| Input buffering and parsing | `O(sum N)` | `256 KiB` fixed buffer |
| Pairwise distance scan per case | `O(N^2)` | `24 KiB` fixed arrays |
| Maximum selection and `sqrt` | `O(N)` | `O(1)` |
| Buffered output | `O(T)` | `256 KiB` fixed buffer |
| Total across `T` cases | `O(T * N^2)` | `O(N + B)` (`B = 2^18` bytes) |

At `T = 50` and `N = 1000`, the loop runs at most `24,975,000` simple integer pair checks in total.

Checking all `N` neighbors separately for every point (`N * (N - 1)` pairs) or calling `sqrt` inside the inner loop does twice the pair work and millions of square roots instead of fifty.
