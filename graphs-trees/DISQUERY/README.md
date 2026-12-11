# DISQUERY - Distance Query (SPOJ)

<https://www.spoj.com/problems/DISQUERY/>

## Problem

A weighted tree of N nodes (up to 100000) answers K queries (up to 100000): for each pair of distinct cities print the shortest and the longest road on the unique path between them.

| item | bound |
|---|---|
| N | up to 100000 |
| K | up to 100000 |
| edge length | up to 1000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5
2 3 100
4 3 200
1 5 150
1 3 50
3
2 4
3 5
1 2
```

Output:

```
100 200
50 150
50 100
```

## Idea

Binary lifting that stores, for each `2^level` jump, the minimum and maximum edge along it. A query lifts the deeper node to the other's depth, then lifts both toward the LCA while merging minima and maxima.

## Why It Works

1. Every jump is a concatenation of two shorter jumps, so its minimum and maximum are those of the halves.
2. The path decomposes into the lifted prefix and the two sides below the LCA, all covered by whole jumps.
3. Merging with min and max is associative, so the answer is the merged extremes.
4. Edges above the LCA are never included because the final step stops at the children of the LCA.

| term | meaning |
|---|---|
| `up[level][node]` | ancestor after 2^level steps |
| `smallest`, `largest` | extremes along that jump |
| `depth` | distance from the root |

## Code

```cpp
    for (int level = 1; level < maximumLevels; level++) {
      for (int node = 1; node <= nodeCount; node++) {
        const int middle = up[level - 1][node];
        up[level][node] = up[level - 1][middle];
        smallest[level][node] = std::min(smallest[level - 1][node],
                                        smallest[level - 1][middle]);
        largest[level][node] = std::max(largest[level - 1][node],
                                       largest[level - 1][middle]);
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N log N) | O(N log N) |
| one query | O(log N) | O(1) |

| measure | Big O |
|---|---|
| time | O((N + K) log N) |
| space | O(N log N) |
