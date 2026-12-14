# BLACKOUT — Blackout (SPOJ)

<https://www.spoj.com/problems/BLACKOUT/>

## Problem

An `N x M` city grid gives the number of residents per block. Marcos performs `Q` independent blackouts, each covering the rectangle between a north-west and a south-east corner, and the total number of bothered residents over all chosen blackouts must not exceed `K`. Maximize the total darkened area.

| item | bound |
|---|---|
| grid | `1 <= N, M <= 2000`, each block `0 .. 1000` |
| blackouts `Q` | `1 <= Q <= 1000` |
| limit `K` | `1 <= K <= 1000` |
| judge limits | 0.200 s - 0.600 s, 50000 B source, 1536 MB |

Sample in, sample out:

```
3 3 2 20
1 2 3
4 5 6
7 8 9
1 1 3 3
1 1 2 2
```

```
4
```

## Idea

Two independent phases.

1. **Rectangle residents in `O(1)`.** Build a 2D prefix table `prefix[i][j]`, the sum of the `i x j` top-left corner, so any query rectangle is four table lookups.
2. **Choose blackouts.** Each blackout is an item with weight = its residents and value = its area. Keep the subset whose total weight is at most `K` and whose total area is largest: a 0/1 knapsack over `Q` items and capacity `K`, one `long long` array `best[0 .. K]`.

The answer is `best[K]`.

## Why It Works

The prefix identity

```
sum(top, left, bottom, right)
  = prefix[bottom][right] - prefix[top-1][right]
  - prefix[bottom][left-1] + prefix[top-1][left-1]
```

counts exactly the rectangle cells: the two lower strips are removed from the full corner and their overlap is added back once.

The knapsack invariant is that after processing the first `k` queries, `best[c]` is the maximum total area obtainable from those queries with total residents at most `c`. Updating capacities downward keeps `best[c - weight]` from already containing item `k`, so each blackout is used at most once. `best` starts all zero and every candidate only raises a cell, so the invariant holds inductively and `best[K]` is the optimum.

Both the residents and the accumulated area can reach `4 * 10^9`, past the 32-bit signed range, so the prefix table, item weights and `best` are all `long long`.

## Code

**2D prefix table.** One flat `long long` array of `(N + 1) * (M + 1)` cells; each row keeps a running sum.

```cpp
        for (int j = 1; j <= columns; ++j) {
            int people = 0;
            if (!next_int(people)) {
                return 0;
            }
            row_sum += people;
            current[j] = above[j] + row_sum;
        }
```

**Rectangle query.** Four prefix lookups per blackout.

```cpp
        const long long people =
            prefix[static_cast<std::size_t>(bottom) * stride + right]
            - prefix[static_cast<std::size_t>(top - 1) * stride + right]
            - prefix[static_cast<std::size_t>(bottom) * stride + (left - 1)]
            + prefix[static_cast<std::size_t>(top - 1) * stride + (left - 1)];
```

**0/1 knapsack sweep.** Descending capacities; rectangles heavier than `K` are skipped.

```cpp
        for (int capacity = limit; capacity >= static_cast<int>(people); --capacity) {
            const long long candidate = best[static_cast<std::size_t>(capacity - people)] + area;
            if (candidate > best[static_cast<std::size_t>(capacity)]) {
                best[static_cast<std::size_t>(capacity)] = candidate;
            }
        }
```

Input uses a buffered `fread` reader because `N * M` reaches four million values.

## Complexity

| phase | time | space |
|---|---|---|
| read matrix and build prefix | `O(N * M)` | `O(N * M)` 64-bit cells |
| rectangle sums | `O(Q)` | `O(1)` extra |
| knapsack | `O(Q * K)` | `O(K)` 64-bit cells |

| measure | Big O |
|---|---|
| time | `O(N * M + Q * K)` |
| space | `O(N * M + K)` |

With the bounds this is at most `4 * 10^6 + 10^6` elementary steps.
