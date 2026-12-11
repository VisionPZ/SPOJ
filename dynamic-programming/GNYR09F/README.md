# GNYR09F — Adjacent Bit Counts (SPOJ)

<https://www.spoj.com/problems/GNYR09F/>

## Problem

For each data set `id n k`, count the n-bit strings (n up to 100) with exactly k adjacent pairs of 1 bits, where the queried count fits a signed 32-bit integer. Print `id count`.

| item | bound |
|---|---|
| data sets P | up to 1000 |
| n | up to 100 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
10
1 5 2
2 20 8
3 30 17
4 40 24
5 50 37
6 60 52
7 70 59
8 80 73
9 90 84
10 100 90
```

Output:

```
1 6
2 63426
3 1861225
4 168212501
5 44874764
6 160916
7 22937308
8 99167
9 15476
10 23076518
```

## Idea

`table[length][pairs][last]` counts strings of a given length, adjacent-pair count and last bit. Prepending a bit, or appending one, extends each string: appending 0 keeps the count, appending 1 adds `last`. Fill up to 100 once, then answer each data set by lookup.

## Why It Works

1. Every string of length L is a string of length L-1 plus one bit, and the only new adjacent pair is formed when both the old last bit and the new bit are 1.
2. The recurrence therefore covers all strings exactly once.
3. The table is indexed by exact counts, so lookups are exact.
4. Counts are kept in unsigned 64-bit arithmetic, which is exact modulo 2^64; the queried results fit 32 bits, so their printed values are exact.

| term | meaning |
|---|---|
| `table[length][pairs][last]` | number of strings |
| answer | sum over the last bit |

## Code

```cpp
  for (int length = 2; length <= 100; length++) {
    for (int pairs = 0; pairs < length; pairs++) {
      for (int last = 0; last <= 1; last++) {
        const unsigned long long ways = table[length - 1][pairs][last];
        if (!ways) continue;
        table[length][pairs][0] += ways;
        table[length][pairs + last][1] += ways;
      }
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| table | O(100^2) | O(100^2) |
| queries | O(P) | O(1) |

| measure | Big O |
|---|---|
| time | O(100^2 + P) |
| space | O(100^2) |
