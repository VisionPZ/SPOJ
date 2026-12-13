# TOURIST - Tourist (SPOJ)

<https://www.spoj.com/problems/TOURIST/>

## Problem

A tourist walks from the north-west corner of a `W x H` grid to the south-east corner using only east and south moves, then walks back using only north and west moves. Cells are walkable `.`, interesting `*` or blocked `#`; an interesting location visited twice counts once. Maximize the number of interesting locations visited.

| item | bound |
|---|---|
| cases | at most 20 per file |
| W, H | 2 to 100 |
| grid characters | `.`, `*`, `#` |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
9 7
*........
.....**#.
..**...#*
..####*#.
.*.#*.*#.
...#**...
*........
5 5
.*.*.
*###.
*.*.*
.###*
.*.*.
```

Output:

```
7
8
```

## Idea

Reversing the return walk turns the round trip into two monotone paths from the start to the end, so walk both paths at the same time: one step per path per anti-diagonal. After `s` steps a walker on row `r` stands on column `s - r`, so the pair of rows `(r1, r2)` is the whole state. Add the star of each cell once, and only once when both walkers share a cell, then take the best of the four predecessor pairs.

## Why It Works

1. The return walk reversed is a second monotone path from start to end, and any two such paths can be walked as a round trip, so both formulations have the same optimum.
2. Every path crosses each anti-diagonal exactly once, so after `s` steps both walkers are on anti-diagonal `s` and their columns follow from their rows.
3. A location is visited by the round trip exactly when one of the two paths contains it; adding `firstGain` plus the second cell's star only when `second != first` counts every interesting location once.
4. Each state is reached from one of four predecessors (neither walker moved down, either one, or both), and steps are processed in increasing order, which fills the table in dependency order.
5. States on blocked cells are skipped, so every counted path stays inside walkable area.

| term | meaning |
|---|---|
| `current[first][second]` | best star count with walkers on rows `first` and `second` |
| `gain` | stars on the two current cells, counted once when they coincide |
| `step` | anti-diagonal index, `row + column` |

## Code

```cpp
      const int lowest = std::max(0, step - (width - 1));
      const int highest = std::min(height - 1, step);
```

```cpp
          int best = currentRow[second];
          if (second > 0 && currentRow[second - 1] > best) best = currentRow[second - 1];
          if (previousRow != nullptr) {
            if ((*previousRow)[second] > best) best = (*previousRow)[second];
            if (second > 0 && (*previousRow)[second - 1] > best) best = (*previousRow)[second - 1];
          }
```

```cpp
    std::printf("%d\n", current[height - 1][height - 1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O((H + W) * H^2) | O(H^2) |

| measure | Big O |
|---|---|
| time | linear in the anti-diagonal count, quadratic in the row count |
| space | quadratic in the row count |
