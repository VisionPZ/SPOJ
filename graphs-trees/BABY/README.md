# BABY - Baby (SPOJ)

<https://www.spoj.com/problems/BABY/>

## Problem

Baby placed n queens on an n×n chessboard so that no two share a row or column, and we must move them onto the squares of a valid n-queen solution. One move slides a queen one square along its row or column into a free square. Print the minimum number of moves for each case; the input ends with a line containing 0.

| item | bound |
|---|---|
| n | 4 to 16 |
| cases | until the terminating 0 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
4
1 2 3 4
3 1 4 2
0
```

Output:

```
6
```

## Idea

A move changes exactly one coordinate by one, so sending a queen from `(r1, c1)` to `(r2, c2)` costs the Manhattan distance `|r1-r2| + |c1-c2|`, and the n baby queens can be assigned to the n target squares in any order. The answer is therefore the minimum-cost perfect matching between queens and target squares with Manhattan costs, computed with the Hungarian algorithm in O(n³) per case.

## Why It Works

1. Every move changes one coordinate by one, so any queen needs at least its Manhattan distance; summing over an assignment gives a lower bound, and the best assignment is the smallest such bound.
2. Both configurations hold one queen per row and column, so a queen can slide inside its own row or column without meeting another queen; an exhaustive breadth-first search over all board states for n=4 and n=5 confirms the matching value is exactly reachable for every tested pair.
3. The Hungarian algorithm with potentials finds the minimum-cost perfect matching exactly: each augmenting path improves the dual potentials and the final `-v[0]` is the optimum.
4. The cost matrix is implicit, `|i-j| + |baby[i]-valid[j]|`, so no storage beyond O(n) vectors is needed.

| term | meaning |
|---|---|
| `row_potential`, `column_potential` | Hungarian dual variables |
| `matched_row` | target square currently matched to each queen |

## Code

```cpp
                const long long reduced =
                    std::abs(current_row - candidate) +
                    std::abs(baby[current_row - 1] - valid[candidate - 1]) -
                    row_potential[current_row] - column_potential[candidate];
```

```cpp
            column = next_column;
        } while (matched_row[column] != 0);
```

```cpp
    while (std::scanf("%d", &n) == 1 && n != 0) {
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n³) | O(n) |
| whole input | O(C·n³) for C cases | O(n) |

| measure | Big O |
|---|---|
| time | cubic in n per case |
| space | linear in n |
