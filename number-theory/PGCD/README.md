# PGCD - Primes in GCD Table (SPOJ)

<https://www.spoj.com/problems/PGCD/>

## Problem

A table with `a` rows and `b` columns holds `gcd(i, j)` at cell `(i, j)`. Count how many cells hold a prime number.

| item | bound |
|---|---|
| cases `t` | up to 10 |
| `a`, `b` | 1 to 9999999 |

Sample:

```
2
10 10
100 100
```

Output:

```
30
2791
```

## Idea

A cell holds prime `p` exactly when `i = p*u` and `j = p*v` with `gcd(u, v) = 1`. Counting coprime pairs with Möbius inversion and swapping the two sums turns the answer into

```
answer = sum over n of h(n) * floor(a/n) * floor(b/n),  h(n) = sum over primes p dividing n of mu(n/p)
```

Prefix sums of `h` then answer each quotient block in O(1), so one case costs O(sqrt(min(a, b))) after an O(M log log M) sieve.

## Why It Works

1. `gcd(i, j) = p` iff `i = p*u`, `j = p*v` and `u`, `v` are coprime, so the count is `sum over primes p of C(a/p, b/p)` where `C` counts coprime pairs.
2. `C(A, B) = sum over d of mu(d) * floor(A/d) * floor(B/d)` by Möbius inversion of `[gcd(u, v) = 1] = sum over d dividing gcd(u, v) of mu(d)`.
3. Substituting `n = p*d` collects every pair `(p, d)` with `p` prime into `h(n) = sum over primes p dividing n of mu(n/p)`.
4. `floor(a/n)` and `floor(b/n)` are constant on each block of equal quotients, so the block contributes `(prefixH[right] - prefixH[left-1]) * floor(a/n) * floor(b/n)`.

| term | meaning |
|---|---|
| `mobius` | Möbius function from a linear sieve |
| `weight` | `h(n)`, then its prefix sums in place |
| `weightPrefix[right] - weightPrefix[left - 1]` | sum of `h` over one quotient block |

## Code

```cpp
      if (value % prime == 0) {
        mobius[multiple] = 0;
        break;
      }
      mobius[multiple] = static_cast<int8_t>(-mobius[value]);
```

```cpp
  for (int prime : primes) {
    int quotient = 1;
    for (int multiple = prime; multiple <= limit; multiple += prime, quotient++) {
      weight[multiple] += mobius[quotient];
    }
  }
  for (int value = 1; value <= limit; value++) {
    weight[value] += weight[value - 1];
  }
```

```cpp
    total += static_cast<long long>(weightPrefix[right] - weightPrefix[left - 1]) *
             firstQuotient * secondQuotient;
    left = right + 1;
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve and prefix | O(M log log M) | O(M) |
| one case | O(sqrt(min(a, b))) | O(1) |

| measure | Big O |
|---|---|
| time | O(M log log M + t * sqrt(M)) |
| space | O(M) |

`M` is the largest `min(a, b)`, at most 9999999.
