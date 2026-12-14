# WAGE - Wood, Axe and Grass (SPOJ)

<https://www.spoj.com/problems/WAGE/>

## Problem

A grid holds one of three life forms: Woods (`W`), Axe (`A`) or Grass (`G`). Each day, every pair of differing forms in cells that share a side fights. Woods beat Axe, Axe beat Grass, Grass beat Woods. The winner takes the loser's cell and the loser leaves it. Report the grid after `n` days.

Input: `t`, then per case `r c n`, then `r` lines of `c` characters. Output: `r` lines of `c` characters per case, with no blank lines between cases.

| item | bound |
|---|---|
| test cases `t` | unbounded in the statement |
| rows `r`, columns `c` | 100 each |
| days `n` | 100 |
| judge time / memory | 1 s / 1536 MB |

Sample input:

```
2
3 3 1
WWW
WAW
WWW
3 4 2
WAGW
AGWA
GWAG
```

Sample output:

```
WWW
WWW
WWW
WWWA
WWAG
WAGW
```

## Idea

Each war is one cell taking over another, like rock-paper-scissors on a board. A cell only loses to one form: the form that beats it. Woods beat Axe, Axe beat Grass, Grass beat Woods, so every form has exactly one predator. A cell with a predator next to it becomes that predator; every other cell keeps its form. One day is one pass over the grid, and `n` days is `n` passes.

## Why It Works

1. In a war between two forms, the winner writes its form into the loser's cell and the loser leaves that cell.
2. A cell can lose to several neighbors, but all of them are its predator: a form has exactly one predator.
3. A cell that wins a war keeps its own cell and takes the loser's cell. That loser's cell is handled at its own position, where the winner is a neighbor.
4. So the final form of a cell is its predator when a predator is adjacent, and its own form otherwise. The rule reads the old grid for every cell, so all wars of a day resolve at once.
5. Two buffers alternate: the next day reads one and writes the other. A day that changes nothing ends the simulation early, since later days repeat it.

Worked example on the second sample case:

```
day 0      day 1      day 2
W A G W    W W A G    W W W A
A G W A    W A G W    W W A G
G W A G    A G W A    W A G W
```

The day-2 grid is the sample output `WWWA / WWAG / WAGW`.

## Code

Predator of each form:

```cpp
char predatorOf(char cell) {
  if (cell == 'W') return 'G';
  if (cell == 'A') return 'W';
  return 'A';
}
```

One cell, one day: become the predator when any of the four neighbors is the predator.

```cpp
          char cell = current[row][column];
          char predator = predatorTable[static_cast<unsigned char>(cell)];
          bool beaten = (current[row - 1][column] == predator) |
                        (current[row + 1][column] == predator) |
                        (current[row][column - 1] == predator) |
                        (current[row][column + 1] == predator);
          char updated = beaten ? predator : cell;
```

Two buffers alternate. The pad row and column hold `.`, so no boundary test runs inside the cell loop.

```cpp
    char (*current)[maxSide + 2] = grid;
    char (*next)[maxSide + 2] = nextGrid;
```

```cpp
      char (*swap)[maxSide + 2] = current;
      current = next;
      next = swap;
```

## Complexity

| phase | time | space |
|---|---|---|
| one day | O(r·c) | O(r·c) |
| one case | O(n·r·c) | O(r·c) |
| all cases | O(t·n·r·c) | O(r·c) |

| measure | Big O |
|---|---|
| time | O(t·n·r·c) |
| space | O(r·c) |

A naive version that rebuilds a new grid each day has the same order; the alternating buffers remove the daily copy and the early stop cuts stable cases short.
