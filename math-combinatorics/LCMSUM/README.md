# LCMSUM — LCM Sum (SPOJ)

<https://www.spoj.com/problems/LCMSUM/>

## Problem

For each of T up to 300000 values n up to 10^6, print `sum of lcm(i, n)` for i from 1 to n.

| item | bound |
|---|---|
| cases T | up to 300000 |
| n | 1 to 1000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
1
2
5
```

Output:

```
1
4
55
```

## Idea

Group terms by `d = gcd(i, n)`: then `i/d` runs over values coprime to `n/d`, whose sum is `m*phi(m)/2` for `m > 1`. This gives

`sum lcm(i, n) = n * (1 + sum over divisors m > 1 of m*phi(m)/2)`.

Precompute phi with a sieve, accumulate `d*phi(d)` into every multiple of d, and answer each query in O(1).

## Why It Works

1. `lcm(i, n) = i*n/gcd(i, n)`, so the sum is n times the sum of `i/gcd`.
2. With `d = gcd(i, n)` and `m = n/d`, the reduced numerators are exactly the numbers coprime to m.
3. Coprimes pair up to m, summing to `m*phi(m)/2`.
4. The divisor sieve fills the inner sum for every value up to the limit once, and the halving is exact because the sum is even.

| term | meaning |
|---|---|
| `phi` | Euler totient by sieve |
| `weighted[n]` | `sum of d*phi(d)` over divisors d > 1 |
| `answer[n]` | `n * (1 + weighted[n]/2)` |

## Code

```cpp
  for (int divisor = 2; divisor <= limit; divisor++) {
    const long long contribution = static_cast<long long>(divisor) * phi[divisor];
    for (int multiple = divisor; multiple <= limit; multiple += divisor) {
      weighted[multiple] += contribution;
    }
  }
  for (int value = 1; value <= limit; value++) {
    answer[value] = value * (1 + weighted[value] / 2);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(limit log limit) | O(limit) |
| queries | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(limit log limit + T) |
| space | O(limit) |
