# ARDA1 — Aragorn and the Dead Marshes (SPOJ)

<https://www.spoj.com/problems/ARDA1/>

## Problem

Given Gollum's preferred place as an N1 × N2 matrix of lowercase letters and Aragorn's map as an M1 × M2 matrix, print the 1-based upper-left corners of every place on the map matching the pattern, in lexicographic order, or `NO MATCH FOUND...` when there is none.

| item | bound |
|---|---|
| pattern rows, columns | 1 ≤ N1, N2 ≤ 300 |
| map cells | 1 ≤ M1 · M2 ≤ 2000 |
| fit | N1 ≤ M1, N2 ≤ M2 |

Sample:

```
3 3
aba
bab
aba
7 6
aababa
ababab
bababa
ababab
ababab
bababa
ababab
```

Output:

```
(1,2)
(1,4)
(2,1)
(2,3)
(5,1)
(5,3)
```

## Idea

Slide the pattern over every legal upper-left corner of the map and compare the overlapping block cell by cell, stopping at the first mismatch. Corners are visited row by row, then column by column, so matches are already emitted in lexicographic order.

## Why It Works

1. Every occurrence of the pattern is uniquely identified by its upper-left corner, so testing all legal corners is exhaustive.
2. A mismatch inside the block proves that corner cannot be an occurrence; early exit never rejects a real match.
3. Row-major corner order is exactly the requested order: `(x1, y1) < (x2, y2)` iff `x1 < x2` or `x1 == x2` and `y1 < y2`.
4. The number of corners is at most M1 · M2 and each block has N1 · N2 cells, and N1 ≤ M1, N2 ≤ M2 make N1 · N2 ≤ M1 · M2 ≤ 2000, so the worst case is under 4 · 10^6 character comparisons.

| term | meaning |
|---|---|
| `startRow`, `startCol` | 0-based upper-left corner under test |
| `matches` | the whole block equals the pattern so far |

## Code

Input is read with `scanf`, every conversion checked, and rows into a width-limited buffer:

```cpp
  if (std::scanf("%d %d", &patternRows, &patternCols) != 2) return 0;
```

```cpp
  if (std::scanf("%d %d", &textRows, &textCols) != 2) return 0;
```

Corner enumeration and the early-exit block comparison:

```cpp
  for (int startRow = 0; startRow + patternRows <= textRows; startRow++) {
    for (int startCol = 0; startCol + patternCols <= textCols; startCol++) {
```

```cpp
      for (int row = 0; row < patternRows && matches; row++) {
        for (int col = 0; col < patternCols; col++) {
          if (text[static_cast<std::size_t>(startRow + row)]
                  [static_cast<std::size_t>(startCol + col)] !=
              pattern[static_cast<std::size_t>(row)]
                     [static_cast<std::size_t>(col)]) {
            matches = false;
            break;
          }
        }
      }
```

## Complexity

| measure | Big O |
|---|---|
| time | O((M1 − N1 + 1)(M2 − N2 + 1) · N1 · N2), at most O(M1 · M2 · N1 · N2) |
| space | O(M1 · M2 + N1 · N2) for the map and the pattern |

| phase | time | space |
|---|---|---|
| read | O(M1 · M2 + N1 · N2) | O(M1 · M2 + N1 · N2) |
| match | O(corners · N1 · N2) | O(1) extra |
