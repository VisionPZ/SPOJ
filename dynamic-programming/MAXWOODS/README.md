# MAXWOODS - Maximum Wood Cutter (SPOJ)

<https://www.spoj.com/problems/MAXWOODS/>

## Problem

A grid of m rows and n columns holds trees (`T`), blocked cells (`#`) and empty cells (`0`). The cutter starts at (0,0) facing right, walks along its row in the direction it faces, and may step one row down, which reverses that direction; it never moves up. It cuts every tree on a visited cell and cannot enter a blocked cell. Maximize the number of trees cut.

| item | bound |
|---|---|
| cases t | 1 to 10 |
| rows m | 1 to 200 |
| columns n | 1 to 200 |

Sample input:

```
4
5 5
0TTTT
T#T#0
#TT#T
T00T0
T0#T0
1 1
T
3 3
T#T
TTT
T#T
1 1
#
```

Sample output:

```
8
1
3
0
```

## Idea

Sweep the rows top to bottom keeping one value per column: the best tree count when the path arrives at that column. Even rows are swept left to right, odd rows right to left, and inside a row a cell also takes the value of the neighbour already swept in that direction. Stepping down keeps the column and hands the value to the next row, whose sweep runs the other way. Blocked cells are skipped, and the answer is the largest value ever reached because the path may stop anywhere.

## Why It Works

1. No move goes up, so each row is entered from the row above, swept once in a fixed direction, and left downward.
2. On an even row a cell is reached from above or from its left neighbour; on an odd row from above or from its right neighbour; the maximum keeps the best partial path per column.
3. A blocked cell is never entered, so its value stays unreachable and cannot seed a path.
4. Every legal path is one sequence of these choices, and the maximum over all cells covers every endpoint.

## Code

```cpp
            if (row % 2 == 0) {
                for (int column = 0; column < columns; ++column) {
                    if (grid[row][column] == '#') continue;
                    int reached = previous[column];
                    if (column > 0) reached = std::max(reached, current[column - 1]);
```

```cpp
                for (int column = columns - 1; column >= 0; --column) {
                    if (grid[row][column] == '#') continue;
                    int reached = previous[column];
                    if (column + 1 < columns) reached = std::max(reached, current[column + 1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(m n) | O(n) |

| measure | Big O |
|---|---|
| time | one pass over the grid |
| space | two row buffers of n values |
