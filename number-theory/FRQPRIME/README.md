# FRQPRIME - Frequent Prime Ranges (SPOJ)

<https://www.spoj.com/problems/FRQPRIME/>

## Problem

A range [L..H] is K-Frequent Prime when it holds at least K primes. For each query (N, K), count the subranges of [2..N] that are K-Frequent Prime.

| item | bound |
|---|---|
| cases T | up to 100 |
| N | 2 to 100000 |
| K | 0 to 10000 |

Sample:

```
4
2 1
5 2
5 1
9 3
```

Output:

```
1
4
9
8
```

## Idea

Sieve primes up to 100000 once and build `primeCount[i]`, the number of primes in [2..i]. A subrange [L..H] is K-Frequent Prime exactly when `primeCount[H] - primeCount[L-1] >= K`. For each left end L the smallest valid H never decreases as L grows, so a two-pointer sweep finds it in linear time. The number of valid right ends for that L is `N - H + 1`. K = 0 accepts every subrange, `(N-1)*N/2`.

## Why It Works

1. `primeCount` is non-decreasing, so for fixed L the condition holds for every H at or above the first valid one.
2. When L increases by one, the prime total in the window only drops, so the minimal valid H can only move right; the pointer is never reset.
3. Summing `N - H + 1` over all L counts each valid subrange once, by its left end.
4. K = 0 needs no prime at all, so all `(N-1)*N/2` subranges of [2..N] qualify.
5. Answers reach 4999950000, so the accumulator is 64-bit.

| term | meaning |
|---|---|
| `primeCount[i]` | primes in [2..i] |
| `needed` | K |
| `limit` | N |
| `high` | minimal valid right end for the current `low` |

## Code

```cpp
      for (long long multiple = (long long)value * value; multiple <= 100000; multiple += value) {
        composite[multiple] = true;
      }
```

```cpp
    if (needed == 0) {
      answer = (long long)(limit - 1) * limit / 2;
    } else if (needed <= primeCount[limit]) {
```

```cpp
        while (high <= limit && primeCount[high] - primeCount[low - 1] < needed) high++;
        if (high > limit) break;
        answer += limit - high + 1;
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve (once) | O(M log log M), M = 100000 | O(M) |
| one query | O(N) | O(1) |
| all queries | O(M log log M + T*N) | O(M) |
