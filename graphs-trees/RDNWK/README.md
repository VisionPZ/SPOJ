# RDNWK - Road Network (SPOJ)

<https://www.spoj.com/problems/RDNWK/>

## Problem

An undirected weighted graph of N cities is given by the upper triangle of its cost matrix (`-1` means no edge). A ranking of P exciting cities is given, and Q queries `K source destination` ask for the shortest path that uses only the first K ranked cities as intermediate cities. For each test case print one line `Case K: A1 A2 ... Aq`, with `-1` when no path exists.

| item | bound |
|---|---|
| N | 1 to 150 |
| edge cost | 1 to 10000, or -1 |
| P | 0 to N |
| Q | 1 to 6000 |
| K | 0 to P |
| time limit | 2.426 s |
| source limit | 50000 B |

Sample:

```
1
4
2 -1 3
1 7
10
2
2 1
3
0 3 4
1 3 4
2 3 4
```

Output:

```
Case 1: 10 8 6
```

## Idea

Sort the queries by K. Keep a distance matrix that starts as the input graph and open the ranked cities one by one in ranking order; each opening runs one Floyd-Warshall relaxation round through that city as the new intermediate. A query with limit K is answered once exactly K cities have been opened.

## Why It Works

1. After ranking cities `r1 ... rk` have been relaxed, `distance[i][j]` is the shortest path using only those cities as intermediates: Floyd's invariant holds when a vertex is added by relaxing every pair through it.
2. All edge weights are positive, so a shortest path never revisits an intermediate, and a path with intermediates among `r1 ... rk` is exactly what a query with limit K allows.
3. K only grows, so sorting queries lets one sweep open each city at most once per test case, and every query is answered at its own K.
4. `distance[s][t]` stays `INF` when the two cities are disconnected under the allowed set, which prints `-1`.
5. Every test case rebuilds its own matrix, ranking, and opened counter, so repeated or reordered cases cannot leak state.

| term | meaning |
|---|---|
| `distance` | shortest distances under the opened intermediates |
| `ranked` | city order from the statement |
| `opened` | number of ranked cities already relaxed |
| `order` | query indices sorted by K |

## Code

```cpp
        if (cost >= 0) {
          distance[i][j] = cost;
          distance[j][i] = cost;
        }
```

```cpp
      while (opened < query.limit) {
        int middle = ranked[opened++];
        for (int i = 0; i < nodeCount; i++) {
          if (distance[i][middle] == INF) continue;
          for (int j = 0; j < nodeCount; j++) {
            if (distance[middle][j] == INF) continue;
            int candidate = distance[i][middle] + distance[middle][j];
            if (candidate < distance[i][j]) distance[i][j] = candidate;
          }
        }
      }
```

```cpp
      if (distance[query.source][query.target] < INF) {
        answers[query.index] = distance[query.source][query.target];
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| reading one case | O(N^2 + Q) | O(N^2 + Q) |
| sorting queries | O(Q log Q) | O(Q) |
| opening all cities | O(N^3) | O(N^2) |
| total per case | O(N^3 + Q log Q) | O(N^2 + Q) |
