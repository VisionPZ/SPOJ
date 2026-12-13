# SMALL - Smallest number (SPOJ)

<https://www.spoj.com/problems/SMALL/>

## Problem

For each N, output the smallest number divisible by every integer from 1 to N, modulo 1000000007.

| item | bound |
|---|---|
| cases T | at most 500 |
| N | 1 to 10000 |

Sample:

```
1
5
```

Output:

```
60
```

## Idea

The answer is LCM(1..N). In its prime factorization a prime p appears with exponent k where p^k is the largest power of p not exceeding N. Going from N-1 to N only changes the answer when N is itself a prime power p^k, and then the LCM gains exactly one factor p. So the table is built incrementally: `lcm[N] = lcm[N-1] * p` if N is a power of the prime p, and `lcm[N] = lcm[N-1]` otherwise.

## Why It Works

1. Every integer m in 1..N divides LCM(1..N), and any common multiple of 1..N is a multiple of the LCM, so the LCM is the smallest valid number.
2. For each prime p, the exponent in the LCM is the largest k with p^k <= N, because p^k itself is in the range while p^(k+1) is not.
3. N contributes a new prime p to the LCM exactly when N = p^k for some k >= 1; every other N adds no new prime power.
4. Multiplying modulo 1000000007 preserves the answer modulo 1000000007 because each step multiplies by a factor at most 10000, and the accumulated product fits in a 64-bit integer before reduction.

| term | meaning |
|---|---|
| `spf[n]` | smallest prime factor of n |
| `lcm[n]` | LCM(1..n) modulo 1000000007 |

## Code

```cpp
    for (int i = 2; i <= MAXN; ++i) {
        if (spf[i] == 0) {
            for (int j = i; j <= MAXN; j += i) {
                if (spf[j] == 0) {
                    spf[j] = i;
                }
            }
        }
    }
```

```cpp
    lcm[1] = 1;
    for (int n = 2; n <= MAXN; ++n) {
        int rest = n;
        int p = spf[n];
        while (rest % p == 0) {
            rest /= p;
        }
        lcm[n] = lcm[n - 1] * (rest == 1 ? p : 1) % MOD;
    }
```

```cpp
    while (t-- > 0) {
        int n = 0;
        if (scanf("%d", &n) != 1) {
            return 0;
        }
        printf("%lld\n", lcm[n]);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve and table | O(MAXN log log MAXN) | O(MAXN) |
| one query | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(MAXN log log MAXN + T) |
| space | O(MAXN) |
