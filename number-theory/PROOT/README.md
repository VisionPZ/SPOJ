# PROOT - Primitive Root (SPOJ)

<https://www.spoj.com/problems/PROOT/>

## Problem

For a prime `p`, an integer `r` is a primitive root of `p` when `r, r², ..., r^(p-1)` are all distinct modulo `p`. Each test case gives `p` and `n` candidates, and every candidate must be answered `YES` or `NO`. Input ends with `p = 0, n = 0`.

| item | bound |
|---|---|
| p | prime, p < 2^31 |
| n | 1 to 100 candidates per case |
| test cases | at most 60 |
| candidate r | 0 ≤ r < p |

Sample:

```
5 2
3
4

7 2
3
4

0 0
```

Output:

```
YES
NO
YES
NO
```

## Idea

`r` is a primitive root modulo `p` exactly when its multiplicative order is `p - 1`. Because `p` is prime, the order divides `p - 1`, so it is enough to factor `p - 1` and check `r^((p-1)/q) != 1 (mod p)` for every prime `q` dividing `p - 1`. Factorization is trial division, the powers use binary exponentiation, and `p < 2^31` keeps every product below `2^62`, inside signed 64-bit range.

## Why It Works

1. Fermat's theorem gives `r^(p-1) = 1 (mod p)` for every `r` not divisible by `p`, so the order of `r` divides `p - 1`.
2. If the order `d` is a proper divisor of `p - 1`, then `(p-1)/d` has a prime factor `q`, and `r^((p-1)/q) = (r^d)^((p-1)/(d*q)) = 1 (mod p)`.
3. Conversely, `r^((p-1)/q) = 1` means the order divides `(p-1)/q < p - 1`.
4. So the order equals `p - 1` iff no prime `q | p - 1` passes the check; all factors of `p - 1` must be tested, not just one.
5. `r = 0` has no order and is rejected directly; for `p = 2` there are no prime factors and `r = 1` is accepted.
6. `p * p < 2^62 < 2^63`, so the 64-bit multiplication in the exponentiation cannot overflow.

## Code

```cpp
static long long modPow(long long base, long long exponent, long long modulus) {
  long long result = 1 % modulus;
  base %= modulus;
  while (exponent > 0) {
    if (exponent & 1) result = result * base % modulus;
    base = base * base % modulus;
    exponent >>= 1;
  }
  return result;
}
```

```cpp
    for (long long divisor = 2; divisor * divisor <= remaining; ++divisor) {
      if (remaining % divisor == 0) {
        primeFactors.push_back(divisor);
        while (remaining % divisor == 0) remaining /= divisor;
      }
    }
```

```cpp
      bool primitive = candidate != 0;
      for (long long factor : primeFactors) {
        if (primitive && modPow(candidate, (prime - 1) / factor, prime) == 1) {
          primitive = false;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| factor one p - 1 | O(√p) | O(ω(p-1)) |
| one candidate | O(ω(p-1) · log p) | O(1) |
| all cases | O(60 · (√p + 100 · ω(p-1) · log p)) | O(ω(p-1)) |

| measure | Big O |
|---|---|
| time | √p + n log p per case |
| space | O(number of distinct prime factors of p-1) |
