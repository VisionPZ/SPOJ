# MNERED - NERED (SPOJ)

<https://www.spoj.com/problems/MNERED/>

## Problem

Cubes are stacked on an N×N board. The M cubes must end up filling a full rectangle with exactly one cube on every square of it, and one move carries a single cube from the top of a square to any other square. Given the board size N and the M cube positions, print the smallest number of moves needed.

Input: one line with N and M, then M lines, each with a row R and a column C.

Output: one integer, the minimum number of moves.

| item | bound |
|---|---|
| board side N | 100 |
| cubes M | 1 to N² |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample 1:

```
4 3
2 2
4 4
1 1
```

Output:

```
2
```

Sample 2:

```
5 8
2 2
3 2
4 2
2 4
3 4
4 4
2 3
2 3
```

Output:

```
3
```

## Idea

The aha moment: a cube that never moves must already stand on a square of the final rectangle, and every other cube moves exactly once. Think of the final rectangle as a tray: each cube already on the tray stays, and each cube outside it needs one trip.

So fix the rectangle shape a×b with a·b = M. Mark a square as occupied when it holds at least one cube. If a placement of the rectangle covers `inside` occupied squares, then M − inside moves are enough and necessary. The answer is the minimum of M − inside over every shape and every placement.

The program tries all factor pairs of M that fit in the board, and for each pair slides the window over the board. A 2D prefix-sum table gives the occupied count of each window in constant time. Checking one window cell by cell would cost a·b steps; the prefix table makes it one subtraction chain.

## Why It Works

1. The final rectangle has exactly one cube per square, so a cube that never moves stays on a distinct square inside it.
2. A square inside the rectangle that holds at least one cube can keep exactly one cube; any extra cubes on it must leave.
3. Therefore at most `inside` cubes stay, so at least M − inside moves are needed.
4. M − inside moves also suffice: move surplus cubes from full squares into the empty squares of the rectangle first, then bring in cubes from outside. Each move fills one empty square, and exactly M − inside squares are empty.
5. The cheapest shape and placement wins, so answer = min over all a×b with a·b = M of M − inside.

| term | meaning |
|---|---|
| `M` | total cubes |
| `inside` | occupied squares covered by the rectangle |
| `M - inside` | cubes that must be lifted, one move each |

Worked example on sample 2 (N=5, M=8). The board occupancy, with a square marked `1` when it holds at least one cube:

```
. . . . .
. 1 1 1 .
. 1 . 1 .
. 1 . 1 .
. . . . .
```

The possible shapes are 2×4 and 4×2:

| shape | best `inside` | moves |
|---|---|---|
| 2×4 | 5 | 3 |
| 4×2 | 4 | 4 |

The 2×4 window captures five occupied squares, so three cubes move. That matches the sample output of 3.

## Code

Building the prefix table, one pass over the board:

```cpp
    for (int row = 1; row <= side; ++row) {
        for (int column = 1; column <= side; ++column) {
            prefix[row][column] = occupied[row][column] + prefix[row - 1][column]
                + prefix[row][column - 1] - prefix[row - 1][column - 1];
        }
    }
```

Each window count is four table lookups:

```cpp
                int inside = prefix[top + height][left + width] - prefix[top][left + width]
                    - prefix[top + height][left] + prefix[top][left];
```

Keeping the cheapest shape:

```cpp
        answer = std::min(answer, cubeCount - bestStays);
```

## Complexity

| phase | time | space |
|---|---|---|
| read cubes and mark squares | O(M) | O(N²) |
| build prefix table | O(N²) | O(N²) |
| all windows of one shape | O((N−a+1)(N−b+1)) | O(1) |
| total | O(N² · d(M)) | O(N²) |

`d(M)` is the number of divisors of M, at most 64 for M ≤ 10000. With N ≤ 100 the whole run is a few million operations, well inside 1 s.

Big O: O(N² · d(M)) time, O(N²) space. The naive window scan without prefix sums would cost O(N² · M) time in the worst case.
