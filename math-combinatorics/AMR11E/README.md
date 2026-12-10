# AMR11E — Distinct Primes (SPOJ)

<https://www.spoj.com/problems/AMR11E/>

## Problem

Lucky numbers are the positive integers with at least three distinct prime factors (30 and 42 are the first two). Given ranks n up to 1000, print the n-th lucky number.

| item | bound |
|---|---|
| cases T | up to 20 |
| rank n | 1 to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
1
2
```

Output:

```
30
42
```

## Idea

Sieve the number of distinct prime factors up to 100000: for every prime, add one to all of its multiples. Then walk the values in order and collect the first 1000 with count at least 3, and answer each rank by lookup.

## Why It Works

1. Each prime contributes exactly one to each multiple, so the final count at v is the number of distinct primes dividing v.
2. The count is at least 3 exactly for lucky numbers.
3. A hundred thousand is far past the thousandth lucky number, which is below 10000, so all needed values are collected.
4. The rank list is filled in increasing order, so `lucky[n]` is the n-th one.

| term | meaning |
|---|---|
| `distinctPrimeCount` | sieve of omega(v) |
| `lucky` | 1-based table of lucky numbers |

## Code

```cpp
  static int lucky[1001];
  int found = 0;
  for (int value = 2; value <= limit && found < 1000; value++) {
    if (distinctPrimeCount[value] >= 3) lucky[++found] = value;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(limit log log limit) | O(limit) |
| queries | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(limit log log limit + T) |
| space | O(limit) |
