
#include <bits/stdc++.h>
using namespace std;
using u64 = uint64_t;
using u128 = __uint128_t;

static const u64 transformMod[3] = {2013265921ULL, 1811939329ULL, 1004535809ULL};
static const u64 crtM1 = transformMod[0];
static const u64 crtM2 = transformMod[1];
static const u64 crtM3 = transformMod[2];
static const u64 crtM1M2 = crtM1 * crtM2;
static u64 crtM1ModM2, crtM1ModM3, crtM1M2ModM3, crtInvM1ModM2, crtInvM1M2ModM3;

static u64 powerMod(u64 base, u64 exponent, u64 modulus) {
    u64 result = 1 % modulus;
    while (exponent) {
        if (exponent & 1) result = (u64)((u128)result * base % modulus);
        base = (u64)((u128)base * base % modulus);
        exponent >>= 1;
    }
    return result;
}

template <u64 modulus, u64 root>
static const vector<u64>& stageRoots() {
    static const int maximumSize = 1 << 19;
    static vector<u64> table;
    if (table.empty()) {
        table.assign(maximumSize, 0);
        for (int half = 1; half < maximumSize; half <<= 1) {
            u64 step = powerMod(root, (modulus - 1) / (2 * half), modulus);
            table[half] = 1;
            for (int offset = 1; offset < half; offset += 1)
                table[half + offset] = table[half + offset - 1] * step % modulus;
        }
    }
    return table;
}

template <u64 modulus, u64 root>
static void numberTransform(vector<u64>& values, bool invert) {
    int size = (int)values.size();
    if (invert) reverse(values.begin() + 1, values.end());
    for (int i = 1, j = 0; i < size; i += 1) {
        int bit = size >> 1;
        for (; j & bit; bit >>= 1) j ^= bit;
        j ^= bit;
        if (i < j) swap(values[i], values[j]);
    }
    const vector<u64>& roots = stageRoots<modulus, root>();
    for (int length = 2; length <= size; length <<= 1) {
        int half = length >> 1;
        const u64* stage = roots.data() + half;
        for (int start = 0; start < size; start += length) {
            for (int offset = 0; offset < half; offset += 1) {
                u64 left = values[start + offset];
                u64 right = values[start + offset + half] * stage[offset] % modulus;
                u64 sum = left + right;
                if (sum >= modulus) sum -= modulus;
                u64 difference = left + modulus - right;
                if (difference >= modulus) difference -= modulus;
                values[start + offset] = sum;
                values[start + offset + half] = difference;
            }
        }
    }
    if (invert) {
        u64 inverse = powerMod((u64)size, modulus - 2, modulus);
        for (u64& value : values) value = value * inverse % modulus;
    }
}

static void transformForward(int which, vector<u64>& values) {
    if (which == 0) numberTransform<2013265921ULL, 31ULL>(values, false);
    else if (which == 1) numberTransform<1811939329ULL, 13ULL>(values, false);
    else numberTransform<1004535809ULL, 3ULL>(values, false);
}

static void transformInverse(int which, vector<u64>& values) {
    if (which == 0) numberTransform<2013265921ULL, 31ULL>(values, true);
    else if (which == 1) numberTransform<1811939329ULL, 13ULL>(values, true);
    else numberTransform<1004535809ULL, 3ULL>(values, true);
}

static u64 reconstruct(u64 residue1, u64 residue2, u64 residue3, u64 prime) {
    u64 part2 = (u64)((u128)((residue2 + crtM2 - residue1 % crtM2) % crtM2) * crtInvM1ModM2 % crtM2);
    u64 combined = (residue1 % crtM3 + (u64)((u128)crtM1ModM3 * part2 % crtM3)) % crtM3;
    u64 part3 = (u64)((u128)((residue3 + crtM3 - combined) % crtM3) * crtInvM1M2ModM3 % crtM3);
    u64 result = (residue1 % prime + (u64)((u128)(crtM1 % prime) * (part2 % prime) % prime)) % prime;
    result = (result + (u64)((u128)(crtM1M2 % prime) * (part3 % prime) % prime)) % prime;
    return result;
}

static void invertAll(const vector<u64>& values, vector<u64>& inverses, u64 prime) {
    int count = (int)values.size();
    vector<u64> prefix(count + 1);
    prefix[0] = 1;
    for (int i = 0; i < count; i += 1)
        prefix[i + 1] = values[i] ? (u64)((u128)prefix[i] * values[i] % prime) : prefix[i];
    u64 backward = powerMod(prefix[count], prime - 2, prime);
    inverses.assign(count, 0);
    for (int i = count - 1; i >= 0; i -= 1) {
        if (values[i]) {
            inverses[i] = (u64)((u128)backward * prefix[i] % prime);
            backward = (u64)((u128)backward * values[i] % prime);
        }
    }
}

struct ShiftPlan {
    int transformSize;
    vector<vector<u64>> spectra;
};

static ShiftPlan preparePlan(const vector<u64>& samples, int degree, u64 prime) {
    ShiftPlan plan;
    int count = degree + 1;
    vector<u64> factorial(count), inverseFactorial(count);
    factorial[0] = 1;
    for (int i = 1; i < count; i += 1) factorial[i] = (u64)((u128)factorial[i - 1] * i % prime);
    inverseFactorial[count - 1] = powerMod(factorial[count - 1], prime - 2, prime);
    for (int i = count - 1; i > 0; i -= 1) inverseFactorial[i - 1] = (u64)((u128)inverseFactorial[i] * i % prime);
    vector<u64> coefficients(count);
    for (int i = 0; i < count; i += 1) {
        u64 coefficient = (u64)((u128)samples[i] * inverseFactorial[i] % prime * inverseFactorial[degree - i] % prime);
        if ((degree - i) & 1) coefficient = (prime - coefficient) % prime;
        coefficients[i] = coefficient;
    }
    int needed = 3 * degree + 1;
    plan.transformSize = 1;
    while (plan.transformSize < needed) plan.transformSize <<= 1;
    plan.spectra.resize(3);
    for (int which = 0; which < 3; which += 1) {
        vector<u64>& spectrum = plan.spectra[which];
        spectrum.assign(plan.transformSize, 0);
        for (int i = 0; i < count; i += 1) spectrum[i] = coefficients[i] % transformMod[which];
        transformForward(which, spectrum);
    }
    return plan;
}

static vector<u64> shiftSamples(const vector<u64>& samples, const ShiftPlan& plan, int degree, u64 shift, u64 prime) {
    int span = 2 * degree + 1;
    vector<u64> denominators(span);
    u64 current = (shift + prime - degree) % prime;
    for (int j = 0; j < span; j += 1) {
        denominators[j] = current;
        current += 1;
        if (current == prime) current = 0;
    }
    vector<u64> inverses;
    invertAll(denominators, inverses, prime);
    vector<vector<u64>> products(3);
    for (int which = 0; which < 3; which += 1) {
        vector<u64> work(plan.transformSize, 0);
        for (int j = 0; j < span; j += 1) work[j] = inverses[j] % transformMod[which];
        transformForward(which, work);
        for (int i = 0; i < plan.transformSize; i += 1) work[i] = work[i] * plan.spectra[which][i] % transformMod[which];
        transformInverse(which, work);
        products[which].swap(work);
    }
    vector<u64> shifted(degree + 1);
    u64 windowProduct = 1;
    for (int j = 0; j <= degree; j += 1) windowProduct = (u64)((u128)windowProduct * denominators[j] % prime);
    for (int k = 0; k <= degree; k += 1) {
        u64 point = shift + k;
        if (point >= prime) point -= prime;
        if (point <= (u64)degree) {
            shifted[k] = samples[point];
        } else {
            u64 coefficient = reconstruct(products[0][k + degree], products[1][k + degree], products[2][k + degree], prime);
            shifted[k] = (u64)((u128)windowProduct * coefficient % prime);
        }
        if (k < degree) {
            if (denominators[k]) {
                windowProduct = (u64)((u128)windowProduct * denominators[k + degree + 1] % prime * inverses[k] % prime);
            } else {
                windowProduct = 1;
                for (int j = k + 1; j <= k + 1 + degree; j += 1)
                    windowProduct = (u64)((u128)windowProduct * denominators[j] % prime);
            }
        }
    }
    return shifted;
}

static vector<u64> growSamples(const vector<u64>& samples, int degree, u64 blockSize, u64 prime) {
    u64 inverseBlock = powerMod(blockSize % prime, prime - 2, prime);
    u64 shiftFirst = (u64)((u128)degree * inverseBlock % prime);
    u64 shiftSecond = degree % prime;
    u64 shiftThird = (shiftFirst + shiftSecond) % prime;
    ShiftPlan plan = preparePlan(samples, degree, prime);
    vector<u64> first = shiftSamples(samples, plan, degree, shiftFirst, prime);
    vector<u64> second = shiftSamples(samples, plan, degree, shiftSecond, prime);
    vector<u64> third = shiftSamples(samples, plan, degree, shiftThird, prime);
    vector<u64> grown(2 * degree + 1);
    for (int k = 0; k <= degree; k += 1) grown[k] = (u64)((u128)samples[k] * first[k] % prime);
    for (int k = 1; k <= degree; k += 1) grown[degree + k] = (u64)((u128)second[k] * third[k] % prime);
    return grown;
}

static const u64 directLimit = 4096;

static u64 directProduct(u64 count, u64 prime) {
    u64 value = 1;
    for (u64 i = 2; i <= count; i += 1) value = (u64)((u128)value * i % prime);
    return value;
}

static u64 factorialModulo(u64 number, u64 prime) {
    if (number >= prime) return 0;
    if (number <= directLimit) return directProduct(number, prime);
    u64 reduced = min(number, prime - 1 - number);
    u64 value;
    if (reduced <= directLimit) {
        value = directProduct(reduced, prime);
    } else {
        u64 blockSize = 1;
        while (blockSize * blockSize < reduced) blockSize <<= 1;
        vector<u64> samples(2);
        samples[0] = 1;
        samples[1] = (blockSize + 1) % prime;
        for (u64 degree = 1; degree < blockSize; degree <<= 1)
            samples = growSamples(samples, (int)degree, blockSize, prime);
        u64 blocks = reduced / blockSize;
        u64 remainder = reduced % blockSize;
        value = 1;
        for (u64 j = 0; j < blocks; j += 1) value = (u64)((u128)value * samples[j] % prime);
        for (u64 i = 1; i <= remainder; i += 1) value = (u64)((u128)value * ((blocks * blockSize + i) % prime) % prime);
    }
    if (number == reduced) return value;
    u64 inverse = powerMod(value, prime - 2, prime);
    if ((reduced & 1) == 0) return (prime - inverse) % prime;
    return inverse;
}

static const int inputBlockBytes = 1 << 16;
static string inputData;
static size_t scanPos = 0;

static void readInput() {
    char block[inputBlockBytes];
    size_t count = 0;
    while ((count = fread(block, 1, inputBlockBytes, stdin)) > 0) inputData.append(block, count);
}

static u64 nextUnsigned() {
    while (scanPos < inputData.size() && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) scanPos += 1;
    u64 value = 0;
    while (scanPos < inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
        value = value * 10 + (inputData[scanPos] - '0');
        scanPos += 1;
    }
    return value;
}

static void initializeConstants() {
    crtM1ModM2 = crtM1 % crtM2;
    crtM1ModM3 = crtM1 % crtM3;
    crtM1M2ModM3 = crtM1M2 % crtM3;
    crtInvM1ModM2 = powerMod(crtM1ModM2, crtM2 - 2, crtM2);
    crtInvM1M2ModM3 = powerMod(crtM1M2ModM3, crtM3 - 2, crtM3);
}

int main() {
    initializeConstants();
    readInput();
    u64 caseCount = nextUnsigned();
    string output;
    output.reserve((size_t)caseCount * 13);
    for (u64 caseIndex = 0; caseIndex < caseCount; caseIndex += 1) {
        u64 number = nextUnsigned();
        u64 prime = nextUnsigned();
        output += to_string(factorialModulo(number, prime));
        output += '\n';
    }
    fwrite(output.data(), 1, output.size(), stdout);
    return 0;
}
