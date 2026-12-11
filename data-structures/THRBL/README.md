# THRBL - Catapult that Ball (SPOJ)

<https://www.spoj.com/problems/THRBL/>

## Problem

N intervals with hill heights (N up to 50000) and M balls, each from city A to city B. A ball can be catapulted if no hill strictly between the cities is higher than the hill at A. Count the successful balls.

| item | bound |
|---|---|
| N, M | up to 50000 |
| heights | up to 10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
7 3
2 3 5 4 2 1 6
3 5
2 5
4 6
```

Output:

```
2
```

## Idea

Build a sparse table for range maximum queries. For each ball, take the maximum height strictly between the two cities and compare it with the height at A.

## Why It Works

1. A ball succeeds exactly when the maximum hill between the endpoints is at most the launch hill.
2. The sparse table answers any range maximum in O(1) as the maximum of two overlapping power-of-two blocks.
3. Blocks may overlap because maximum is idempotent, so no exact partition is needed.

| term | meaning |
|---|---|
| `sparse[level][i]` | maximum over `2^level` entries from i |
| `logarithm` | floor log of the range length |

## Code

```cpp
    const int level = logarithm[end - start + 1];
    const int highest = std::max(sparse[level][start],
                                 sparse[level][end - (1 << level) + 1]);
    if (highest <= heights[from]) successful++;
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N log N) | O(N log N) |
| each ball | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log N + M) |
| space | O(N log N) |
