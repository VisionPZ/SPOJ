# ACPC10I — The Cyber Traveling Salesman (SPOJ)

<https://www.spoj.com/problems/ACPC10I/>

## Problem

Given `N` cities (`2 < N < 9`) with integer coordinates `(xi, yi)` in `[-1000, 1000]`, no two cities share a location. No three cities lie on one straight line.

A symmetric matrix gives positive road costs `cij` up to `10^6`, with `cii = 0`. Find a minimum-cost cycle starting at city `0`, visiting each city once, and returning to city `0`.

When `k` roads intersect at a non-city point, builders pay `k * (k - 1) * C / 2` for bypass bridges, with `0 < C <= 10^6`. Print `k. M` for each test case until the input terminates with `0 0`.

## Idea

The bypass formula `k * (k - 1) / 2` counts pairs of roads meeting at one point. Every crossing pair contributes exactly `C`, whether two, three, or four roads concur.

No three cities are collinear, so non-adjacent edges either stay disjoint or strictly cross inside both segments. We precompute a 28-bit `crossMask` per edge using exact integer orientation tests.

The tour fixes city `0` and breaks reversal symmetry by enforcing `firstCity < lastCity`. Branch-and-bound DFS tracks visited vertices, used edges, current cost, and an admissible remaining-cost lower bound.

The table below lists each component of the solver and its bound.

| Component | Representation | Bound |
| :--- | :--- | :--- |
| Cities | Static coordinate and cost arrays | At most 8 cities |
| Edges | Dense index table and 28-bit masks | At most 28 edges |
| Crossings | Exact `int64` orientation signs | At most 20 pairs per tour |
| Search | DFS with `firstCity < lastCity` | At most 2,520 tours |

Every structure stays fixed in memory with zero heap allocation per test case.

## Why It Works

Let `P` be a non-city intersection point shared by `k` edges of a cycle. Those `k` edges form `k * (k - 1) / 2` distinct pairs that intersect at `P`.

Each pair of non-adjacent edges intersects in at most one point because no three cities are collinear. Summing `C` over every crossing pair equals summing `k * (k - 1) * C / 2` over all intersection points.

Adding edge `(u, v)` adds crossings only with edges already in `usedEdgesMask` whose bit appears in `crossMask[edge]`. A portable 32-bit SWAR popcount returns that exact count in constant time.

For the lower bound, let `minEdgeCost[v]` be the cheapest road incident to city `v`. Every remaining edge `(x, y)` satisfies `2 * cost(x, y) >= minEdgeCost[x] + minEdgeCost[y]`.

Summing over remaining edges gives `remainingCost >= (remainingMinSum + 1) shr 1`, since each unvisited city contributes twice and both open ends contribute once. Since `C > 0`, future bridge costs are nonnegative, so pruning when `nextCost + lowerBound >= bestTotalCost` never skips an optimal tour.

Reversing a tour keeps the same undirected edges, road costs, and crossing pairs. Requiring `currentCity > firstCity` at the closing step visits each distinct undirected cycle once.

## Code

The full solution lives in [solution.nim](solution.nim). The orientation and crossing check uses exact integer arithmetic.

```nim
proc orientation(originCity, firstCity, secondCity: int): int64 {.inline.} =
  (coordX[firstCity] - coordX[originCity]) * (coordY[secondCity] - coordY[originCity]) -
    (coordY[firstCity] - coordY[originCity]) * (coordX[secondCity] - coordX[originCity])

proc segmentsCross(firstStart, firstFinish, secondStart, secondFinish: int): bool {.inline.} =
  let firstSideA = orientation(firstStart, firstFinish, secondStart)
  let firstSideB = orientation(firstStart, firstFinish, secondFinish)
  if not ((firstSideA > 0 and firstSideB < 0) or (firstSideA < 0 and firstSideB > 0)):
    return false
  let secondSideA = orientation(secondStart, secondFinish, firstStart)
  let secondSideB = orientation(secondStart, secondFinish, firstFinish)
  (secondSideA > 0 and secondSideB < 0) or (secondSideA < 0 and secondSideB > 0)
```

The search function updates crossings via `crossMask`, enforces `firstCity < lastCity`, and prunes with the degree-endpoint lower bound.

```nim
proc searchTours(visitedCount, currentCity, firstCity: int,
                 visitedMask, usedEdgesMask: uint32,
                 currentCost, remainingMinSum: int64) =
  if visitedCount == cityCount:
    if currentCity > firstCity:
      let closingEdge = edgeId[currentCity][0]
      let addedCrossings = popCount32(usedEdgesMask and crossMask[closingEdge])
      let totalCost = currentCost + edgePrice[closingEdge] + int64(addedCrossings) * bridgeCost
      if totalCost < bestTotalCost:
        bestTotalCost = totalCost
    return
  for nextCity in 1 ..< cityCount:
    let nextBit = 1'u32 shl nextCity
    if (visitedMask and nextBit) != 0'u32:
      continue
    if visitedCount == cityCount - 1 and nextCity < firstCity:
      continue
    let stepEdge = edgeId[currentCity][nextCity]
    let addedCrossings = popCount32(usedEdgesMask and crossMask[stepEdge])
    let nextCost = currentCost + edgePrice[stepEdge] + int64(addedCrossings) * bridgeCost
    let nextRemainingSum = remainingMinSum - minEdgeCost[currentCity] - minEdgeCost[nextCity]
    if nextCost + ((nextRemainingSum + 1) shr 1) >= bestTotalCost:
      continue
    searchTours(visitedCount + 1, nextCity, firstCity,
                visitedMask or nextBit,
                usedEdgesMask or (1'u32 shl stepEdge),
                nextCost, nextRemainingSum)
```

## Complexity

Precomputing `edgeId` and `crossMask` checks every pair of edges in `O(N^4)` time. For `N = 8`, at most 210 disjoint edge pairs require an orientation test.

The search visits at most `(N - 1)! / 2` tours, doing `O(1)` work per step with a 32-bit mask popcount. For `N = 8`, that worst case is 2,520 complete tours before pruning.

Space complexity is `O(N^2)` in fixed-size arrays, plus the input buffer and a flushed output buffer. Maximum total cost is `28 * 10^6`, well inside `int64`, and cross products reach at most `8 * 10^6`.
