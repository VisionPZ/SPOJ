# BYECAKES - Buy the Cakes (SPOJ)

<https://www.spoj.com/problems/BYECAKES/>

## Problem

For each case of `E F S M E' F' S' M'` (stock of eggs, flour, sugar, milk and the amounts one cake needs), John bakes a whole number of cakes and uses every ingredient exactly. Print how much of each ingredient he must buy. Input ends with eight -1 values.

| item | bound |
|---|---|
| ingredients | 4 per case |
| values | stock 0..1000, recipe 1..1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2 3 4 5 1 1 1 1
3 6 9 0 1 2 3 4
-1 -1 -1 -1 -1 -1 -1 -1
```

Output:

```
3 2 1 0
0 0 0 12
```

## Idea

The number of cakes must be at least `ceil(stock / recipe)` for every ingredient, so take the maximum of those ceilings, then buy `cakes * recipe - stock` of each.

## Why It Works

1. Making c cakes needs `c * recipe` of each ingredient, which must cover the stock.
2. The smallest such c is the maximum of the per-ingredient ceilings.
3. Buying the difference leaves nothing over, which is exactly John's requirement.

| term | meaning |
|---|---|
| `have` | current stock |
| `need` | recipe per cake |
| `cakes` | number of cakes made |

## Code

```cpp
    int cakes = 0;
    for (int index = 0; index < 4; index++) {
      const int required = (have[index] + need[index] - 1) / need[index];
      if (required > cakes) cakes = required;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(input cases) |
| space | O(1) |
