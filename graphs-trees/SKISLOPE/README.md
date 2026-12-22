# SKISLOPE — Ski slopes (SPOJ)

https://www.spoj.com/problems/SKISLOPE/

## Problem

A skier starts at flat region `1` and skis down one-way slopes to reach flat region `N`. Each slope has a length `d` and a speed cap `s_max`, and the skier wants the route with the lowest total effort divided by total distance.

Input starts with `T` test cases. Each case gives `N` and `R`, followed by `R` lines containing `topFlat`, `bottomFlat`, `maxSpeed`, and `slopeLength`. Output prints one number per case with four decimal digits, rounded up.

These are the statement bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `T <= 20` |
| Flats `N` | `N <= 1000` |
| Slopes `R` | `R <= 20000` |
| Speed cap `maxSpeed` | `maxSpeed <= 100` |
| Slope length `slopeLength` | `slopeLength <= 1000` |
| Time / Memory / Source | `1000 ms` / `1536 MB` / `50000 B` |

Every path fits in `64`-bit signed integers after scaling by `10000`.

Sample input:

```text
2
4 5
1 4 30 60
1 2 50 40
1 3 60 20
2 4 60 50
3 4 50 50
3 3
1 2 50 40
1 3 40 20
2 3 20 30
```

Sample output:

```text
14.4445
30.0000
```

## Idea

Finding the lowest average effort works like setting a price cap at a market and asking if any basket stays under budget. Every slope reaches its lowest effort per unit distance at `min(maxSpeed, 60)`, because effort climbs both below and above speed `60`. We binary search the scaled answer `targetScaled` in `[100000, 700000]` and run one linear shortest-path pass over the directed acyclic graph (DAG, a graph with no cycles) at each step.

Testing one candidate costs `O(N + R)` time, and checking `20` binary-search steps finishes well inside the limit. Enumerating every route between `1` and `N` grows exponentially with `R` and cannot finish. Exact integer binary search avoids floating-point drift and guarantees exact ceiling rounding at the fourth decimal digit.

## Why It Works

1. The effort per unit distance is `70 - s` for `s <= 60` and `s - 50` for `s > 60`. It decreases up to `s = 60` (value `10`) and increases above `60`.
2. A skier never needs to exceed speed `60`, even when `maxSpeed` is `100`. Thus the best unit effort on a slope is `10` when `maxSpeed >= 60` and `70 - maxSpeed` otherwise.
3. Let `K` be the answer scaled by `10000`. A route achieves average effort at most `K / 10000` if and only if `sum((10000 * unitEffort - K) * slopeLength) <= 0`.
4. Scaling converts the ceiling test into exact integer subtraction and addition. The smallest `K` that allows a non-positive route from `1` to `N` is the exact answer rounded up to four decimals.

The table lists each formula term used in the shortest-path check.

| Term | Formula | Meaning |
| :--- | :--- | :--- |
| `unitEffort` | `10` if `maxSpeed >= 60`, else `70 - maxSpeed` | Best effort per unit distance on one slope |
| `ratioScale` | `10000` | Fixed scale for four decimal places |
| `edgeWeight` | `(unitEffort * ratioScale - targetScaled) * slopeLength` | Shifted integer cost for one slope |
| Feasibility | `distTable[nodeCount] <= 0` | True when some route stays at or below `targetScaled` |

Each single edge weight stays within `[-600000000, 600000000]`, and a path sums at most `999` edges.

Consider the first sample case with `N = 4` and `R = 5`. Each edge gets its best unit effort `w` and total effort `e = w * d`.

| Route | Total Effort `e` | Total Distance `d` | Exact Ratio `e / d` | Cost at `K = 144444` | Cost at `K = 144445` |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `1 -> 4` | `2400` | `60` | `40.000000` | `+15333360` | `+15333300` |
| `1 -> 2 -> 4` | `1300` | `90` | `14.444444` | `+40` | `-50` |
| `1 -> 3 -> 4` | `1200` | `70` | `17.142857` | `+1888920` | `+1888850` |

At `K = 144444`, every route stays positive, so `14.4444` fails. At `K = 144445`, route `1 -> 2 -> 4` drops to `-50`, so the search prints `14.4445`.

Rounding guard: exact integer math keeps `10 + 1 / 999000` positive at `K = 100000` and non-positive at `K = 100001`. An exact ratio such as `30.0000` hits `0` at `K = 300000` and prints `30.0000`.

## Code

Slope speed clamp computes each edge's best effort per unit distance.

```nim
proc unitEffortForSpeed(maxSpeed: int): int =
  if maxSpeed >= optimalSpeed:
    return optimalUnitEffort
  return lowSpeedBase - maxSpeed
```

This runs once per edge during input reading in `O(1)` time. Clamping `maxSpeed >= optimalSpeed` avoids picking speed `100` where effort climbs to `50` instead of `10`.

DAG feasibility check tests whether any path from `1` to `nodeCount` stays non-positive for `targetScaled`.

```nim
proc canReachWithinRatio(
  nodeCount: int,
  headOffset: seq[int],
  edgeTo: seq[int],
  edgeUnitEffort: seq[int],
  edgeLength: seq[int],
  topoOrder: seq[int],
  targetScaled: int64,
  distTable: var seq[int64]
): bool =
  for nodeIdx in 1..nodeCount:
    distTable[nodeIdx] = unreachableCost
  distTable[1] = 0'i64
  for orderIdx in 0..<nodeCount:
    let currNode = topoOrder[orderIdx]
    let currDist = distTable[currNode]
    if currDist == unreachableCost:
      continue
    if currNode == nodeCount:
      return currDist <= 0'i64
    let edgeStart = headOffset[currNode]
    let edgeEnd = headOffset[currNode + 1]
    for edgeIdx in edgeStart..<edgeEnd:
      let nextNode = edgeTo[edgeIdx]
      let edgeWeight = (int64(edgeUnitEffort[edgeIdx]) * ratioScale - targetScaled) * int64(edgeLength[edgeIdx])
      let candDist = currDist + edgeWeight
      if candDist < distTable[nextNode]:
        distTable[nextNode] = candDist
        if nextNode == nodeCount and candDist <= 0'i64:
          return true
  return distTable[nodeCount] <= 0'i64
```

The outer loop visits `nodeCount` flats and the inner loop scans `edgeCount` edges total, taking `O(N + R)` time. Skipping `unreachableCost` prevents unreachable flats from creating fake negative paths. Returning early when `nextNode == nodeCount` and `candDist <= 0'i64` skips unnecessary relaxations.

Binary search narrows `lowRatio` and `highRatio` to the exact scaled ceiling.

```nim
    var lowRatio = int64(minUnitEffort) * ratioScale
    var highRatio = int64(maxUnitEffort) * ratioScale
    if lowRatio < highRatio:
      if isAscendingDag:
        for nodeIdx in 1..nodeCount:
          topoOrder[nodeIdx - 1] = nodeIdx
      else:
        buildTopoOrder(nodeCount, headOffset, edgeTo, inDegree, topoOrder)
      while lowRatio < highRatio:
        let midRatio = (lowRatio + highRatio) div 2'i64
        if canReachWithinRatio(nodeCount, headOffset, edgeTo, edgeUnitEffort, edgeLength, topoOrder, midRatio, distTable):
          highRatio = midRatio
        else:
          lowRatio = midRatio + 1'i64
```

The search spans at most `600000` integers, so it runs at most `20` iterations. When every slope shares the same unit effort, `lowRatio == highRatio` skips the search completely. Checking `isAscendingDag` avoids running Kahn's topological sort when flats are already ordered `1` to `N`.

Fixed-point printer emits `wholePart` and four zero-padded digits of `fracPart`.

```nim
proc appendFormattedRatio(outputBuffer: var string, scaledRatio: int64) =
  let wholePart = scaledRatio div ratioScale
  let fracPart = scaledRatio mod ratioScale
  outputBuffer.add($wholePart)
  outputBuffer.add('.')
  if fracPart < 1000'i64:
    outputBuffer.add('0')
  if fracPart < 100'i64:
    outputBuffer.add('0')
  if fracPart < 10'i64:
    outputBuffer.add('0')
  outputBuffer.add($fracPart)
  outputBuffer.add('\n')
```

This runs once per case in `O(1)` time. Manual zero padding keeps outputs such as `10.0001` exact without floating-point formatting.

## Complexity

Every phase runs over flat arrays reused across all `T` cases.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan and CSR build | `O(N + R)` | `O(N + R)` |
| Optional topological sort | `O(N + R)` | `O(N)` |
| Binary search (`<= 20` DAG passes) | `O((N + R) log(600000))` | `O(N)` |
| Formatting and buffered write | `O(1)` per case | `O(1)` buffer cap (`256 KiB`) |
| Total per case | `O((N + R) log S)` | `O(N + R)` |

Here `S = 600000` is the range of scaled unit efforts `[100000, 700000]`. Checking all simple paths directly takes exponential time in `N` and `R`. This binary-search DAG method finishes in linear-logarithmic time with exact integer precision.
