# NUMPATH - Number of paths (SPOJ)

<https://www.spoj.com/problems/NUMPATH/>

## Problem

A grid has R rows and C columns, with source at the upper-left cell and destination at the lower-right cell; moves are only down or right. Count the paths between the two cells for up to 50 test cases.

| item | bound |
|---|---|
| cases T | up to 50 |
| R, C | 1 to 7 |

Sample:

```
2
1 1
2 2
```

Output:

```
1
2
```

## Idea

A path from (1,1) to (R,C) is a sequence of exactly R+C-2 moves: R-1 down moves and C-1 right moves. The path is fully determined by which of the R+C-2 positions are down moves, so the answer is the binomial coefficient C(R+C-2, R-1). All coefficients up to 12 are precomputed once with Pascal's triangle.

## Why It Works

1. Every legal path has exactly R-1 down steps and C-1 right steps, whatever the order.
2. Choosing the R-1 positions of the down steps among R+C-2 slots gives C(R+C-2, R-1) distinct paths, and every choice stays inside the grid.
3. Pascal's identity computes each coefficient from exact integers, so the value is exact; the largest answer, C(12,6) = 924, fits easily in 64 bits.
4. For a 1x1 grid the formula gives C(0,0) = 1, the empty path from the only cell to itself.

## Code

Pascal's triangle:

```cpp
            binomial[n][k] = binomial[n - 1][k - 1] + binomial[n - 1][k];
```

Answer per case:

```cpp
        printf("%lld\n", binomial[r + c - 2][r - 1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(12^2) | O(12^2) |
| one case | O(1) | O(1) |
| whole input | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of test cases |
| space | constant |
