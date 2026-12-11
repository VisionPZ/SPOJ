# MAKEMAZE - Validate the Maze (SPOJ)

<https://www.spoj.com/problems/MAKEMAZE/>

## Problem

A maze is an m by n grid of `#` walls and `.` spaces. It is valid when exactly two openings exist on the border (an entry and an exit) and a path connects them. Answer `valid` or `invalid` per maze.

| item | bound |
|---|---|
| cases t | up to 10000 |
| m, n | up to 20 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
6
4 4
####
#...
#.##
#.##
...
```

Output:

```
valid
valid
invalid
valid
invalid
invalid
```

## Idea

Collect the border cells that are `.`. If there are not exactly two, the maze is invalid. Otherwise run a breadth-first search from one opening and check whether the other is reached.

## Why It Works

1. A maze with a single entry and exit has exactly two border openings; more or fewer invalidate it.
2. The search explores every cell reachable through `.` cells with four-direction moves.
3. Reaching the other opening is equivalent to a path between them.

| term | meaning |
|---|---|
| `openings` | border `.` cells |
| `visited` | cells reached by the search |

## Code

```cpp
    for (int direction = 0; direction < 4; direction++) {
      const int nextRow = current.first + dr[direction];
      const int nextColumn = current.second + dc[direction];
      if (nextRow < 0 || nextRow >= rows || nextColumn < 0 || nextColumn >= columns) continue;
      if (visited[nextRow][nextColumn] || grid[nextRow][nextColumn] != '.') continue;
      visited[nextRow][nextColumn] = true;
      pending.push({nextRow, nextColumn});
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one maze | O(m n) | O(m n) |

| measure | Big O |
|---|---|
| time | O(m n) per maze |
| space | O(m n) |
