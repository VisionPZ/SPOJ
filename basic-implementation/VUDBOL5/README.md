# VUDBOL5 — Ninja (SPOJ)

https://www.spoj.com/problems/VUDBOL5/

## Problem

Each query gives a cube side length `N` and four target volumes `A`, `B`, `C`, and `D`. Decide whether one vertical cut and one horizontal cut split the `N x N x N` cube into four whole-unit blocks with those exact volumes.

Input contains multiple lines, each holding five integers `N`, `A`, `B`, `C`, and `D`. A line containing five zeros ends the input and produces no output.

Output `Possible` if the two cuts match the four volumes, or `Impossible` otherwise, one word per line.

The table lists the problem bounds and judge limits.

| Parameter | Limit |
| --- | --- |
| Cube side `N` | `2 <= N <= 1000000` |
| Piece sizes `A, B, C, D` | `1 <= A, B, C, D <= 2^63` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The piece sizes can reach `2^63`, which exceeds signed 64-bit integer range.

Sample input:

```text
2 5 1 1 1
2 2 2 2 2
3 12 3 6 6
0 0 0 0 0
```

Sample output:

```text
Impossible
Possible
Possible
```

## Idea

Think of slicing a square layer cake with one vertical knife stroke and one horizontal knife stroke, then stacking `N` identical layers together. Sorting the four volumes exposes the smallest corner block, so two sums divided by `N^2` recover both cut positions in constant time.

A naive search tests every pair of cuts `(x, y)` in `O(N^2)` work per query, which reaches `10^12` pairs when `N = 1000000`. The closed-form check runs in `O(1)` time and `O(1)` extra space per query with no overflow.

## Why It Works

1. By symmetry, swap each cut `x` or `y` with `N - x` or `N - y` so `1 <= x <= N - x` and `1 <= y <= N - y`.
2. The four block volumes are `N * x * y`, `N * x * (N - y)`, `N * (N - x) * y`, and `N * (N - x) * (N - y)`.
3. After sorting into `pieceZero <= pieceOne <= pieceTwo <= pieceThree`, `pieceZero` is always `N * x * y` and `pieceThree` is always `N * (N - x) * (N - y)`.
4. The middle pair `{pieceOne, pieceTwo}` holds `N * x * (N - y)` and `N * (N - x) * y` in either order.
5. Adding `pieceZero + pieceOne` factors out `N * x * (y + N - y) = N^2 * x`, and `pieceZero + pieceTwo` gives `N^2 * y` (or swapped).
6. Subtracting each raw piece from `remainingVolume = N^3` checks the sum with zero risk of addition overflow even when values equal `2^63`.
7. Once `firstSum = N^2 * cutOne`, `secondSum = N^2 * cutTwo`, `1 <= cutOne, cutTwo < N`, and `N * cutOne * cutTwo == pieceZero` hold, all four sorted volumes match automatically.
8. During input parsing, `readNextClampedInt` clamps any value above `10^18` to `overflowSentinel`, keeping every arithmetic step inside signed 64-bit range.

The table maps each formula term to its geometric role.

| Term | Meaning |
| --- | --- |
| `squareSide = cubeSide * cubeSide` | Face area `N^2` before cutting, at most `10^12` |
| `cubeVolume = squareSide * cubeSide` | Total cube volume `N^3` (computed as `squareSide * cubeSide`), at most `10^18` |
| `firstSum = pieceZero + pieceOne` | Combined volume of the first strip, equal to `N^2 * cutOne` |
| `secondSum = pieceZero + pieceTwo` | Combined volume of the perpendicular strip, equal to `N^2 * cutTwo` |
| `cubeSide * cutOne * cutTwo` | Corner block volume, which must equal `pieceZero` |

Every valid pair passes all checks, and every non-cut or perturbed tuple fails at least one check.

The table traces the three sample queries and one trap case where both sums divide `N^2`.

| `N` | Sorted pieces | `N^2` | `firstSum` | `secondSum` | `cutOne, cutTwo` | `N * cutOne * cutTwo` | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `2` | `1, 1, 1, 5` | `4` | `2` (rem `2`) | `2` (rem `2`) | `0, 0` | `0` | `Impossible` |
| `2` | `2, 2, 2, 2` | `4` | `4` (rem `0`) | `4` (rem `0`) | `1, 1` | `2` | `Possible` |
| `3` | `3, 6, 6, 12` | `9` | `9` (rem `0`) | `9` (rem `0`) | `1, 1` | `3` | `Possible` |
| `10` | `170, 230, 230, 370` | `100` | `400` (rem `0`) | `400` (rem `0`) | `4, 4` | `160 != 170` | `Impossible` |

The final product check rejects `10 170 230 230 370` even though all four pieces divide `10`, sum to `1000`, and yield integer pair sums.

## Code

Bulk input reads stdin in `1 MiB` chunks into one flat string to cut syscall overhead.

```nim
proc readAllInput(): string =
  result = ""
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = result.len
    result.setLen(prevLength + bytesRead)
    copyMem(addr result[prevLength], addr chunk[0], bytesRead)
```

The loop runs until EOF and copies each raw byte block directly into `result` in linear total time.

The digit scanner parses each integer while clamping values above `10^18` to `overflowSentinel`.

```nim
proc readNextClampedInt(inputData: string, scanPos: var int, hasToken: var bool): int64 =
  let totalBytes = inputData.len
  while scanPos < totalBytes:
    let charCode = ord(inputData[scanPos])
    if charCode >= firstDigitCode and charCode <= lastDigitCode:
      break
    inc scanPos
  if scanPos >= totalBytes:
    hasToken = false
    return 0'i64
  hasToken = true
  var parsedValue = 0'i64
  while scanPos < totalBytes:
    let digitValue = ord(inputData[scanPos]) - firstDigitCode
    if digitValue < 0 or digitValue > 9:
      break
    if parsedValue < overflowSentinel:
      if parsedValue < beforeLastDigitLimit or (parsedValue == beforeLastDigitLimit and digitValue == 0):
        parsedValue = parsedValue * 10'i64 + int64(digitValue)
      else:
        parsedValue = overflowSentinel
    inc scanPos
  return parsedValue
```

Checking `beforeLastDigitLimit` avoids overflow on `2^63` and longer leading-zero tokens in `O(token length)` time.

`canCutCube` validates the volume sum by subtraction, sorts the four pieces, and verifies both cuts and the corner volume.

```nim
proc canCutCube(cubeSide, rawZero, rawOne, rawTwo, rawThree: int64): bool =
  if cubeSide < 2'i64 or cubeSide > maxCubeSide:
    return false
  let squareSide = cubeSide * cubeSide
  let cubeVolume = squareSide * cubeSide
  var remainingVolume = cubeVolume
  if rawZero < 1'i64 or rawZero > remainingVolume:
    return false
  remainingVolume = remainingVolume - rawZero
  if rawOne < 1'i64 or rawOne > remainingVolume:
    return false
  remainingVolume = remainingVolume - rawOne
  if rawTwo < 1'i64 or rawTwo > remainingVolume:
    return false
  remainingVolume = remainingVolume - rawTwo
  if rawThree != remainingVolume:
    return false
  var pieceZero = rawZero
  var pieceOne = rawOne
  var pieceTwo = rawTwo
  var pieceThree = rawThree
  if pieceZero > pieceOne:
    swap(pieceZero, pieceOne)
  if pieceTwo > pieceThree:
    swap(pieceTwo, pieceThree)
  if pieceZero > pieceTwo:
    swap(pieceZero, pieceTwo)
  if pieceOne > pieceThree:
    swap(pieceOne, pieceThree)
  if pieceOne > pieceTwo:
    swap(pieceOne, pieceTwo)
  let firstSum = pieceZero + pieceOne
  if (firstSum mod squareSide) != 0'i64:
    return false
  let secondSum = pieceZero + pieceTwo
  if (secondSum mod squareSide) != 0'i64:
    return false
  let cutOne = firstSum div squareSide
  let cutTwo = secondSum div squareSide
  if cutOne < 1'i64 or cutOne >= cubeSide or cutTwo < 1'i64 or cutTwo >= cubeSide:
    return false
  return cubeSide * cutOne * cutTwo == pieceZero
```

Five compare-and-swap lines sort the four pieces with no allocation, and every product stays at most `10^18`.

The main loop checks the five-zero terminator and flushes answers in `256 KiB` blocks.

```nim
    if cubeSide == 0'i64 and rawZero == 0'i64 and rawOne == 0'i64 and rawTwo == 0'i64 and rawThree == 0'i64:
      break
    if canCutCube(cubeSide, rawZero, rawOne, rawTwo, rawThree):
      outputBuffer.add(possibleLine)
    else:
      outputBuffer.add(impossibleLine)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Reusing `outputBuffer` with `setLen(0)` bounds output memory to `256 KiB` and avoids per-line write syscalls.

## Complexity

Let `Q` be the number of queries and `B` be the total input byte count. The table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input read | `O(B)` | `O(B)` |
| Digit scanning | `O(B)` | `O(1)` |
| Per-query check | `O(1)` | `O(1)` |
| Buffered output write | `O(Q)` | `O(1)` (`256 KiB` cap) |
| Total | `O(B + Q)` | `O(B)` |

A brute-force pair search over all cuts takes `O(N^2)` per query instead of `O(1)`, making large cubes impossible within the time limit.
