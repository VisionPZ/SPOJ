# MKJUMPS - Making Jumps (SPOJ)

<https://www.spoj.com/problems/MKJUMPS/>

## Problem

A modified chessboard is a stack of rows drawn on a 10 by 10 grid: every row is a run of squares, and every row starts at its own offset from the left edge. A knight starts on the upper-left square. Count the squares it cannot reach while never resting on a square twice.

Input holds several boards. Each board starts with `n`, the row count, then `n` pairs `skip length`: the row begins at column `skip` and holds `length` squares. A line holding `0` ends the input.

Output prints one line per board, numbered from 1, with `square` singular when the count is 1.

| item | bound |
|---|---|
| rows per board | 1 to 10 |
| columns per board | 10 |
| `skip` | 0 to 9 |
| `length` | at least 1 |
| time / memory | 1 s / 1536 MB |
| source | 50000 bytes |

Sample input:

```
7 0 3 0 3 0 4 0 4 1 3 1 7 4 4
3 0 3 0 3 0 3
2 0 1 2 1
0
```

Sample output:

```
Case 1, 4 squares can not be reached.
Case 2, 1 square can not be reached.
Case 3, 0 squares can not be reached.
```

## Idea

One run of the knight is a simple path: squares are vertices, knight moves are edges, and no square repeats. The missed count of a run is the board size minus its length, so the smallest miss comes from the longest simple path. A depth-first search tries every path from the start, and an upper bound cuts a branch as soon as it cannot beat the best path found so far.

Longest path is NP-hard in general. The board holds at most 100 squares, and the bound below is tight enough to keep real boards small.

## Why It Works

1. A run without a repeated square is a simple path, and every simple path is a legal run.
2. The missed count is total - length, so the longest path gives the answer.
3. DFS from the start enumerates every simple path exactly once.
4. Knight moves always switch square color, so the remaining path alternates colors. With `same` and `opposite` leftover squares of the current color and the other color, at most `min(2 * opposite, 2 * same + 1)` squares can follow.
5. A square with one free neighbor can only be the last square of the path, so at most one such square per branch is usable.
6. Both rules overestimate the reachable length, so pruning with them never removes a path that could beat the best.

Worked example, case 1: the board holds 28 squares and the longest run visits 24, so 4 squares stay unvisited.

| term | meaning |
|---|---|
| `bestPath` | longest path found so far |
| `upperBound` | most squares a branch can still add |
| `visited` | squares on the current path |

## Code

Rows are read as an absolute start column and a length:

```cpp
        for (int row = 0; row < rowCount; ++row) {
            if (std::scanf("%d %d", &rowStart[row], &rowLength[row]) != 2) {
                return 0;
            }
        }
```

The color-alternation bound caps what one component can still add:

```cpp
        int same = cellEven ? even : size - even;
        int opposite = size - same;
        int parity = 2 * opposite;
        if (2 * same + 1 < parity) {
            parity = 2 * same + 1;
        }
```

A branch stops when its carried cap cannot beat the best path:

```cpp
    int bound = upperBound(cell);
    if (depth + bound < cap) {
        cap = depth + bound;
    }
    if (cap <= bestPath) {
        return;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one board | exponential worst case, O(100) per search node | O(100) |

| measure | Big O |
|---|---|
| time | worst-case exponential, small with the bounds on at most 100 squares |
| space | O(squares) |

A plain reachability sweep is linear, but it ignores the no-repeat rule and answers a different question.
