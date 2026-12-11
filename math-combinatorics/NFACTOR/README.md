# NFACTOR - N-Factorful (SPOJ)

<https://www.spoj.com/problems/NFACTOR/>

## Problem

A number is n-factorful when it has exactly n distinct prime factors (1 is 0-factorful). For each query `a b n` count the n-factorful numbers in [a, b], with b up to 10^6 and up to 10000 queries.

| item | bound |
|---|---|
| cases T | below 10000 |
| a, b | 1 to 10^6 |
| n | 0 to 10 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
5
1 3 1
1 10 2
1 10 3
1 100 3
1 1000 0
```

Output:

```
2
2
0
8
1
```

## Idea

Sieve the number of distinct prime factors of every value up to 10^6 by adding one to all multiples of each prime. Group the values by their factor count into sorted lists, then answer each query with two binary searches.

## Why It Works

1. Every prime divides its multiples once, so the count at a value is the number of distinct primes dividing it.
2. The sorted list of a group gives all values with that factor count in increasing order.
3. The count in [a, b] is the difference of the two binary searches.

| term | meaning |
|---|---|
| `omega` | distinct prime factor count |
| `positions[n]` | sorted values with that count |

## Code

```cpp
    const std::vector<int> &list = positions[wanted];
    std::printf("%d\n", static_cast<int>(
        std::upper_bound(list.begin(), list.end(), second) -
        std::lower_bound(list.begin(), list.end(), first)));
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(limit log log limit) | O(limit) |
| one query | O(log limit) | O(1) |

| measure | Big O |
|---|---|
| time | O(limit log log limit + T log limit) |
| space | O(limit) |
