# ZIGZAG - Zig-Zag (SPOJ)

<https://www.spoj.com/problems/ZIGZAG/>

## Problem

An N×N matrix is filled with 1 to N² along diagonals, alternating direction. A rabbit starts on cell 1 and makes K jumps U, D, L or R that never leave the matrix. Sum the numbers of every visited cell, counting repeats.

| item | bound |
|---|---|
| N | 1 to 100000 |
| K | 1 to 300000 |
| answer | does not fit 32 bits |

Sample:

```
6 8
DDRRUULL
```

Output:

```
47
```

## Idea

A cell `(row, column)` lies on diagonal `d = row + column`. Diagonals are numbered in order, so the value is the diagonal's first number plus the position along it. The direction of increasing numbers alternates with the parity of `d`, so the position is a row distance.

## Why It Works

1. Diagonal `d` holds `min(d+1, 2N-1-d)` cells and its numbers are consecutive, so cells before it are `d(d+1)/2` for `d < N` and `N² - (2N-d)(2N-1-d)/2` otherwise.
2. On even `d` numbers grow as the row falls, so the first value sits at the highest row; on odd `d` they grow with the row, starting at the lowest row.
3. The offset inside a diagonal is therefore `highestRow - row` or `row - lowestRow`, and the value follows in O(1).
4. Every jump updates one coordinate by one, so K lookups reproduce the visit sum exactly, including the starting cell.
5. The sum is at most `(K+1)·N² = 300001·10¹⁰ < 2⁶³`, so 64-bit integers hold it.

| term | meaning |
|---|---|
| `diagonal` | `row + column` |
| `start` | first number on the diagonal |

## Code

```cpp
  if (diagonal < size) {
    start = diagonal * (diagonal + 1) / 2 + 1;
  } else {
    start = size * size -
            (2 * size - diagonal) * (2 * size - 1 - diagonal) / 2 + 1;
  }
```

```cpp
  if (diagonal % 2 == 0) {
    long long highestRow = diagonal < size ? diagonal : size - 1;
    return start + (highestRow - row);
  }
  long long lowestRow = diagonal < size ? 0 : diagonal - (size - 1);
  return start + (row - lowestRow);
```

```cpp
    if (direction == 'U') {
      row--;
    } else if (direction == 'D') {
      row++;
    } else if (direction == 'L') {
      column--;
    } else {
      column++;
    }
    total += cellValue(size, row, column);
```

## Complexity

| phase | time | space |
|---|---|---|
| one cell value | O(1) | O(1) |
| whole walk | O(K) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the jumps |
| space | O(1) |
