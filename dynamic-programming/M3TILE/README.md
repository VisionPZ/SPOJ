# M3TILE - Tiling a 3 by n board (SPOJ)

<https://www.spoj.com/problems/M3TILE/>

## Problem

Count the ways to tile a 3 by n rectangle with 2 by 1 dominoes, for n from 0 to 30, until a line with -1.

| item | bound |
|---|---|
| n | 0 to 30 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
8
12
-1
```

Output:

```
3
153
2131
```

## Idea

Odd n has no tiling (the area 3n must be even), and for even n the counts satisfy `a(n) = 4a(n-2) - a(n-4)` with `a(0) = 1` and `a(2) = 3`. Fill the table up to 30 once and answer each case.

## Why It Works

1. Each domino covers two cells, so odd n has zero tilings.
2. A profile DP over columns shows that the even-length counts satisfy the second-order recurrence: after the first two columns every extension is a combination of the two basic blocks.
3. The closed recurrence is verified against the profile DP for every n up to 30 in the suite generator.

| term | meaning |
|---|---|
| `table[n]` | tilings of 3 by n |
| `length` | n |

## Code

```cpp
  for (int length = 4; length <= 30; length += 2) {
    table[length] = 4 * table[length - 2] - table[length - 4];
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| table | O(30) | O(31) |
| queries | O(1) each | O(1) |

| measure | Big O |
|---|---|
| time | O(1) |
| space | O(1) |
