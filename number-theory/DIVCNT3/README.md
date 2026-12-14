# DIVCNT3 - Counting Divisors (cube) (SPOJ)

<https://www.spoj.com/problems/DIVCNT3/>

## Problem

For T queries, each with N up to 10^11, compute S3(N) = sum over i = 1..N of σ0(i³), the divisor count of every cube summed.

| item | bound |
|---|---|
| cases T | up to 10000 |
| N | 1 to 10^11 |
| memory | 1536 MB |
| source | 12288 bytes |
| time | 20 s per file |

Sample:

```
5
1
2
3
10
100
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

Sieve the answer like a prime table, but keep a running total per value instead of a list of numbers.

For i = ∏p^a the cube is i³ = ∏p^(3a), so σ0(i³) = ∏(3a+1), and that product equals Σ_{d|i} 3^ω(d). So S3 is the prefix sum of a multiplicative function f with f(p^a) = 3a+1. A Min_25-style sieve computes it in two passes: a table of π(v) at every distinct floor value v = ⌊N/k⌋, then a recursion that peels off prime powers. Only O(√N) floor values exist, so N = 10^11 needs about a million table slots instead of a hundred billion steps.

The naive way factors each i up to N and multiplies its exponents. That visits every i, which N = 10^11 rules out.

## Why It Works

1. For i = ∏p^a, i³ = ∏p^(3a), so σ0(i³) = ∏(3a+1). Expanding ∏(1+3a) gives Σ_{d|i} 3^ω(d): each prime of d contributes either 1 or 3.
2. Hence f(m) = σ0(m³) is multiplicative with f(p^a) = 3a+1, and S3(N) = Σ_{m≤N} f(m) = 1 + T(N, 0).
3. T(v, j) sums f(m) over m ≤ v whose smallest prime factor is above the j-th prime. Splitting m = p^a·m' at its smallest prime gives T(v, j) = 4(π(v) − j) + Σ_{p ≤ √v} Σ_a f(p^a)(1 + T(v/p^a, next(p))).
4. The term 4(π(v) − j) covers every prime in (√v, v]: it appears only once, and f(p) = 4.
5. Every v in the recursion is a floor value ⌊N/k⌋, so one table of O(√N) slots serves them all.
6. The prime table starts at g(v) = v − 1 and crosses out multiples of each prime p: g(v) −= g(v/p) − π(p−1). Once every p ≤ √N is done, g(v) = π(v).

| term | meaning |
|---|---|
| `f(m)` | σ0(m³) |
| `T(v, j)` | f-sum over m ≤ v with smallest prime factor above the j-th prime |
| `π(v)` | number of primes ≤ v |
| `S3(N)` | 1 + T(N, 0) |

Worked example, N = 10. Each row adds f(i) to the running total:

| i | σ0(i³) | running total |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 4 | 5 |
| 3 | 4 | 9 |
| 4 | 7 | 16 |
| 5 | 4 | 20 |
| 6 | 16 | 36 |
| 7 | 4 | 40 |
| 8 | 10 | 50 |
| 9 | 7 | 57 |
| 10 | 16 | 73 |

The final total, 73, matches the sample.

## Code

The slot map turns a floor value into its table index: small values sit at the tail, large ones at N/v.

```cpp
  int slot(long long value) const {
    if (value <= root) return slotCount - (int)value + 1;
    return (int)(bound / value);
  }
```

The prime table is sieved by every prime p ≤ √N, and each slot subtracts the count of multiples that survive below p.

```cpp
      long long alreadyCounted = primeCount[(std::size_t)slot(prime - 1)];
      long long square = prime * prime;
      int last = square <= root ? slotCount - (int)square + 1
                                : (int)(n / square);
      for (int index = 1; index <= last; index++) {
        long long quotient = slotValue[(std::size_t)index] / prime;
        primeCount[(std::size_t)index] -=
            primeCount[(std::size_t)slot(quotient)] - alreadyCounted;
      }
```

The recursion handles one prime at a time: an exponent-1 branch, then every higher power p^e with weight 3e+1.

```cpp
      long long prime = primes[(std::size_t)index];
      if (prime * prime > value) break;
      result += 4 * sumAbove(value / prime, index + 1);
      long long power = prime * prime;
      int exponent = 2;
      while (power <= value) {
        result += (long long)(3 * exponent + 1) *
                  (1 + sumAbove(value / power, index + 1));
        if (power > value / prime) break;
        power *= prime;
        exponent++;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve to L = 10^6 | O(L) | O(L) |
| one query | O(N^(3/4) / log N) | O(√N) |

| measure | Big O |
|---|---|
| time | O(L + Σ N_i^(3/4) / log N_i) |
| space | O(L + √N) |

The naive form costs O(N) per query, because it visits every i up to N.
