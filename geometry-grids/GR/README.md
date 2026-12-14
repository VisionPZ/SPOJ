# GR - Grand (SPOJ)

<https://www.spoj.com/problems/GR/>

## Problem

An N×N matrix is filled row by row with 1 to N². It is rotated T times by 90 degrees clockwise, and four employees stand on its sides: Ameen on top, Atef at the bottom, Sameh on the left, Shafeek on the right. Print the employee whose side has the greatest sum, then the final matrix.

| item | bound |
|---|---|
| N | 3 to 25 |
| T | 1 to 10⁹ |

Sample:

```
3 4
```

Output:

```
Atef
1 2 3
4 5 6
7 8 9
```

## Idea

Only `T mod 4` turns matter, since four quarter turns restore the matrix. Apply at most three clockwise rotations, sum the four border lines of the result, and report the largest one with its owner.

## Why It Works

1. A 90 degree clockwise turn maps the element at `(row, col)` to `(col, N-1-row)`, which is exactly the assignment used in the rotation loop.
2. After four turns every element returns to its start, so `T` and `T mod 4` produce the same matrix.
3. The four side sums are the top row, bottom row, left column and right column of the rotated matrix, each accumulated in one pass.
4. The sides are tested in the order Ameen, Atef, Sameh, Shafeek with a strict `>`, so the first of equal maxima would win; for N ≥ 3 the maximum is unique anyway, because one side always contains the cell N² and no other line can match it.

| term | meaning |
|---|---|
| `matrix` | current N×N grid |
| `rotations` | `T mod 4` |

## Code

```cpp
    int rotations = static_cast<int>(turns % 4);
    for (int step = 0; step < rotations; step++) {
      int rotated[25][25];
      for (int row = 0; row < n; row++) {
        for (int col = 0; col < n; col++) {
          rotated[col][n - 1 - row] = matrix[row][col];
        }
      }
```

```cpp
    long long best = top;
    const char *winner = "Ameen";
    if (bottom > best) {
      best = bottom;
      winner = "Atef";
    }
    if (left > best) {
      best = left;
      winner = "Sameh";
    }
    if (right > best) {
      best = right;
      winner = "Shafeek";
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N²) | O(N²) |

| measure | Big O |
|---|---|
| time | quadratic in N |
| space | O(N²) |
