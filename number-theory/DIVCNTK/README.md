# DIVCNTK - Counting Divisors (general) (SPOJ)

<https://www.spoj.com/problems/DIVCNTK/>

## Problem

For T cases, each with N and K up to 10^10, compute S_K(N) = Σ_{i=1..N} σ0(i^K) modulo 2^64, where σ0 is the number of positive divisors.

| item | bound |
|---|---|
| cases T | up to 10000 |
| N, K | 1 to 10^10 |
| time | 5 s per file (file 1: 1 s) |

Sample:

```
5
1 3
2 3
3 3
10 3
100 3
```

Output:

```
1
5
9
73
2302
```

## Idea

For i = ∏p^a the power is i^K = ∏p^(aK), so σ0(i^K) = ∏(aK+1). That makes f(i) = σ0(i^K) multiplicative with f(p^a) = aK+1, and the answer is the prefix sum of f. A Min_25 sieve computes it in two passes: a prime-counting sieve gives π(v) at every distinct floor value v = ⌊N/j⌋, then a recursion peels off prime powers.

The naive way factors every i up to N and multiplies its exponents, which N = 10^10 rules out.

## Why It Works

1. For i = ∏p^a, i^K = ∏p^(aK), so σ0(i^K) = ∏(aK+1); hence f is multiplicative with f(p^a) = aK+1 and S_K(N) = 1 + T(N, 0).
2. T(v, j) sums f(m) over 2 ≤ m ≤ v whose smallest prime factor is above the j-th prime. Splitting m = p^a·m′ at its smallest prime gives T(v, j) = (K+1)(π(v) − j) + Σ_{p ≤ √v} Σ_{a≥1} f(p^a)(1 + T(v/p^a, next(p))).
3. The term (K+1)(π(v) − j) covers every prime in (p_j, v]: such a prime appears once, with f(p) = K+1.
4. Every v in the recursion is a floor value ⌊N/d⌋, since ⌊⌊N/a⌋/b⌋ = ⌊N/(ab)⌋, so one table of O(√N) slots serves all recursive calls.
5. The prime table starts at g(v) = v − 1 and crosses out multiples of each prime p: g(v) −= g(v/p) − π(p−1). After every p ≤ √N is processed, g(v) = π(v).
6. All arithmetic is unsigned 64-bit, whose defined wraparound is exactly arithmetic modulo 2^64.

| term | meaning |
|---|---|
| `f(m)` | σ0(m^K) |
| `T(v, j)` | f-sum over m ≤ v with smallest prime factor above the j-th prime |
| `π(v)` | number of primes ≤ v |
| `S_K(N)` | 1 + T(N, 0) |

## Code

Small values sit at the tail of the table and large floor values at N/v:

```cpp
  int slot(u64 v) const {
    if (v <= root) return count - (int)v + 1;
    return (int)(bound / v);
  }
```

The prime table is sieved by every prime p ≤ √N, each slot subtracting the count of surviving multiples below p:

```cpp
      u64 before = primeCount[(size_t)slot(prime - 1)];
      u64 square = prime * prime;
      int last = square <= root ? count - (int)square + 1 : (int)(n / square);
      for (int index = 1; index <= last; index++) {
        u64 quotient = value[(size_t)index] / prime;
        primeCount[(size_t)index] -=
            primeCount[(size_t)slot(quotient)] - before;
      }
```

The recursion handles one prime at a time: the exponent-1 branch, then every higher power p^e with weight eK+1:

```cpp
      result += (k + 1) * sumAbove(v / prime, index + 1, k);
      u64 power = prime * prime;
      u64 exponent = 2;
      while (power <= v) {
        result += (exponent * k + 1) * (1 + sumAbove(v / power, index + 1, k));
        if (power > v / prime) break;
        power *= prime;
        exponent++;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve of primes to 10^5 | O(√N log log N) | O(√N) |
| one query | O(N^(3/4) / log N) | O(√N) |

| measure | Big O |
|---|---|
| time | O(√N log log N + N^(3/4) / log N) per query |
| space | O(√N) |

The naive form costs O(N) per query, because it factors every i up to N.
