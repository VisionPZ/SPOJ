# MICEMAZE — Mice and Maze (SPOJ)

<https://www.spoj.com/problems/MICEMAZE/>

## Problem

A directed maze has N cells (at most 100), M one-way passages with travel times, an exit cell E and a time limit T. One mouse starts in every cell and always takes a shortest path to E. Count the mice that reach the exit within T.

Input is N, E, T, then M and M lines `a b cost`.

| item | bound |
|---|---|
| cells N | up to 100 |
| connections M | many |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4
2
1
8
1 2 1
1 3 1
2 1 1
2 4 1
3 1 1
3 4 1
4 2 1
4 3 1
```

Output:

```
3
```

## Idea

Reverse every passage and run Dijkstra from the exit. The distance to a cell in the reversed graph is exactly the shortest time from that cell to the exit in the original one. Count cells whose distance is at most T.

## Why It Works

1. A path from cell c to E becomes a path from E to c when every edge is reversed.
2. Dijkstra computes exact shortest times because all costs are nonnegative.
3. The mouse in a cell escapes exactly when its shortest time is at most T, and the mouse at the exit escapes with time 0.

| term | meaning |
|---|---|
| `reversed[to]` | passages entering `to`, used backwards |
| `distance` | shortest time from the exit |
| `pending` | min-heap of (time, cell) |

## Code

```cpp
    for (const Connection &connection : reversed[current.second]) {
      const int candidate = current.first + connection.cost;
      if (candidate < distance[connection.target]) {
        distance[connection.target] = candidate;
        pending.push({candidate, connection.target});
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| Dijkstra | O((N + M) log N) | O(N + M) |

| measure | Big O |
|---|---|
| time | O((N + M) log N) |
| space | O(N + M) |
