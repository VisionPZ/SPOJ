#include <cstddef>
#include <cstdio>
#include <cstring>
#include <vector>

namespace {

const std::size_t IO_BUFFER_BYTES = 1U << 18;
const unsigned long LOWER_16_MASK = 0xFFFFUL;
const unsigned long LOWER_32_MASK = 0xFFFFFFFFUL;
const unsigned long SMALL_POWER_LIMIT = 512UL;
const unsigned long RADIX_BASE = 256UL;
const unsigned long RADIX_MASK = 255UL;
const int RADIX_SHIFT = 8;

template <bool Has64BitLong>
struct Word64Ops;

template <>
struct Word64Ops<true> {
    typedef unsigned long Word;

    static Word zero() {
        return 0UL;
    }

    static Word one() {
        return 1UL;
    }

    static Word fromUL(unsigned long value) {
        return value;
    }

    static Word add(Word left, Word right) {
        return left + right;
    }

    static Word mul(Word left, Word right) {
        return left * right;
    }

    static bool isZero(Word value) {
        return value == 0UL;
    }

    static std::size_t formatDecimal(Word value, char* outDigits) {
        if (value == 0UL) {
            outDigits[0] = '0';
            return 1;
        }
        char reversed[24];
        std::size_t length = 0;
        while (value > 0UL) {
            reversed[length++] = static_cast<char>('0' + (value % 10UL));
            value /= 10UL;
        }
        for (std::size_t idx = 0; idx < length; ++idx) {
            outDigits[idx] = reversed[length - 1 - idx];
        }
        return length;
    }
};

template <>
struct Word64Ops<false> {
    struct Word {
        unsigned long lowHalf;
        unsigned long highHalf;
    };

    static Word zero() {
        Word result;
        result.lowHalf = 0UL;
        result.highHalf = 0UL;
        return result;
    }

    static Word one() {
        Word result;
        result.lowHalf = 1UL;
        result.highHalf = 0UL;
        return result;
    }

    static Word fromUL(unsigned long value) {
        Word result;
        result.lowHalf = value & LOWER_32_MASK;
        result.highHalf = 0UL;
        return result;
    }

    static Word add(Word left, Word right) {
        Word result;
        unsigned long lowSum = (left.lowHalf + right.lowHalf) & LOWER_32_MASK;
        unsigned long carry = (lowSum < left.lowHalf) ? 1UL : 0UL;
        result.lowHalf = lowSum;
        result.highHalf = (left.highHalf + right.highHalf + carry) & LOWER_32_MASK;
        return result;
    }

    static Word mul(Word left, Word right) {
        unsigned long leftLow = left.lowHalf & LOWER_32_MASK;
        unsigned long leftHigh = left.highHalf & LOWER_32_MASK;
        unsigned long rightLow = right.lowHalf & LOWER_32_MASK;
        unsigned long rightHigh = right.highHalf & LOWER_32_MASK;

        unsigned long a0 = leftLow & LOWER_16_MASK;
        unsigned long a1 = leftLow >> 16;
        unsigned long b0 = rightLow & LOWER_16_MASK;
        unsigned long b1 = rightLow >> 16;

        unsigned long p00 = a0 * b0;
        unsigned long p01 = a0 * b1;
        unsigned long p10 = a1 * b0;
        unsigned long p11 = a1 * b1;

        unsigned long midFirst = (p01 + p10) & LOWER_32_MASK;
        unsigned long carry = (midFirst < p01) ? (1UL << 16) : 0UL;
        unsigned long p00High = p00 >> 16;
        unsigned long midTotal = (midFirst + p00High) & LOWER_32_MASK;
        if (midTotal < midFirst) {
            carry += 1UL << 16;
        }

        unsigned long lowPart = (p00 & LOWER_16_MASK) | ((midTotal & LOWER_16_MASK) << 16);
        unsigned long highPart = p11 + (midTotal >> 16) + carry;
        highPart += leftLow * rightHigh + leftHigh * rightLow;

        Word result;
        result.lowHalf = lowPart & LOWER_32_MASK;
        result.highHalf = highPart & LOWER_32_MASK;
        return result;
    }

    static bool isZero(Word value) {
        return value.lowHalf == 0UL && value.highHalf == 0UL;
    }

    static std::size_t formatDecimal(Word value, char* outDigits) {
        if (isZero(value)) {
            outDigits[0] = '0';
            return 1;
        }
        unsigned long limbs[4];
        limbs[0] = (value.highHalf >> 16) & LOWER_16_MASK;
        limbs[1] = value.highHalf & LOWER_16_MASK;
        limbs[2] = (value.lowHalf >> 16) & LOWER_16_MASK;
        limbs[3] = value.lowHalf & LOWER_16_MASK;
        char reversed[24];
        std::size_t length = 0;
        while (limbs[0] != 0UL || limbs[1] != 0UL || limbs[2] != 0UL || limbs[3] != 0UL) {
            unsigned long remainder = 0UL;
            for (int idx = 0; idx < 4; ++idx) {
                unsigned long combined = (remainder << 16) | limbs[idx];
                limbs[idx] = combined / 10UL;
                remainder = combined % 10UL;
            }
            reversed[length++] = static_cast<char>('0' + remainder);
        }
        for (std::size_t idx = 0; idx < length; ++idx) {
            outDigits[idx] = reversed[length - 1 - idx];
        }
        return length;
    }
};

#ifdef FORCE_32BIT_WORD64
typedef Word64Ops<false> W64;
#else
typedef Word64Ops<(sizeof(unsigned long) >= 8)> W64;
#endif
typedef W64::Word Word;

class FastScanner {
public:
    FastScanner() : buffer_(IO_BUFFER_BYTES), readPos_(0), readEnd_(0) {}

    bool nextUnsigned(unsigned long& outputValue) {
        int currentByte = nextByte();
        while (currentByte != EOF && currentByte <= ' ') {
            currentByte = nextByte();
        }
        if (currentByte == EOF) {
            return false;
        }
        unsigned long parsed = 0UL;
        while (currentByte >= '0' && currentByte <= '9') {
            parsed = parsed * 10UL + static_cast<unsigned long>(currentByte - '0');
            currentByte = nextByte();
        }
        outputValue = parsed;
        return true;
    }

private:
    std::vector<char> buffer_;
    std::size_t readPos_;
    std::size_t readEnd_;

    int nextByte() {
        if (readPos_ >= readEnd_) {
            readEnd_ = std::fread(&buffer_[0], 1, IO_BUFFER_BYTES, stdin);
            readPos_ = 0;
            if (readEnd_ == 0) {
                return EOF;
            }
        }
        return static_cast<unsigned char>(buffer_[readPos_++]);
    }
};

class FastWriter {
public:
    FastWriter() : buffer_(IO_BUFFER_BYTES), writePos_(0) {}

    ~FastWriter() {
        flush();
    }

    void writeWordLine(Word value) {
        if (writePos_ + 24 > IO_BUFFER_BYTES) {
            flush();
        }
        std::size_t length = W64::formatDecimal(value, &buffer_[writePos_]);
        writePos_ += length;
        buffer_[writePos_++] = '\n';
    }

    void flush() {
        if (writePos_ > 0) {
            std::fwrite(&buffer_[0], 1, writePos_, stdout);
            writePos_ = 0;
        }
    }

private:
    std::vector<char> buffer_;
    std::size_t writePos_;
};

struct Affine2 {
    Word m00;
    Word m01;
    Word c0;
    Word m10;
    Word m11;
    Word c1;
};

Affine2 identityAffine2() {
    Affine2 result;
    result.m00 = W64::one();
    result.m01 = W64::zero();
    result.c0 = W64::zero();
    result.m10 = W64::zero();
    result.m11 = W64::one();
    result.c1 = W64::zero();
    return result;
}

Affine2 composeAffine2(const Affine2& second, const Affine2& first) {
    Affine2 result;
    result.m00 = W64::add(W64::mul(second.m00, first.m00), W64::mul(second.m01, first.m10));
    result.m01 = W64::add(W64::mul(second.m00, first.m01), W64::mul(second.m01, first.m11));
    result.c0 = W64::add(
        W64::add(W64::mul(second.m00, first.c0), W64::mul(second.m01, first.c1)),
        second.c0);
    result.m10 = W64::add(W64::mul(second.m10, first.m00), W64::mul(second.m11, first.m10));
    result.m11 = W64::add(W64::mul(second.m10, first.m01), W64::mul(second.m11, first.m11));
    result.c1 = W64::add(
        W64::add(W64::mul(second.m10, first.c0), W64::mul(second.m11, first.c1)),
        second.c1);
    return result;
}

void applyAffine2(const Affine2& map, Word& firstBox, Word& secondBox) {
    Word nextFirst = W64::add(
        W64::add(W64::mul(map.m00, firstBox), W64::mul(map.m01, secondBox)),
        map.c0);
    Word nextSecond = W64::add(
        W64::add(W64::mul(map.m10, firstBox), W64::mul(map.m11, secondBox)),
        map.c1);
    firstBox = nextFirst;
    secondBox = nextSecond;
}

struct AffineMap {
    int size;
    std::vector<Word> data;

    AffineMap() : size(0) {}

    void initIdentity(int dimension) {
        size = dimension;
        data.assign(static_cast<std::size_t>(dimension) * static_cast<std::size_t>(dimension + 1),
                    W64::zero());
        for (int row = 0; row < dimension; ++row) {
            data[static_cast<std::size_t>(row) * static_cast<std::size_t>(dimension + 1)
                 + static_cast<std::size_t>(row)] = W64::one();
        }
    }

    Word* rowPtr(int row) {
        return &data[static_cast<std::size_t>(row) * static_cast<std::size_t>(size + 1)];
    }

    const Word* rowPtr(int row) const {
        return &data[static_cast<std::size_t>(row) * static_cast<std::size_t>(size + 1)];
    }
};

void composeAffineMap(const AffineMap& second, const AffineMap& first, AffineMap& output) {
    int dimension = second.size;
    int stride = dimension + 1;
    output.size = dimension;
    output.data.assign(static_cast<std::size_t>(dimension) * static_cast<std::size_t>(stride),
                       W64::zero());
    for (int row = 0; row < dimension; ++row) {
        const Word* secondRow = second.rowPtr(row);
        Word* outRow = output.rowPtr(row);
        for (int mid = 0; mid < dimension; ++mid) {
            Word coeff = secondRow[mid];
            if (W64::isZero(coeff)) {
                continue;
            }
            const Word* firstRow = first.rowPtr(mid);
            for (int col = 0; col <= dimension; ++col) {
                outRow[col] = W64::add(outRow[col], W64::mul(coeff, firstRow[col]));
            }
        }
        outRow[dimension] = W64::add(outRow[dimension], secondRow[dimension]);
    }
}

void applyAffineMap(const AffineMap& map, std::vector<Word>& state, std::vector<Word>& scratch) {
    int dimension = map.size;
    for (int row = 0; row < dimension; ++row) {
        const Word* currentRow = map.rowPtr(row);
        Word sum = currentRow[dimension];
        for (int col = 0; col < dimension; ++col) {
            sum = W64::add(sum, W64::mul(currentRow[col], state[static_cast<std::size_t>(col)]));
        }
        scratch[static_cast<std::size_t>(row)] = sum;
    }
    state.swap(scratch);
}

void applyOp(AffineMap& map, unsigned long opCode, unsigned long firstArg, unsigned long secondArg) {
    int dimension = map.size;
    int firstRow = static_cast<int>(firstArg) - 1;
    if (opCode == 1UL) {
        Word* targetRow = map.rowPtr(firstRow);
        targetRow[dimension] = W64::add(targetRow[dimension], W64::fromUL(secondArg));
    } else if (opCode == 2UL) {
        Word* targetRow = map.rowPtr(firstRow);
        Word factor = W64::fromUL(secondArg);
        for (int col = 0; col <= dimension; ++col) {
            targetRow[col] = W64::mul(targetRow[col], factor);
        }
    } else if (opCode == 3UL) {
        int secondRow = static_cast<int>(secondArg) - 1;
        if (firstRow != secondRow) {
            Word* rowA = map.rowPtr(firstRow);
            Word* rowB = map.rowPtr(secondRow);
            for (int col = 0; col <= dimension; ++col) {
                Word saved = rowA[col];
                rowA[col] = rowB[col];
                rowB[col] = saved;
            }
        }
    } else if (opCode == 4UL) {
        Word* targetRow = map.rowPtr(firstRow);
        for (int col = 0; col <= dimension; ++col) {
            targetRow[col] = W64::zero();
        }
    }
}

Affine2 extractAffine2(const AffineMap& map) {
    Affine2 result;
    const Word* row0 = map.rowPtr(0);
    const Word* row1 = map.rowPtr(1);
    result.m00 = row0[0];
    result.m01 = row0[1];
    result.c0 = row0[2];
    result.m10 = row1[0];
    result.m11 = row1[1];
    result.c1 = row1[2];
    return result;
}

bool readAffineMap(FastScanner& scanner, int boxCount, AffineMap& map) {
    unsigned long opCount = 0UL;
    if (!scanner.nextUnsigned(opCount)) {
        return false;
    }
    map.initIdentity(boxCount);
    for (unsigned long idx = 0; idx < opCount; ++idx) {
        unsigned long opCode = 0UL;
        unsigned long firstArg = 0UL;
        unsigned long secondArg = 0UL;
        if (!scanner.nextUnsigned(opCode) || !scanner.nextUnsigned(firstArg)) {
            return false;
        }
        if (opCode <= 3UL) {
            if (!scanner.nextUnsigned(secondArg)) {
                return false;
            }
        }
        applyOp(map, opCode, firstArg, secondArg);
    }
    return true;
}

struct TestCase {
    int boxCount;
    int depth;
    unsigned long stepCount;
    AffineMap ordinaryMap;
    AffineMap specialMap;
};

void buildKuddusPrimes(unsigned long limit, std::vector<unsigned long>& kuddusPrimes) {
    kuddusPrimes.clear();
    if (limit < 5UL) {
        return;
    }
    std::size_t halfLimit = static_cast<std::size_t>(limit / 2UL);
    std::vector<unsigned char> isComposite((halfLimit >> 3) + 1, 0);
    for (unsigned long factor = 3UL; factor * factor <= limit; factor += 2UL) {
        std::size_t factorIndex = static_cast<std::size_t>(factor >> 1);
        if ((isComposite[factorIndex >> 3] & (1U << (factorIndex & 7))) == 0) {
            unsigned long start = factor * factor;
            unsigned long step = factor << 1;
            for (unsigned long multiple = start; multiple <= limit; multiple += step) {
                std::size_t multIndex = static_cast<std::size_t>(multiple >> 1);
                isComposite[multIndex >> 3] |= static_cast<unsigned char>(1U << (multIndex & 7));
            }
        }
    }
    for (unsigned long candidate = 5UL; candidate <= limit; candidate += 4UL) {
        std::size_t candIndex = static_cast<std::size_t>(candidate >> 1);
        if ((isComposite[candIndex >> 3] & (1U << (candIndex & 7))) == 0) {
            kuddusPrimes.push_back(candidate);
        }
    }
}

void buildNextSpecialLayer(const std::vector<unsigned long>& previousLayer,
                           std::vector<unsigned long>& nextLayer) {
    nextLayer.clear();
    std::size_t count = previousLayer.size();
    for (std::size_t idx = 0; idx < count; ++idx) {
        unsigned long oneBasedPos = previousLayer[idx];
        if (oneBasedPos >= 1UL && static_cast<std::size_t>(oneBasedPos - 1UL) < count) {
            nextLayer.push_back(previousLayer[static_cast<std::size_t>(oneBasedPos - 1UL)]);
        } else {
            break;
        }
    }
}

void applyGapAffine2(unsigned long gap,
                     const std::vector<Affine2>& smallPowers,
                     const std::vector<Affine2>& bitPowers,
                     Word& firstBox,
                     Word& secondBox) {
    if (gap == 0UL) {
        return;
    }
    if (gap <= SMALL_POWER_LIMIT) {
        applyAffine2(smallPowers[static_cast<std::size_t>(gap)], firstBox, secondBox);
        return;
    }
    std::size_t bitIndex = 0;
    while (gap > 0UL) {
        if ((gap & 1UL) != 0UL) {
            applyAffine2(bitPowers[bitIndex], firstBox, secondBox);
        }
        gap >>= 1;
        ++bitIndex;
    }
}

Word solveSizeTwo(const TestCase& testCase, const std::vector<unsigned long>& specialSteps) {
    Affine2 ordinary = extractAffine2(testCase.ordinaryMap);
    Affine2 special = extractAffine2(testCase.specialMap);

    std::vector<Affine2> smallPowers(SMALL_POWER_LIMIT + 1);
    smallPowers[0] = identityAffine2();
    for (unsigned long exp = 1UL; exp <= SMALL_POWER_LIMIT; ++exp) {
        smallPowers[static_cast<std::size_t>(exp)] =
            composeAffine2(ordinary, smallPowers[static_cast<std::size_t>(exp - 1UL)]);
    }

    std::vector<Affine2> bitPowers;
    bitPowers.push_back(ordinary);
    unsigned long span = 1UL;
    while (span <= testCase.stepCount / 2UL) {
        bitPowers.push_back(composeAffine2(bitPowers.back(), bitPowers.back()));
        span <<= 1;
    }

    Word firstBox = W64::zero();
    Word secondBox = W64::zero();
    unsigned long prevStep = 0UL;
    std::size_t totalSpecial = specialSteps.size();
    for (std::size_t idx = 0; idx < totalSpecial; ++idx) {
        unsigned long currentSpecial = specialSteps[idx];
        if (currentSpecial > testCase.stepCount) {
            break;
        }
        unsigned long gap = currentSpecial - prevStep - 1UL;
        applyGapAffine2(gap, smallPowers, bitPowers, firstBox, secondBox);
        applyAffine2(special, firstBox, secondBox);
        prevStep = currentSpecial;
    }
    unsigned long tailGap = testCase.stepCount - prevStep;
    applyGapAffine2(tailGap, smallPowers, bitPowers, firstBox, secondBox);
    return W64::add(firstBox, secondBox);
}

void buildBinaryPowers(const AffineMap& baseMap,
                       unsigned long maxExponent,
                       std::vector<AffineMap>& bitPowers) {
    bitPowers.clear();
    if (maxExponent == 0UL) {
        return;
    }
    bitPowers.push_back(baseMap);
    unsigned long span = 1UL;
    while (span <= maxExponent / 2UL) {
        AffineMap nextPower;
        composeAffineMap(bitPowers.back(), bitPowers.back(), nextPower);
        bitPowers.push_back(nextPower);
        span <<= 1;
    }
}

void applyGapBinary(unsigned long gap,
                    const std::vector<AffineMap>& bitPowers,
                    std::vector<Word>& state,
                    std::vector<Word>& scratch) {
    std::size_t bitIndex = 0;
    while (gap > 0UL) {
        if ((gap & 1UL) != 0UL) {
            applyAffineMap(bitPowers[bitIndex], state, scratch);
        }
        gap >>= 1;
        ++bitIndex;
    }
}

void applyGapRadix256(unsigned long gap,
                      const std::vector<AffineMap>& lowPowers,
                      const std::vector<AffineMap>& highPowers,
                      const std::vector<AffineMap>& bitPowers,
                      std::vector<Word>& state,
                      std::vector<Word>& scratch) {
    unsigned long lowPart = gap & RADIX_MASK;
    if (lowPart > 0UL) {
        applyAffineMap(lowPowers[static_cast<std::size_t>(lowPart)], state, scratch);
    }
    unsigned long highPart = gap >> RADIX_SHIFT;
    if (highPart > 0UL) {
        if (highPart < highPowers.size()) {
            applyAffineMap(highPowers[static_cast<std::size_t>(highPart)], state, scratch);
        } else {
            applyGapBinary(gap - lowPart, bitPowers, state, scratch);
        }
    }
}

Word solveGeneral(const TestCase& testCase, const std::vector<unsigned long>& specialSteps) {
    int dimension = testCase.boxCount;
    std::vector<Word> state(static_cast<std::size_t>(dimension), W64::zero());
    std::vector<Word> scratch(static_cast<std::size_t>(dimension), W64::zero());

    std::size_t usedSpecial = 0;
    unsigned long maxGap = 0UL;
    unsigned long prevCheck = 0UL;
    while (usedSpecial < specialSteps.size() && specialSteps[usedSpecial] <= testCase.stepCount) {
        unsigned long gap = specialSteps[usedSpecial] - prevCheck - 1UL;
        if (gap > maxGap) {
            maxGap = gap;
        }
        prevCheck = specialSteps[usedSpecial];
        ++usedSpecial;
    }
    if (testCase.stepCount - prevCheck > maxGap) {
        maxGap = testCase.stepCount - prevCheck;
    }

    std::vector<AffineMap> bitPowers;
    buildBinaryPowers(testCase.ordinaryMap, maxGap, bitPowers);

    bool useRadixTable = (usedSpecial >= 64 && dimension <= 12 && maxGap >= 16UL);
    std::vector<AffineMap> lowPowers;
    std::vector<AffineMap> highPowers;
    if (useRadixTable) {
        unsigned long lowLimit = (maxGap < RADIX_MASK) ? maxGap : RADIX_MASK;
        lowPowers.resize(static_cast<std::size_t>(lowLimit + 1UL));
        lowPowers[0].initIdentity(dimension);
        for (unsigned long exp = 1UL; exp <= lowLimit; ++exp) {
            composeAffineMap(testCase.ordinaryMap,
                             lowPowers[static_cast<std::size_t>(exp - 1UL)],
                             lowPowers[static_cast<std::size_t>(exp)]);
        }
        if (maxGap >= RADIX_BASE) {
            unsigned long highCount = maxGap >> RADIX_SHIFT;
            if (highCount > 64UL) {
                highCount = 64UL;
            }
            highPowers.resize(static_cast<std::size_t>(highCount + 1UL));
            highPowers[0].initIdentity(dimension);
            AffineMap base256;
            composeAffineMap(testCase.ordinaryMap, lowPowers[RADIX_MASK], base256);
            for (unsigned long exp = 1UL; exp <= highCount; ++exp) {
                composeAffineMap(base256,
                                 highPowers[static_cast<std::size_t>(exp - 1UL)],
                                 highPowers[static_cast<std::size_t>(exp)]);
            }
        }
    }

    unsigned long prevStep = 0UL;
    for (std::size_t idx = 0; idx < usedSpecial; ++idx) {
        unsigned long currentSpecial = specialSteps[idx];
        unsigned long gap = currentSpecial - prevStep - 1UL;
        if (gap > 0UL) {
            if (useRadixTable) {
                applyGapRadix256(gap, lowPowers, highPowers, bitPowers, state, scratch);
            } else {
                applyGapBinary(gap, bitPowers, state, scratch);
            }
        }
        applyAffineMap(testCase.specialMap, state, scratch);
        prevStep = currentSpecial;
    }
    unsigned long tailGap = testCase.stepCount - prevStep;
    if (tailGap > 0UL) {
        if (useRadixTable) {
            applyGapRadix256(tailGap, lowPowers, highPowers, bitPowers, state, scratch);
        } else {
            applyGapBinary(tailGap, bitPowers, state, scratch);
        }
    }

    Word total = W64::zero();
    for (int idx = 0; idx < dimension; ++idx) {
        total = W64::add(total, state[static_cast<std::size_t>(idx)]);
    }
    return total;
}

}

int main() {
    FastScanner scanner;
    FastWriter writer;
    std::vector<TestCase> testCases;
    unsigned long maxSieveLimit = 0UL;
    bool needLayer2 = false;
    bool needLayer3 = false;

    unsigned long boxCountRaw = 0UL;
    while (scanner.nextUnsigned(boxCountRaw)) {
        unsigned long depthRaw = 0UL;
        if (!scanner.nextUnsigned(depthRaw)) {
            break;
        }
        TestCase testCase;
        testCase.boxCount = static_cast<int>(boxCountRaw);
        testCase.depth = static_cast<int>(depthRaw);
        if (!readAffineMap(scanner, testCase.boxCount, testCase.ordinaryMap)) {
            break;
        }
        if (!readAffineMap(scanner, testCase.boxCount, testCase.specialMap)) {
            break;
        }
        if (!scanner.nextUnsigned(testCase.stepCount)) {
            break;
        }
        if (testCase.depth <= 3 && testCase.stepCount > maxSieveLimit) {
            maxSieveLimit = testCase.stepCount;
        }
        if (testCase.depth == 2) {
            needLayer2 = true;
        } else if (testCase.depth == 3) {
            needLayer2 = true;
            needLayer3 = true;
        }
        testCases.push_back(testCase);
    }

    std::vector<unsigned long> specialLayer1;
    std::vector<unsigned long> specialLayer2;
    std::vector<unsigned long> specialLayer3;
    std::vector<unsigned long> emptyLayer;

    if (maxSieveLimit >= 5UL) {
        buildKuddusPrimes(maxSieveLimit, specialLayer1);
        if (needLayer2) {
            buildNextSpecialLayer(specialLayer1, specialLayer2);
        }
        if (needLayer3) {
            buildNextSpecialLayer(specialLayer2, specialLayer3);
        }
    }

    for (std::size_t idx = 0; idx < testCases.size(); ++idx) {
        const TestCase& testCase = testCases[idx];
        const std::vector<unsigned long>* chosenLayer = &emptyLayer;
        if (testCase.depth == 1) {
            chosenLayer = &specialLayer1;
        } else if (testCase.depth == 2) {
            chosenLayer = &specialLayer2;
        } else if (testCase.depth == 3) {
            chosenLayer = &specialLayer3;
        }
        Word answer;
        if (testCase.boxCount == 2 && testCase.depth == 1) {
            answer = solveSizeTwo(testCase, *chosenLayer);
        } else {
            answer = solveGeneral(testCase, *chosenLayer);
        }
        writer.writeWordLine(answer);
    }

    writer.flush();
    return 0;
}
