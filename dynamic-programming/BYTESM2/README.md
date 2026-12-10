# BYTESM2 — Philosophers Stone (SPOJ)

<https://www.spoj.com/problems/BYTESM2/>

## Problem

A grid of h rows and w columns holds 0 to 100 stones per tile. Starting anywhere in the first row, collect the stones of each visited tile and move down one row at a time to the tile directly below, diagonally left, or diagonally right. Maximize the total.

Input is T cases with h w and the grid. Output the best total per case.

| item | bound |
|---|---|
| cases T | 1 to 100 |
| rows, columns | 1 to 100 |
| stones per tile | 0 to 100 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
6 5
3 1 7 4 2
2 1 3 1 1
1 2 2 1 8
2 2 1 5 3
2 1 4 4 4
5 2 7 5 1
```

Output:

```
32
```

## Idea

Row by row, `best[x]` is the largest total ending at column x of the previous row. For each tile, add its stones to the best of the three reachable columns above it. The answer is the largest value in the last row.

## Why It Works

1. Any path enters a tile from directly above, upper left, or upper right, so the recurrence covers every path.
2. Taking the maximum over those three keeps the best path to each tile.
3. The first row has no predecessor, so it starts as itself.
4. The answer is the maximum over the last row because the path may end in any column.

| term | meaning |
|---|---|
| `previous` | best totals of the row above |
| `row` | best totals of the current row |
| `answer` | maximum over the last row |

## Code

**One row of the DP.** Each tile extends the best of its three upper neighbours.

```cpp
    for (int y = 0; y < height; y++) {
      for (int x = 0; x < width; x++) {
        if (std::scanf("%d", &row[x]) != 1) return 0;
        int best = previous[x];
        if (x > 0) best = std::max(best, previous[x - 1]);
        if (x + 1 < width) best = std::max(best, previous[x + 1]);
        row[x] += best;
      }
      for (int x = 0; x < width; x++) previous[x] = row[x];
    }
```

**The final answer.** The best ending column of the last row.

```cpp
    int answer = 0;
    for (int x = 0; x < width; x++) answer = std::max(answer, previous[x]);
    std::printf("%d\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(h w) | O(w) |
| all cases | O(sum h w) | O(w) |

| measure | Big O |
|---|---|
| time | linear in the number of tiles |
| space | two rows |
