# GCDEX - GCD Extreme (SPOJ)

<https://www.spoj.com/problems/GCDEX/>

## Problem

For each N up to 10^6 (at most 20000 queries), compute `G = sum of gcd(i, j)` over all pairs `1 <= i < j <= N`.

| item | bound |
|---|---|
| N | 2 to 1000000 |
| lines | at most 20000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
10
100
200000
0
```

Output:

```
67
13015
143295493160
```

## Idea

Group pairs by `g = gcd(i, j)`: writing `i = g a`, `j = g b`, the reduced pair is coprime with `a < b <= N/g`. The number of coprime pairs with upper value b is `phi(b)`, so

`G(N) = sum over g of g * (S(N/g) - 1)`, where `S(x) = phi(1) + ... + phi(x)` and the -1 removes b = 1.

Precompute phi with a sieve, its prefix sums, then for every g add `g*(S(q)-1)` to every N in `[g q, g q + g - 1]` with a difference array, giving O(N log N) total and O(1) queries.

## Why It Works

1. Each pair has exactly one gcd, so the groups partition all pairs.
2. For a fixed upper b, the lower partners coprime to it number phi(b).
3. `floor(N/g)` is constant on the interval `[g q, g q + g - 1]`, so the range update is exact.
4. The difference array turns all updates into one linear pass.

| term | meaning |
|---|---|
| `phi` | Euler totient by sieve |
| `prefix` | S(x) |
| `difference` | range additions of each term |

## Code

```cpp
  for (int divisor = 1; divisor <= limit; divisor++) {
    for (int quotient = 2; quotient <= limit / divisor; quotient++) {
      const long long contribution = static_cast<long long>(divisor) * (prefix[quotient] - 1);
      const int start = divisor * quotient;
      const int end = std::min(limit, start + divisor - 1);
      difference[start] += contribution;
      difference[end + 1] -= contribution;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(N log log N) | O(N) |
| range updates | O(N log N) | O(N) |
| queries | O(1) each | O(1) |

| measure | Big O |
|---|---|
| time | O(N log N + queries) |
| space | O(N) |
