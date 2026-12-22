#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <emmintrin.h>

static constexpr size_t inputBufferSize = 1 << 20;
static constexpr size_t outputBufferSize = 1 << 19;
static constexpr size_t flushThreshold = outputBufferSize - 32;
static constexpr int vecPairCount = 2;
static constexpr int vecLaneCount = vecPairCount * 2;
static constexpr int scalarLaneCount = 2;
static constexpr int batchSize = vecLaneCount + scalarLaneCount;
static constexpr uint64_t maxSmallMod = 1000000000ULL;

static char inputBuffer[inputBufferSize];
static size_t inputPos = 0;
static size_t inputLen = 0;
static char outputBuffer[outputBufferSize];
static size_t outputLen = 0;
static char digitPairs[201];

static void initDigitPairs() {
    for (int value = 0; value < 100; ++value) {
        digitPairs[value * 2] = static_cast<char>('0' + (value / 10));
        digitPairs[value * 2 + 1] = static_cast<char>('0' + (value % 10));
    }
}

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

static inline void flushOutput() {
    if (outputLen > 0) {
        std::fwrite(outputBuffer, 1, outputLen, stdout);
        outputLen = 0;
    }
}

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

static inline uint32_t montInvPos(uint32_t modulus) {
    uint32_t inv = 1u;
    inv *= 2u - modulus * inv;
    inv *= 2u - modulus * inv;
    inv *= 2u - modulus * inv;
    inv *= 2u - modulus * inv;
    inv *= 2u - modulus * inv;
    return inv;
}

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

static inline __m128i sseAddMod(__m128i left, __m128i right, __m128i modulus) {
    return sseCondSub(_mm_add_epi64(left, right), modulus);
}

static inline __m128i sseSelect(__m128i whenZero, __m128i whenOne, __m128i mask) {
    return _mm_xor_si128(whenZero, _mm_and_si128(mask, _mm_xor_si128(whenZero, whenOne)));
}

static inline uint32_t invSevenMod(uint32_t modulus) {
    static constexpr uint64_t multipliers[7] = {0, 6, 3, 2, 5, 4, 1};
    return static_cast<uint32_t>((multipliers[modulus % 7u] * modulus + 1u) / 7u);
}

static uint32_t modInverse(uint32_t value, uint32_t modulus) {
    int64_t oldRem = value;
    int64_t curRem = modulus;
    int64_t oldCoef = 1;
    int64_t curCoef = 0;
    while (curRem != 0) {
        int64_t quot = oldRem / curRem;
        int64_t nextRem = oldRem - quot * curRem;
        oldRem = curRem;
        curRem = nextRem;
        int64_t nextCoef = oldCoef - quot * curCoef;
        oldCoef = curCoef;
        curCoef = nextCoef;
    }
    if (oldCoef < 0) {
        oldCoef += modulus;
    }
    return static_cast<uint32_t>(oldCoef);
}

static inline uint32_t finalizeMont(uint32_t coef0, uint32_t coef1, uint32_t coef2, uint32_t powTwo,
                                    uint64_t steps, uint32_t modulus, uint32_t negInv) {
    uint64_t modWide = modulus;
    uint64_t val0 = coef0;
    uint64_t val1 = coef1;
    uint64_t val2 = coef2;
    uint64_t quad0 = unsignedRedc1(val0 * val0, modulus, negInv);
    uint64_t quad1 = unsignedRedc1(val1 * val1, modulus, negInv);
    uint64_t quad2 = unsignedRedc1(val2 * val2, modulus, negInv);
    uint64_t quad01 = unsignedRedc1(val0 * val1, modulus, negInv);
    uint64_t quad02 = unsignedRedc1(val0 * val2, modulus, negInv);
    uint64_t quad12 = unsignedRedc1(val1 * val2, modulus, negInv);
    uint64_t firstSumMont = (53u * val0 + 95u * val1 + 171u * val2) % modWide;
    uint64_t firstPart = unsignedRedc1(static_cast<uint64_t>(powTwo) * firstSumMont, modulus, negInv);
    uint64_t secondPart = (
        5u * quad0 +
        22u * quad2 +
        2u * quad01 +
        22u * quad02 +
        15u * modWide -
        10u * quad1 -
        5u * quad12
    ) % modWide;
    if ((steps & 1u) != 0u && secondPart != 0u) {
        secondPart = modWide - secondPart;
    }
    uint64_t totalMont = (4u * (firstPart + (secondPart << 1))) % modWide;
    return unsignedRedc1(totalMont, modulus, negInv);
}

static inline uint32_t solveOddWide(uint64_t steps, uint32_t modulus, uint32_t posInv) {
    uint32_t negInv = 0u - posInv;
    uint64_t modWide = modulus;
    uint32_t oneMont = static_cast<uint32_t>((1ULL << 32) % modWide);
    uint32_t coef0 = oneMont;
    uint32_t coef1 = 0u;
    uint32_t coef2 = 0u;
    uint32_t powTwo = oneMont;
    int bitPos = 63 - __builtin_clzll(steps);
    for (; bitPos >= 0; --bitPos) {
        uint64_t val0 = coef0;
        uint64_t val1 = coef1;
        uint64_t val2 = coef2;
        uint64_t sqr0 = unsignedRedc1(val0 * val0, modulus, negInv);
        uint64_t sqr1 = unsignedRedc1(val1 * val1, modulus, negInv);
        uint64_t sqr2 = unsignedRedc1(val2 * val2, modulus, negInv);
        uint64_t prod01 = static_cast<uint64_t>(unsignedRedc1(val0 * val1, modulus, negInv)) << 1;
        uint64_t prod02 = static_cast<uint64_t>(unsignedRedc1(val0 * val2, modulus, negInv)) << 1;
        uint64_t prod12 = static_cast<uint64_t>(unsignedRedc1(val1 * val2, modulus, negInv)) << 1;
        coef0 = static_cast<uint32_t>((sqr0 + 3u * modWide - prod12 - sqr2) % modWide);
        coef1 = static_cast<uint32_t>((prod01 + (prod12 << 1) + sqr2) % modWide);
        coef2 = static_cast<uint32_t>((prod02 + sqr1 + prod12 + 3u * sqr2) % modWide);
        powTwo = unsignedRedc1(static_cast<uint64_t>(powTwo) * powTwo, modulus, negInv);
        if (((steps >> bitPos) & 1u) != 0u) {
            uint32_t mul0 = (coef2 == 0u) ? 0u : (modulus - coef2);
            uint32_t mul1 = condSubBranchless(condSubBranchless(coef0 + coef2, modulus) + coef2, modulus);
            uint32_t mul2 = condSubBranchless(coef1 + coef2, modulus);
            coef0 = mul0;
            coef1 = mul1;
            coef2 = mul2;
            powTwo = condSubBranchless(powTwo << 1, modulus);
        }
    }
    return finalizeMont(coef0, coef1, coef2, powTwo, steps, modulus, negInv);
}

static inline uint32_t solveOddScalar(uint64_t steps, uint32_t modulus, uint32_t posInv) {
    uint32_t negInv = 0u - posInv;
    uint64_t modWide = modulus;
    uint32_t oneMont = static_cast<uint32_t>((1ULL << 32) % modWide);
    uint64_t bias = modWide * modWide * 3u;
    uint32_t coef0 = oneMont;
    uint32_t coef1 = 0u;
    uint32_t coef2 = 0u;
    uint32_t powTwo = oneMont;
    int bitPos = 63 - __builtin_clzll(steps);
    uint64_t shiftedSteps = steps << (63 - bitPos);
    for (; bitPos >= 0; --bitPos) {
        uint64_t val0 = coef0;
        uint64_t val1 = coef1;
        uint64_t val2 = coef2;
        uint64_t term0 = val0 * val0;
        uint64_t term1 = (val0 * val1) << 1;
        uint64_t term2 = ((val0 * val2) << 1) + val1 * val1;
        uint64_t term3 = (val1 * val2) << 1;
        uint64_t term4 = val2 * val2;
        uint32_t red0 = unsignedRedc3(term0 + bias - term3 - term4, modulus, negInv);
        uint32_t red1 = unsignedRedc3(term1 + (term3 << 1) + term4, modulus, negInv);
        uint32_t red2 = unsignedRedc3(term2 + term3 + term4 * 3u, modulus, negInv);
        uint32_t redPow = unsignedRedc1(static_cast<uint64_t>(powTwo) * powTwo, modulus, negInv);
        uint32_t takeMask = static_cast<uint32_t>(static_cast<int64_t>(shiftedSteps) >> 63);
        shiftedSteps <<= 1;
        uint32_t mul0 = (red2 == 0u) ? 0u : (modulus - red2);
        uint32_t mul1 = condSubBranchless(condSubBranchless(red0 + red2, modulus) + red2, modulus);
        uint32_t mul2 = condSubBranchless(red1 + red2, modulus);
        uint32_t mulPow = condSubBranchless(redPow << 1, modulus);
        coef0 = red0 ^ (takeMask & (red0 ^ mul0));
        coef1 = red1 ^ (takeMask & (red1 ^ mul1));
        coef2 = red2 ^ (takeMask & (red2 ^ mul2));
        powTwo = redPow ^ (takeMask & (redPow ^ mulPow));
    }
    return finalizeMont(coef0, coef1, coef2, powTwo, steps, modulus, negInv);
}

static inline void solveOddDual(const uint64_t steps[batchSize], const uint32_t moduli[batchSize],
                                const uint32_t posInvs[batchSize], uint32_t results[batchSize]) {
    int maxBit = 0;
    for (int lane = 0; lane < batchSize; ++lane) {
        int laneBit = 63 - __builtin_clzll(steps[lane]);
        if (laneBit > maxBit) {
            maxBit = laneBit;
        }
    }
    int initShift = 63 - maxBit;

    __m128i zeroVec = _mm_setzero_si128();
    __m128i vecMod[vecPairCount];
    __m128i vecNegInv[vecPairCount];
    __m128i vecBias[vecPairCount];
    __m128i vecSteps[vecPairCount];
    __m128i vecCoef0[vecPairCount];
    __m128i vecCoef1[vecPairCount];
    __m128i vecCoef2[vecPairCount];
    __m128i vecPowTwo[vecPairCount];

    for (int pairIdx = 0; pairIdx < vecPairCount; ++pairIdx) {
        int laneA = pairIdx * 2;
        int laneB = pairIdx * 2 + 1;
        uint64_t modA = moduli[laneA];
        uint64_t modB = moduli[laneB];
        uint32_t negInvA = 0u - posInvs[laneA];
        uint32_t negInvB = 0u - posInvs[laneB];
        uint32_t oneA = static_cast<uint32_t>((1ULL << 32) % modA);
        uint32_t oneB = static_cast<uint32_t>((1ULL << 32) % modB);
        vecMod[pairIdx] = _mm_set_epi64x(static_cast<int64_t>(modB), static_cast<int64_t>(modA));
        vecNegInv[pairIdx] = _mm_set_epi64x(static_cast<int64_t>(negInvB), static_cast<int64_t>(negInvA));
        vecBias[pairIdx] = _mm_set_epi64x(static_cast<int64_t>(modB * modB * 3u),
                                          static_cast<int64_t>(modA * modA * 3u));
        vecSteps[pairIdx] = _mm_set_epi64x(static_cast<int64_t>(steps[laneB] << initShift),
                                           static_cast<int64_t>(steps[laneA] << initShift));
        vecCoef0[pairIdx] = _mm_set_epi64x(static_cast<int64_t>(oneB), static_cast<int64_t>(oneA));
        vecCoef1[pairIdx] = zeroVec;
        vecCoef2[pairIdx] = zeroVec;
        vecPowTwo[pairIdx] = vecCoef0[pairIdx];
    }

    uint32_t scalarMod[scalarLaneCount];
    uint32_t scalarNegInv[scalarLaneCount];
    uint64_t scalarBias[scalarLaneCount];
    uint64_t scalarSteps[scalarLaneCount];
    uint32_t scalarCoef0[scalarLaneCount];
    uint32_t scalarCoef1[scalarLaneCount];
    uint32_t scalarCoef2[scalarLaneCount];
    uint32_t scalarPowTwo[scalarLaneCount];

    for (int sIdx = 0; sIdx < scalarLaneCount; ++sIdx) {
        int lane = vecLaneCount + sIdx;
        uint64_t modWide = moduli[lane];
        scalarMod[sIdx] = moduli[lane];
        scalarNegInv[sIdx] = 0u - posInvs[lane];
        scalarBias[sIdx] = modWide * modWide * 3u;
        scalarSteps[sIdx] = steps[lane] << initShift;
        uint32_t oneMont = static_cast<uint32_t>((1ULL << 32) % modWide);
        scalarCoef0[sIdx] = oneMont;
        scalarCoef1[sIdx] = 0u;
        scalarCoef2[sIdx] = 0u;
        scalarPowTwo[sIdx] = oneMont;
    }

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

    alignas(16) uint64_t outCoef0[2];
    alignas(16) uint64_t outCoef1[2];
    alignas(16) uint64_t outCoef2[2];
    alignas(16) uint64_t outPowTwo[2];
    for (int pairIdx = 0; pairIdx < vecPairCount; ++pairIdx) {
        _mm_store_si128(reinterpret_cast<__m128i *>(outCoef0), vecCoef0[pairIdx]);
        _mm_store_si128(reinterpret_cast<__m128i *>(outCoef1), vecCoef1[pairIdx]);
        _mm_store_si128(reinterpret_cast<__m128i *>(outCoef2), vecCoef2[pairIdx]);
        _mm_store_si128(reinterpret_cast<__m128i *>(outPowTwo), vecPowTwo[pairIdx]);
        for (int sub = 0; sub < 2; ++sub) {
            int lane = pairIdx * 2 + sub;
            results[lane] = finalizeMont(static_cast<uint32_t>(outCoef0[sub]),
                                         static_cast<uint32_t>(outCoef1[sub]),
                                         static_cast<uint32_t>(outCoef2[sub]),
                                         static_cast<uint32_t>(outPowTwo[sub]),
                                         steps[lane], moduli[lane], 0u - posInvs[lane]);
        }
    }
    for (int sIdx = 0; sIdx < scalarLaneCount; ++sIdx) {
        int lane = vecLaneCount + sIdx;
        results[lane] = finalizeMont(scalarCoef0[sIdx], scalarCoef1[sIdx], scalarCoef2[sIdx],
                                     scalarPowTwo[sIdx], steps[lane], moduli[lane], scalarNegInv[sIdx]);
    }
}

static inline uint32_t solveMod7(uint64_t steps) {
    static constexpr uint8_t halfCycle[21] = {
        1, 1, 3, 1, 6, 4, 1, 3, 3, 2, 3, 4, 5, 3, 2, 2, 6, 2, 5, 1, 2
    };
    int tableIdx = static_cast<int>(steps % 42u);
    return tableIdx < 21 ? halfCycle[tableIdx] : (7u - halfCycle[tableIdx - 21]);
}

static inline uint32_t solvePow2(uint64_t steps, int shiftTwo) {
    if (shiftTwo <= 3 && steps >= static_cast<uint64_t>(shiftTwo)) {
        return 0u;
    }
    uint32_t mask = (1u << shiftTwo) - 1u;
    bool includeFirst = steps < static_cast<uint64_t>(shiftTwo);
    uint32_t coef0 = 1u;
    uint32_t coef1 = 0u;
    uint32_t coef2 = 0u;
    int bitPos = 63 - __builtin_clzll(steps);
    for (; bitPos >= 0; --bitPos) {
        uint32_t term0 = coef0 * coef0;
        uint32_t term1 = (coef0 * coef1) << 1;
        uint32_t term2 = ((coef0 * coef2) << 1) + coef1 * coef1;
        uint32_t term3 = (coef1 * coef2) << 1;
        uint32_t term4 = coef2 * coef2;
        coef0 = (term0 - term3 - term4) & mask;
        coef1 = (term1 + (term3 << 1) + term4) & mask;
        coef2 = (term2 + term3 + term4 * 3u) & mask;
        if (((steps >> bitPos) & 1u) != 0u) {
            uint32_t mul0 = (0u - coef2) & mask;
            uint32_t mul1 = (coef0 + (coef2 << 1)) & mask;
            uint32_t mul2 = (coef1 + coef2) & mask;
            coef0 = mul0;
            coef1 = mul1;
            coef2 = mul2;
        }
    }
    uint32_t quad0 = coef0 * coef0;
    uint32_t quad1 = coef1 * coef1;
    uint32_t quad2 = coef2 * coef2;
    uint32_t quad01 = coef0 * coef1;
    uint32_t quad02 = coef0 * coef2;
    uint32_t quad12 = coef1 * coef2;
    uint32_t secondPart = (5u * quad0 - 10u * quad1 + 22u * quad2 +
                           2u * quad01 + 22u * quad02 - 5u * quad12) & mask;
    if ((steps & 1u) != 0u) {
        secondPart = (0u - secondPart) & mask;
    }
    uint32_t numerator = (secondPart << 3) & mask;
    if (includeFirst) {
        uint32_t firstPart = (53u * coef0 + 95u * coef1 + 171u * coef2) & mask;
        numerator = (numerator + (firstPart << (static_cast<int>(steps) + 2))) & mask;
    }
    return (numerator * (montInvPos(7u) & mask)) & mask;
}

static inline uint32_t finishCase(uint64_t steps, uint32_t oddMod, int shiftTwo,
                                  uint32_t posInvOdd, uint32_t oddNum, bool hasSeven,
                                  uint32_t powerSeven, uint32_t remMod) {
    static constexpr uint32_t invMod7[7] = {0, 1, 4, 5, 2, 3, 6};
    uint32_t oddAnswer = 0u;
    if (!hasSeven) {
        oddAnswer = static_cast<uint32_t>((static_cast<uint64_t>(oddNum) * invSevenMod(oddMod)) % oddMod);
    } else {
        uint32_t sevenAnswer = 0u;
        if (powerSeven == 7u) {
            sevenAnswer = solveMod7(steps);
        } else if (static_cast<uint64_t>(powerSeven) * 7u <= maxSmallMod) {
            uint32_t extendedMod = powerSeven * 7u;
            sevenAnswer = solveOddScalar(steps, extendedMod, montInvPos(extendedMod)) / 7u;
        } else {
            uint32_t extendedMod = static_cast<uint32_t>(static_cast<uint64_t>(powerSeven) * 7u);
            sevenAnswer = solveOddWide(steps, extendedMod, montInvPos(extendedMod)) / 7u;
        }
        if (remMod == 1u) {
            oddAnswer = sevenAnswer;
        } else if (powerSeven == 7u) {
            uint32_t remAnswer = static_cast<uint32_t>((static_cast<uint64_t>(oddNum) * invSevenMod(remMod)) % remMod);
            uint32_t diffSeven = (sevenAnswer + 7u - (remAnswer % 7u)) % 7u;
            uint32_t liftSeven = (diffSeven * invMod7[remMod % 7u]) % 7u;
            oddAnswer = remAnswer + liftSeven * remMod;
        } else {
            uint32_t remAnswer = static_cast<uint32_t>((static_cast<uint64_t>(oddNum) * invSevenMod(remMod)) % remMod);
            uint32_t diffRem = (remAnswer + remMod - (sevenAnswer % remMod)) % remMod;
            uint32_t liftRem = static_cast<uint32_t>(
                (static_cast<uint64_t>(diffRem) * modInverse(powerSeven % remMod, remMod)) % remMod);
            oddAnswer = sevenAnswer + liftRem * powerSeven;
        }
    }
    if (shiftTwo == 0) {
        return oddAnswer;
    }
    uint32_t twoAnswer = solvePow2(steps, shiftTwo);
    uint32_t mask = (1u << shiftTwo) - 1u;
    uint32_t invOdd = posInvOdd & mask;
    uint32_t diffTwo = (twoAnswer - oddAnswer) & mask;
    uint32_t liftTwo = (diffTwo * invOdd) & mask;
    return oddAnswer + liftTwo * oddMod;
}

struct PendingCase {
    uint64_t steps;
    uint32_t oddMod;
    uint32_t posInvOdd;
    uint32_t powerSeven;
    uint32_t remMod;
    int shiftTwo;
    bool hasSeven;
};

int main() {
    initDigitPairs();
    uint64_t length = 0u;
    uint64_t modWide = 0u;
    uint64_t batchSteps[batchSize];
    uint32_t batchMod[batchSize];
    uint32_t batchInv[batchSize];
    uint32_t batchOut[batchSize];
    PendingCase pending[batchSize];
    int pendingCount = 0;

    auto flushBatch = [&]() {
        if (pendingCount == 0) {
            return;
        }
        if (pendingCount == batchSize) {
            solveOddDual(batchSteps, batchMod, batchInv, batchOut);
        } else {
            for (int lane = 0; lane < pendingCount; ++lane) {
                batchOut[lane] = solveOddScalar(batchSteps[lane], batchMod[lane], batchInv[lane]);
            }
        }
        for (int lane = 0; lane < pendingCount; ++lane) {
            const PendingCase &item = pending[lane];
            writeUint32Line(finishCase(item.steps, item.oddMod, item.shiftTwo, item.posInvOdd,
                                       batchOut[lane], item.hasSeven, item.powerSeven, item.remMod));
        }
        pendingCount = 0;
    };

    while (nextUint64(length)) {
        if (!nextUint64(modWide)) {
            break;
        }
        uint32_t modulus = static_cast<uint32_t>(modWide);
        if (length == 1u) {
            flushBatch();
            writeUint32Line(36u % modulus);
            continue;
        }
        uint64_t steps = length - 1u;
        int shiftTwo = __builtin_ctz(modulus);
        uint32_t oddMod = modulus >> shiftTwo;
        if (oddMod == 1u) {
            flushBatch();
            writeUint32Line(solvePow2(steps, shiftTwo));
            continue;
        }
        uint32_t posInvOdd = montInvPos(oddMod);
        if ((oddMod % 7u) != 0u) {
            batchSteps[pendingCount] = steps;
            batchMod[pendingCount] = oddMod;
            batchInv[pendingCount] = posInvOdd;
            pending[pendingCount] = {steps, oddMod, posInvOdd, 1u, oddMod, shiftTwo, false};
            if (++pendingCount == batchSize) {
                flushBatch();
            }
        } else {
            uint32_t remMod = oddMod / 7u;
            uint32_t powerSeven = 7u;
            while ((remMod % 7u) == 0u) {
                remMod /= 7u;
                powerSeven *= 7u;
            }
            if (remMod == 1u) {
                flushBatch();
                writeUint32Line(finishCase(steps, oddMod, shiftTwo, posInvOdd, 0u, true, powerSeven, 1u));
            } else {
                uint32_t posInvRem = montInvPos(remMod);
                batchSteps[pendingCount] = steps;
                batchMod[pendingCount] = remMod;
                batchInv[pendingCount] = posInvRem;
                pending[pendingCount] = {steps, oddMod, posInvOdd, powerSeven, remMod, shiftTwo, true};
                if (++pendingCount == batchSize) {
                    flushBatch();
                }
            }
        }
    }
    flushBatch();
    flushOutput();
    return 0;
}
