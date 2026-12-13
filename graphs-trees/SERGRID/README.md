# SERGRID - Grid (SPOJ)

<https://www.spoj.com/problems/SERGRID/>

## Problem

An n × m grid of digits: from a cell holding digit k you jump exactly k cells up, down, left or right, never leaving the grid. Find the minimum number of jumps from the top-left cell to the bottom-right cell, or -1 when no route exists.

| item | bound |
|---|---|
| rows n | 1 to 500 |
| columns m | 1 to 500 |
| digit k | 0 to 9 |

Input: one test case, n and m, then n lines of m digits.

Output: one integer, the minimum move count, or -1.

Sample:

```
5 4
2120
1203
3113
1120
1110
```

Output:

```
6
```

## Idea

Every jump costs one move, so the answer is an unweighted shortest path: expand the start cell, then its neighbors, then theirs, and the first time the target appears its ring number is the minimum. BFS (breadth-first search) does exactly that ring-by-ring walk with a queue, and each cell is expanded at most once, for O(n·m) work. A depth-first search would try every jump order and can revisit cells exponentially; BFS settles each cell once.

## Why It Works

1. The grid is a graph: cells are nodes and every legal jump is an edge of cost one.
2. BFS processes nodes in nondecreasing distance order, so a cell's first label is already its shortest distance.
3. A cell is labeled once, so its digit drives at most four jumps in total.
4. Cells with no route keep distance -1, so the target reports -1 exactly when it is unreachable.

| term | meaning |
|---|---|
| `rows`, `cols` | grid dimensions |
| `grid[cell]` | digit k stored at a cell |
| `distance[cell]` | fewest moves from the start, -1 if unreached |
| `pending` | queue of cells whose jumps are not yet expanded |

Worked example on the sample: `(0,0) → (0,2) → (2,2) → (2,1) → (1,1) → (1,3) → (4,3)` uses six jumps, matching the expected output 6.

## Code

Reading the digits one character at a time skips whitespace, so rows with spaces or CRLF parse the same:

```cpp
    char digit;
    if (std::scanf(" %c", &digit) != 1) return 0;
    grid[index] = digit - '0';
```

The queue starts at the top-left cell, and digit 0 offers no jump:

```cpp
  std::vector<int> distance(cellCount, -1);
  std::queue<int> pending;
  distance[0] = 0;
  pending.push(0);
```

```cpp
    int step = grid[cell];
    if (step == 0) continue;
    int nextRow[4] = {row - step, row + step, row, row};
    int nextCol[4] = {col, col, col - step, col + step};
```

Each unvisited neighbor is labeled and queued exactly once:

```cpp
      int next = nextRow[direction] * cols + nextCol[direction];
      if (distance[next] == -1) {
        distance[next] = distance[cell] + 1;
        pending.push(next);
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| read grid | O(n·m) | O(n·m) |
| BFS | O(n·m) | O(n·m) |
| total | O(n·m) | O(n·m) |

Big O: time O(n·m), space O(n·m), since every cell enters the queue at most once and each expansion checks four directions.
