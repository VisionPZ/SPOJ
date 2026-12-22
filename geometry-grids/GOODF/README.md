# GOODF — Good Aim (SPOJ)

Problem URL: https://www.spoj.com/problems/GOODF/

## Problem

One team sits at desk `(X, Y)` on a `1..10^6` integer grid among `N` opposing teams, each with `m_i` members at `(x_i, y_i)`. For each query team `t_i`, find the total members on the closed line segment from `(X, Y)` to `(x_{t_i}, y_{t_i})`.

The first line holds `N`, `Q`, `X`, and `Y`. The next `N` lines each hold `x_i`, `y_i`, and `m_i`. The last `Q` lines each hold a team index `t_i`. Print `Q` lines with one integer per line.

This table lists the input bounds and judge limits.

| Item | Constraint or limit |
| --- | --- |
| Teams `N` | `1 <= N <= 10^6` |
| Queries `Q` | `1 <= Q <= 10^6` |
| Origin `(X, Y)` | `1 <= X, Y <= 10^6` |
| Team desk `(x_i, y_i)` | `1 <= x_i, y_i <= 10^6`, all desks distinct |
| Team size `m_i` | `1 <= m_i <= 10^6` |
| Query index `t_i` | `1 <= t_i <= N` |
| Time limit | `3 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

All queries are independent, so earlier queries never remove any team from the room.

Sample input:

```text
6 6 3 2
5 6 3
2 1 5
4 4 2
4 3 1
5 4 2
7 6 1
6
5
4
3
2
1
```

Sample output:

```text
4
3
1
2
5
5
```

## Idea

Sort teams into lanes from `(X, Y)` like sorting envelopes by street and house number. Divide each offset `(dx, dy)` by `gcd(|dx|, |dy|)` to get its exact direction and step distance.

Pack `(direction, distance)` into one 62-bit integer and sort with 8-bit least-significant-digit radix sort (a non-comparison byte sort). Walk the sorted list to compute running prefix sums per ray, then answer each query with one array lookup. Checking every team pair per query takes `O(Q * N)` time, which misses the limit by orders of magnitude.

## Why It Works

1. Shift each team relative to `(X, Y)` so `dx = x_i - X` and `dy = y_i - Y`.
2. Both `dx` and `dy` lie in `[-999999, 999999]`, and `(dx, dy)` is never `(0, 0)`.
3. Let `g = gcd(|dx|, |dy|)`. Then `ux = dx / g` and `uy = dy / g` form a unique reduced direction vector.
4. Two teams share a ray from `(X, Y)` if and only if their `(ux, uy)` pairs match, including signs.
5. Opposite rays such as `(1, 1)` and `(-1, -1)` keep distinct vectors, so they never merge.
6. Along any single ray `(ux, uy)`, every team sits at `(X + g * ux, Y + g * uy)`. Therefore `g` strictly orders teams by distance from `(X, Y)`.
7. Adding `1000000` maps `ux` and `uy` into `[1, 1999999]`, which each fit in 21 bits.
8. Packing `((ux + 1000000) << 41) | ((uy + 1000000) << 20) | g` uses 62 bits and stays non-negative in signed 64-bit integers.
9. Sorting these keys groups equal rays together in ascending distance order without floating-point angles.
10. One ray can hold up to `999999` teams with `10^6` members each, so prefix sums reach nearly `10^12` and require 64-bit integers.

This table defines every term in the key formula.

| Term | Range | Meaning |
| --- | --- | --- |
| `deltaX`, `deltaY` | `[-999999, 999999]` | Offset from `(X, Y)` to team `i` |
| `stepGcd` | `[1, 999999]` | Greatest common divisor of `|deltaX|` and `|deltaY|` |
| `shiftedUnitX`, `shiftedUnitY` | `[1, 1999999]` | Reduced ray direction shifted to non-negative 21-bit integers |
| `teamKeys[i]` | `[0, 2^62 - 1]` | Packed `(shiftedUnitX, shiftedUnitY, stepGcd)` sort key |
| `currentDir` | `[0, 2^42 - 1]` | High 42 bits identifying the ray after sorting |

The packed layout preserves exact ray equality and exact distance order with zero rounding error.

This table traces the sample input with origin `(3, 2)`.

| Team | `(x, y)` | `(dx, dy)` | `g` | `(ux, uy)` | `m_i` | Ray sum |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | `(2, 1)` | `(-1, -1)` | `1` | `(-1, -1)` | `5` | `5` |
| 4 | `(4, 3)` | `(1, 1)` | `1` | `(1, 1)` | `1` | `1` |
| 5 | `(5, 4)` | `(2, 2)` | `2` | `(1, 1)` | `2` | `3` |
| 6 | `(7, 6)` | `(4, 4)` | `4` | `(1, 1)` | `1` | `4` |
| 3 | `(4, 4)` | `(1, 2)` | `1` | `(1, 2)` | `2` | `2` |
| 1 | `(5, 6)` | `(2, 4)` | `2` | `(1, 2)` | `3` | `5` |

Reading queries `6, 5, 4, 3, 2, 1` from the last column prints `4, 3, 1, 2, 5, 5`.

## Code

This helper computes the greatest common divisor with an iterative Euclidean loop.

```nim
proc computeGcd(firstVal, secondVal: int32): int32 {.inline.} =
  var leftVal = firstVal
  var rightVal = secondVal
  while rightVal != 0:
    let remainder = leftVal mod rightVal
    leftVal = rightVal
    rightVal = remainder
  result = leftVal
```

It handles zero on either axis for horizontal and vertical rays and runs in `O(log min(|dx|, |dy|))` time.

This function sorts all packed keys and original team indices using 8-bit radix sort.

```nim
proc sortTeamsByRay(teamCount: int; teamKeys: var seq[int64]; teamOrder: var seq[int32]) =
  var scratchKeys = newSeq[int64](teamCount)
  var scratchOrder = newSeq[int32](teamCount)
  var bucketCounts: array[PassCount, array[RadixBuckets, int32]]
  for i in 0 ..< teamCount:
    let keyVal = teamKeys[i]
    for passIdx in 0 ..< PassCount:
      let bucketIndex = int((keyVal shr (passIdx * RadixBits)) and RadixMask)
      inc bucketCounts[passIdx][bucketIndex]
  let firstKey = teamKeys[0]
  var inMain = true
  for passIdx in 0 ..< PassCount:
    let shiftAmount = passIdx * RadixBits
    let firstBucket = int((firstKey shr shiftAmount) and RadixMask)
    if bucketCounts[passIdx][firstBucket] == int32(teamCount):
      continue
    var runningOffset = 0'i32
    for bucketIndex in 0 ..< RadixBuckets:
      let freq = bucketCounts[passIdx][bucketIndex]
      bucketCounts[passIdx][bucketIndex] = runningOffset
      runningOffset += freq
    if inMain:
      for i in 0 ..< teamCount:
        let keyVal = teamKeys[i]
        let bucketIndex = int((keyVal shr shiftAmount) and RadixMask)
        let destination = int(bucketCounts[passIdx][bucketIndex])
        bucketCounts[passIdx][bucketIndex] = int32(destination + 1)
        scratchKeys[destination] = keyVal
        scratchOrder[destination] = teamOrder[i]
    else:
      for i in 0 ..< teamCount:
        let keyVal = scratchKeys[i]
        let bucketIndex = int((keyVal shr shiftAmount) and RadixMask)
        let destination = int(bucketCounts[passIdx][bucketIndex])
        bucketCounts[passIdx][bucketIndex] = int32(destination + 1)
        teamKeys[destination] = keyVal
        teamOrder[destination] = scratchOrder[i]
    inMain = not inMain
  if not inMain:
    swap(teamKeys, scratchKeys)
    swap(teamOrder, scratchOrder)
```

It counts all 8 byte histograms in one pass, skips constant bytes, and swaps ping-pong arrays without recursion or hash collisions.

The driver reads teams with a bulk buffer scanner, builds packed keys, accumulates prefix sums per ray, and writes answers through a `256 KiB` buffer.

```nim
proc main() =
  let teamCount = int(nextInt32())
  let queryCount = int(nextInt32())
  let originX = nextInt32()
  let originY = nextInt32()
  var teamKeys = newSeq[int64](teamCount)
  var teamOrder = newSeq[int32](teamCount)
  var teamMembers = newSeq[int32](teamCount)
  for i in 0 ..< teamCount:
    let deltaX = nextInt32() - originX
    let deltaY = nextInt32() - originY
    teamMembers[i] = nextInt32()
    let absDeltaX = if deltaX < 0: -deltaX else: deltaX
    let absDeltaY = if deltaY < 0: -deltaY else: deltaY
    let stepGcd = computeGcd(absDeltaX, absDeltaY)
    let shiftedUnitX = int64(deltaX div stepGcd) + CoordBias
    let shiftedUnitY = int64(deltaY div stepGcd) + CoordBias
    teamKeys[i] = (shiftedUnitX shl 41) or (shiftedUnitY shl 20) or int64(stepGcd)
    teamOrder[i] = int32(i)
  if teamCount > 1:
    sortTeamsByRay(teamCount, teamKeys, teamOrder)
  var teamAnswers = newSeq[int64](teamCount)
  var previousDir = -1'i64
  var runningTotal = 0'i64
  for i in 0 ..< teamCount:
    let currentDir = teamKeys[i] shr 20
    if currentDir != previousDir:
      previousDir = currentDir
      runningTotal = 0'i64
    let teamIndex = int(teamOrder[i])
    runningTotal += int64(teamMembers[teamIndex])
    teamAnswers[teamIndex] = runningTotal
  for i in 0 ..< queryCount:
    let targetIndex = int(nextInt32()) - 1
    writeInt64Line(teamAnswers[targetIndex])
  flushOutput()
```

Shifting `teamKeys[i]` right by 20 bits isolates the ray ID, and `teamAnswers` stores 64-bit sums indexed by the original team number.

## Complexity

Let `C = 10^6` be the coordinate bound and `B = 8` be the byte pass count.

| Phase | Time | Space |
| --- | --- | --- |
| Read teams and reduce directions | `O(N log C)` | `O(N)` |
| 8-pass radix sort | `O(B * N)` | `O(N)` |
| Prefix sum sweep | `O(N)` | `O(N)` |
| Answer queries and flush output | `O(Q)` | `O(1)` buffer |
| Total | `O(N (log C + B) + Q)` | `O(N)` |

Peak memory stays under `40 MB`, and a naive pairwise collinearity scan per query takes `O(Q * N)` time. Total work scales linearly with `N` and `Q`.
