# MLASERP - Laser Phones (SPOJ)

<https://www.spoj.com/problems/MLASERP/>

## Problem

A pasture is a W x H grid with two cows (`C`), rocks (`*`) and diagonal mirrors (`/`, `\`) that deflect a laser beam by 90 degrees. Find the minimum number of mirrors M that lets the beam travel between the two cows.

| item | bound |
|---|---|
| W, H | 1 to 100 |

Sample:

```
7 8
.......
......C
......*
*****.*
....*..
....*..
.C..*..
.......
```

Output:

```
3
```

## Idea

Split every cell into four states, one per beam heading. Moving one cell forward keeps the heading and costs 0. Changing the heading by 90 degrees is a mirror and costs 1. A 0-1 BFS over `cell x heading` states with a deque gives the fewest mirrors: forward transitions go to the front, turns go to the back.

## Why It Works

1. The beam between two consecutive mirrors is a straight run, so the mirror count equals the number of 90 degree turns along the route.
2. Any route is a walk over grid cells with a heading; the state graph has exactly these moves, with cost 0 for a forward step and cost 1 for a perpendicular turn.
3. A deque keeps states ordered by cost: a 0-cost step is pushed to the front, a 1-cost step to the back, which is Dijkstra for edge weights 0 and 1.
4. All four headings are seeded at the source with cost 0, because the laser needs no mirror to leave the cow, and the answer is the smallest cost over the four headings at the target cow.

| term | meaning |
|---|---|
| `distance[state]` | fewest mirrors to stand on the cell with that heading |
| `pending` | deque of states ordered by cost |

## Code

```cpp
    if (nextRow >= 0 && nextRow < height && nextColumn >= 0 && nextColumn < width &&
        grid[nextRow][nextColumn] != '*') {
      int nextState = ((nextRow * width) + nextColumn) * 4 + direction;
      if (distance[nextState] > cost) {
        distance[nextState] = cost;
        pending.push_front(nextState);
      }
    }
```

```cpp
    for (int turn = 1; turn <= 3; turn += 2) {
      int nextDirection = (direction + turn) % 4;
      int nextState = cell * 4 + nextDirection;
      if (distance[nextState] > cost + 1) {
        distance[nextState] = cost + 1;
        pending.push_back(nextState);
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one grid | O(W x H) | O(W x H) |

| measure | Big O |
|---|---|
| time | O(W x H), four states per cell and O(1) edges per state |
| space | O(W x H) for the distance array and the deque |
