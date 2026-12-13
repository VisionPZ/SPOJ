# ROBOTGRI - Robot Grid (SPOJ)

<https://www.spoj.com/problems/ROBOTGRI/>

## Problem

A robot sits in the top-left corner of an n x n grid of walkable `.` and blocked `#` cells and wants the bottom-right corner. Count the paths that use only right and down moves, modulo 2^31 - 1. If no such path exists but a path exists when up and left moves are allowed, print `THE GAME IS A LIE`; if the goal is unreachable even then, print `INCONCEIVABLE`.

| item | bound |
|---|---|
| n | 2 to 1000 |
| grid | n x n characters, `.` or `#` |
| start and goal | always walkable |

Sample (as published on SPOJ):

```
.....
#..#.
#..#.
...#.
.....
```

Output:

```
6
```

## Idea

A monotone path count is the classic grid DP: `dp[i][j] = dp[i-1][j] + dp[i][j-1]` over walkable cells, reduced modulo 2^31 - 1. The second question is pure connectivity: if the modular count is zero, a flood fill over the four directions decides between `THE GAME IS A LIE` and `INCONCEIVABLE`.

## Why It Works

1. Every right/down path into a cell enters from above or from the left, and those two sets are disjoint, so the sum counts each path exactly once.
2. Reduction modulo 2^31 - 1 is applied after every addition, so a 64-bit path total never has to be stored.
3. A modular zero does not prove absence of paths, so reachability is tracked separately with a boolean rolling-row pass; only when it is false is the answer a phrase.
4. Four-directional connectivity is an equivalence relation on walkable cells, so one flood fill from the start decides whether the goal is in the same component.
5. The grid dimensions are read from the first token when it is numeric and from the row count otherwise, which covers both the statement format and the sample as printed.

## Code

```cpp
                    const uint32_t from_up = (i > 0) ? dp_prev[j] : 0;
                    const uint32_t from_left = (j > 0) ? dp_cur[j - 1] : 0;
                    value = from_up + from_left;
                    if (value >= MOD) {
                        value -= MOD;
                    }
```

```cpp
    if (monotone) {
        printf("%u\n", static_cast<unsigned>(dp_prev[n - 1]));
    } else if (connected) {
        printf("THE GAME IS A LIE\n");
    } else {
        printf("INCONCEIVABLE\n");
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| reachability DP | O(n^2) | O(n) |
| path-count DP | O(n^2) | O(n) |
| four-direction flood fill | O(n^2) | O(n^2) |

| measure | Big O |
|---|---|
| time | O(n^2) |
| space | O(n^2) |
