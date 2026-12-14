# DCEPC706 - Party (SPOJ)

<https://www.spoj.com/problems/DCEPC706/>

## Problem

Three people live at cells marked `1`, `2` and `3` in an M x N grid. They may step north, south, east or west onto passable cells (`.` or a house), wait, and meet anywhere passable, including outside the grid, which is entirely passable. Walls (`#`) block movement. Find the minimum time at which all three can stand on the same point.

| item | bound |
|---|---|
| cases T | up to 10 |
| M, N | 1 to 200 |
| houses | exactly one `1`, one `2`, one `3` per case |

Sample:

```
1
4 4
#...
.2#.
..#3
1..#
```

Output:

```
4
```

## Idea

Meeting time at a point p is the largest of the three shortest-path distances from the houses to p, so the answer is the minimum of that maximum over all passable p. Three breadth-first searches, one per house, compute every distance.

The grid is first surrounded by one ring of passable cells, which represents the outside world. The ring is enough: any meeting point farther outside can be projected onto the ring, and that projection is no farther from any exit point, so it never increases the meeting time.

## Why It Works

1. In an unweighted grid, BFS from a source labels each reachable cell with its exact shortest-path distance, since cells are settled in nondecreasing distance order.
2. A meeting is possible at p exactly when p is passable and all three distances are finite; all three can arrive by time `max(d1, d2, d3)` and one of them cannot arrive sooner.
3. Outside the grid is connected, and the shortest route between two ring cells stays in the ring, so BFS on the extended grid gives the true outside distances.
4. For a meeting point p beyond the ring, clamping p to the ring keeps every exit-to-p distance at most what it was, so an optimal meeting always exists inside the extended grid.

| term | meaning |
|---|---|
| `kUnreachable` | sentinel distance for cells no BFS reaches |
| `distanceTo[house][cell]` | shortest distance from one house to a cell |

## Code

```cpp
void search(int rowCount, int columnCount, int source, int house) {
  int cellCount = rowCount * columnCount;
  for (int cell = 0; cell < cellCount; cell++) distanceTo[house][cell] = kUnreachable;
  distanceTo[house][source] = 0;
```

```cpp
    int rows = rowCount + 2;
    int columns = columnCount + 2;
```

```cpp
      int meeting = 0;
      for (int house = 0; house < 3; house++)
        if (distanceTo[house][cell] > meeting) meeting = distanceTo[house][cell];
      if (meeting < best) best = meeting;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(M N) | O(M N) |
| all cases | O(T M N) | O(M N) |

| measure | Big O |
|---|---|
| time | linear in the grid |
| space | one distance table per house |
