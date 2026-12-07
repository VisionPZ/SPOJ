#include <bits/stdc++.h>
using namespace std;

using Int64 = long long;
using Uint64 = unsigned long long;
using Uint128 = unsigned __int128;

static const int offsetCount = 301;
static const int offsetCenter = offsetCount / 2;

static inline Uint128 triangle128(Uint64 value) {
    return (Uint128)value * (value + 1) >> 1;
}

static inline Uint128 multiplyWide(Uint128 left, Uint128 right) {
    if ((left >> 64) == 0 && (right >> 64) == 0) {
        return (Uint128)(Uint64)left * (Uint64)right;
    }
    return left * right;
}

static Int64 integerSqrt(Int64 value) {
    if (value <= 0) return 0;
    Uint64 target = (Uint64)value;
    Uint64 root = 1ULL << ((64 - __builtin_clzll(target)) / 2);
    while (true) {
        Uint64 nextRoot = (root + target / root) >> 1;
        if (nextRoot >= root) break;
        root = nextRoot;
    }
    while ((Uint128)(root + 1) * (root + 1) <= (Uint128)target) ++root;
    while ((Uint128)root * root > (Uint128)target) --root;
    return (Int64)root;
}

static void evaluateDimension(Int64 width, Int64 height, Int64 matchBudget, Uint128 &bestRectangles) {
    if (width <= 0 || height <= 0) return;
    if ((Uint128)(Uint64)width * (Uint64)height > (Uint128)(Uint64)matchBudget) return;
    if (width == 1) {
        if ((Uint128)3 * (Uint64)height + 1 > (Uint128)(Uint64)matchBudget) return;
        Uint128 candidate = triangle128((Uint64)height);
        if (candidate > bestRectangles) bestRectangles = candidate;
        return;
    }
    Uint64 span = (Uint64)(2 * (Uint64)width * (Uint64)height + (Uint64)width - (Uint64)height);
    if (span + 2 > (Uint64)matchBudget) return;
    Uint64 fullRows = ((Uint64)matchBudget - span) >> 1;
    if (fullRows > (Uint64)height) fullRows = (Uint64)height;
    if (fullRows < 1) return;
    Uint128 candidate = multiplyWide(triangle128((Uint64)width), triangle128(fullRows));
    if (fullRows < (Uint64)height) {
        candidate += multiplyWide(triangle128((Uint64)width - 1),
                                 triangle128((Uint64)height) - triangle128(fullRows));
    }
    if (candidate > bestRectangles) bestRectangles = candidate;
}

static void probeRowCount(Int64 rowCount, Int64 matchBudget, Uint128 &bestRectangles) {
    if (rowCount <= 0) return;
    Int64 topWidth = (matchBudget + rowCount) / (2 * rowCount + 1);
    evaluateDimension(topWidth, rowCount, matchBudget, bestRectangles);
    evaluateDimension(topWidth - 1, rowCount, matchBudget, bestRectangles);
    evaluateDimension(rowCount, topWidth, matchBudget, bestRectangles);
    evaluateDimension(rowCount, topWidth - 1, matchBudget, bestRectangles);
    evaluateDimension(rowCount, topWidth + 1, matchBudget, bestRectangles);
}

struct MontgomeryContext {
    Uint64 modulus;
    Uint64 negInverse;
    Uint64 oneForm;
    Uint64 squareRootForm;

    explicit MontgomeryContext(Uint64 value) : modulus(value) {
        Uint64 inverse = 1;
        for (int round = 0; round < 6; ++round) inverse *= 2 - modulus * inverse;
        negInverse = (Uint64)0 - inverse;
        Uint64 base = (Uint64)(((Uint128)1 << 64) % modulus);
        squareRootForm = (Uint64)((Uint128)base * base % modulus);
        oneForm = reduce((Uint128)squareRootForm);
    }

    inline Uint64 reduce(Uint128 wideProduct) const {
        Uint64 lowWord = (Uint64)wideProduct * negInverse;
        Uint128 shifted = (wideProduct + (Uint128)lowWord * modulus) >> 64;
        Uint64 result = (Uint64)shifted;
        return result >= modulus ? result - modulus : result;
    }

    inline Uint64 multiply(Uint64 left, Uint64 right) const {
        return reduce((Uint128)left * right);
    }

    inline Uint64 add(Uint64 left, Uint64 right) const {
        Uint64 sum = left + right;
        return sum >= modulus ? sum - modulus : sum;
    }

    inline Uint64 toForm(Uint64 value) const {
        return reduce((Uint128)value * squareRootForm);
    }

    inline Uint64 power(Uint64 base, Uint64 exponent) const {
        Uint64 result = oneForm;
        while (exponent > 0) {
            if (exponent & 1) result = multiply(result, base);
            base = multiply(base, base);
            exponent >>= 1;
        }
        return result;
    }
};

static bool isPrime(Uint64 value) {
    if (value < 2) return false;
    static const Uint64 witnessBases[7] = {2ULL, 325ULL, 9375ULL, 28178ULL, 450775ULL, 9780504ULL, 1795265022ULL};
    for (Uint64 base : witnessBases) {
        if (value % base == 0) return value == base;
    }
    Uint64 oddPart = value - 1;
    int twoCount = 0;
    while ((oddPart & 1) == 0) { oddPart >>= 1; ++twoCount; }
    MontgomeryContext context(value);
    Uint64 minusOneForm = context.toForm(value - 1);
    for (Uint64 base : witnessBases) {
        Uint64 current = context.power(context.toForm(base), oddPart);
        if (current == context.oneForm || current == minusOneForm) continue;
        bool witnessFound = true;
        for (int step = 1; step < twoCount; ++step) {
            current = context.multiply(current, current);
            if (current == minusOneForm) { witnessFound = false; break; }
        }
        if (witnessFound) return false;
    }
    return true;
}

static Uint64 pollardRho(Uint64 value) {
    if ((value & 1) == 0) return 2;
    if (value % 3 == 0) return 3;
    MontgomeryContext context(value);
    Uint64 startForm = context.toForm(2);
    for (Uint64 constant = 1; constant <= 64; ++constant) {
        Uint64 constantForm = context.toForm(constant);
        Uint64 slow = startForm, fast = startForm, differenceProduct = context.oneForm, savedForm = fast;
        Uint64 divisor = 1, cycleLength = 1;
        while (divisor == 1) {
            slow = fast;
            for (Uint64 step = 0; step < cycleLength; ++step) fast = context.add(context.multiply(fast, fast), constantForm);
            Uint64 blockOffset = 0;
            while (blockOffset < cycleLength && divisor == 1) {
                savedForm = fast;
                Uint64 blockLength = std::min<Uint64>(128, cycleLength - blockOffset);
                for (Uint64 step = 0; step < blockLength; ++step) {
                    fast = context.add(context.multiply(fast, fast), constantForm);
                    Uint64 difference = slow > fast ? slow - fast : fast - slow;
                    differenceProduct = context.multiply(differenceProduct, difference);
                }
                divisor = std::gcd(differenceProduct, value);
                blockOffset += blockLength;
            }
            cycleLength <<= 1;
            if (cycleLength > (1ULL << 40)) break;
        }
        if (divisor == value) {
            divisor = 1;
            do {
                savedForm = context.add(context.multiply(savedForm, savedForm), constantForm);
                Uint64 difference = slow > savedForm ? slow - savedForm : savedForm - slow;
                divisor = std::gcd(difference, value);
            } while (divisor == 1);
        }
        if (divisor != value && divisor != 1) return divisor;
    }
    return value;
}

static void collectFactors(Uint64 value, vector<Uint64> &primes) {
    if (value == 1) return;
    if (isPrime(value)) { primes.push_back(value); return; }
    Uint64 divisor = pollardRho(value);
    collectFactors(divisor, primes);
    collectFactors(value / divisor, primes);
}

static void buildDivisors(const vector<Uint64> &primes, vector<Uint64> &divisors) {
    divisors.clear();
    divisors.push_back(1);
    size_t index = 0;
    while (index < primes.size()) {
        size_t end = index;
        while (end < primes.size() && primes[end] == primes[index]) ++end;
        int exponent = (int)(end - index);
        size_t baseCount = divisors.size();
        Uint64 multiplier = 1;
        for (int power = 1; power <= exponent; ++power) {
            multiplier *= primes[index];
            for (size_t slot = 0; slot < baseCount; ++slot) {
                divisors.push_back(divisors[slot] * multiplier);
            }
        }
        index = end;
    }
}

static void factorSweep(Int64 matchCount, Uint128 &bestRectangles) {
    Uint64 central = (Uint64)2 * (Uint64)matchCount + 1;
    if ((Int64)central - 2 * offsetCenter <= 1) return;
    static Uint64 remaining[offsetCount];
    static vector<Uint64> primeLists[offsetCount];
    static vector<Uint64> smallPrimes;
    if (smallPrimes.empty()) {
        vector<bool> composite(1000, false);
        for (int value = 2; value < 1000; ++value) {
            if (composite[value]) continue;
            smallPrimes.push_back((Uint64)value);
            for (int multiple = value * value; multiple < 1000; multiple += value) composite[multiple] = true;
        }
    }
    for (int slot = 0; slot < offsetCount; ++slot) {
        int delta = 2 * (slot - offsetCenter);
        remaining[slot] = central + (Uint64)delta;
        primeLists[slot].clear();
    }
    for (Uint64 prime : smallPrimes) {
        Uint64 residue = central % prime;
        for (int slot = 0; slot < offsetCount; ++slot) {
            int delta = 2 * (slot - offsetCenter);
            Int64 shifted = (Int64)(residue) + delta;
            if (shifted % (Int64)prime != 0) continue;
            while (remaining[slot] % prime == 0) {
                remaining[slot] /= prime;
                primeLists[slot].push_back(prime);
            }
        }
    }
    vector<Uint64> divisors;
    for (int slot = 0; slot < offsetCount; ++slot) {
        collectFactors(remaining[slot], primeLists[slot]);
        sort(primeLists[slot].begin(), primeLists[slot].end());
        buildDivisors(primeLists[slot], divisors);
        Uint64 product = central + (Uint64)(2 * (slot - offsetCenter));
        for (Uint64 divisor : divisors) {
            if ((Uint128)divisor * divisor > (Uint128)product) continue;
            Uint64 other = product / divisor;
            Int64 height = (Int64)((divisor - 1) / 2);
            Int64 width = (Int64)((other - 1) / 2);
            probeRowCount(height, matchCount, bestRectangles);
            if (height > 0) {
                evaluateDimension(width, height, matchCount, bestRectangles);
                evaluateDimension(width + 1, height, matchCount, bestRectangles);
                evaluateDimension(height, width, matchCount, bestRectangles);
                evaluateDimension(height, width + 1, matchCount, bestRectangles);
            }
        }
    }
}

static Uint128 solveCase(Int64 matchCount) {
    if (matchCount < 4) return 0;
    Uint128 bestRectangles = 0;
    Int64 side = integerSqrt(matchCount / 2);
    if (side <= 60000) {
        for (Int64 rowCount = 1; rowCount <= side + 2; ++rowCount) {
            probeRowCount(rowCount, matchCount, bestRectangles);
        }
    } else {
        for (Int64 rowCount = 1; rowCount <= 30000; ++rowCount) {
            probeRowCount(rowCount, matchCount, bestRectangles);
        }
        Int64 lowRow = side - 45000;
        if (lowRow < 1) lowRow = 1;
        for (Int64 rowCount = lowRow; rowCount <= side + 45000; ++rowCount) {
            probeRowCount(rowCount, matchCount, bestRectangles);
        }
        factorSweep(matchCount, bestRectangles);
    }
    return bestRectangles;
}

static string toString128(Uint128 value) {
    if (value == 0) return "0";
    char digits[48];
    int position = 48;
    while (value > 0) {
        digits[--position] = (char)('0' + (int)(value % 10));
        value /= 10;
    }
    return string(digits + position, digits + 48);
}

static string readAllInput() {
    string inputData;
    char chunk[1 << 16];
    size_t received = fread(chunk, 1, sizeof(chunk), stdin);
    while (received > 0) {
        inputData.append(chunk, received);
        received = fread(chunk, 1, sizeof(chunk), stdin);
    }
    return inputData;
}

int main() {
    string inputData = readAllInput();
    size_t scanPosition = 0;
    auto nextInteger = [&]() -> Int64 {
        while (scanPosition < inputData.size() && (inputData[scanPosition] < '0' || inputData[scanPosition] > '9')) ++scanPosition;
        Int64 value = 0;
        while (scanPosition < inputData.size() && inputData[scanPosition] >= '0' && inputData[scanPosition] <= '9') {
            value = value * 10 + (inputData[scanPosition] - '0');
            ++scanPosition;
        }
        return value;
    };
    if (scanPosition >= inputData.size()) return 0;
    Int64 caseCount = nextInteger();
    vector<Int64> seenCounts;
    vector<Uint128> seenAnswers;
    seenCounts.reserve((size_t)caseCount + 1);
    seenAnswers.reserve((size_t)caseCount + 1);
    string outputBuffer;
    outputBuffer.reserve(1 << 17);
    for (Int64 caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
        Int64 matchCount = nextInteger();
        Uint128 answer = 0;
        bool reused = false;
        for (size_t previous = 0; previous < seenCounts.size(); ++previous) {
            if (seenCounts[previous] == matchCount) { answer = seenAnswers[previous]; reused = true; break; }
        }
        if (!reused) {
            answer = solveCase(matchCount);
            seenCounts.push_back(matchCount);
            seenAnswers.push_back(answer);
        }
        outputBuffer += toString128(answer);
        outputBuffer += '\n';
        if (outputBuffer.size() >= (1 << 17)) {
            fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
            outputBuffer.clear();
        }
    }
    if (!outputBuffer.empty()) fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    return 0;
}
