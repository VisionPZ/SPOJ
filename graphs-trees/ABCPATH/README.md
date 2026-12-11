# ABCPATH - ABC Path (SPOJ)

<https://www.spoj.com/problems/ABCPATH/>

## Problem

In an H x W grid of uppercase letters, find the length of the longest path
that spells consecutive letters starting at 'A', where each step goes to one
of the eight neighbours. Several grids follow, terminated by `0 0`.

| item | bound |
|---|---|
| height H | 1 to 50 |
| width W | 1 to 50 |
| letters | A to Z |

Sample:

```
4 3
ABE
CFG
BDH
ABC
0 0
```

Output:

```
Case 1: 4
```

## Idea

Let `best[cell]` be the longest consecutive run starting at that cell. A run
starting at letter `c` is 1 plus the best run starting at a neighbour holding
`c + 1`. Processing letters from 'Z' down to 'A' guarantees those neighbours
are already computed, so one sweep fills the table. The answer is the largest
`best` over all 'A' cells, or 0 when there is no 'A'.

## Why It Works

1. Letters strictly increase along a path, so the dependency graph is acyclic
   and the descending letter order is a valid topological order.
2. `best` for 'Z' is 1: no neighbour can hold '['.
3. For every other letter, the recurrence takes exactly the longest legal
   continuation, so `best[cell]` is the true maximum run from that cell.
4. A path must start at 'A', so the maximum over 'A' cells is the answer; an
   empty set gives 0.

| term | meaning |
|---|---|
| `best[i][j]` | longest consecutive run starting at cell (i, j) |
| `letter + 1` | the only letter a path can step to |

## Code

```cpp
        std::vector<std::vector<int>> best(static_cast<size_t>(height),
                                          std::vector<int>(static_cast<size_t>(width), 0));
```

```cpp
                            if (grid[static_cast<size_t>(ni)][static_cast<size_t>(nj)] ==
                                static_cast<char>(letter + 1)) {
                                value = std::max(value, 1 + best[static_cast<size_t>(ni)]
                                                                    [static_cast<size_t>(nj)]);
                            }
```

## Complexity

| phase | time | space |
|---|---|---|
| one grid | O(26 * H * W) | O(H * W) |

| measure | Big O |
|---|---|
| time | 26 letter sweeps over the grid |
| space | one integer per cell |
