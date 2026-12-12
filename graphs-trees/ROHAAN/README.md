# ROHAAN - Rohan's army (SPOJ)

<https://www.spoj.com/problems/ROHAAN/>

## Problem

N army stations with a directed distance matrix. Each order moves one army from station s to d, and an army may pass through other stations when that is shorter. For each test case, print the minimum total travel distance over all orders.

| item | bound |
|---|---|
| cases T | up to 50 |
| stations N | up to 50 |
| orders R | up to 50 |
| distance | 1 to 10^6 |

Sample:

```
1
3
0 1 1
1 0 1
1 9 0
2
2 1
3 2
```

Output:

```
Case #1: 3
```

## Idea

The matrix is a directed weighted graph, and the roads are not symmetric. Every order costs the shortest path from s to d, so first compute all-pairs shortest paths with Floyd-Warshall, then sum the entries for the orders. Diagonal entries start at 0 and direct edges may be worse than a detour, so the matrix is relaxed in place before any order is read.

## Why It Works

1. Floyd-Warshall invariant: after processing middle k, `distance[a][b]` is the cheapest a-to-b route whose intermediate stations are all at most k.
2. The graph is complete, so every pair has a route and no infinity handling is needed.
3. Roads are directed: `distance[a][b]` and `distance[b][a]` are relaxed independently, which matches the asymmetric matrix.
4. Summing the final matrix entries for the orders is exactly the minimum travel distance, because each army moves independently.

| term | meaning |
|---|---|
| `stationCount` | N |
| `orderCount` | R |
| `distance` | current shortest path matrix |

## Code

```cpp
    for (int middle = 0; middle < stationCount; middle++) {
      for (int from = 0; from < stationCount; from++) {
        for (int to = 0; to < stationCount; to++) {
          long long candidate = distance[from][middle] + distance[middle][to];
          if (candidate < distance[from][to]) {
            distance[from][to] = candidate;
          }
        }
      }
    }
```

```cpp
      total += distance[source - 1][destination - 1];
    }
    std::printf("Case #%d: %lld\n", caseIndex, total);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N^3 + R) | O(N^2) |

| measure | Big O |
|---|---|
| time | cubic in N |
| space | quadratic in N |
