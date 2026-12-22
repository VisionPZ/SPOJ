# TANKS — Tanks (SPOJ)

https://www.spoj.com/problems/TANKS/

## Problem

Each tank moves along a 2D line at a constant integer velocity from its starting point at time zero.
Choose one integer time at or after zero and one straight line across the plane.
Find the largest number of tanks lying on that line at that instant.

Input holds at most 10 test cases and ends with a single `0`.
Each case starts with `N`, followed by `N` lines of four nonzero integers `Xi Yi VXi VYi`.
Output one integer per test case on its own line.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases | At most 10 |
| Tanks `N` per case | 1 to 100 |
| Coordinates `Xi, Yi` | Nonzero, `\|Xi\|, \|Yi\| <= 10^8` |
| Velocities `VXi, VYi` | Nonzero, `\|VXi\|, \|VYi\| <= 100` |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Tanks can share a position at any moment without blocking each other.

Sample input:

```
4
10 10 -1 -1
3 1 4 6
2 8 5 -1
1 3 1 4
0
```

Sample output:

```
3
```

## Idea

Three moving points lining up is like three runners crossing the same stretched tape at a single second.
For every pair of distinct tanks, solve the exact quadratic equation that makes a third tank collinear with them.
Count how many tanks share each nonnegative integer time, and check any tank collisions separately through reduced direction vectors.

Each triple takes constant work with exact 128-bit integer arithmetic.
A brute-force time sweep fails because integer collision times can reach `4 * 10^16`.
Grouping identical tanks and checking pairs turns a huge time range into a small exact search.

## Why It Works

1. Identical tanks `(x, y, vx, vy)` occupy the same point at every second, so we merge them into one entry carrying `weight`.
2. When at most two unique tanks remain, a single line hits all of them at time `0`.
3. For three tanks `i`, `j`, `k`, collinearity at time `t` means the cross product of `(P_j(t) - P_i(t))` and `(P_k(t) - P_i(t))` equals `0`.
4. Expanding that cross product gives a quadratic `coeffA * t^2 + coeffB * t + coeffC = 0` with integer coefficients.
5. Coefficients fit in 64-bit integers, while the discriminant `coeffB^2 - 4 * coeffA * coeffC` can reach `5.12 * 10^22` and overflows `int64` and `float64`.
6. Exact `UInt128` arithmetic plus integer square-root correction detects perfect squares without rounding error.
7. Two distinct unique tanks collide at most once, with `meetTime <= 2 * 10^8`. We skip `meetTime` inside the pair loop and test that point separately with reduced directions.
8. Any optimal set of three or more unique tanks either contains a colliding pair or defines a unique line from its first two indices. Every later tank in that set shares that root time or stays collinear forever.

This table defines every term in the collinearity equation for pair `(firstIdx, secondIdx)` and tank `thirdIdx`.

| Term | Formula or bound |
| --- | --- |
| `dxPair, dyPair` | Relative starting offset between tank `secondIdx` and tank `firstIdx`, bounded by `2 * 10^8` |
| `dvxPair, dvyPair` | Relative velocity between tank `secondIdx` and tank `firstIdx`, bounded by `200` |
| `coeffA` | `dvxPair * dvyThird - dvyPair * dvxThird`, bounded by `8 * 10^4` |
| `coeffB` | `(dxPair * dvyThird - dyPair * dvxThird) + (dvxPair * dyThird - dvyPair * dxThird)`, bounded by `1.6 * 10^11` |
| `coeffC` | `dxPair * dyThird - dyPair * dxThird`, bounded by `8 * 10^16` |
| `discriminant` | `coeffB^2 - 4 * coeffA * coeffC`, stored exactly in `UInt128` |
| `alwaysWeight` | Sum of weights for tanks collinear with the pair at every time |

Every candidate root is validated by exact integer remainder before acceptance.

For the sample input, the four tanks occupy these positions at times `0`, `1`, and `2`.

| Time | Tank 0 | Tank 1 | Tank 2 | Tank 3 |
| --- | --- | --- | --- | --- |
| `t = 0` | `(10, 10)` | `(3, 1)` | `(2, 8)` | `(1, 3)` |
| `t = 1` | `(9, 9)` | `(7, 7)` | `(7, 7)` | `(2, 7)` |
| `t = 2` | `(8, 8)` | `(11, 13)` | `(12, 6)` | `(3, 11)` |

Tanks `1` and `2` collide at `(7, 7)` when `t = 1`.

This table lists the collinearity equation for all four triples in the sample.

| Triple | `coeffA` | `coeffB` | `coeffC` | Discriminant | Integer roots |
| --- | --- | --- | --- | --- | --- |
| `(0, 1, 2)` | `-42` | `100` | `-58` | `256` | `[1]` |
| `(0, 1, 3)` | `11` | `11` | `-32` | `1529` | none |
| `(0, 2, 3)` | `30` | `-78` | `38` | `1524` | none |
| `(1, 2, 3)` | `-23` | `11` | `12` | `1225` | `[1]` |

At `t = 1`, the collision point `(7, 7)` holds `sameWeight = 2`. Direction `(1, 1)` adds one tank, giving answer `3`.

## Code

Exact unsigned 128-bit multiplication and integer square root (avoids `int64` overflow and `float64` rounding):

```nim
proc mulUint64(leftVal, rightVal: uint64): UInt128 {.inline.} =
  const lowMask = 0xFFFFFFFF'u64
  let leftLow = leftVal and lowMask
  let leftHigh = leftVal shr 32
  let rightLow = rightVal and lowMask
  let rightHigh = rightVal shr 32
  let partLL = leftLow * rightLow
  let partLH = leftLow * rightHigh
  let partHL = leftHigh * rightLow
  let partHH = leftHigh * rightHigh
  let midSum = (partLL shr 32) + (partLH and lowMask) + (partHL and lowMask)
  result.lowPart = (midSum shl 32) or (partLL and lowMask)
  result.highPart = partHH + (partLH shr 32) + (partHL shr 32) + (midSum shr 32)
```

Splitting each 64-bit operand into 32-bit halves computes an exact 128-bit product.
All intermediate sums stay within `uint64`.
Cost is constant time per call.

Exact 128-bit integer square root with correction loops:

```nim
proc isqrtUint128(discriminant: UInt128): uint64 {.inline.} =
  let approx = float64(discriminant.highPart) * twoTo64Float + float64(discriminant.lowPart)
  var root = uint64(sqrt(approx))
  while greaterUint128(mulUint64(root, root), discriminant):
    dec root
  while true:
    let nextRoot = root + 1'u64
    if greaterUint128(mulUint64(nextRoot, nextRoot), discriminant):
      break
    root = nextRoot
  return root
```

Floating square root seeds the guess near the true value.
Two adjustment loops eliminate any rounding drift from `float64`.
The caller then compares `mulUint64(root, root)` against `discriminant` for exact equality.

Pairwise collinearity root collection for one triple `(firstIdx, secondIdx, thirdIdx)`:

```nim
        let coeffA = dvxPair * dvyThird - dvyPair * dvxThird
        let coeffB = (dxPair * dvyThird - dyPair * dvxThird) +
                     (dvxPair * dyThird - dvyPair * dxThird)
        let coeffC = dxPair * dyThird - dyPair * dxThird
        let thirdWeight = tankWeight[thirdIdx]
        if coeffA == 0:
          if coeffB == 0:
            if coeffC == 0:
              alwaysWeight += thirdWeight
          else:
            if (-coeffC) mod coeffB == 0:
              let linTime = (-coeffC) div coeffB
              if linTime >= 0 and (not hasMeet or linTime != meetTime):
                rootList[rootCount] = RootEntry(timeVal: linTime, weight: thirdWeight)
                inc rootCount
```

Linear and constant triples skip the 128-bit square root path.
The guard `not hasMeet or linTime != meetTime` stops colliding pairs from counting every tank in the plane.
Each accepted root appends into the fixed-size stack array `rootList`.

Collision point evaluation using normalized integer direction vectors:

```nim
proc maxThroughEvent(uniqueCount: int; eventTime, eventX, eventY: int64): int =
  var sameWeight = 0
  var dirCount = 0
  for idx in 0 ..< uniqueCount:
    var relX = tankX[idx] + eventTime * tankVx[idx] - eventX
    var relY = tankY[idx] + eventTime * tankVy[idx] - eventY
    if relX == 0 and relY == 0:
      sameWeight += tankWeight[idx]
    else:
      let divisor = int64(gcdUint64(absToUint64(relX), absToUint64(relY)))
      relX = relX div divisor
      relY = relY div divisor
      if relX < 0 or (relX == 0 and relY < 0):
        relX = -relX
        relY = -relY
      dirList[dirCount] = DirEntry(dirX: relX, dirY: relY, weight: tankWeight[idx])
      inc dirCount
```

Opposite directions fold onto one half-plane so tanks on both sides of the collision point share one key.
`eventTime` is at most `2 * 10^8`, so `relX` and `relY` stay far below the `int64` limit.
Sorting `dirList` counts each line through `(eventX, eventY)` in `O(N log N)`.

## Complexity

This table breaks down time and space across each phase for `N` tanks per test case.

| Phase | Time | Space |
| --- | --- | --- |
| Deduplicate identical tanks | `O(N^2)` | `O(N)` |
| Triple equation roots per pair | `O(N^3)` | `O(N)` |
| Sort roots per pair | `O(N^3 log N)` | `O(N)` |
| Sort and evaluate collision events | `O(C log C + U * N log N)` | `O(C)` |
| Total (with `C, U <= N(N-1)/2`) | `O(N^3 log N)` | `O(N^2)` |

For `N <= 100`, there are at most `161,700` triples and `4,950` collision pairs per test case.
A naive integer-time sweep runs in `O(T_max * N^2 log N)` with `T_max` up to `4 * 10^16`, which cannot finish in time.
Exact pairwise polynomial solving finds the global maximum in milliseconds using fixed memory.
