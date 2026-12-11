# ABCD - Colouring a 2x2N table (SPOJ)

<https://www.spoj.com/problems/ABCD/>

## Problem

A table has 2 rows and 2N columns. The first row is given as a string of 2N
letters from `{A, B, C, D}` with no two adjacent cells equal. Colour the second
row with the same four colours so that:

- each colour appears exactly N times in the whole table;
- no two adjacent cells share a colour (adjacent means horizontal or vertical).

A solution is guaranteed to exist.

| item | bound |
|---|---|
| N | 1 to 50000 |
| first row | 2N letters, adjacent cells differ |
| second row | 2N letters, semantic answer |

Sample:

```
1
CB
```

Output:

```
AD
```

## Idea

Split the columns into N pairs `(1,2), (3,4), ...`. Inside a pair the first row
holds two different colours, so exactly two colours are free. Fill the pair's two
second-row cells with those free colours. Then each pair of columns contains
A, B, C, D exactly once across its four cells, which gives the exact N count per
colour after N pairs. The only interaction between pairs is the boundary: order
the two free colours so that the first one differs from the last colour of the
previous pair.

## Why It Works

1. The two second-row colours of a pair are the complement of the pair's
   first-row colours: they differ from the cells above and from each other.
2. Every pair contributes each colour exactly once across both rows, so N pairs
   give exactly N cells of each colour in the table.
3. At a boundary the two candidate first colours are distinct, so at most one of
   them equals the previous last colour; the other one is always available.
4. Each pair is settled immediately after that choice, so one left-to-right pass
   suffices and never backtracks.

| term | meaning |
|---|---|
| `left`, `right` | first-row colours of the current column pair |
| `low`, `high` | the two free colours, in increasing order |
| `previous` | last colour written in the second row |

## Code

The free colours of a pair:

```cpp
      for (int color = 0; color < 4; color++) {
        if (color == left || color == right) continue;
        if (low < 0) {
          low = color;
        } else {
          high = color;
        }
      }
```

The orientation that keeps the boundary legal:

```cpp
      if (low != previous) {
        second[2 * pair] = static_cast<char>('A' + low);
        second[2 * pair + 1] = static_cast<char>('A' + high);
        previous = high;
      } else {
        second[2 * pair] = static_cast<char>('A' + high);
        second[2 * pair + 1] = static_cast<char>('A' + low);
        previous = low;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one table | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in 2N |
| space | two rows of 2N characters |
