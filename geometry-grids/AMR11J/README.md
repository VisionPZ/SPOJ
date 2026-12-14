# AMR11J - Goblin Wars (SPOJ)

<https://www.spoj.com/problems/AMR11J/>

## Problem

An R×C magical grid holds one-cell civilizations (lowercase letters), uninhabitable cells (`#`) and free cells (`.`). Every year each civilization expands into all unoccupied adjacent cells; a cell entered by two or more civilizations in the same year becomes a battle cell `*`, and battle cells never expand. Output the grid after expansion stops, with a blank line after each case.

| item | bound |
|---|---|
| cases T | up to 5 |
| rows R | 1 to 500 |
| columns C | 1 to 500 |

Sample input:

```
5
3 5
#####
a...b
#####
3 4
####
a..b
####
3 3
#c#
a.b
#d#
3 3
#c#
...
a.b
3 5
.....
.#.#.
a...b
```

Sample output:

```
#####
aa*bb
#####

####
aabb
####

#c#
a*b
#d#

#c#
acb
a*b

aa*bb
a#.#b
aa*bb
```

## Idea

One multi-source BFS over the grid, seeded with every civilization cell at distance 0. A cell's distance is the year it is first reached. When a later source reaches an already-claimed cell at the same distance with a different owner, the cell becomes `*`. Battle cells are skipped when popped, so they stop expanding.

## Why It Works

1. BFS layers equal years: all cells at distance d are exactly the cells reached in year d.
2. Two different civilizations reaching a cell at the same distance means a simultaneous arrival, which is precisely a battle, so the cell is marked `*`.
3. The queue pops cells in nondecreasing distance, so every claim on a distance-d cell happens before that cell is popped; a `*` cell is then skipped, matching "the civilizations fighting in a particular cell do not try to expand from that cell".
4. Walls, initial letters and battle cells are occupied, so nobody can enter them at a later distance.
5. Every unoccupied neighbour of every reached cell is visited, so expansion continues until no move is possible.

| term | meaning |
|---|---|
| `distance` | first year a cell is reached |
| `owner` | civilization holding the cell, or `*` |

## Code

```cpp
    if (owner[row][col] == '*') continue;
```

```cpp
      int nextDistance = distance[row][col] + 1;
      if (distance[nextRow][nextCol] == -1) {
        distance[nextRow][nextCol] = nextDistance;
        owner[nextRow][nextCol] = owner[row][col];
        pending.push(nextRow * cols + nextCol);
      } else if (distance[nextRow][nextCol] == nextDistance &&
                 owner[nextRow][nextCol] != owner[row][col]) {
        owner[nextRow][nextCol] = '*';
      }
```

```cpp
      } else if (distance[row][col] == -1) {
        std::putchar('.');
      } else {
        std::putchar(owner[row][col]);
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(R·C) | O(R·C) |

| measure | Big O |
|---|---|
| time | O(R·C) per case |
| space | O(R·C) per case |
