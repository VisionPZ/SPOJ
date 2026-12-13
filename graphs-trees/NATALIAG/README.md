# NATALIAG - Natalia's maze (SPOJ)

<https://www.spoj.com/problems/NATALIAG/>

## Problem

A rectangular maze of M rows and N columns is given. Each cell is open (`O`), closed (`*`), the entrance (`$`) or the destination (`#`). Natalia moves one cell north, south, east or west at a time and never enters a closed cell. For each maze, report the minimum number of steps from the entrance to the destination, or `-1` when no route exists.

Input: T test cases. Each case starts with M and N, then M rows of N characters.
Output: one line per case with the minimum step count or `-1`.

| item | bound |
|---|---|
| cases T | 1 to 100 |
| rows M | 1 to 100 |
| columns N | 2 to 100 |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample:

```
2
3 3
$OO
***
OO#
3 3
$*#
O*O
OOO
```

Output:

```
-1
6
```

## Idea

Picture a drop of water spreading one ring at a time through every open cell: the first ring that reaches the destination is the shortest route. That is breadth-first search (BFS) on the maze, with each open cell as a node and each side-by-side pair as an edge.

A queue holds the frontier of cells at the current distance. Each cell enters the queue once, so one maze costs O(M·N) work. Enumerating every route instead grows exponentially, because the number of walks through an open grid explodes with the step count.

## Why It Works

The maze is an unweighted graph: every move costs one step.

1. BFS visits cells in nondecreasing distance order, so the destination leaves the queue with its final distance.
2. The first visit of a cell is its shortest distance; any later route is longer.
3. Walls are never enqueued, so every queued cell is reachable.
4. If the queue empties before the destination is reached, no route exists.

| term | meaning |
|---|---|
| `distance[row][col]` | steps from the entrance, `-1` when unvisited |
| `queueRow`, `queueCol` | the FIFO frontier |
| `base` | distance of the cell being expanded |

Worked example on a small maze:

```
$OO*
O*OO
OOO#
```

The distance table BFS fills:

```
0 1 2 *
1 * 3 4
2 3 4 5
```

The destination sits at distance 5.

## Code

Checking every scanner call keeps a truncated input from running on stale values:

```cpp
      char line[128];
      if (std::scanf("%127s", line) != 1) return 0;
```

Expanding one cell: bounds first, then the wall test, then the visited test:

```cpp
      for (int direction = 0; direction < 4; direction++) {
        int nextRow = row + rowStep[direction];
        int nextCol = col + colStep[direction];
        if (nextRow < 0 || nextRow >= rows || nextCol < 0 || nextCol >= cols) continue;
        if (grid[nextRow][nextCol] == '*') continue;
        if (distance[nextRow][nextCol] != -1) continue;
        distance[nextRow][nextCol] = base + 1;
```

An unreachable destination keeps its `-1`:

```cpp
    int answer = -1;
    if (goalRow >= 0) answer = distance[goalRow][goalCol];
    std::printf("%d\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one maze | O(M·N) | O(M·N) |
| all cases | O(sum of M·N) | O(M·N) |

The Big O is O(M·N) per maze. The naive walk enumeration is exponential in the number of steps, so BFS wins by never revisiting a cell.
