# NGIRL - Namit In Trouble (SPOJ)

<https://www.spoj.com/problems/NGIRL/>

## Problem

Gifts stand at positions 1..N and the position is the price. Namit buys only gifts at positions with exactly 3 divisors, and his girlfriend likes only prices above K. For each query (N, K) report the number of such gifts and how many of them she likes.

| item | bound |
|---|---|
| cases T | 1 to 1000 |
| N | 1 to 10^10 - 1 |
| K | 1 to 10^10 |

Sample:

```
3
10 2
20 7
10 4
```

Output:

```
2 2
2 1
2 1
```

## Idea

A number has exactly 3 divisors exactly when it is the square of a prime, so a gift qualifies when its position is `p*p` for a prime `p`. The qualifying positions up to N are the primes `p <= floor(sqrt(N))`, and the girlfriend likes those with `p*p > K`, that is `p > floor(sqrt(K))`. Sieve the primes up to 100000 once, keep a prefix count, and answer each query with two integer square roots and two lookups.

## Why It Works

1. Divisors pair up as `d` and `n/d`, so an odd divisor count means `n` is a perfect square; exactly 3 divisors then means `n = p*p` with `p` prime.
2. `p*p <= N` is equivalent to `p <= floor(sqrt(N))`, so the total is the prime count at that bound.
3. `p*p > K` is equivalent to `p > floor(sqrt(K))` for integer `p`, so the liked count is the difference of two prefix counts.
4. The largest bound is `sqrt(10^10) = 100000`, which the sieve covers completely, and the binary-search square root is exact in 64-bit integers.

| term | meaning |
|---|---|
| `LIMIT` | 100000, the largest square root the bounds allow |
| `prime_count` | prefix count of primes up to each index |

## Code

```cpp
int isqrt(long long x) {
    int lo = 0;
    int hi = LIMIT;
    while (lo < hi) {
        int mid = (lo + hi + 1) / 2;
        if (static_cast<long long>(mid) * mid <= x) {
            lo = mid;
        } else {
            hi = mid - 1;
        }
    }
    return lo;
}
```

```cpp
        int upper = isqrt(n);
        int lower = isqrt(k);
        if (lower > upper) {
            lower = upper;
        }
        std::printf("%d %d\n", prime_count[upper], prime_count[upper] - prime_count[lower]);
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(LIMIT log log LIMIT) | O(LIMIT) |
| one query | O(log LIMIT) | O(1) |

| measure | Big O |
|---|---|
| time | O(LIMIT log log LIMIT + T log LIMIT) |
| space | O(LIMIT) |
