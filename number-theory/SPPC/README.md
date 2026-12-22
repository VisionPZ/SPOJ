# SPPC — The SPP constant challenge (SPOJ)

https://www.spoj.com/problems/SPPC/

## Problem

Count the number of edge-adjacent key walks of length $N$ on a 6-by-6 keypad, modulo $M$. Every consecutive pair of keys in a password must share a horizontal or vertical edge.

Each input line gives two integers `N` and `M`, up to `666,666` lines. Output one line per pair holding the password count modulo `M`.

The table below lists the problem constraints and judge limits.

| Item | Value |
|---|---|
| Input lines | `666,666` |
| Password length $N$ | $1 \le N \le 10^{18}$ |
| Modulus $M$ | $2 \le M \le 10^9$ |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every query fits in 64-bit input parsing and a 32-bit unsigned answer.

Sample input:

```
1 10
2 100
987654321123456789 1000000000
```

Sample output:

```
6
20
831617808
```

## Idea

Think of folding a square sheet of paper along its creases until all matching corners sit together. A 6-by-6 grid splits into two identical paths of length 6, and their symmetric eigenvalues collapse into one cubic ring.

We compute a single power $t^{N-1} \bmod (t^3 - t^2 - 2t + 1)$ using branchless Montgomery multiplication (division-free modular reduction using powers of two). A 6-term quadratic form recovers the reciprocal root power with zero extra exponentiation. Six independent queries advance together across four SSE2 lanes and two scalar lanes, hiding multiplication latency and removing branch mispredictions.

This dual-port cubic loop keeps every query near sixty branchless squarings across disjoint execution units.

## Why It Works

1. The 6-by-6 grid is the Cartesian product $P_6 \square P_6$ of two six-vertex paths.
2. Only the three symmetric eigenvectors of $P_6$ contribute to the total walk sum. Their eigenvalues $\lambda_0, \lambda_1, \lambda_2$ are the roots of $s(x) = x^3 - x^2 - 2x + 1$.
3. Pair sums $\lambda_i + \lambda_j$ form two orbits: $2\lambda_i$ on the diagonal and $\lambda_i + \lambda_j = 1 - \lambda_k = \lambda_k^{-1}$ off the diagonal.
4. Let $k = N - 1$ and write $t^k = a + b t + c t^2 \bmod s(t)$. One ring element determines both eigenvalue orbits.
5. Because $N(t) = -1$, the inverse $t^{-k} = (-1)^k t^k(\sigma(t)) t^k(\sigma^2(t))$ is a quadratic polynomial in $(a, b, c)$ with no division.
6. Evaluating the trace on $t^{-k}$ collapses into one 6-term quadratic form $B(k)$, and symmetry pulls out a factor of 4.
7. The discriminant of $s(x)$ is $7^2$, so the exact integer formula divides by 7 at the end.
8. Split $M = 2^v \cdot 7^w \cdot M_r$. Factor 7 uses a 21-entry table when $w = 1$, and modulus $7^{w+1}$ when $w \ge 2$.
9. For $M_r \le 10^9$, `8 * M_r^2` fits in `uint64_t`, and two branchless subtractions keep every Montgomery result inside $[0, M_r)$.
10. For $M = 7^{10} \cdot c$, modulus $7^{11} = 1{,}977{,}326{,}743$ uses per-product reduction so no 64-bit value overflows.
11. Batching four SSE2 lanes with two scalar lanes splits multiplies across vector and integer pipelines without requiring AVX.

The table below lists each closed-form term in the final count.

| Term | Formula |
|---|---|
| Step count | $k = N - 1$ |
| Ring modulus | $s(t) = t^3 - t^2 - 2t + 1$ |
| First sum | $A(k) = 53 a + 95 b + 171 c$ |
| Second sum | $B(k) = (-1)^k (5 a^2 - 10 b^2 + 22 c^2 + 2 a b + 22 a c - 5 b c)$ |
| Total walks | $W(N) = \dfrac{4 \cdot (2^k A(k) + 2 B(k))}{7}$ |

All coefficients stay exact integers, and 7 always divides the numerator.

The table below traces the formula for lengths $N = 1$ through $5$.

| $N$ | $k$ | $(a, b, c)$ | $A(k)$ | $B(k)$ | $W(N)$ |
|---|---|---|---|---|---|
| 1 | 0 | (1, 0, 0) | 53 | 5 | 36 |
| 2 | 1 | (0, 1, 0) | 95 | 10 | 120 |
| 3 | 2 | (0, 0, 1) | 171 | 22 | 416 |
| 4 | 3 | (-1, 2, 1) | 308 | 49 | 1464 |
| 5 | 4 | (-1, 1, 3) | 555 | 110 | 5200 |

Each row matches direct 36-cell keypad dynamic programming and the sample values modulo 10 and 100.

## Code

Bulk reader and digit scanner:

```cpp
static inline bool refillInput() {
    inputLen = std::fread(inputBuffer, 1, inputBufferSize, stdin);
    inputPos = 0;
    return inputLen > 0;
}

static inline bool nextUint64(uint64_t &target) {
    int byteVal = 0;
    for (;;) {
        if (__builtin_expect(inputPos >= inputLen, 0)) {
            if (!refillInput()) {
                return false;
            }
        }
        byteVal = static_cast<unsigned char>(inputBuffer[inputPos++]);
        if (static_cast<unsigned>(byteVal - '0') <= 9u) {
            break;
        }
    }
    uint64_t parsed = static_cast<uint64_t>(byteVal - '0');
    for (;;) {
        if (__builtin_expect(inputPos >= inputLen, 0)) {
            if (!refillInput()) {
                break;
            }
        }
        byteVal = static_cast<unsigned char>(inputBuffer[inputPos++]);
        unsigned digit = static_cast<unsigned>(byteVal - '0');
        if (digit > 9u) {
            break;
        }
        parsed = parsed * 10u + digit;
    }
    target = parsed;
    return true;
}
```

`inputBuffer` holds 1 MiB at a time, so `refillInput` avoids per-line read calls. `nextUint64` skips spaces, tabs, blank lines, and carriage returns, handling split tokens across chunks in $O(1)$ per byte.

Buffered output formatter using a two-digit lookup table:

```cpp
static inline void writeUint32Line(uint32_t value) {
    if (__builtin_expect(outputLen >= flushThreshold, 0)) {
        flushOutput();
    }
    char scratch[12];
    int writePos = 12;
    while (value >= 100u) {
        uint32_t quotient = value / 100u;
        uint32_t remainder = value - quotient * 100u;
        writePos -= 2;
        scratch[writePos] = digitPairs[remainder * 2];
        scratch[writePos + 1] = digitPairs[remainder * 2 + 1];
        value = quotient;
    }
    if (value >= 10u) {
        writePos -= 2;
        scratch[writePos] = digitPairs[value * 2];
        scratch[writePos + 1] = digitPairs[value * 2 + 1];
    } else {
        scratch[--writePos] = static_cast<char>('0' + value);
    }
    int digitLen = 12 - writePos;
    std::memcpy(outputBuffer + outputLen, scratch + writePos, static_cast<size_t>(digitLen));
    outputLen += static_cast<size_t>(digitLen);
    outputBuffer[outputLen++] = '\n';
}
```

`digitPairs` emits two decimal characters per division by 100. `outputBuffer` flushes in 512 KiB blocks to minimize stream overhead.

Branchless scalar and SSE2 Montgomery reduction helpers:

```cpp
static inline uint32_t condSubBranchless(uint32_t value, uint32_t modulus) {
    uint32_t diff = value - modulus;
    uint32_t signMask = static_cast<uint32_t>(static_cast<int32_t>(diff) >> 31);
    return diff + (signMask & modulus);
}

static inline uint32_t unsignedRedc1(uint64_t value, uint32_t modulus, uint32_t negInv) {
    uint32_t factor = static_cast<uint32_t>(value) * negInv;
    uint32_t high = static_cast<uint32_t>((value + static_cast<uint64_t>(factor) * modulus) >> 32);
    return condSubBranchless(high, modulus);
}

static inline uint32_t unsignedRedc3(uint64_t value, uint32_t modulus, uint32_t negInv) {
    uint32_t factor = static_cast<uint32_t>(value) * negInv;
    uint32_t high = static_cast<uint32_t>((value + static_cast<uint64_t>(factor) * modulus) >> 32);
    return condSubBranchless(condSubBranchless(high, modulus), modulus);
}

static inline __m128i sseCondSub(__m128i value, __m128i modulus) {
    __m128i diff = _mm_sub_epi64(value, modulus);
    __m128i signMask = _mm_shuffle_epi32(diff, _MM_SHUFFLE(3, 3, 1, 1));
    return _mm_add_epi64(diff, _mm_and_si128(signMask, modulus));
}

static inline __m128i sseRedc1(__m128i value, __m128i modulus, __m128i negInv) {
    __m128i factor = _mm_mul_epu32(value, negInv);
    __m128i high = _mm_srli_epi64(_mm_add_epi64(value, _mm_mul_epu32(factor, modulus)), 32);
    return sseCondSub(high, modulus);
}

static inline __m128i sseRedc3(__m128i value, __m128i modulus, __m128i negInv) {
    __m128i factor = _mm_mul_epu32(value, negInv);
    __m128i high = _mm_srli_epi64(_mm_add_epi64(value, _mm_mul_epu32(factor, modulus)), 32);
    return sseCondSub(sseCondSub(high, modulus), modulus);
}
```

Both paths avoid conditional branches completely. Because $M \le 10^9$, `high` is strictly below $3 M < 2^{32}$ and `diff` stays inside signed 32-bit range.

Dual-port SSE2 and scalar inner loop inside `solveOddDual`:

```cpp
    for (int bitPos = maxBit; bitPos >= 0; --bitPos) {
        for (int pairIdx = 0; pairIdx < vecPairCount; ++pairIdx) {
            __m128i val0 = vecCoef0[pairIdx];
            __m128i val1 = vecCoef1[pairIdx];
            __m128i val2 = vecCoef2[pairIdx];
            __m128i modVec = vecMod[pairIdx];
            __m128i negInvVec = vecNegInv[pairIdx];
            __m128i term0 = _mm_mul_epu32(val0, val0);
            __m128i term1 = _mm_slli_epi64(_mm_mul_epu32(val0, val1), 1);
            __m128i term2 = _mm_add_epi64(_mm_slli_epi64(_mm_mul_epu32(val0, val2), 1),
                                          _mm_mul_epu32(val1, val1));
            __m128i term3 = _mm_slli_epi64(_mm_mul_epu32(val1, val2), 1);
            __m128i term4 = _mm_mul_epu32(val2, val2);
            __m128i red0 = sseRedc3(_mm_sub_epi64(_mm_sub_epi64(_mm_add_epi64(term0, vecBias[pairIdx]),
                                                                term3), term4), modVec, negInvVec);
            __m128i red1 = sseRedc3(_mm_add_epi64(_mm_add_epi64(term1, _mm_slli_epi64(term3, 1)),
                                                  term4), modVec, negInvVec);
            __m128i red2 = sseRedc3(_mm_add_epi64(_mm_add_epi64(term2, term3),
                                                  _mm_add_epi64(term4, _mm_slli_epi64(term4, 1))),
                                    modVec, negInvVec);
            __m128i redPow = sseRedc1(_mm_mul_epu32(vecPowTwo[pairIdx], vecPowTwo[pairIdx]),
                                      modVec, negInvVec);
            __m128i takeMask = _mm_shuffle_epi32(_mm_srai_epi32(vecSteps[pairIdx], 31),
                                                 _MM_SHUFFLE(3, 3, 1, 1));
            vecSteps[pairIdx] = _mm_add_epi64(vecSteps[pairIdx], vecSteps[pairIdx]);
            __m128i isZero = _mm_cmpeq_epi32(red2, zeroVec);
            __m128i mul0 = _mm_andnot_si128(isZero, _mm_sub_epi64(modVec, red2));
            __m128i mul1 = sseAddMod(sseAddMod(red0, red2, modVec), red2, modVec);
            __m128i mul2 = sseAddMod(red1, red2, modVec);
            __m128i mulPow = sseCondSub(_mm_slli_epi64(redPow, 1), modVec);
            vecCoef0[pairIdx] = sseSelect(red0, mul0, takeMask);
            vecCoef1[pairIdx] = sseSelect(red1, mul1, takeMask);
            vecCoef2[pairIdx] = sseSelect(red2, mul2, takeMask);
            vecPowTwo[pairIdx] = sseSelect(redPow, mulPow, takeMask);
        }
        for (int sIdx = 0; sIdx < scalarLaneCount; ++sIdx) {
            uint64_t val0 = scalarCoef0[sIdx];
            uint64_t val1 = scalarCoef1[sIdx];
            uint64_t val2 = scalarCoef2[sIdx];
            uint32_t modVal = scalarMod[sIdx];
            uint32_t negInvVal = scalarNegInv[sIdx];
            uint64_t term0 = val0 * val0;
            uint64_t term1 = (val0 * val1) << 1;
            uint64_t term2 = ((val0 * val2) << 1) + val1 * val1;
            uint64_t term3 = (val1 * val2) << 1;
            uint64_t term4 = val2 * val2;
            uint32_t red0 = unsignedRedc3(term0 + scalarBias[sIdx] - term3 - term4, modVal, negInvVal);
            uint32_t red1 = unsignedRedc3(term1 + (term3 << 1) + term4, modVal, negInvVal);
            uint32_t red2 = unsignedRedc3(term2 + term3 + term4 * 3u, modVal, negInvVal);
            uint32_t redPow = unsignedRedc1(static_cast<uint64_t>(scalarPowTwo[sIdx]) * scalarPowTwo[sIdx],
                                            modVal, negInvVal);
            uint32_t takeMask = static_cast<uint32_t>(static_cast<int64_t>(scalarSteps[sIdx]) >> 63);
            scalarSteps[sIdx] <<= 1;
            uint32_t mul0 = (red2 == 0u) ? 0u : (modVal - red2);
            uint32_t mul1 = condSubBranchless(condSubBranchless(red0 + red2, modVal) + red2, modVal);
            uint32_t mul2 = condSubBranchless(red1 + red2, modVal);
            uint32_t mulPow = condSubBranchless(redPow << 1, modVal);
            scalarCoef0[sIdx] = red0 ^ (takeMask & (red0 ^ mul0));
            scalarCoef1[sIdx] = red1 ^ (takeMask & (red1 ^ mul1));
            scalarCoef2[sIdx] = red2 ^ (takeMask & (red2 ^ mul2));
            scalarPowTwo[sIdx] = redPow ^ (takeMask & (redPow ^ mulPow));
        }
    }
```

Six independent queries advance one bit per iteration: four on SSE2 `_mm_mul_epu32` and two on scalar `uint64_t`. Left-shifting `vecSteps` and `scalarSteps` replaces variable shifts with one-cycle additions and feeds the sign mask directly into branchless selects.

## Complexity

The table below breaks down time and space across every phase for $T$ queries.

| Phase | Time | Space |
|---|---|---|
| Input scanning | $O(\text{input bytes})$ | $O(1)$ (`1 MiB` buffer) |
| Batched cubic powering | $O(T \log N)$ | $O(1)$ (6 lanes) |
| Final trace and CRT per query | $O(1)$ | $O(1)$ |
| Output buffering | $O(\text{output bytes})$ | $O(1)$ (`512 KiB` buffer) |
| Total | $O(T \log N)$ | $O(1)$ |

A naive 36-by-36 matrix power also runs in $O(T \log N)$ time, but uses roughly $250\times$ more arithmetic per bit.

Constant-size buffers, one cubic ring, and branchless dual-port batching solve every query with fixed memory and minimal per-bit latency.
