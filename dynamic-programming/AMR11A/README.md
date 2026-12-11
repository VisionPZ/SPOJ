# AMR11A - Magic Grid (SPOJ)

<https://www.spoj.com/problems/AMR11A/>

## Problem

Harry walks from the top-left to the bottom-right of an R by C grid (both up to 500) moving only right or down. Each cell adds its value to his strength, and his strength must stay strictly positive. Find the minimum starting strength.

| item | bound |
|---|---|
| cases T | up to 5 |
| R, C | 2 to 500 |
| cell value | -1000 to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
2 3
0 1 -3
1 -2 0
2 2
0 1
2 0
3 4
0 -2 -3 1
-1 4 0 -2
1 -2 -3 0
```

Output:

```
2
1
2
```

## Idea

Work backwards: `need[i][j]` is the minimum strength required on entering cell (i, j). After entering, the best continuation is the cheaper of the two neighbours, so `need[i][j] = max(1, min(need[i+1][j], need[i][j+1]) - value[i][j])`.

## Why It Works

1. A path enters a cell and then continues either right or down, so the requirement is the better neighbour's requirement minus the cell's gain.
2. The maximum with 1 enforces positive strength after the cell.
3. The base case at the destination is `max(1, 1 - value)`.
4. Filling from the bottom-right uses only already computed cells, so `need[1][1]` is the answer.

| term | meaning |
|---|---|
| `grid` | cell values |
| `need` | minimum required strength |

## Code

```cpp
    for (int row = rows - 1; row >= 1; row--) {
      for (int column = columns - 1; column >= 1; column--) {
        const long long following = need[row + 1][column] < need[row][column + 1]
            ? need[row + 1][column] : need[row][column + 1];
        need[row][column] = following - grid[row][column];
        if (need[row][column] < 1) need[row][column] = 1;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(R C) | O(R C) |

| measure | Big O |
|---|---|
| time | O(R C) per case |
| space | O(R C) |
