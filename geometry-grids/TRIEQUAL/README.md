# TRIEQUAL — Triangle equality (SPOJ)

<https://www.spoj.com/problems/TRIEQUAL/>

## Problem

Count ordered triplets of distinct points `(A, B, C)` among `N` distinct integer points. Keep those where `d(A, B) + d(B, C) = d(A, C)` under Manhattan distance.

The Manhattan distance between `(x1, y1)` and `(x2, y2)` is `|x1 - x2| + |y1 - y2|`.

The table lists input constraints and judge limits.

| Field | Bound |
| --- | --- |
| Test cases `T` | `1 <= T <= 10` |
| Points per case `N` | `N <= 50000` (distinct) |
| Coordinates `xi, yi` | `0 <= xi, yi <= 10^8` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The output fits in a signed 64-bit integer because the maximum count is `N * (N - 1) * (N - 2) / 3`.

Input:

```text
2
3
0 0
1 1
2 2
3
0 0
1 2
2 1
```

Output:

```text
2
0
```

## Idea

Imagine standing at the middle point `B` and looking toward four closed corners: bottom-left, top-right, top-left, and bottom-right.

A triplet `(A, B, C)` achieves Manhattan equality whenever `B` lies inside the closed axis-aligned rectangle spanned by `A` and `C`. A coordinate-compressed sweep line counts all four corner totals for each point. It uses a Fenwick tree (a prefix-sum array) in `O(log N)` time per point.

A naive triple loop tests all `N^3` ordered triplets and times out far below `N = 50000`.

Sorting with radix passes and sweeping left to right drops total time to `O(N log N)` per test case.

## Why It Works

1. The Manhattan distance splits into independent `x` and `y` terms. Equality holds if and only if `|xA - xB| + |xB - xC| = |xA - xC|` and `|yA - yB| + |yB - yC| = |yA - yC|`.

2. Each 1D equality holds if and only if `B` sits between `A` and `C` inclusive. That means either `A` lies in `southWest` and `C` in `northEast`, or `A` in `northWest` and `C` in `southEast`, or swapped.

3. All points are distinct, so `A != B` and `C != B` automatically imply `A != C`. Otherwise `xA = xB = xC` and `yA = yB = yC`, which contradicts distinctness.

4. A pair on the same horizontal line (`yA = yB = yC`) enters both `southWest * northEast` and `northWest * southEast`. Vertical collinear pairs (`xA = xB = xC`) overlap the same way. Subtracting `leftEqual * rightEqual` and `downEqual * upEqual` removes both overlaps.

5. Grouping equal `x` values lets one Fenwick query (`lessLeft`, where `x < xB` and `y < yB`) run per point. Combining it with `prefY` and `seenY` yields all four corners.

The table defines every count for a fixed middle point `B` (excluding `B` itself).

| Term | Meaning |
| --- | --- |
| `lessLeft` | Points with `x < xB` and `y < yB` |
| `leftEqual` | Points with `x < xB` and `y = yB` |
| `rightEqual` | Points with `x > xB` and `y = yB` |
| `downEqual` | Points with `x = xB` and `y < yB` |
| `upEqual` | Points with `x = xB` and `y > yB` |
| `southWest` | Points with `x <= xB` and `y <= yB` |
| `northEast` | Points with `x >= xB` and `y >= yB` |
| `northWest` | Points with `x <= xB` and `y >= yB` |
| `southEast` | Points with `x >= xB` and `y <= yB` |

Each valid pair `{A, C}` adds `1` to `southWest * northEast + northWest * southEast - leftEqual * rightEqual - downEqual * upEqual`. Multiplying by `2` counts both `(A, B, C)` and `(C, B, A)`.

The table traces the formula on the five points `(0,0), (0,2), (1,0), (1,1), (2,0)`.

| `B` | `southWest` | `northEast` | `northWest` | `southEast` | `leftEqual` | `rightEqual` | `downEqual` | `upEqual` | Ordered count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `(0, 0)` | `0` | `4` | `1` | `2` | `0` | `2` | `0` | `1` | `4` |
| `(0, 2)` | `1` | `0` | `0` | `4` | `0` | `0` | `1` | `0` | `0` |
| `(1, 0)` | `1` | `2` | `3` | `1` | `1` | `1` | `0` | `1` | `8` |
| `(1, 1)` | `2` | `0` | `1` | `2` | `0` | `0` | `1` | `0` | `4` |
| `(2, 0)` | `2` | `0` | `4` | `0` | `2` | `0` | `0` | `0` | `0` |

The five middle-point counts sum to `16`, matching direct distance checks over all `60` ordered triplets.

## Code

Coordinate compression packs each `y` value with its original index, sorts with radix passes, and builds `totalY` and `prefY` in `O(N)` work.

```nim
  radixSort(yPairs, numPoints, CoordShift, 3)

  var distinctY = 0
  var prevY = -1'i64
  for i in 0 ..< numPoints:
    let rawY = yPairs[i] shr CoordShift
    let pointIdx = int(yPairs[i] and IndexMask)
    if i == 0 or rawY != prevY:
      inc distinctY
      prevY = rawY
      totalY[distinctY] = 0
    inc totalY[distinctY]
    packedPts[pointIdx] = (int64(coordX[pointIdx]) shl CoordShift) or int64(distinctY)

  prefY[0] = 0
  for i in 1 .. distinctY:
    prefY[i] = prefY[i - 1] + totalY[i]
    seenY[i] = 0
    fenwick[i] = 0
```

Sorting `packedPts` by `(x, rankY)` lets one sweep process each vertical column together and derive all four closed corner counts from one Fenwick query.

```nim
  while groupStart < numPoints:
    let currentX = packedPts[groupStart] shr CoordShift
    var groupEnd = groupStart + 1
    while groupEnd < numPoints and (packedPts[groupEnd] shr CoordShift) == currentX:
      inc groupEnd
    let groupSize = int64(groupEnd - groupStart)
    for i in groupStart ..< groupEnd:
      let rankY = int(packedPts[i] and IndexMask)
      let lessLeft = int64(fenwickQuery(rankY - 1))
      let leftEqual = int64(seenY[rankY])
      let lessOrEqualLeft = lessLeft + leftEqual
      let greaterOrEqualLeft = totalLeft - lessLeft
      let rightEqual = int64(totalY[rankY]) - 1 - leftEqual
      let downEqual = int64(i - groupStart)
      let upEqual = groupSize - 1 - downEqual
      let southWest = lessOrEqualLeft + downEqual
      let northWest = greaterOrEqualLeft + upEqual
      let southEast = int64(prefY[rankY]) - 1 - lessOrEqualLeft
      let northEast = totalPoints64 - 1 - int64(prefY[rankY - 1]) - greaterOrEqualLeft
      answer += southWest * northEast + northWest * southEast - leftEqual * rightEqual - downEqual * upEqual
    for i in groupStart ..< groupEnd:
      let rankY = int(packedPts[i] and IndexMask)
      fenwickAdd(rankY, distinctY)
      inc seenY[rankY]
      inc totalLeft
    groupStart = groupEnd
```

All corner counts and products use `int64` so values up to `50000^2` and final sums up to `1.25 * 10^14` never overflow.

Buffered chunk reads and writes process input and output through fixed `256 KiB` arrays to keep I/O overhead negligible.

```nim
proc nextChar(): int {.inline.} =
  if inputPos >= inputLen:
    inputLen = stdin.readBuffer(addr inputBuf[0], InputChunk)
    inputPos = 0
    if inputLen == 0:
      return -1
  result = ord(inputBuf[inputPos])
  inc inputPos
```

The `fenwickAdd` and `fenwickQuery` procedures operate on `1..distinctY`, returning `0` when `rankY - 1` equals `0`.

## Complexity

Let `N` be the number of points in a test case and `T` be the number of test cases.

The table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read points and pack keys | `O(N)` | `O(N)` |
| Radix sort `yPairs` (3 passes of 11 bits) | `O(N)` | `O(N + 2^11)` |
| Compress `y` and build `prefY` | `O(N)` | `O(N)` |
| Radix sort `packedPts` (4 passes of 11 bits) | `O(N)` | `O(N + 2^11)` |
| Sweep with Fenwick tree | `O(N log N)` | `O(N)` |
| Total across `T` cases | `O(T * N log N)` | `O(N + 2^11)` |

A naive `O(T * N^3)` loop runs up to `1.25 * 10^15` steps. The Fenwick sweep runs at most `8 * 10^6` updates and queries.
