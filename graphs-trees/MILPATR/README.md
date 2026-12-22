# MILPATR — Military patrol (SPOJ)

<https://www.spoj.com/problems/MILPATR/>

## Problem

Dystopia has `N` cities and `R` directed roads with positive lengths `D`. Each patrol vehicle follows a directed cycle of at least two cities. Every city belongs to exactly one vehicle's cycle.

Find the minimum total distance traveled by all patrol vehicles. Print `Impossible` if no valid assignment of cycles covers every city.

| Bound | Limit |
| --- | --- |
| Test cases `T` | `T <= 10` |
| Cities `N` | `N <= 200` |
| Directed roads `R` | `R <= 10000` |
| Road length `D` | `1 <= D <= 1000000`, `N1 != N2` |
| Judge limits | `1000 ms`, `1536 MB`, `50000 B` source |

The small bound on `N` allows a cubic-time assignment algorithm.

Sample input:

```text
2
3 3
1 2 1
2 3 1
1 3 1
4 6
1 2 2
2 3 2
3 4 2
4 1 2
1 4 1
3 2 1
```

Sample output:

```text
Impossible
6
```

## Idea

A valid patrol assignment gives every city one outgoing road and one incoming road. Because the graph has no self-loops, every resulting component is a cycle of length at least two.

Model the problem as a complete `N x N` bipartite graph. Place outgoing cities on the left and incoming cities on the right. Assign weight `D` to each existing road `N1 -> N2` and weight `10^9` to missing pairs.

Run the Hungarian algorithm to find a minimum-weight perfect matching. If every matched edge is a real road, the matching weight is the minimum cycle cover cost. Otherwise print `Impossible`.

## Why It Works

1. Any directed cycle cover selects one outgoing edge and one incoming edge per city, which defines a bijection on `{1..N}`.
2. Conversely, any bijection with no fixed points decomposes into vertex-disjoint directed cycles of length at least two.
3. The statement forbids self-loops (`N1 != N2`), so no matching using only real roads can contain a fixed point.
4. Any valid cover uses `N <= 200` roads of length at most `10^6`, giving total weight at most `2 * 10^8`.
5. Setting missing edge cost to `10^9` separates valid covers from any matching that selects a missing road.

The table compares the cost of valid covers and invalid matchings.

| Term | Value |
| --- | --- |
| Maximum valid cover cost | `200 * 10^6 = 2 * 10^8` |
| Missing edge sentinel | `10^9` |
| Slack initialization sentinel | `10^15` |
| Potential storage type | `int64` |

Because `10^9` exceeds every real cover cost, the Hungarian algorithm never picks a missing edge when a valid cover exists.

The sample illustrates the cycle split on four cities.

| Cover | Edges | Total cost |
| --- | --- | --- |
| Single 4-cycle | `1->2, 2->3, 3->4, 4->1` | `8` |
| Two 2-cycles | `1->4, 4->1` and `2->3, 3->2` | `6` |

Splitting into two shorter cycles lowers the total distance from `8` to `6`.

## Code

The solver returns early when `N <= 1` or when any city lacks an incoming or outgoing road.

```nim
  if cityCount == 0:
    return 0
  if cityCount == 1:
    return absentEdgeCost
  for i in 1..cityCount:
    if outDegree[i] == 0 or inDegree[i] == 0:
      return absentEdgeCost
```

Each Hungarian step relaxes column slacks from the active row and updates row and column potentials by `minDelta`.

```nim
      for j in 1..cityCount:
        if not visitedCol[j]:
          let slack = costMatrix[rowBase + j] - potRow[activeRow] - potCol[j]
          if slack < minSlack[j]:
            minSlack[j] = slack
            prevColumn[j] = currentCol
          if minSlack[j] < minDelta:
            minDelta = minSlack[j]
            nextCol = j
      for j in 0..cityCount:
        if visitedCol[j]:
          potRow[matchRow[j]] += minDelta
          potCol[j] -= minDelta
        else:
          minSlack[j] -= minDelta
```

After matching all `N` rows, the final loop checks every selected edge against `absentEdgeCost` before summing distances.

```nim
  var totalDistance: int64 = 0
  for j in 1..cityCount:
    let matchedRow = matchRow[j]
    let edgeCost = costMatrix[matchedRow * matrixStride + j]
    if edgeCost >= absentEdgeCost:
      return absentEdgeCost
    totalDistance += edgeCost
  totalDistance
```

## Complexity

Let `N <= 200` be the number of cities, `R <= 10000` be the number of roads, and `T <= 10` be the number of test cases.

- **Time:** `O(T * (N^3 + R))` — each test case loads `R` edges into the matrix and executes `N` phases of the Hungarian algorithm in `O(N^2)` per phase.
- **Space:** `O(N^2)` — fixed global arrays store the `201 x 201` cost matrix and matching state, plus `O(1)` chunk buffers for I/O.
