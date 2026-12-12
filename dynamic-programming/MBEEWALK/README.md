# MBEEWALK - Bee Walk (SPOJ)

<https://www.spoj.com/problems/MBEEWALK/>

## Problem

A bee larva sits in one hexagonal cell of a large honeycomb. Each step it creeps into one of the six cells that share an edge with its cell. For each given n, count the walks of exactly n steps that finish in the starting cell.

| item | bound |
|---|---|
| cases | first line T, then one n per line |
| n | 1 to 14 |
| time limit | 1 s |
| source limit | 50000 bytes |

The sample input describes two cases, n = 2 and n = 4:

```
2
2
4
```

The sample output is one line per case:

```
6
90
```

## Idea

The honeycomb cell graph is a triangular lattice: every cell has six neighbors, so a walk is a sequence of moves on a grid. Instead of listing walks, keep one number per cell: how many walks end there. Start with a single walk at the origin, and for every step add each cell's count to its six neighbors. After fourteen steps the origin's count for each step count is the answer to every possible case, so each test case is a table lookup. The naive way tries all 6^n walks, which is 78 billion at n = 14.

## Why It Works

1. A walk of k+1 steps is a walk of k steps plus one move, so the count at a cell is the sum of the counts at its six neighbors.
2. The table starts with one walk of length 0 at the origin, so induction on k proves every entry exact.
3. The answer for n is the origin's entry after n steps.
4. A walk of at most 14 steps stays within 14 moves of the origin, so a 29x29 grid holds every reachable cell.
5. Counts fit in 64 bits: the answer stays below 2^31 and the table total is at most 6^14.

| term | meaning |
|---|---|
| `closedWalks[step]` | walks that return to the origin after `step` steps |
| `current[x][y]` | walks ending in cell (x, y) after the steps done so far |
| `following[x][y]` | the same table one step later |

For a worked check, at n = 2 the larva picks one of six first moves and must undo it, which gives 6 closed walks. At n = 4 the table gives 90, the sample value.

## Code

One step spreads every cell count to its six neighbors:

```cpp
        for (int direction = 0; direction < 6; direction++) {
          int nextX = x + stepX[direction];
          int nextY = y + stepY[direction];
          if (nextX >= 0 && nextX < span && nextY >= 0 && nextY < span) {
            following[nextX][nextY] += ways;
          }
        }
```

The origin entry after each step is stored for all cases:

```cpp
    closedWalks[step] = current[center][center];
```

Each case prints its stored answer:

```cpp
    std::printf("%lld\n", closedWalks[steps]);
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(14 * 29^2 * 6) | O(29^2) |
| one case | O(1) | O(1) |
| T cases | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) after a constant precompute |
| space | O(1) |

Enumerating walks instead would cost O(6^n) for every case.
