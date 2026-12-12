# DIVSUM2 - Divisor Summation (2) (SPOJ)

<https://www.spoj.com/problems/DIVSUM2/>

## Problem

For each of up to 500 numbers n (1 ≤ n ≤ 1e16), print the sum of all divisors of n strictly smaller than n.

| item | bound |
|---|---|
| cases T | 500 |
| n | 1 to 1e16 |

Sample:

```
3
2
10
20
```

Output:

```
1
8
22
```

## Idea

Sum of divisors is multiplicative: if `n = p1^e1 * p2^e2 * ...`, then `sigma(n) = product of (1 + p + ... + p^e)` over the prime powers. The proper divisor sum is `sigma(n) - n`. Trial division to 1e8 per case is hopeless at 500 cases, so the algorithm peels off factors with Pollard's rho, guarded by a deterministic 64-bit Miller-Rabin test.

## Why It Works

1. Every divisor of n appears exactly once in the expansion of the product over prime powers, so the product equals `sigma(n)`.
2. Miller-Rabin with the seven bases `2, 325, 9375, 28178, 450775, 9780504, 1795265022` is exact for every n below 2^64, and 1e16 is far below that.
3. Pollard's rho finds a non-trivial factor d of a composite n; recursing on d and n/d lists every prime factor.
4. The proper divisor sum is `sigma(n) - n`, because the only divisor removed is n itself.
5. `a * b % m` is done in `unsigned __int128`, so no product of two values below 1e16 wraps.

| term | meaning |
|---|---|
| `sigma` | sum of all divisors |
| `factors` | prime factors with repetition |
| `mulmod` | overflow-free 128-bit product |

## Code

```cpp
u64 mulmod(u64 a, u64 b, u64 m) {
  return static_cast<u64>(static_cast<u128>(a) * b % m);
}
```

```cpp
    u128 sigma = 1;
    for (int i = 0; i < factorCount;) {
      int j = i;
      while (j < factorCount && factors[j] == factors[i]) ++j;
      u128 term = 0;
      u128 power = 1;
      for (int e = 0; e <= j - i; ++e) {
        term += power;
        power *= factors[i];
      }
      sigma *= term;
      i = j;
    }
    std::printf("%llu\n", static_cast<u64>(sigma - n));
```

## Complexity

| phase | time | space |
|---|---|---|
| primality test | O(log n) modular multiplications | O(1) |
| rho factorization | O(n^(1/4)) expected steps | O(log n) factor stack |
| divisor sum | O(number of prime factors) | O(1) |

| measure | Big O |
|---|---|
| time | O(n^(1/4) log n) expected per case |
| space | O(log n) |
