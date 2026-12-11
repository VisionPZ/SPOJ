# WACHOVIA — Bank Robbery (SPOJ)

<https://www.spoj.com/problems/WACHOVIA/>

## Problem

A truck carries at most K weight and the bank holds M bags, each with a weight and a value. Choose bags to maximize the stolen value. Input is N instances; output `Hey stupid robber, you can get P.` per instance.

| item | bound |
|---|---|
| instances N | 1 to 200 |
| truck capacity K | 8 to 1000 |
| bags M | 1 to 50 |
| weight | 8 to 200, value 1 to 25 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
34 5
178 12
30 1
13 7
34 8
87 6
900 1
900 25
100 10
27 16
131 9
132 17
6 5
6 23
56 21
100 25
1 25
25 25
100 2
```

Output:

```
Hey stupid robber, you can get 8.
Hey stupid robber, you can get 25.
Hey stupid robber, you can get 99.
```

## Idea

Classic 0/1 knapsack: `best[c]` is the maximum value using exactly the bags seen so far within capacity c, updated backwards over capacities for each bag.

## Why It Works

1. Processing bags one at a time, either a bag is skipped (old `best[c]`) or taken (`best[c-weight] + value` from the previous bags).
2. Iterating capacities downwards guarantees each bag is used at most once.
3. By induction over bags, `best[c]` is optimal for every capacity, so `best[K]` is the answer.

| term | meaning |
|---|---|
| `best[c]` | max value with capacity c |
| `weight`, `value` | one bag |

## Code

```cpp
      for (int capacityLeft = capacity; capacityLeft >= weight; capacityLeft--) {
        best[capacityLeft] = std::max(best[capacityLeft],
                                     best[capacityLeft - weight] + value);
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one instance | O(M K) | O(K) |

| measure | Big O |
|---|---|
| time | O(M K) per instance |
| space | O(K) |
