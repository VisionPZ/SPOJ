# CARNIVAL — Complan Carnival (SPOJ)

<https://www.spoj.com/problems/CARNIVAL/>

## Problem

Given `N` rides, a budget `M`, and a starting height `H`, find the largest subset of rides you can take once each. Each ride needs current height at least `t[i]`, costs `m[i]` dollars, and adds `h[i]` to your height.

Input begins with `N`, `M`, and `H`. The next `N` lines each hold `t[i]`, `m[i]`, and `h[i]`. Output prints one integer, the maximum ride count.

The problem limits and judge ceiling are listed below:

| item | bound |
|---|---|
| ride count `N` | `1 <= N <= 100` |
| budget `M` and cost `m[i]` | `0 <= m[i] <= M <= 1000` |
| heights `t[i]`, `h[i]`, `H` | `0 <= t[i], h[i], H <= 10^7` |
| judge limit | 204 ms, 1536 MB |

Zero-cost rides (`m[i] = 0`) and zero-gain rides (`h[i] = 0`) are legal, so each ride stays single-use.

Sample input and output:

```
5 10 1
3 4 5
10 1 3
2 4 0
1 10 7
1 2 2
```

```
3
```

Taking rides 5, 1, and 3 in that order spends all 10 dollars and reaches height 8.

## Idea

Sort the rides from lowest height requirement to highest like unlocking doors from shortest to tallest key. Because height never shrinks, any feasible subset works in that sorted order. A 2D table (dynamic programming grid) stores the tallest height reachable for each `(count, spent)` pair.

Each ride updates at most `count * M` table entries, keeping the total work near `N^2 * M / 2`. Checking all `N!` ride orders is far too slow because `100!` dwarfs every budget.

Sorting removes the ordering question, and the table keeps only the tallest height per `(count, spent)` state.

## Why It Works

1. Every height gain `h[i]` is non-negative, so swapping two adjacent rides with `t[u] > t[v]` never breaks feasibility.
2. Repeating those swaps places any valid subset in non-decreasing order of `t[i]`.
3. For a fixed ride count and money spent, a taller state always dominates a shorter state on all remaining rides.
4. Clamping every height above `maxRequiredHeight` preserves every height check because no ride demands more.
5. Iterating `count` and `spend` backward guarantees each ride enters any subset at most once, even when `cost = 0`.
6. When `currentRide.minHeight > maxReachableHeight`, no later ride in the sorted list can ever be unlocked.

Key terms in the program match the formula roles below:

| term | meaning |
|---|---|
| `bestHeight` | flat `(N + 1) * (M + 1)` table holding max height per `(count, spent)` |
| `rowMaxHeight` | tallest height currently reachable for each ride `count` |
| `maxRequiredHeight` | largest `minHeight` among rides costing at most `budget` |
| `maxTaken` | largest reachable ride count after processing earlier rides |
| `stride` | row width `budget + 1` in `bestHeight` |

Every height comparison uses `int64`, and clamping keeps values bounded by `maxRequiredHeight`.

Worked trace on the sample (`M = 10`, `H = 1`, `maxRequiredHeight = 10`):

| step | ride `(t, m, h)` | reachable `(count, spent, height)` states |
|---|---|---|
| start | none | `(0, 0, 1)` |
| 1 | `(1, 10, 7)` | `(0, 0, 1)`, `(1, 10, 8)` |
| 2 | `(1, 2, 2)` | `(0, 0, 1)`, `(1, 2, 3)`, `(1, 10, 8)` |
| 3 | `(2, 4, 0)` | `(0, 0, 1)`, `(1, 2, 3)`, `(1, 10, 8)`, `(2, 6, 3)` |
| 4 | `(3, 4, 5)` | `(0, 0, 1)`, `(1, 2, 3)`, `(1, 10, 8)`, `(2, 6, 8)`, `(3, 10, 8)` |
| 5 | `(10, 1, 3)` | unchanged because `8 < 10` |

The largest reachable ride count at the end is `3`.

## Code

**Ride sorter.** `sortRidesByHeight` orders the affordable rides by non-decreasing height requirement.

```nim
proc sortRidesByHeight(rides: var seq[Ride]) =
  let rideCount = rides.len
  for index in 1 ..< rideCount:
    let currentRide = rides[index]
    var insertPos = index
    while insertPos > 0 and rides[insertPos - 1].minHeight > currentRide.minHeight:
      rides[insertPos] = rides[insertPos - 1]
      dec(insertPos)
    rides[insertPos] = currentRide
```

The insertion loop runs at most `N * (N - 1) / 2` swaps. That takes `O(N^2)` time with zero extra arrays.

**State transition.** `solve` scans each ride once and updates reachable `(count, spent)` entries in reverse order.

```nim
  for rideIdx in 0 ..< validCount:
    let currentRide = rides[rideIdx]
    if currentRide.minHeight > maxReachableHeight:
      break
    let rideCost = currentRide.cost
    let maxSpend = budget - rideCost
    let rideReq = currentRide.minHeight
    let rideGain = currentRide.gain
    var nextMaxTaken = maxTaken
    for count in countdown(maxTaken, 0):
      if rowMaxHeight[count] < rideReq:
        continue
      let srcOffset = count * stride
      let dstOffset = (count + 1) * stride + rideCost
      for spend in countdown(maxSpend, 0):
        let prevHeight = bestHeight[srcOffset + spend]
        if prevHeight < rideReq:
          continue
        var nextHeight = prevHeight + rideGain
        if nextHeight > maxRequiredHeight:
          nextHeight = maxRequiredHeight
        let targetIdx = dstOffset + spend
        if nextHeight > bestHeight[targetIdx]:
          bestHeight[targetIdx] = nextHeight
          if nextHeight > rowMaxHeight[count + 1]:
            rowMaxHeight[count + 1] = nextHeight
          if nextHeight > maxReachableHeight:
            maxReachableHeight = nextHeight
          if count + 1 > nextMaxTaken:
            nextMaxTaken = count + 1
    maxTaken = nextMaxTaken
```

Reverse iteration over `count` prevents a zero-cost ride from feeding itself in the same pass. Checking `rowMaxHeight[count] < rideReq` skips whole empty rows, and committing `nextMaxTaken` after the loop isolates the new row.

## Complexity

The phase costs and overall bounds appear in the table below:

| phase | time | space |
|---|---|---|
| read and filter input | `O(N)` | `O(N)` |
| sort rides by height | `O(N^2)` | `O(1)` |
| DP table updates | `O(N^2 * M)` | `O(N * M)` |
| total | `O(N^2 * M)` | `O(N * M)` |

With `N <= 100` and `M <= 1000`, the flat table holds at most `101,101` entries and finishes in a single fast pass.

Trying all subsets and orders takes `O(N! * N)` time, while the DP table stays well inside the judge limits.
