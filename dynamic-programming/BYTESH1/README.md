# BYTESH1 - Filch's Dilemma (SPOJ)

<https://www.spoj.com/problems/BYTESH1/>

## Problem

A 2×N path is carpeted with 1×2 dominoes and L-shaped trominoes covering three squares. Both types may rotate and supplies are unlimited. Count the tilings and print the last four digits, written without leading zeros.

| item | bound |
|---|---|
| cases T | 1 to 100 |
| path length N | 1 to 1000000 |
| judge limit | 2000 ms, 1536 MB |

Sample input:

```
2
3
13
```

Sample output:

```
5
3465
```

## Idea

Process the strip column by column with a profile state: which cells of the current column are already covered (none, top, bottom, both). The four-state transfer matrix has characteristic polynomial `x^3 - 2x^2 - 1`, so the count satisfies `f(N) = 2*f(N-1) + f(N-3)` with `f(1) = 1`, `f(2) = 2`, `f(3) = 5`. Precompute `f` modulo 10000 up to the largest N and answer each case in constant time.

## Why It Works

1. Each piece covers whole cells, so a column boundary is fully described by the two-bit mask of cells already occupied in the next column.
2. Enumerating every way to finish a column gives transitions `0→0`, `0→1`, `0→2`, `0→3`, `1→2`, `1→3`, `2→1`, `2→3`, `3→0`.
3. The characteristic polynomial of that matrix is `x^3 - 2x^2 - 1`, so every component, including the answer, follows `f(N) = 2*f(N-1) + f(N-3)`.
4. The initial counts `1, 2, 5` for N = 1, 2, 3 reproduce the sample value for N = 13: the exact count 13465 prints as 3465.

| term | meaning |
|---|---|
| `ways[n]` | tilings of a 2×n strip modulo 10000 |
| `modulus` | 10000, the last four digits |

## Code

```cpp
  for (int length = 3; length <= limit; length++) {
    ways[length] = (2 * ways[length - 1] + ways[length - 3]) % modulus;
  }
```

```cpp
    std::printf("%d\n", ways[length]);
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(10^6) | O(10^6) |
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(10^6 + T) |
| space | O(10^6) |
