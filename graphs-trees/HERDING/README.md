# HERDING - Herding Cats (SPOJ)

<https://www.spoj.com/problems/HERDING/>

## Problem

An n by m grid (up to 1000 each) gives, per cell, the direction a cat heads (N, E, S, W), always inside the city. One trap catches every cat entering its square. Find the minimum number of traps.

| item | bound |
|---|---|
| rows, columns | up to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3 4
SWWW
SEWN
EEEN
```

Output:

```
2
```

## Idea

Each cell points to exactly one other cell, so the grid is a functional graph, and a cat eventually runs around a cycle. One trap per cycle suffices and is necessary, so count the cycles with a colouring walk (0 unseen, 1 on the current path, 2 finished).

## Why It Works

1. Every functional graph ends in a cycle, so one trap per cycle catches all cats in it.
2. A cycle needs its own trap because a cat in it never leaves it.
3. Colouring detects a cycle exactly when the walk re-enters a node marked as on the path.
4. Each cell is visited a constant number of times, so the scan is linear.

| term | meaning |
|---|---|
| `color` | 0 unseen, 1 on path, 2 done |
| `cycles` | number of cycles |

## Code

```cpp
    while (color[node] == 0) {
      color[node] = 1;
      const int row = node / columns;
      const int column = node % columns;
      int nextRow = row;
      int nextColumn = column;
      const char direction = grid[row][column];
      if (direction == 'N') nextRow--;
      else if (direction == 'S') nextRow++;
      else if (direction == 'E') nextColumn++;
      else nextColumn--;
      node = nextRow * columns + nextColumn;
    }
    if (color[node] == 1) cycles++;
```

## Complexity

| phase | time | space |
|---|---|---|
| whole grid | O(n m) | O(n m) |

| measure | Big O |
|---|---|
| time | O(n m) |
| space | O(n m) |
