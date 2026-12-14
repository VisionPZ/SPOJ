# CRCLE_UI - Circle and UI (SPOJ)

<https://www.spoj.com/problems/CRCLE_UI/>

## Problem

Color N sectors of a circle with K colors so that adjacent sectors differ. N and K are decimals of up to 1000 digits and T < 1000; each answer is taken modulo 10^9+7.

| item | bound |
|---|---|
| cases T | up to 999 |
| N | 1 < N < 10^1000 |
| K | 2 < K < 10^1000 |

Sample:

```
2
2 3
3 3
```

Output:

```
6
6
```

## Idea

The number of proper colorings of a cycle is the chromatic polynomial `(K-1)^N + (-1)^N (K-1)`. Work modulo `p = 10^9+7`: reduce `K-1` mod p, reduce N mod p-1 for the power (Fermat) and mod 2 for the sign, and return 0 when `K-1 ≡ 0 (mod p)`.

## Why It Works

1. Breaking the circle at one sector gives K choices for it and K-1 for each following sector, and the colorings that close with equal end colors must be subtracted; this yields `(K-1)^N + (-1)^N (K-1)`.
2. For prime p and `b = (K-1) mod p ≠ 0`, `b^N mod p` depends only on `N mod (p-1)`, and `(-1)^N` depends only on `N mod 2`.
3. If `b ≡ 0 (mod p)` then both terms are 0 modulo p, so the answer is 0.
4. All three reductions are computed by scanning the decimal strings, so 1000-digit values never need big-integer arithmetic.

| term | meaning |
|---|---|
| `base` | `(K-1) mod p` |
| `exponent` | `N mod (p-1)` |
| `parity` | `N mod 2` |

## Code

```cpp
        long long exponent = decimal_mod(sectors, ORDER);
        long long parity = decimal_mod(sectors, 2);
        long long base = (decimal_mod(colors, MOD) - 1 + MOD) % MOD;
        long long first = (base == 0) ? 0 : power_mod(base, exponent);
        long long second = (parity == 0) ? base : (MOD - base) % MOD;
```

```cpp
static long long decimal_mod(const char *text, long long modulus) {
    long long value = 0;
    for (const char *digit = text; *digit != '\0'; ++digit) {
        value = (value * 10 + (*digit - '0')) % modulus;
    }
    return value;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(digits(N) + digits(K) + log p) | O(1) |
| all test cases | O(input length) | O(1) |
