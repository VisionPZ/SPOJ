# DIVFACT - Divisors of Factorial (SPOJ)

<https://www.spoj.com/problems/DIVFACT/>

## Problem

For each `N`, count the divisors of `N!` and print the count modulo 10^9+7.

Input: `T`, then `T` lines with `N`.

| item | bound |
|---|---|
| cases `T` | 1 to 500 |
| `N` | 0 to 50000 |
| time limit | 1 s |
| memory limit | 1536 MB |

Sample:

```
3
2
3
4
```

Output:

```
2
4
8
```

## Idea

If `N! = 2^e2 * 3^e3 * ...`, the divisor count is `(e2+1)(e3+1)...`. Legendre's formula gives each exponent: `e = N/p + N/p^2 + N/p^3 + ...`.

That is O(pi(N) log N) per case after a sieve. Multiplying out `N!` itself would be enormous.

## Why It Works

1. Every divisor picks an exponent from 0 to `e` for each prime, so there are `e+1` choices per prime.
2. Choices multiply, giving the divisor count.
3. `N/p^k` counts multiples of `p^k` up to `N`, so their sum counts each factor `p` exactly once.
4. The count is taken modulo 10^9+7 at each step.

| term | meaning |
|---|---|
| `primes` | all primes up to 50000 |
| `exponent` | power of one prime in `N!` |
| `answer` | running divisor count |

Example `N = 4`: `4! = 24 = 2^3 * 3`, so the count is `(3+1)(1+1) = 8`.

## Code

Legendre's formula for one prime:

```cpp
    for (int index = 0; index < primeCount && primes[index] <= value; index++) {
      int prime = primes[index];
      long long exponent = 0;
      for (long long power = prime; power <= value; power *= prime)
        exponent += value / power;
```

Multiplying the divisor count modulo 10^9+7:

```cpp
      answer = answer * ((exponent + 1) % modulus) % modulus;
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(M log log M) | O(M) |
| one case | O(pi(N) log N) | O(1) |

Big O: time O(M log log M + T pi(N) log N), space O(M), with M = 50000.
