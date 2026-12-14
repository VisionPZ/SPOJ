# ESCJAILA - Escape the Jail (SPOJ)

<https://www.spoj.com/problems/ESCJAILA/>

## Problem

Harry stands in an N x M prison grid (N, M up to 100). Cells are empty (`.`), walls (`W`), doors (`D`), opening buttons (`O`) and closing buttons (`C`), and exactly one cell holds Harry (`H`). All doors start closed; stepping on `O` opens every door, stepping on `C` closes every door, and a closed door cannot be entered. Harry escapes by standing on a border cell and taking one extra step out. For each test case print the minimum number of steps, or -1. Input is a sequence of cases terminated by `-1 -1`.

| item | bound |
|---|---|
| N, M | 1 to 100 |
| test cases | until `-1 -1` |

Sample:

```
3 7
WWWWWWW
DH..OCD
WWWWWWW
-1 -1
```

Output:

```
8
```

## Idea

A shortest path in a graph whose node is `(row, column, doors)` and whose edges are single moves. Doors is one bit: entering `O` sets it, entering `C` clears it, entering `D` is allowed only while it is set. A BFS from Harry's cell expands every node once; the first border node popped is the nearest escape, and its distance plus one step out is the answer.

## Why It Works

1. The future of the walk depends only on the cell and whether doors are open, so the 2*N*M triples are a complete state.
2. Every move costs one, so BFS visits states in nondecreasing distance.
3. A border state at distance d escapes in exactly d+1 steps, and no other state escapes sooner.
4. If BFS exhausts the reachable states, no border cell is reachable and the answer is -1.

| term | meaning |
|---|---|
| `doors` | 1 while doors are open, 0 while closed |
| `steps` | BFS distance of the state |

## Code

```cpp
        const char target = grid[nextRow][nextColumn];
        if (target == 'W') continue;
        if (target == 'D' && doors == 0) continue;
        int nextDoors = doors;
        if (target == 'O') nextDoors = 1;
        if (target == 'C') nextDoors = 0;
```

```cpp
      if (row == 0 || row == rows - 1 || column == 0 || column == columns - 1) {
        answer = steps + 1;
        break;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N*M) | O(N*M) |

| measure | Big O |
|---|---|
| time | linear in the grid size, twice per cell |
| space | 2*N*M distances |
