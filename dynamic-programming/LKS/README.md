# LKS - 0/1 Knapsack (SPOJ)

<https://www.spoj.com/problems/LKS/>

## Problem

K is the knapsack size and N the number of items (K up to 2*10^6, N up to 500), each with a value and a weight. Print the maximum total value with total weight at most K. The answer fits a signed 32-bit integer.

| item | bound |
|---|---|
| K | up to 2000000 |
| N | up to 500 |
| values, weights | up to 10^7 |
| judge limit | 2 s, 1536 MB, 50000 B source |

Sample:

```
10 3
7 3
8 8
4 6
```

Output:

```
11
```

## Idea

One-dimensional 0/1 knapsack: `best[c]` is the maximum value with capacity c, updated backwards for each item. The loop only goes up to the largest reachable capacity so far, which saves work when items are few.

## Why It Works

1. Either an item is skipped (old `best[c]`) or taken once (`best[c-weight] + value` from the previous items).
2. Iterating capacities downwards guarantees each item is used at most once.
3. The reachable bound never skips a capacity that could still be improved.
4. Taking the maximum over all capacities is the answer.

| term | meaning |
|---|---|
| `best[c]` | max value at capacity c |
| `reachable` | largest capacity touched so far |

## Code

```cpp
    reachable = std::min(capacity, reachable + weight);
    for (int current = reachable; current >= weight; current--) {
      const int candidate = best[current - weight] + value;
      if (candidate > best[current]) best[current] = candidate;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| whole input | O(N K) | O(K) |

| measure | Big O |
|---|---|
| time | O(N K) |
| space | O(K) |
