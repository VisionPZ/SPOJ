#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <emmintrin.h>
#include <vector>

using u32 = uint32_t;
using u64 = uint64_t;
using i64 = int64_t;
using u128 = unsigned __int128;

static constexpr int InitialSieveCap = 150016;
static constexpr size_t ReadChunkBytes = 1u << 16;
static constexpr size_t FlushBlockBytes = 1u << 18;
static constexpr double SafeCpuBudgetSec = 23.0;

static char readBuf[ReadChunkBytes];
static size_t readPos = 0;
static size_t readLen = 0;
static char outBuf[FlushBlockBytes + 64];
static size_t outPos = 0;

static int sieveCap = 0;
static std::vector<int> spfVec;
static std::vector<int> restVec;
static std::vector<int> primeVec;
static std::vector<u32> powVec;
static std::vector<u32> prefVec;
static std::vector<u32> invLowVec;

static inline int nextByte() {
    if (readPos >= readLen) {
        readLen = fread(readBuf, 1, ReadChunkBytes, stdin);
        readPos = 0;
        if (readLen == 0) return -1;
    }
    return static_cast<unsigned char>(readBuf[readPos++]);
}

static bool readNextUInt64(u64& value) {
    int ch = nextByte();
    while (ch != -1 && (ch < '0' || ch > '9')) ch = nextByte();
    if (ch == -1) return false;
    u64 acc = 0;
    while (ch >= '0' && ch <= '9') {
        acc = acc * 10 + static_cast<u64>(ch - '0');
        ch = nextByte();
    }
    value = acc;
    return true;
}

static inline void flushOutput() {
    if (outPos > 0) {
        fwrite(outBuf, 1, outPos, stdout);
        outPos = 0;
    }
}

static inline void appendUInt32Line(u32 value) {
    char digits[12];
    int digitCount = 0;
    if (value == 0) {
        outBuf[outPos++] = '0';
    } else {
        while (value > 0) {
            u32 nextVal = value / 10;
            digits[digitCount++] = static_cast<char>('0' + (value - nextVal * 10));
            value = nextVal;
        }
        while (digitCount > 0) {
            outBuf[outPos++] = digits[--digitCount];
        }
    }
    outBuf[outPos++] = '\n';
    if (outPos >= FlushBlockBytes) flushOutput();
}

static void ensureSieve(int limit) {
    if (limit <= sieveCap) return;
    int newCap = sieveCap == 0 ? InitialSieveCap : sieveCap;
    while (newCap < limit) newCap <<= 1;
    spfVec.assign(newCap + 1, 0);
    restVec.assign(newCap + 1, 0);
    powVec.resize(newCap + 1);
    prefVec.resize(newCap + 1);
    invLowVec.resize(newCap + 1);
    primeVec.clear();
    for (int idx = 2; idx <= newCap; ++idx) {
        if (spfVec[idx] == 0) {
            spfVec[idx] = idx;
            restVec[idx] = 1;
            primeVec.push_back(idx);
        }
        int curSpf = spfVec[idx];
        for (int pr : primeVec) {
            i64 prod = static_cast<i64>(idx) * pr;
            if (pr > curSpf || prod > newCap) break;
            spfVec[prod] = pr;
            restVec[prod] = idx;
        }
    }
    sieveCap = newCap;
}

static inline u32 fastMod64(u64 value, u32 modulus, u64 barrettMult) {
    u64 quot = static_cast<u64>((static_cast<u128>(value) * barrettMult) >> 64);
    u64 rem = value - quot * modulus;
    return static_cast<u32>(rem >= modulus ? rem - modulus : rem);
}

static inline u32 mulModBarrett(u32 left, u32 right, u32 modulus, u64 barrettMult) {
    return fastMod64(static_cast<u64>(left) * right, modulus, barrettMult);
}

static inline u32 calcNegInv(u32 modulus) {
    u32 inv = modulus;
    inv *= 2u - modulus * inv;
    inv *= 2u - modulus * inv;
    inv *= 2u - modulus * inv;
    inv *= 2u - modulus * inv;
    return 0u - inv;
}

static inline u32 montMul(u32 left, u32 right, u32 modulus, u32 negInv) {
    u64 prod = static_cast<u64>(left) * right;
    u32 factor = static_cast<u32>(prod) * negInv;
    u32 reduced = static_cast<u32>((prod + static_cast<u64>(factor) * modulus) >> 32);
    return reduced >= modulus ? reduced - modulus : reduced;
}

static inline u32 montReduceWide(u64 value, u32 modulus, u32 negInv) {
    u32 factor = static_cast<u32>(value) * negInv;
    u32 reduced = static_cast<u32>((value + static_cast<u64>(factor) * modulus) >> 32);
    if (reduced >= modulus) reduced -= modulus;
    if (reduced >= modulus) reduced -= modulus;
    return reduced;
}

static inline u32 addMod(u32 left, u32 right, u32 modulus) {
    u32 sum = left + right;
    return sum >= modulus ? sum - modulus : sum;
}

static inline u32 subMod(u32 left, u32 right, u32 modulus) {
    return left >= right ? left - right : left + modulus - right;
}

static inline __m128i setPair(u32 firstVal, u32 secondVal) {
    return _mm_set_epi32(0, static_cast<int>(secondVal), 0, static_cast<int>(firstVal));
}

static inline __m128i sseMontMul(__m128i left, __m128i right, __m128i modV, __m128i negInvV, __m128i modMinus1V) {
    __m128i prod = _mm_mul_epu32(left, right);
    __m128i factor = _mm_mul_epu32(prod, negInvV);
    __m128i added = _mm_add_epi64(prod, _mm_mul_epu32(factor, modV));
    __m128i reduced = _mm_srli_epi64(added, 32);
    __m128i greater = _mm_cmpgt_epi32(reduced, modMinus1V);
    return _mm_sub_epi32(reduced, _mm_and_si128(greater, modV));
}

static inline __m128i sseAddMod(__m128i left, __m128i right, __m128i modV, __m128i modMinus1V) {
    __m128i sum = _mm_add_epi32(left, right);
    __m128i greater = _mm_cmpgt_epi32(sum, modMinus1V);
    return _mm_sub_epi32(sum, _mm_and_si128(greater, modV));
}

static inline __m128i sseSubMod(__m128i left, __m128i right, __m128i modV) {
    __m128i diff = _mm_sub_epi32(left, right);
    __m128i negMask = _mm_srai_epi32(diff, 31);
    return _mm_add_epi32(diff, _mm_and_si128(negMask, modV));
}

static u32 montPow(u32 baseMont, u32 exponent, u32 modulus, u32 negInv, u32 oneMont) {
    u32 acc = oneMont;
    while (exponent > 0) {
        if ((exponent & 1u) != 0) acc = montMul(acc, baseMont, modulus, negInv);
        baseMont = montMul(baseMont, baseMont, modulus, negInv);
        exponent >>= 1;
    }
    return acc;
}

static u32 modInv(u32 value, u32 modulus) {
    i64 a = value;
    i64 b = modulus;
    i64 x0 = 1;
    i64 x1 = 0;
    while (b != 0) {
        i64 quot = a / b;
        i64 nextA = a - quot * b;
        a = b;
        b = nextA;
        i64 nextX = x0 - quot * x1;
        x0 = x1;
        x1 = nextX;
    }
    if (x0 < 0) x0 += modulus;
    return static_cast<u32>(x0);
}

static inline u32 sumPower1(u32 limit, u32 modulus) {
    u32 firstVal = limit;
    u32 secondVal = limit + 1;
    if ((firstVal & 1u) == 0) firstVal >>= 1;
    else secondVal >>= 1;
    return static_cast<u32>((static_cast<u64>(firstVal) * secondVal) % modulus);
}

static inline u32 sumPower2(u32 limit, u32 modulus) {
    u32 a = limit;
    u32 b = limit + 1;
    u32 c = (limit << 1) + 1;
    if ((a & 1u) == 0) a >>= 1;
    else b >>= 1;
    if (a % 3u == 0) a /= 3u;
    else if (b % 3u == 0) b /= 3u;
    else c /= 3u;
    u64 pair = (static_cast<u64>(a) * b) % modulus;
    return static_cast<u32>((pair * c) % modulus);
}

static inline u32 sumPower4(u32 limit, u32 modulus) {
    u32 s2 = sumPower2(limit, modulus);
    u64 uVal = (static_cast<u64>(limit) * (limit + 1)) % modulus;
    u64 factor = (3u * uVal + modulus - 1) % modulus;
    u32 rem = modulus % 5u;
    u64 mult = 1;
    if (rem == 1u) mult = 4;
    else if (rem == 2u) mult = 2;
    else if (rem == 3u) mult = 3;
    u64 inv5 = (mult * modulus + 1) / 5u;
    u64 prod = (static_cast<u64>(s2) * factor) % modulus;
    return static_cast<u32>((prod * inv5) % modulus);
}

static void fillPowersMont(int limit, u32 exponent, u32 modulus, u32 negInv, u32 oneMont, u32 r2) {
    u32* powArr = powVec.data();
    powArr[1] = oneMont;
    const int primeCount = static_cast<int>(primeVec.size());
    const int* primes = primeVec.data();
    const int topBit = 31 - __builtin_clz(exponent);
    int pIdx = 0;
    for (; pIdx + 7 < primeCount && primes[pIdx + 7] <= limit; pIdx += 8) {
        u32 b0 = montMul(primes[pIdx], r2, modulus, negInv);
        u32 b1 = montMul(primes[pIdx + 1], r2, modulus, negInv);
        u32 b2 = montMul(primes[pIdx + 2], r2, modulus, negInv);
        u32 b3 = montMul(primes[pIdx + 3], r2, modulus, negInv);
        u32 b4 = montMul(primes[pIdx + 4], r2, modulus, negInv);
        u32 b5 = montMul(primes[pIdx + 5], r2, modulus, negInv);
        u32 b6 = montMul(primes[pIdx + 6], r2, modulus, negInv);
        u32 b7 = montMul(primes[pIdx + 7], r2, modulus, negInv);
        u32 a0 = b0, a1 = b1, a2 = b2, a3 = b3;
        u32 a4 = b4, a5 = b5, a6 = b6, a7 = b7;
        for (int bit = topBit - 1; bit >= 0; --bit) {
            a0 = montMul(a0, a0, modulus, negInv);
            a1 = montMul(a1, a1, modulus, negInv);
            a2 = montMul(a2, a2, modulus, negInv);
            a3 = montMul(a3, a3, modulus, negInv);
            a4 = montMul(a4, a4, modulus, negInv);
            a5 = montMul(a5, a5, modulus, negInv);
            a6 = montMul(a6, a6, modulus, negInv);
            a7 = montMul(a7, a7, modulus, negInv);
            if (((exponent >> bit) & 1u) != 0) {
                a0 = montMul(a0, b0, modulus, negInv);
                a1 = montMul(a1, b1, modulus, negInv);
                a2 = montMul(a2, b2, modulus, negInv);
                a3 = montMul(a3, b3, modulus, negInv);
                a4 = montMul(a4, b4, modulus, negInv);
                a5 = montMul(a5, b5, modulus, negInv);
                a6 = montMul(a6, b6, modulus, negInv);
                a7 = montMul(a7, b7, modulus, negInv);
            }
        }
        powArr[primes[pIdx]] = a0;
        powArr[primes[pIdx + 1]] = a1;
        powArr[primes[pIdx + 2]] = a2;
        powArr[primes[pIdx + 3]] = a3;
        powArr[primes[pIdx + 4]] = a4;
        powArr[primes[pIdx + 5]] = a5;
        powArr[primes[pIdx + 6]] = a6;
        powArr[primes[pIdx + 7]] = a7;
    }
    for (; pIdx < primeCount && primes[pIdx] <= limit; ++pIdx) {
        int pr = primes[pIdx];
        powArr[pr] = montPow(montMul(pr, r2, modulus, negInv), exponent, modulus, negInv, oneMont);
    }
    const int* spfArr = spfVec.data();
    const int* restArr = restVec.data();
    int idx = 4;
    for (; idx + 3 <= limit; idx += 4) {
        int r0 = restArr[idx];
        if (r0 > 1) powArr[idx] = montMul(powArr[spfArr[idx]], powArr[r0], modulus, negInv);
        int r1 = restArr[idx + 1];
        if (r1 > 1) powArr[idx + 1] = montMul(powArr[spfArr[idx + 1]], powArr[r1], modulus, negInv);
        int r2f = restArr[idx + 2];
        if (r2f > 1) powArr[idx + 2] = montMul(powArr[spfArr[idx + 2]], powArr[r2f], modulus, negInv);
        int r3f = restArr[idx + 3];
        if (r3f > 1) powArr[idx + 3] = montMul(powArr[spfArr[idx + 3]], powArr[r3f], modulus, negInv);
    }
    for (; idx <= limit; ++idx) {
        int r0 = restArr[idx];
        if (r0 > 1) powArr[idx] = montMul(powArr[spfArr[idx]], powArr[r0], modulus, negInv);
    }
}

static void fillHarmonicMont(int limit, u32 modulus, u32 negInv, u32 oneMont, u32 r2) {
    u32* powArr = powVec.data();
    u32* prefArr = prefVec.data();
    powArr[1] = oneMont;
    const int primeCount = static_cast<int>(primeVec.size());
    int count = 0;
    while (count < primeCount && primeVec[count] <= limit) ++count;
    if (count > 0) {
        u32 prod = oneMont;
        for (int idx = 0; idx < count; ++idx) {
            int pr = primeVec[idx];
            prefArr[idx] = prod;
            u32 prMont = montMul(pr, r2, modulus, negInv);
            powArr[pr] = prMont;
            prod = montMul(prod, prMont, modulus, negInv);
        }
        u32 invProd = montMul(modInv(montMul(prod, 1u, modulus, negInv), modulus), r2, modulus, negInv);
        for (int idx = count - 1; idx >= 0; --idx) {
            int pr = primeVec[idx];
            u32 prMont = powArr[pr];
            powArr[pr] = montMul(invProd, prefArr[idx], modulus, negInv);
            invProd = montMul(invProd, prMont, modulus, negInv);
        }
    }
    for (int idx = 4; idx <= limit; ++idx) {
        if (restVec[idx] > 1) {
            powArr[idx] = montMul(powArr[spfVec[idx]], powArr[restVec[idx]], modulus, negInv);
        }
    }
}

static u32 directSum(int limit, u32 exponent, u32 modulus) {
    ensureSieve(limit);
    u32 negInv = calcNegInv(modulus);
    u32 oneMont = static_cast<u32>((1ULL << 32) % modulus);
    u32 r2 = static_cast<u32>((static_cast<u64>(oneMont) * oneMont) % modulus);
    if (exponent == modulus - 2u) {
        fillHarmonicMont(limit, modulus, negInv, oneMont, r2);
    } else {
        fillPowersMont(limit, exponent, modulus, negInv, oneMont, r2);
    }
    u64 sum = 0;
    const u32* powArr = powVec.data();
    for (int idx = 1; idx <= limit; ++idx) sum += powArr[idx];
    return montMul(static_cast<u32>(sum % modulus), 1u, modulus, negInv);
}

static u32 lagrangeHybrid(u32 limitR, u32 exponent, u32 modulus, u64 barrettMult) {
    bool isEven = (exponent & 1u) == 0;
    int m = isEven ? static_cast<int>(exponent >> 1) : static_cast<int>((exponent + 1u) >> 1);
    ensureSieve(m);
    u32 negInv = calcNegInv(modulus);
    u32 oneMont = static_cast<u32>((1ULL << 32) % modulus);
    u32 twoMont = addMod(oneMont, oneMont, modulus);
    u32 r2 = static_cast<u32>((static_cast<u64>(oneMont) * oneMont) % modulus);

    fillPowersMont(m, exponent, modulus, negInv, oneMont, r2);
    u32* powArr = powVec.data();
    u32* prefArr = prefVec.data();
    u32* invLowArr = invLowVec.data();
    u32 runSum = 0;
    for (int idx = 1; idx <= m; ++idx) {
        runSum = addMod(runSum, powArr[idx], modulus);
        powArr[idx] = runSum;
    }

    int q = m >> 2;
    int q2 = q << 1;
    int q3 = q2 + q;
    u32 lp0 = 1, lp1 = 1, lp2 = 1, lp3 = 1;
    int k0 = 1, k1 = q + 1, k2 = q2 + 1, k3 = q3 + 1;
    int stepIdx = 0;
    for (; stepIdx + 1 < q; stepIdx += 2) {
        lp0 = fastMod64(static_cast<u64>(lp0) * (static_cast<u64>(k0) * (k0 + 1)), modulus, barrettMult);
        lp1 = fastMod64(static_cast<u64>(lp1) * (static_cast<u64>(k1) * (k1 + 1)), modulus, barrettMult);
        lp2 = fastMod64(static_cast<u64>(lp2) * (static_cast<u64>(k2) * (k2 + 1)), modulus, barrettMult);
        lp3 = fastMod64(static_cast<u64>(lp3) * (static_cast<u64>(k3) * (k3 + 1)), modulus, barrettMult);
        k0 += 2;
        k1 += 2;
        k2 += 2;
        k3 += 2;
    }
    if (stepIdx < q) {
        lp0 = mulModBarrett(lp0, static_cast<u32>(k0++), modulus, barrettMult);
        lp1 = mulModBarrett(lp1, static_cast<u32>(k1++), modulus, barrettMult);
        lp2 = mulModBarrett(lp2, static_cast<u32>(k2++), modulus, barrettMult);
        lp3 = mulModBarrett(lp3, static_cast<u32>(k3++), modulus, barrettMult);
    }
    for (int idx = q3 + q + 1; idx <= m; ++idx) {
        lp3 = mulModBarrett(lp3, static_cast<u32>(idx), modulus, barrettMult);
    }

    int maxFact = (m << 1) + 1;
    u32 hp0 = 1, hp1 = 1, hp2 = 1, hp3 = 1;
    int h0 = m + 2, h1 = m + q + 2, h2 = m + q2 + 2, h3 = m + q3 + 2;
    stepIdx = 0;
    for (; stepIdx + 1 < q; stepIdx += 2) {
        hp0 = fastMod64(static_cast<u64>(hp0) * (static_cast<u64>(h0) * (h0 + 1)), modulus, barrettMult);
        hp1 = fastMod64(static_cast<u64>(hp1) * (static_cast<u64>(h1) * (h1 + 1)), modulus, barrettMult);
        hp2 = fastMod64(static_cast<u64>(hp2) * (static_cast<u64>(h2) * (h2 + 1)), modulus, barrettMult);
        hp3 = fastMod64(static_cast<u64>(hp3) * (static_cast<u64>(h3) * (h3 + 1)), modulus, barrettMult);
        h0 += 2;
        h1 += 2;
        h2 += 2;
        h3 += 2;
    }
    if (stepIdx < q) {
        hp0 = mulModBarrett(hp0, static_cast<u32>(h0++), modulus, barrettMult);
        hp1 = mulModBarrett(hp1, static_cast<u32>(h1++), modulus, barrettMult);
        hp2 = mulModBarrett(hp2, static_cast<u32>(h2++), modulus, barrettMult);
        hp3 = mulModBarrett(hp3, static_cast<u32>(h3++), modulus, barrettMult);
    }
    for (int idx = m + q3 + q + 2; idx <= maxFact; ++idx) {
        hp3 = mulModBarrett(hp3, static_cast<u32>(idx), modulus, barrettMult);
    }

    u32 factLow = mulModBarrett(mulModBarrett(lp0, lp1, modulus, barrettMult), mulModBarrett(lp2, lp3, modulus, barrettMult), modulus, barrettMult);
    u32 factHi = mulModBarrett(mulModBarrett(hp0, hp1, modulus, barrettMult), mulModBarrett(hp2, hp3, modulus, barrettMult), modulus, barrettMult);
    u32 factTail = mulModBarrett(factHi, static_cast<u32>(m + 1), modulus, barrettMult);
    u32 invAll = modInv(mulModBarrett(factLow, factTail, modulus, barrettMult), modulus);

    u32 il3 = mulModBarrett(invAll, factTail, modulus, barrettMult);
    u32 il2 = mulModBarrett(il3, lp3, modulus, barrettMult);
    u32 il1 = mulModBarrett(il2, lp2, modulus, barrettMult);
    u32 il0 = mulModBarrett(il1, lp1, modulus, barrettMult);

    u32 ih3 = invAll;
    u32 ih2 = mulModBarrett(invAll, hp3, modulus, barrettMult);
    u32 ih1 = mulModBarrett(ih2, hp2, modulus, barrettMult);
    u32 ih0 = mulModBarrett(ih1, hp1, modulus, barrettMult);

    for (int idx = m; idx > q3 + q; --idx) {
        il3 = mulModBarrett(il3, static_cast<u32>(idx), modulus, barrettMult);
        invLowArr[idx - 1] = il3;
    }
    int r0 = q, r1 = q2, r2i = q3, r3 = q3 + q;
    for (int t = 0; t < q; ++t) {
        il0 = mulModBarrett(il0, static_cast<u32>(r0), modulus, barrettMult);
        il1 = mulModBarrett(il1, static_cast<u32>(r1), modulus, barrettMult);
        il2 = mulModBarrett(il2, static_cast<u32>(r2i), modulus, barrettMult);
        il3 = mulModBarrett(il3, static_cast<u32>(r3), modulus, barrettMult);
        invLowArr[r0 - 1] = il0;
        invLowArr[r1 - 1] = il1;
        invLowArr[r2i - 1] = il2;
        invLowArr[r3 - 1] = il3;
        --r0;
        --r1;
        --r2i;
        --r3;
    }

    u32 uq = fastMod64(static_cast<u64>(limitR) * (limitR + 1), modulus, barrettMult);
    u32 d0 = uq;
    u32 s0 = 0;
    u32 d1 = subMod(uq, fastMod64(static_cast<u64>(q) * (q + 1), modulus, barrettMult), modulus);
    u32 s1 = static_cast<u32>(q << 1);
    u32 d2 = subMod(uq, fastMod64(static_cast<u64>(q2) * (q2 + 1), modulus, barrettMult), modulus);
    u32 s2 = static_cast<u32>(q2 << 1);
    u32 d3 = subMod(uq, fastMod64(static_cast<u64>(q3) * (q3 + 1), modulus, barrettMult), modulus);
    u32 s3 = static_cast<u32>(q3 << 1);
    u32 p0 = 1, p1 = 1, p2 = 1, p3 = 1;
    for (int t = 0; t < q; ++t) {
        prefArr[1 + t] = p0;
        prefArr[q + 1 + t] = p1;
        prefArr[q2 + 1 + t] = p2;
        prefArr[q3 + 1 + t] = p3;
        s0 += 2;
        s1 += 2;
        s2 += 2;
        s3 += 2;
        d0 = subMod(d0, s0, modulus);
        d1 = subMod(d1, s1, modulus);
        d2 = subMod(d2, s2, modulus);
        d3 = subMod(d3, s3, modulus);
        p0 = mulModBarrett(p0, d0, modulus, barrettMult);
        p1 = mulModBarrett(p1, d1, modulus, barrettMult);
        p2 = mulModBarrett(p2, d2, modulus, barrettMult);
        p3 = mulModBarrett(p3, d3, modulus, barrettMult);
    }
    for (int idx = q3 + q + 1; idx <= m; ++idx) {
        prefArr[idx] = p3;
        s3 += 2;
        d3 = subMod(d3, s3, modulus);
        p3 = mulModBarrett(p3, d3, modulus, barrettMult);
    }

    u32 cp01 = mulModBarrett(p0, p1, modulus, barrettMult);
    u32 cp23 = mulModBarrett(p2, p3, modulus, barrettMult);
    u32 ext[4] = {
        mulModBarrett(p1, cp23, modulus, barrettMult),
        mulModBarrett(p0, cp23, modulus, barrettMult),
        mulModBarrett(cp01, p3, modulus, barrettMult),
        mulModBarrett(cp01, p2, modulus, barrettMult)
    };

    u32 chunkSum[4] = { 0, 0, 0, 0 };
    u32 hv0s = static_cast<u32>(m + q + 1);
    u32 hv1s = static_cast<u32>(m + q2 + 1);
    u32 hv2s = static_cast<u32>(m + q3 + 1);
    u32 hv3s = static_cast<u32>(maxFact);
    u32 sc3 = 1;
    if (m > q3 + q) {
        u64 posAcc = 0;
        u64 negAcc = 0;
        bool isPos = true;
        for (int idx = m; idx > q3 + q; --idx) {
            u32 weight = mulModBarrett(mulModBarrett(prefArr[idx], sc3, modulus, barrettMult), mulModBarrett(invLowArr[m - idx], ih3, modulus, barrettMult), modulus, barrettMult);
            if (!isEven) weight = mulModBarrett(weight, static_cast<u32>(2 * idx + 1), modulus, barrettMult);
            if (isPos) posAcc += static_cast<u64>(powArr[idx]) * weight;
            else negAcc += static_cast<u64>(powArr[idx]) * weight;
            isPos = !isPos;
            sc3 = mulModBarrett(sc3, d3, modulus, barrettMult);
            d3 = addMod(d3, s3, modulus);
            s3 -= 2;
            ih3 = mulModBarrett(ih3, hv3s, modulus, barrettMult);
            --hv3s;
        }
        chunkSum[3] = montMul(subMod(fastMod64(posAcc, modulus, barrettMult), fastMod64(negAcc, modulus, barrettMult), modulus), 1u, modulus, negInv);
    }

    __m128i modV = setPair(modulus, modulus);
    __m128i negInvV = setPair(negInv, negInv);
    __m128i modMinus1V = setPair(modulus - 1u, modulus - 1u);
    __m128i oneV = setPair(oneMont, oneMont);
    __m128i twoV = setPair(twoMont, twoMont);

    __m128i scA = setPair(oneMont, oneMont);
    __m128i scB = setPair(oneMont, montMul(sc3, r2, modulus, negInv));
    __m128i ihA = setPair(montMul(ih0, r2, modulus, negInv), montMul(ih1, r2, modulus, negInv));
    __m128i ihB = setPair(montMul(ih2, r2, modulus, negInv), montMul(ih3, r2, modulus, negInv));
    __m128i dA = setPair(montMul(d0, r2, modulus, negInv), montMul(d1, r2, modulus, negInv));
    __m128i dB = setPair(montMul(d2, r2, modulus, negInv), montMul(d3, r2, modulus, negInv));
    __m128i sA = setPair(montMul(s0, r2, modulus, negInv), montMul(s1, r2, modulus, negInv));
    __m128i sB = setPair(montMul(s2, r2, modulus, negInv), montMul(s3, r2, modulus, negInv));
    __m128i hvA = setPair(montMul(hv0s, r2, modulus, negInv), montMul(hv1s, r2, modulus, negInv));
    __m128i hvB = setPair(montMul(hv2s, r2, modulus, negInv), montMul(hv3s, r2, modulus, negInv));

    __m128i paA = _mm_setzero_si128(), naA = _mm_setzero_si128();
    __m128i paB = _mm_setzero_si128(), naB = _mm_setzero_si128();
    __m128i tpA = _mm_setzero_si128(), tnA = _mm_setzero_si128();
    __m128i tpB = _mm_setzero_si128(), tnB = _mm_setzero_si128();

    auto reducePair = [&](__m128i vec) {
        u32 lo = montReduceWide(static_cast<u64>(_mm_cvtsi128_si64(vec)), modulus, negInv);
        u32 hi = montReduceWide(static_cast<u64>(_mm_cvtsi128_si64(_mm_srli_si128(vec, 8))), modulus, negInv);
        return setPair(lo, hi);
    };

    int i0 = q, i1 = q2, i2 = q3, i3 = q3 + q;
    int flushCount = 0;
    if (isEven) {
        for (int t = 0; t + 1 < q; t += 2) {
            __m128i pfA = setPair(prefArr[i0], prefArr[i1]);
            __m128i pfB = setPair(prefArr[i2], prefArr[i3]);
            __m128i ivA = setPair(invLowArr[m - i0], invLowArr[m - i1]);
            __m128i ivB = setPair(invLowArr[m - i2], invLowArr[m - i3]);
            __m128i wA = sseMontMul(sseMontMul(pfA, scA, modV, negInvV, modMinus1V), sseMontMul(ivA, ihA, modV, negInvV, modMinus1V), modV, negInvV, modMinus1V);
            __m128i wB = sseMontMul(sseMontMul(pfB, scB, modV, negInvV, modMinus1V), sseMontMul(ivB, ihB, modV, negInvV, modMinus1V), modV, negInvV, modMinus1V);
            paA = _mm_add_epi64(paA, _mm_mul_epu32(setPair(powArr[i0], powArr[i1]), wA));
            paB = _mm_add_epi64(paB, _mm_mul_epu32(setPair(powArr[i2], powArr[i3]), wB));
            scA = sseMontMul(scA, dA, modV, negInvV, modMinus1V);
            scB = sseMontMul(scB, dB, modV, negInvV, modMinus1V);
            dA = sseAddMod(dA, sA, modV, modMinus1V);
            dB = sseAddMod(dB, sB, modV, modMinus1V);
            sA = sseSubMod(sA, twoV, modV);
            sB = sseSubMod(sB, twoV, modV);
            ihA = sseMontMul(ihA, hvA, modV, negInvV, modMinus1V);
            ihB = sseMontMul(ihB, hvB, modV, negInvV, modMinus1V);
            hvA = sseSubMod(hvA, oneV, modV);
            hvB = sseSubMod(hvB, oneV, modV);
            --i0; --i1; --i2; --i3;

            pfA = setPair(prefArr[i0], prefArr[i1]);
            pfB = setPair(prefArr[i2], prefArr[i3]);
            ivA = setPair(invLowArr[m - i0], invLowArr[m - i1]);
            ivB = setPair(invLowArr[m - i2], invLowArr[m - i3]);
            wA = sseMontMul(sseMontMul(pfA, scA, modV, negInvV, modMinus1V), sseMontMul(ivA, ihA, modV, negInvV, modMinus1V), modV, negInvV, modMinus1V);
            wB = sseMontMul(sseMontMul(pfB, scB, modV, negInvV, modMinus1V), sseMontMul(ivB, ihB, modV, negInvV, modMinus1V), modV, negInvV, modMinus1V);
            naA = _mm_add_epi64(naA, _mm_mul_epu32(setPair(powArr[i0], powArr[i1]), wA));
            naB = _mm_add_epi64(naB, _mm_mul_epu32(setPair(powArr[i2], powArr[i3]), wB));
            scA = sseMontMul(scA, dA, modV, negInvV, modMinus1V);
            scB = sseMontMul(scB, dB, modV, negInvV, modMinus1V);
            dA = sseAddMod(dA, sA, modV, modMinus1V);
            dB = sseAddMod(dB, sB, modV, modMinus1V);
            sA = sseSubMod(sA, twoV, modV);
            sB = sseSubMod(sB, twoV, modV);
            ihA = sseMontMul(ihA, hvA, modV, negInvV, modMinus1V);
            ihB = sseMontMul(ihB, hvB, modV, negInvV, modMinus1V);
            hvA = sseSubMod(hvA, oneV, modV);
            hvB = sseSubMod(hvB, oneV, modV);
            --i0; --i1; --i2; --i3;

            if (++flushCount == 8) {
                tpA = sseAddMod(tpA, reducePair(paA), modV, modMinus1V);
                tnA = sseAddMod(tnA, reducePair(naA), modV, modMinus1V);
                tpB = sseAddMod(tpB, reducePair(paB), modV, modMinus1V);
                tnB = sseAddMod(tnB, reducePair(naB), modV, modMinus1V);
                paA = naA = paB = naB = _mm_setzero_si128();
                flushCount = 0;
            }
        }
        if (i0 == 1) {
            __m128i pfA = setPair(prefArr[i0], prefArr[i1]);
            __m128i pfB = setPair(prefArr[i2], prefArr[i3]);
            __m128i ivA = setPair(invLowArr[m - i0], invLowArr[m - i1]);
            __m128i ivB = setPair(invLowArr[m - i2], invLowArr[m - i3]);
            __m128i wA = sseMontMul(sseMontMul(pfA, scA, modV, negInvV, modMinus1V), sseMontMul(ivA, ihA, modV, negInvV, modMinus1V), modV, negInvV, modMinus1V);
            __m128i wB = sseMontMul(sseMontMul(pfB, scB, modV, negInvV, modMinus1V), sseMontMul(ivB, ihB, modV, negInvV, modMinus1V), modV, negInvV, modMinus1V);
            paA = _mm_add_epi64(paA, _mm_mul_epu32(setPair(powArr[i0], powArr[i1]), wA));
            paB = _mm_add_epi64(paB, _mm_mul_epu32(setPair(powArr[i2], powArr[i3]), wB));
        }
    } else {
        __m128i odA = sseAddMod(sA, oneV, modV, modMinus1V);
        __m128i odB = sseAddMod(sB, oneV, modV, modMinus1V);
        for (int t = 0; t + 1 < q; t += 2) {
            __m128i pfA = setPair(prefArr[i0], prefArr[i1]);
            __m128i pfB = setPair(prefArr[i2], prefArr[i3]);
            __m128i ivA = setPair(invLowArr[m - i0], invLowArr[m - i1]);
            __m128i ivB = setPair(invLowArr[m - i2], invLowArr[m - i3]);
            __m128i denA = sseMontMul(sseMontMul(ivA, ihA, modV, negInvV, modMinus1V), odA, modV, negInvV, modMinus1V);
            __m128i denB = sseMontMul(sseMontMul(ivB, ihB, modV, negInvV, modMinus1V), odB, modV, negInvV, modMinus1V);
            __m128i wA = sseMontMul(sseMontMul(pfA, scA, modV, negInvV, modMinus1V), denA, modV, negInvV, modMinus1V);
            __m128i wB = sseMontMul(sseMontMul(pfB, scB, modV, negInvV, modMinus1V), denB, modV, negInvV, modMinus1V);
            paA = _mm_add_epi64(paA, _mm_mul_epu32(setPair(powArr[i0], powArr[i1]), wA));
            paB = _mm_add_epi64(paB, _mm_mul_epu32(setPair(powArr[i2], powArr[i3]), wB));
            odA = sseSubMod(odA, twoV, modV);
            odB = sseSubMod(odB, twoV, modV);
            scA = sseMontMul(scA, dA, modV, negInvV, modMinus1V);
            scB = sseMontMul(scB, dB, modV, negInvV, modMinus1V);
            dA = sseAddMod(dA, sA, modV, modMinus1V);
            dB = sseAddMod(dB, sB, modV, modMinus1V);
            sA = sseSubMod(sA, twoV, modV);
            sB = sseSubMod(sB, twoV, modV);
            ihA = sseMontMul(ihA, hvA, modV, negInvV, modMinus1V);
            ihB = sseMontMul(ihB, hvB, modV, negInvV, modMinus1V);
            hvA = sseSubMod(hvA, oneV, modV);
            hvB = sseSubMod(hvB, oneV, modV);
            --i0; --i1; --i2; --i3;

            pfA = setPair(prefArr[i0], prefArr[i1]);
            pfB = setPair(prefArr[i2], prefArr[i3]);
            ivA = setPair(invLowArr[m - i0], invLowArr[m - i1]);
            ivB = setPair(invLowArr[m - i2], invLowArr[m - i3]);
            denA = sseMontMul(sseMontMul(ivA, ihA, modV, negInvV, modMinus1V), odA, modV, negInvV, modMinus1V);
            denB = sseMontMul(sseMontMul(ivB, ihB, modV, negInvV, modMinus1V), odB, modV, negInvV, modMinus1V);
            wA = sseMontMul(sseMontMul(pfA, scA, modV, negInvV, modMinus1V), denA, modV, negInvV, modMinus1V);
            wB = sseMontMul(sseMontMul(pfB, scB, modV, negInvV, modMinus1V), denB, modV, negInvV, modMinus1V);
            naA = _mm_add_epi64(naA, _mm_mul_epu32(setPair(powArr[i0], powArr[i1]), wA));
            naB = _mm_add_epi64(naB, _mm_mul_epu32(setPair(powArr[i2], powArr[i3]), wB));
            odA = sseSubMod(odA, twoV, modV);
            odB = sseSubMod(odB, twoV, modV);
            scA = sseMontMul(scA, dA, modV, negInvV, modMinus1V);
            scB = sseMontMul(scB, dB, modV, negInvV, modMinus1V);
            dA = sseAddMod(dA, sA, modV, modMinus1V);
            dB = sseAddMod(dB, sB, modV, modMinus1V);
            sA = sseSubMod(sA, twoV, modV);
            sB = sseSubMod(sB, twoV, modV);
            ihA = sseMontMul(ihA, hvA, modV, negInvV, modMinus1V);
            ihB = sseMontMul(ihB, hvB, modV, negInvV, modMinus1V);
            hvA = sseSubMod(hvA, oneV, modV);
            hvB = sseSubMod(hvB, oneV, modV);
            --i0; --i1; --i2; --i3;

            if (++flushCount == 8) {
                tpA = sseAddMod(tpA, reducePair(paA), modV, modMinus1V);
                tnA = sseAddMod(tnA, reducePair(naA), modV, modMinus1V);
                tpB = sseAddMod(tpB, reducePair(paB), modV, modMinus1V);
                tnB = sseAddMod(tnB, reducePair(naB), modV, modMinus1V);
                paA = naA = paB = naB = _mm_setzero_si128();
                flushCount = 0;
            }
        }
        if (i0 == 1) {
            __m128i pfA = setPair(prefArr[i0], prefArr[i1]);
            __m128i pfB = setPair(prefArr[i2], prefArr[i3]);
            __m128i ivA = setPair(invLowArr[m - i0], invLowArr[m - i1]);
            __m128i ivB = setPair(invLowArr[m - i2], invLowArr[m - i3]);
            __m128i denA = sseMontMul(sseMontMul(ivA, ihA, modV, negInvV, modMinus1V), odA, modV, negInvV, modMinus1V);
            __m128i denB = sseMontMul(sseMontMul(ivB, ihB, modV, negInvV, modMinus1V), odB, modV, negInvV, modMinus1V);
            __m128i wA = sseMontMul(sseMontMul(pfA, scA, modV, negInvV, modMinus1V), denA, modV, negInvV, modMinus1V);
            __m128i wB = sseMontMul(sseMontMul(pfB, scB, modV, negInvV, modMinus1V), denB, modV, negInvV, modMinus1V);
            paA = _mm_add_epi64(paA, _mm_mul_epu32(setPair(powArr[i0], powArr[i1]), wA));
            paB = _mm_add_epi64(paB, _mm_mul_epu32(setPair(powArr[i2], powArr[i3]), wB));
        }
    }

    tpA = sseAddMod(tpA, reducePair(paA), modV, modMinus1V);
    tnA = sseAddMod(tnA, reducePair(naA), modV, modMinus1V);
    tpB = sseAddMod(tpB, reducePair(paB), modV, modMinus1V);
    tnB = sseAddMod(tnB, reducePair(naB), modV, modMinus1V);
    __m128i resA = sseSubMod(tpA, tnA, modV);
    __m128i resB = sseSubMod(tpB, tnB, modV);
    u32 r0v = montMul(static_cast<u32>(_mm_cvtsi128_si32(resA)), r2, modulus, negInv);
    u32 r1v = montMul(static_cast<u32>(_mm_cvtsi128_si32(_mm_srli_si128(resA, 8))), r2, modulus, negInv);
    u32 r2v = montMul(static_cast<u32>(_mm_cvtsi128_si32(resB)), r2, modulus, negInv);
    u32 r3v = montMul(static_cast<u32>(_mm_cvtsi128_si32(_mm_srli_si128(resB, 8))), r2, modulus, negInv);
    if (((m - q) & 1) != 0 && r0v != 0) r0v = modulus - r0v;
    if (((m - q2) & 1) != 0 && r1v != 0) r1v = modulus - r1v;
    if (((m - q3) & 1) != 0 && r2v != 0) r2v = modulus - r2v;
    if (((m - (q3 + q)) & 1) != 0 && r3v != 0) r3v = modulus - r3v;
    chunkSum[0] = r0v;
    chunkSum[1] = r1v;
    chunkSum[2] = r2v;
    chunkSum[3] = addMod(chunkSum[3], r3v, modulus);

    u64 combined = static_cast<u64>(chunkSum[0]) * ext[0]
                 + static_cast<u64>(chunkSum[1]) * ext[1]
                 + static_cast<u64>(chunkSum[2]) * ext[2]
                 + static_cast<u64>(chunkSum[3]) * ext[3];
    u32 sumVal = fastMod64(combined, modulus, barrettMult);
    u32 outer = isEven ? mulModBarrett(uq, (limitR << 1) + 1u, modulus, barrettMult) : uq;
    return mulModBarrett(outer, sumVal, modulus, barrettMult);
}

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
