# MATGAME - Matrix Game (SPOJ)

<https://www.spoj.com/problems/MATGAME/>

## Problem

A matrix of N×M non-zero numbers. On a turn a player picks a row holding a non-zero entry, takes its left-most non-zero value K, and subtracts any amount from 1 to K from it. The matrix is cleared eventually; the player who moves last wins. Both players play optimally.

| item | bound |
|---|---|
| cases T | up to 1000 |
| N, M | 1 to 50 |
| values | 1 to 50 |

Sample:

```
3
2 2
1 1
1 1

1 3
2 1 1

2 2
3 2
3 2
```

Output:

```
SECOND
FIRST
SECOND
```

## Idea

Each row is an independent game, so the matrix value is the XOR of the row Grundy values. A row is the ordinal sum of its entries: only the left-most non-zero heap may be touched, and when it reaches zero the remaining suffix becomes the active game. Scanning a row right to left with `B` the Grundy value of the processed suffix, prepending the value `a` gives `a` when `a > B`, otherwise `a - 1`.

## Why It Works

1. A move changes exactly one row, so the matrix is the disjunctive sum of the row games and its Grundy value is the XOR of theirs.
2. With suffix Grundy `B`, the row game `a : B` has options `a' : B` for `a' < a`, and `B` itself once `a` is exhausted, so its value is `g(0) = B`, `g(a) = mex{g(0), …, g(a-1)}`.
3. That sequence lists every non-negative integer exactly once: for `1 ≤ a ≤ B` it yields `a - 1` (the value `B` is skipped), and for `a > B` it yields `a`.
4. All matrix values are non-zero, so the `g(0) = B` case never needs storing; a single running value per row suffices.
5. `FIRST` wins exactly when the XOR is non-zero, by the Sprague-Grundy theorem.

## Code

```cpp
      int rowValue = 0;
      for (int column = columnCount - 1; column >= 0; column--) {
        int value = values[column];
        rowValue = value > rowValue ? value : value - 1;
      }
      combined ^= rowValue;
```

```cpp
    std::printf("%s\n", combined != 0 ? "FIRST" : "SECOND");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N·M) | O(M) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(M) per row |
