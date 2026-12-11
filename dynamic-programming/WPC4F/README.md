# WPC4F - Through the Grid (SPOJ)

<https://www.spoj.com/problems/WPC4F/>

## Problem

Mario crosses an alley of n turtles. Each turtle is left in one of three states (A, D, B) with a per-state energy cost, and two neighboring turtles may not share a state. Minimize the total energy.

| item | bound |
|---|---|
| cases T | up to 5 |
| turtles n | up to 20 |
| per-state cost | 0 to 1000 |

Sample:

```
2
3
0 1 2
1 4 8
9 2 5
4
10 10 10
2 4 9
12 7 10
6 6 6
```

Output:

```
4
25
```

## Idea

The alley is a grid of n rows (turtles) and 3 columns (states), and consecutive rows may not use the same column. Let `dp[c]` be the minimum total cost for the rows processed so far when the last turtle is in state `c`. Each new row updates it as `next[c] = cost[c] + min(dp[p] for p != c)`. The answer is `min(dp)` after the last row.

## Why It Works

1. Any legal assignment is a path through the grid that changes column between consecutive rows, and its cost is the sum of the chosen cells.
2. `dp[c]` is exactly the cheapest legal assignment for the processed prefix ending in column `c`, by induction over the rows.
3. The transition keeps every column change legal, and every legal prefix ending in `c` extends some legal prefix ending in `p != c`, so no candidate is dropped.
4. Costs are non-negative, so the cheapest prefix is always the right base for an extension, and `min(dp)` at the end is the global optimum.

| term | meaning |
|---|---|
| `dp[c]` | best cost of the prefix ending in state c |
| `next[c]` | same value after one more turtle |
| `firstRow` | no prior row, so all three states are free |

## Code

```cpp
        int next[3];
        for (int column = 0; column < 3; column++) {
          int best = kInfinity;
          for (int previous = 0; previous < 3; previous++) {
            if (previous != column) best = std::min(best, dp[previous]);
          }
          next[column] = best + cost[column];
        }
```

```cpp
      if (std::scanf("%d %d %d", &cost[0], &cost[1], &cost[2]) != 3) return 0;
```

```cpp
    int answer = 0;
    if (!firstRow) answer = std::min(dp[0], std::min(dp[1], dp[2]));
    std::printf("%d\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of turtles |
| space | constant, three running costs |
