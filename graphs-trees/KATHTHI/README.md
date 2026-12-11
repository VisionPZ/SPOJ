# KATHTHI - Grid escape (SPOJ)

<https://www.spoj.com/problems/KATHTHI/>

## Problem

In an R by C grid of lowercase cells, moving to an adjacent cell of the same letter is free, otherwise it costs one guard. Find the minimum cost from (0,0) to (R-1,C-1), for up to 10 grids of up to 1000 by 1000.

| item | bound |
|---|---|
| cases t | up to 10 |
| rows, columns | 2 to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4
2 2
aa
aa
2 3
abc
def
6 6
akaccc
aaacfc
amdfcc
aokhdd
zyxwdp
zyxwdd
5 5
abbbc
abacc
aaacc
aefci
cdgdd
```

Output:

```
0
3
2
2
```

## Idea

0-1 breadth-first search: a deque holds cells, free moves go to the front and guard moves to the back, and a distance grid keeps the best cost per cell. The deque order keeps distances nondecreasing, exactly like Dijkstra on 0/1 weights.

## Why It Works

1. Edge costs are only 0 or 1, so the deque maintains the frontier in nondecreasing distance.
2. A cell is relaxed only when a strictly smaller cost is found.
3. The first time the target is settled its distance is minimal.
4. Each cell enters a bounded number of times, so the work is linear in the grid.

| term | meaning |
|---|---|
| `grid` | the prison map |
| `distance` | best guards killed per cell |
| `pending` | the 0-1 deque |

## Code

```cpp
        const int cost = grid[nextRow][nextColumn] != grid[row][column] ? 1 : 0;
        const int candidate = distance[row][column] + cost;
        if (distance[nextRow][nextColumn] != -1 && distance[nextRow][nextColumn] <= candidate) continue;
        distance[nextRow][nextColumn] = candidate;
        if (cost == 0) {
          pending.push_front({nextRow, nextColumn});
        } else {
          pending.push_back({nextRow, nextColumn});
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one grid | O(R C) | O(R C) |

| measure | Big O |
|---|---|
| time | O(R C) per grid |
| space | O(R C) |
