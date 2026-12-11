# TRIKA - Miroslava's Trika (SPOJ)

<https://www.spoj.com/problems/TRIKA/>

## Problem

Abotrika plays alone on an N x M court and starts at cell (X, Y) holding power P[X][Y]. He moves only right or down, and each cell he enters costs its power P[i][j]. The goal is cell (N, M). Print "Y" and the maximum remaining power when it is at least 0, otherwise "N".

| item | bound |
|---|---|
| N, M | 2 to 20 |
| X, Y | 1 <= X <= N, 1 <= Y <= M |
| P[i][j] | 1 to 99 |

Sample:

```
4 4
1 1
100 55 10 2
20 10 90 1
60 20 22 4
1 30 70 5
```

Output:

```
Y 23
```

Second sample:

```
2 2
1 1
1 55
20 10
```

Output:

```
N
```

## Idea

The remaining power after a path is P[X][Y] minus the sum of the powers of every entered cell, the goal included. Maximizing the remaining power is minimizing that path sum. The table `best[row][column]` holds the best remaining power at a cell, taken from the better of its top and left neighbours and reduced by the cell's own power. Cells above the start row or left of the start column stay unreachable.

## Why It Works

1. Every right/down path starts with the same power P[X][Y], so ranking paths reduces to ranking the sum of the entered cells.
2. Any path reaching (row, column) arrives from (row-1, column) or (row, column-1), so its best value is the maximum of those two predecessor values minus P[row][column].
3. Filling rows from X and columns from Y visits every predecessor first, so the table is correct by induction.
4. `best[N][M]` is the maximum remaining power, and the output rule "Y" for at least 0, "N" otherwise, is applied to it.

## Code

```cpp
    best[x][y] = power[x][y];
```

```cpp
        const long long from =
            std::max(best[row - 1][column], best[row][column - 1]);
```

```cpp
    if (best[n][m] >= 0) {
      std::printf("Y %lld\n", best[n][m]);
    } else {
      std::printf("N\n");
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N*M) | O(N*M) |

| measure | Big O |
|---|---|
| time | O(N*M) |
| space | O(N*M) |
