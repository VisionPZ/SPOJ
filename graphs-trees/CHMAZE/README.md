# CHMAZE - Character Maze (SPOJ)

<https://www.spoj.com/problems/CHMAZE/>

## Problem

Luke and Leia start in the northwest corner of a grid and want the southeast corner. Each time step they move one cell (or stay), and the walls change: a list of P patterns cycles, so at time T the pattern `T mod P` is active. A cell with a boundary at that time is fatal. Find the minimum number of steps, or report that escape is impossible.

| item | bound |
|---|---|
| rows | 1 to 20 |
| columns | 1 to 20 |
| patterns | 1 to 10 |

Sample:

```
5 5 1
00000
00000
00000
00000
00000
5 5 2
00000
00000
00000
00000
00000
01110
01110
11111
01110
01110
0 0 0
```

Output:

```
Case 1: Luke and Leia can escape in 8 steps.
Case 2: Luke and Leia cannot escape.
```

## Idea

The only thing that matters about the elapsed time is its remainder modulo P, because the maze repeats every P steps. Build a BFS over states `(row, col, time mod P)`: from a state at time T, try the five moves (four directions plus staying), and accept a destination only if it is inside the grid, free in pattern `(T+1) mod P`, and not visited at that phase. The first time the southeast corner is popped is the minimum step count.

## Why It Works

1. Any position at time T is fully described by `(row, col, T mod P)`: the future walls depend only on the phase.
2. A move to a cell that is a boundary at the arrival time is exactly the death condition, so rejecting those cells is correct.
3. BFS explores states in nondecreasing time, so the first arrival at the southeast corner is optimal.
4. There are at most `r*c*p <= 4000` states, so the search terminates even when escape is impossible.

| term | meaning |
|---|---|
| `phase` | `nextTime % patterns` |
| `seen` | visited flag per pattern, row, column |

## Code

```cpp
            int nextTime = current.time + 1;
            int phase = nextTime % patterns;
```

```cpp
                if (maze[phase][nr][nc] == '1' || seen[phase][nr][nc]) {
                    continue;
                }
                seen[phase][nr][nc] = true;
                pending.push(State{nr, nc, nextTime});
```

```cpp
        if (maze[0][0][0] == '0') {
            seen[0][0][0] = true;
            pending.push(State{0, 0, 0});
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(r * c * p) | O(r * c * p) |

| measure | Big O |
|---|---|
| time | at most 4000 states with 5 edges each |
| space | the visited array and the queue |
