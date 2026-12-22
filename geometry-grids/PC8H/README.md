# PC8H — Repair Depots (SPOJ)

<https://www.spoj.com/problems/PC8H/>

## Problem

RoboCorp has `n` PoliceBots parked at given city coordinates and may build `c` repair depots anywhere. Each bot travels to its nearest depot. Choose the depot positions so the longest trip is as short as possible, and report that longest distance.

Input starts with the number of test cases `t`. Each case gives `n` and `c`, then `n` lines with the `x y` coordinates of one bot. Output is one line per case with exactly six digits after the decimal point.

| Item | Bound |
|---|---|
| Test cases `t` | 1 to 350 |
| Bots `n` | 1 to 16 |
| Depots `c` | 1 to `n` |
| Coordinates | 0.0 to 10.0 on each axis |
| Judge limit | 0.1 s, 1536 MB, 50000 B source |

The sample input:

```
2
9 3
1 1
1 2
1 3
2 1
2 2
2 3
3 1
3 2
3 3
4 2
0 0
1 1
2 4
3 9
```

The sample output:

```
1.000000
2.236068
```

## Idea

Cover the points with `c` round blankets of the same size, and find the smallest blanket that still covers every point.

A depot serves a group of bots, and the best depot for a group sits at the center of the group's minimum enclosing circle (MEC). So the task is a bottleneck partition: split the bots into at most `c` groups and minimize the largest group radius.

The program binary-searches that radius over a finite candidate list. Every MEC is fixed by two points on a diameter or by three points on an acute triangle, so the list is complete. Each trial radius asks one yes/no question: can `c` disks of this radius cover all bots? A memoized search answers it.

Each trial costs `O(2^n * n)` in the worst case, with `n` at most 16, so the mask table has at most 65536 entries. Trying every partition would cost a Bell number, which is astronomically larger.

## Why It Works

1. Moving a depot to its group's MEC center never increases the distance to any bot in the group.
2. The MEC of a point set is a diameter circle of some pair, or a circumcircle of some acute triple.
3. Therefore the best radius is one of the `O(n^3)` candidate radii.
4. For a fixed radius `r`, a cover by `c` disks is exactly a legal placement of `c` depots.
5. The search picks one uncovered bot and tries every disk that covers it, so it misses no cover.
6. A failed subproblem is remembered with its remaining budget, so no branch repeats work.
7. If `k` points are pairwise farther than `2r`, no disk of radius `r` holds two of them, so `k` disks are required. That bound prunes hopeless branches.

| Term | Meaning |
|---|---|
| group | bots assigned to one depot |
| MEC | smallest circle that contains a group |
| candidate radius | half a pair distance or a triple circumradius |
| frontier | candidate circles left after removing dominated ones |
| packing | points pairwise farther than `2r` |
| budget | depots still allowed in the search |

The table names the quantities used by the program.

A script trace of the second sample case, with points A `(0,0)`, B `(1,1)`, C `(2,4)`, D `(3,9)` and `c = 2`:

| Split | Largest radius |
|---|---|
| {A,B,C} + {D} | 2.236068 |
| {A,B} + {C,D} | 2.549510 |
| {A,C} + {B,D} | 4.123106 |
| {A,D} + {B,C} | 4.743416 |

The best split wins because the circle with diameter AC holds A, B and C.

On a 3 by 3 grid with unit spacing, one depot needs 1.414214, two need 1.118034, and three need 1.000000. More depots never hurt.

## Code

**Input scan.** One buffer holds the whole stream, and a cursor walks it.

```nim
proc nextToken(): string =
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\r', '\n'}:
    inc scanPos
  while scanPos < inputData.len and inputData[scanPos] notin {' ', '\t', '\r', '\n'}:
    result.add inputData[scanPos]
    inc scanPos
```

The scanner skips any whitespace, so CRLF, tabs and blank lines all parse. It reads each token once.

**Diameter circles.** Each pair contributes the circle with the pair as diameter.

```nim
  for i in 0 ..< n:
    for j in i + 1 ..< n:
      let centerX = (pointsX[i] + pointsX[j]) * 0.5
      let centerY = (pointsY[i] + pointsY[j]) * 0.5
      let radius2 = dist2[i][j] * 0.25
```

The center is the midpoint, so the radius is half the pair distance.

**Acute triples only.** An obtuse triangle has its circumcenter outside, and the covering circle is already the diameter circle of its longest side.

```nim
        let longest = max(sideIJ, max(sideJK, sideIK))
        if longest >= sideIJ + sideJK + sideIK - longest - 1e-12:
          continue
```

Skipping those triples keeps the candidate list small without losing any MEC.

**Frontier filter.** A circle that is contained in a cheaper circle is useless.

```nim
  for idx in order:
    let mask = candidateMask[idx]
    var dominated = false
    for k in 0 ..< frontierMask.len:
      if (mask and frontierMask[k]) == mask:
        dominated = true
        break
    if not dominated:
      frontierRadius2.add candidateRadius2[idx]
      frontierMask.add mask
```

Circles arrive in increasing radius order, so the first superset found is also the cheapest. What survives is sorted by radius.

**Packing bound.** Far-apart points force separate disks.

```nim
proc packingBound(mask: int): int =
  var chosen = 0
  var bits = mask
  while bits != 0:
    let p = countBits((bits and -bits) - 1)
    bits = bits and (bits - 1)
    if (chosen and not int(distantMask[p])) == 0:
      chosen = chosen or (1 shl p)
      inc result
```

The test keeps a point only when it is far from every kept point. The count is a lower bound on the disks needed.

**Branch and memo.** Try each disk for the hardest uncovered point, then remember failure.

```nim
    for disk in coverMasks[p]:
      if canCover(mask and not int(disk), remaining - 1):
        return true
    if failedBudget[mask] == 0:
      failedMasks.add mask
    failedBudget[mask] = uint8(remaining)
    false
```

The point with the fewest covering disks branches first. A failed mask records the budget that failed, so a later visit with no more budget stops at once.

**Binary search.** The answer index lies between the first feasible candidate and the last.

```nim
  var lo = 0
  var hi = frontierRadius2.len - 1
  while lo < hi:
    let mid = (lo + hi) div 2
    if coverable(n, c, mid + 1, frontierRadius2[mid]): hi = mid
    else: lo = mid + 1
  sqrt(frontierRadius2[lo])
```

Each test is monotone in the radius, so halving the range is safe.

**Output.** Answers collect in one buffer and flush once.

```nim
  outputBuffer.add formatFloat(solveCase(n, c), ffDecimal, 6)
  outputBuffer.add '\n'
stdout.write outputBuffer
```

Six decimals match the required format, and one write avoids per-line cost.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Pair distances | `O(n^2)` per case | `O(n^2)` |
| Candidate circles | `O(n^3)` per case | `O(n^3)` |
| Frontier filter | `O(n^6)` worst case per case | `O(n^3)` |
| Binary search | `O(log n^3)` cover tests | `O(1)` |
| One cover test | `O(2^n * n)` worst case | `O(2^n)` |

The frontier filter is quadratic in the candidate count, which is small for `n <= 16`.

| Measure | Big O |
|---|---|
| Time per case | `O(2^n * n * log n)` worst case |
| Space | `O(2^n + n^2)` |

The mask table is capped at 65536 entries by the statement's `n <= 16`. Enumerating every partition instead would grow like a Bell number, far beyond any time limit.
