# CUBARTWK - Cubist Artwork (SPOJ)

<https://www.spoj.com/problems/CUBARTWK/>

## Problem

A w x d grid of unit cells holds stacks of unit cubes. The front view lists the maximum stack height h_i of each column, the side view lists the maximum stack height s_j of each row. For each dataset, output the minimum number of cubes consistent with both views. Datasets repeat until `0 0`.

| item | bound |
|---|---|
| w, d | 1 to 10 |
| heights | 1 to 20 |
| datasets | until `0 0` |

Sample:

```
5 5
1 2 3 4 5
1 2 3 4 5
0 0
```

Output:

```
15
```

## Idea

Start from `sum(h) + sum(s)`: every column must contain its front height somewhere and every row must contain its side height somewhere. A single cell can witness both a column and a row only when `h_i == s_j`, and it then contributes that shared value once instead of twice. Count occurrences of each height on both sides and pair equal values greedily:

`answer = sum(h) + sum(s) - sum_v v * min(countH[v], countS[v])`

## Why It Works

1. Each column i needs a cell of height `h_i`, so the total is at least `sum(h)`; each row j needs a cell of height `s_j`, so it is at least `sum(s)`.
2. A cell can satisfy both requirements only if its value equals `h_i` and `s_j`, which forces `h_i == s_j`; hence savings come only from matching equal heights.
3. Columns and rows are each used at most once as witnesses, so for value v at most `min(countH[v], countS[v])` matches of value v exist: `answer` is a lower bound.
4. That bound is attained: put `v` in each matched cell, put `h_i` in an unmatched column at a row with `s_j >= h_i`, and `s_j` in an unmatched row at a column with `h_i >= s_j`. Such partners exist because a valid installation exists (all heights share the same maximum). Fill the rest with zero.

| term | meaning |
|---|---|
| `frontCount[v]` | number of columns whose front height is v |
| `sideCount[v]` | number of rows whose side height is v |
| `pairs` | witness cells of height v shared by a column and a row |

## Code

```cpp
    for (int j = 0; j < d; j++) {
      int h;
      if (std::scanf("%d", &h) != 1) return 0;
      sideCount[h]++;
      total += h;
    }
```

```cpp
    for (int v = 1; v <= 20; v++) {
      int pairs = frontCount[v] < sideCount[v] ? frontCount[v] : sideCount[v];
      total -= (long long)v * pairs;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one dataset | O(w + d) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the dataset size |
| space | O(1), two 21-entry counters |
