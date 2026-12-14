# NQUEEN - N-Queens Problem (SPOJ)

<https://www.spoj.com/problems/NQUEEN/>

## Problem

Input lines arrive until EOF. Each line starts with N, followed by N integers: the column of a queen already fixed in that row, or 0 when the row is free. Fill the remaining rows so that N queens share no column and no diagonal, and print the column of the queen in every row. N is at most 50 and at least one completion is guaranteed.

| item | bound |
|---|---|
| cases | until EOF, unbounded |
| N | 1 to 50 |
| fixed queens | 0 to N per case, always consistent with some solution |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 10000 B |

Sample:

```
4 0 0 0 0
8 2 0 0 0 4 0 0 0
```

Output:

```
2 4 1 3
2 6 1 7 4 8 3 5
```

## Idea

Fill the board row by row with backtracking. A column mask and two diagonal masks record the squares already attacked; the diagonals span 2N-1 indices, so they use 128-bit masks. Fixed queens are loaded into the masks first. At every step the free row with the fewest legal columns (minimum remaining values) is chosen, its columns are tried from the lowest one up, and a dead end undoes the placement and backtracks.

## Why It Works

1. A square is legal exactly when its column and both of its diagonals are free, and the three masks contain exactly those occupied lines.
2. Fixed queens enter the masks before the search, so every completion produced keeps them in their rows and columns.
3. Choosing the most constrained row only reorders the search; every legal column is still tried, so no completion is skipped.
4. Mask updates are undone exactly on backtracking, so sibling branches see the same state the parent had.
5. The statement guarantees a completion, so the complete search always returns one.

| term | meaning |
|---|---|
| `columns` | occupied columns |
| `diagonalUp` | occupied anti-diagonals, indexed by row + column |
| `diagonalDown` | occupied main diagonals, indexed by N - 1 - row + column |

## Code

```cpp
    const unsigned __int128 blocked =
        static_cast<unsigned __int128>(columns) | (diagonalUp >> row) |
        (diagonalDown >> (n - 1 - row));
    const unsigned long long mask =
        static_cast<unsigned long long>(~blocked) & full;
```

```cpp
    const unsigned long long bit = options & (~options + 1);
    options ^= bit;
    const unsigned __int128 wide = bit;
    columns |= bit;
    diagonalUp |= wide << pick;
    diagonalDown |= wide << (n - 1 - pick);
```

```cpp
        const unsigned long long bit = 1ULL << (column - 1);
        const unsigned __int128 wide = bit;
        placed[row] = column;
        columns |= bit;
        diagonalUp |= wide << row;
        diagonalDown |= wide << (n - 1 - row);
```

## Complexity

| phase | time | space |
|---|---|---|
| one node | O(N) to pick the row, O(1) per column | O(1) |
| whole search | O(N!) worst case, pruned heavily in practice | O(N) recursion and arrays |

| measure | Big O |
|---|---|
| time | exponential in the worst case |
| space | O(N) |
