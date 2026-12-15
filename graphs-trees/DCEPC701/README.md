# DCEPC701 - The Amazing Maze (SPOJ)

<https://www.spoj.com/problems/DCEPC701/>

## Problem

A rectangular maze of M by N cells holds walls (`#`) and walking cells (`.`). Each wall turns into a walking cell at a given time, and a walk takes 1 unit of time between adjacent cells; waiting is allowed. Given the opening time of every cell and the positions of Nikka and Chintu, find the minimum time to reach Chintu.

| item | bound |
|---|---|
| cases T | up to 10 |
| M, N | up to 200 |
| wall opening time | 1 to 10000 |
| coordinates | 0 to M-1, 0 to N-1 |

Sample:

```
2
1 5
..#..
0 0 1 0 0
0 0
0 4
3 3
.##
##.
##.
0 1 2
3 4 0
6 7 0
0 0
2 2
```

Output:

```
4
4
```

## Idea

Run Dijkstra over cells where the label of a cell is the earliest arrival time. Reaching a neighbour at time `arrival + 1` is only possible once the neighbour is walkable, so its arrival is `max(arrival + 1, openTime)`. A min-heap always expands the cell with the smallest arrival time.

## Why It Works

1. Waiting is free, so an earlier arrival at a cell can mimic every later one; the earliest arrival dominates.
2. The arrival time `max(arrival + 1, openTime)` is non-decreasing in `arrival`, so relaxing with the earliest label is optimal (FIFO network).
3. Dijkstra pops labels in increasing order, so each popped cell is final and the first pop of the target is the answer.
4. Every wall opens by time 10000, so the whole grid is connected eventually and the target is always reached.

| term | meaning |
|---|---|
| `arrival` | earliest time the current cell is reached |
| `openTime` | time the cell becomes walkable |
| `dist` | best known arrival per cell |

## Code

```cpp
        int nextArrival = arrival + 1;
        if (nextArrival < openTime[nextRow][nextCol]) {
          nextArrival = openTime[nextRow][nextCol];
        }
        if (nextArrival < dist[nextRow][nextCol]) {
          dist[nextRow][nextCol] = nextArrival;
          pending.push(State(nextArrival, nextRow * cols + nextCol));
        }
```

```cpp
      State current = pending.top();
      pending.pop();
      int arrival = current.first;
      int row = current.second / cols;
      int col = current.second % cols;
      if (arrival != dist[row][col]) continue;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(MN log(MN)) | O(MN) |

| measure | Big O |
|---|---|
| time | O(T * MN log(MN)) |
| space | O(MN) |
