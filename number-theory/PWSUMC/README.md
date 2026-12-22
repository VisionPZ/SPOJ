# PWSUMC - Power Sum (SPOJ)

https://www.spoj.com/problems/PWSUMC/

## Problem

The input contains up to 100000 lines.
Each line gives two integers: `N` and a prime number `P`.

For the `k`-th line (1-indexed), print `Sum(i^k for i in [1..N]) mod P`.
The values `N` are uniform random, and the primes `P` are log-uniform random.
The judge awards one point per leading line printed before the time limit.

| Item | Value |
| --- | --- |
| Lines `k` | Up to 100000 |
| Upper bound `N` | `0 < N <= 10^9` |
| Prime modulus `P` | `1 < P <= 10^9` |
| Time limit | 25000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
2 5
3 7
2 13
```

Sample output:

```
3
0
9
```

## Idea

Use Fermat's Little Theorem to reduce both the exponent `k` and the upper bound `N` modulo `P`.
Fold `N mod P` down to `r <= (P - 1) / 2` by symmetry around `(P - 1) / 2`.

Sum powers directly with a linear prime sieve when `e = P - 2` or `r <= 5 * m`.
Otherwise interpolate `S_e(x)` in `u = x * (x + 1)` so the node count drops in half.
Stop cleanly at `23.0 s` CPU time and flush stdout so the challenge judge grades all completed lines.

## Why It Works

1. For `P = 2`, every odd `i` adds `1` and every even `i` adds `0`.
   The answer is `(N - (N >> 1)) & 1`.
2. For odd prime `P`, let `e = k % (P - 1)`.
   When `e = 0`, every nonzero residue raised to `k` equals `1`, giving `(N - N / P) % P`.
3. For `1 <= e <= P - 2`, the full period sum `Sum(i^e for i in [1..P-1])` is `0 mod P`.
   If `q = N % P` equals `0` or `P - 1`, the sum is `0`.
4. Fold `q` to `r = min(q, P - 1 - q)`.
   Negate only when `q > r` and `e` is even.
   If `e` is even and `r = (P - 1) / 2`, pairing terms gives `0`.
5. Exponents `e` from `1` to `4` use exact closed forms with no modular inverse call.
   Values `r = 1` and `r = 2` return immediately.
6. `S_e(-1 - x) = S_e(x)` for odd `e`, and `S_e(-1 - x) = -S_e(x)` for even `e`.
   Writing `u = x * (x + 1)` cuts node count to `m = ceil(e / 2)`.
7. Factoring `u_i - u_j = (i - j)(i + j + 1)` collapses each Lagrange denominator to factorial inverses.
   For `e <= P - 3`, `2m + 1 < P` holds, so all factorials are invertible modulo `P`.
8. For `e = P - 2`, `r <= (P - 1) / 2` holds and `i^(P - 2)` equals `i^-1 mod P`.
   Batch inversion computes all prime inverses using one extended-GCD inverse.
9. Factorials multiply two consecutive indices per 64-bit Barrett step because `P * k * (k + 1) < 2^64`.
   The evaluation loop runs 4 chunks in portable SSE2 Montgomery form with 8-term lazy reduction.
10. Prime powers run 8-way left-to-right Montgomery exponentiation, saving one squaring and multiply per prime.
    The `SafeCpuBudgetSec` check runs every 16 lines and exits `0` cleanly before the 25 s hard kill.

| Variable | Meaning |
| --- | --- |
| `expVal` | Reduced exponent `k % (P - 1)` |
| `rVal` | Folded bound `min(q, P - 1 - q)` |
| `m` | Node count `e / 2` (even `e`) or `(e + 1) / 2` (odd `e`) |
| `barrettMult` | Precomputed `floor(2^64 / P)` for fast 64-bit reduction |
| `negInv` | Value satisfying `P * negInv = -1 (mod 2^32)` |
| `SafeCpuBudgetSec` | Clean-exit CPU threshold (`23.0` seconds) |

In sample 1, `k = 1`, `N = 2`, `P = 5`, so `1 + 2 = 3 (mod 5)`.
In sample 2, `k = 2`, `N = 3`, `P = 7`, so `1 + 4 + 9 = 14 = 0 (mod 7)`.
In sample 3, `k = 3`, `N = 2`, `P = 13`, so `1 + 8 = 9 (mod 13)`.

## Code

Barrett and Montgomery arithmetic helpers:

```cpp
static inline u32 fastMod64(u64 value, u32 modulus, u64 barrettMult) {
    u64 quot = static_cast<u64>((static_cast<u128>(value) * barrettMult) >> 64);
    u64 rem = value - quot * modulus;
    return static_cast<u32>(rem >= modulus ? rem - modulus : rem);
}
```

```cpp
static inline u32 montMul(u32 left, u32 right, u32 modulus, u32 negInv) {
    u64 prod = static_cast<u64>(left) * right;
    u32 factor = static_cast<u32>(prod) * negInv;
    u32 reduced = static_cast<u32>((prod + static_cast<u64>(factor) * modulus) >> 32);
    return reduced >= modulus ? reduced - modulus : reduced;
}
```

```cpp
static inline __m128i sseMontMul(__m128i left, __m128i right, __m128i modV, __m128i negInvV, __m128i modMinus1V) {
    __m128i prod = _mm_mul_epu32(left, right);
    __m128i factor = _mm_mul_epu32(prod, negInvV);
    __m128i added = _mm_add_epi64(prod, _mm_mul_epu32(factor, modV));
    __m128i reduced = _mm_srli_epi64(added, 32);
    __m128i greater = _mm_cmpgt_epi32(reduced, modMinus1V);
    return _mm_sub_epi32(reduced, _mm_and_si128(greater, modV));
}
```

Case reduction and dispatch:

```cpp
static u32 solveCase(u64 lineIndex, u64 nVal, u32 modulus) {
    if (modulus == 2u) {
        return static_cast<u32>((nVal - (nVal >> 1)) & 1u);
    }
    u32 expVal = static_cast<u32>(lineIndex % (modulus - 1u));
    if (expVal == 0u) {
        return static_cast<u32>((nVal - nVal / modulus) % modulus);
    }
    u32 qVal = static_cast<u32>(nVal % modulus);
    if (qVal == 0u || qVal == modulus - 1u) {
        return 0u;
    }
    u32 altVal = modulus - 1u - qVal;
    u32 rVal = qVal;
    bool negate = false;
    if (altVal < qVal) {
        rVal = altVal;
        negate = (expVal & 1u) == 0u;
    }
    if ((expVal & 1u) == 0u && rVal == ((modulus - 1u) >> 1)) {
        return 0u;
    }
    u32 ans = 0u;
    if (rVal == 1u) {
        ans = 1u;
    } else if (rVal == 2u) {
        u32 negInv = calcNegInv(modulus);
        u32 oneMont = static_cast<u32>((1ULL << 32) % modulus);
        u32 r2 = static_cast<u32>((static_cast<u64>(oneMont) * oneMont) % modulus);
        u32 p2 = montMul(montPow(montMul(2u, r2, modulus, negInv), expVal, modulus, negInv, oneMont), 1u, modulus, negInv);
        ans = addMod(1u, p2, modulus);
    } else if (expVal == 1u) {
        ans = sumPower1(rVal, modulus);
    } else if (expVal == 2u) {
        ans = sumPower2(rVal, modulus);
    } else if (expVal == 3u) {
        u32 s1 = sumPower1(rVal, modulus);
        ans = static_cast<u32>((static_cast<u64>(s1) * s1) % modulus);
    } else if (expVal == 4u) {
        ans = sumPower4(rVal, modulus);
    } else {
        u32 mVal = (expVal & 1u) == 0u ? (expVal >> 1) : ((expVal + 1u) >> 1);
        if (expVal == modulus - 2u || static_cast<u64>(rVal) <= static_cast<u64>(mVal) * 5u) {
            ans = directSum(static_cast<int>(rVal), expVal, modulus);
        } else {
            u64 barrettMult = (~0ULL) / modulus;
            ans = lagrangeHybrid(rVal, expVal, modulus, barrettMult);
        }
    }
    if (negate && ans != 0u) ans = modulus - ans;
    return ans;
}
```

Streaming main loop with CPU-budget exit guard:

```cpp
int main() {
    clock_t startClock = clock();
    double limitTicks = SafeCpuBudgetSec * static_cast<double>(CLOCKS_PER_SEC);
    u64 nVal = 0;
    u64 pVal = 0;
    u64 lineIndex = 0;
    while (readNextUInt64(nVal) && readNextUInt64(pVal)) {
        if ((lineIndex & 15u) == 0u && lineIndex > 0u) {
            if (static_cast<double>(clock() - startClock) >= limitTicks) break;
        }
        ++lineIndex;
        u32 ans = solveCase(lineIndex, nVal, static_cast<u32>(pVal));
        appendUInt32Line(ans);
    }
    flushOutput();
    return 0;
}
```

## Complexity

Let `e = k % (P - 1)` and `r = min(N % P, P - 1 - N % P)`.
Let `m = ceil(e / 2)`.

- Time per line: `O(min(r, e))` modular operations.
  The prime sieve uses `O(L / log L * log e)` multiplications for primes and `O(L)` for composites, where `L` is `r` or `m`.
- Total time for `K` lines: `O(Sum_{k=1..K} min(r_k, e_k))`.
- Space: `O(max L)` for sieve and interpolation arrays, plus fixed `ReadChunkBytes` and `FlushBlockBytes` I/O buffers.
