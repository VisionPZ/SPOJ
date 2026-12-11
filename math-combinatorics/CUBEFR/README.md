# CUBEFR — Cube Free Numbers (SPOJ)

<https://www.spoj.com/problems/CUBEFR/>

## Problem

A number is cube free when no cube greater than 1 divides it. For each of T queries n up to 10^6, print `Case k: p` where p is n's position among cube free numbers, or `Case k: Not Cube Free`.

| item | bound |
|---|---|
| queries T | up to 100000 |
| n | 1 to 1000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
10
1
2
3
4
5
6
7
8
9
10
```

Output:

```
Case 1: 1
Case 2: 2
Case 3: 3
Case 4: 4
Case 5: 5
Case 6: 6
Case 7: 7
Case 8: Not Cube Free
Case 9: 8
Case 10: 9
```

## Idea

Sieve all multiples of every cube `base^3` as not cube free, then sweep once assigning each cube free number its rank. Queries are direct lookups.

## Why It Works

1. A number is not cube free exactly when some `base^3` divides it, so marking all multiples of each cube is exact.
2. Bases only need to go up to the cube root of the limit.
3. The rank sweep counts cube free numbers in increasing order, so `rankOf[n]` is n's position.

| term | meaning |
|---|---|
| `cubeFree` | sieve flags |
| `rankOf` | position among cube free numbers |

## Code

```cpp
  for (int base = 2; base * base * base <= limit; base++) {
    const int cube = base * base * base;
    for (int multiple = cube; multiple <= limit; multiple += cube) cubeFree[multiple] = false;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(limit) amortized over cube multiples | O(limit) |
| queries | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(limit + T) |
| space | O(limit) |
