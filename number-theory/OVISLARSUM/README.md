# OVISLARSUM - Sum of i mod mod (SPOJ)

<https://www.spoj.com/problems/OVISLARSUM/>

## Problem

Given `L`, `R` and `mod`, print the value of `sum += i % mod` for `i` from `L` to `R`, reduced modulo `10^9+7`.

| item | bound |
|---|---|
| L | 1 to 10^18 |
| R | L to 10^18 |
| mod | 1 to 10^18 |

Sample:

```
4 5 6
```

Output:

```
9
```

## Idea

Define the prefix `f(N) = sum_{i=0}^{N} (i mod M)`. With `q = N / M` and `r = N % M` the values split into `q` complete blocks `0..M-1` plus a partial block `0..r`:

`f(N) = q * M * (M-1) / 2 + r * (r+1) / 2`

The answer is `(f(R) - f(L-1)) mod P`, with `P = 10^9+7`. Every factor is reduced modulo `P` and the division by two becomes multiplication by the modular inverse `(P+1)/2`.

## Why It Works

1. For any `i`, `i mod M` equals `i - M * floor(i / M)`, so the residue sequence is periodic with period `M`: `0, 1, ..., M-1, 0, 1, ...`.
2. The integers `0..N` contain exactly `q = N / M` full periods, each summing to `M(M-1)/2`, followed by the `r+1` values `0..r` summing to `r(r+1)/2`.
3. Subtracting `f(L-1)` from `f(R)` leaves exactly the terms `L..R`.
4. `P` is prime and odd, so `2` is invertible modulo `P`; each intermediate product is below `P^2 < 2^64`, so plain 64-bit arithmetic is exact.

## Code

```cpp
static unsigned long long prefixSum(unsigned long long limit, unsigned long long modulus) {
  unsigned long long blocks = limit / modulus;
  unsigned long long remainder = limit % modulus;
  unsigned long long fullBlock =
      multiply(multiply(modulus % MOD, (modulus - 1) % MOD), INVERSE_TWO);
  unsigned long long partial =
      multiply(multiply(remainder % MOD, (remainder + 1) % MOD), INVERSE_TWO);
  return (multiply(blocks % MOD, fullBlock) + partial) % MOD;
}
```

```cpp
    unsigned long long total =
        (prefixSum(right, modulus) + MOD - prefixSum(left - 1, modulus)) % MOD;
    std::printf("%llu\n", total);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | constant |
| space | O(1) |
