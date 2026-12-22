#include <bits/stdc++.h>
using namespace std;
using i128 = __int128_t;

struct DigitCounter {
    int digitCount, halfCount;
    long long ways[13][128];
    long long digitWeight[13][128];
    long long pow10[16];
    i128 completionCount[13][128];
    i128 completionFirst[13][128];
    i128 completionSecond[13][128];

    explicit DigitCounter(int digits) : digitCount(digits), halfCount(digits / 2) {
        memset(ways, 0, sizeof(ways));
        memset(digitWeight, 0, sizeof(digitWeight));
        memset(completionCount, 0, sizeof(completionCount));
        memset(completionFirst, 0, sizeof(completionFirst));
        memset(completionSecond, 0, sizeof(completionSecond));
        ways[0][0] = 1;
        for (int length = 1; length <= halfCount; ++length)
            for (int sum = 0; sum <= 9 * length; ++sum)
                for (int digit = 0; digit <= 9 && digit <= sum; ++digit)
                    ways[length][sum] += ways[length - 1][sum - digit];
        for (int length = 1; length <= halfCount; ++length)
            for (int sum = 0; sum <= 9 * length; ++sum)
                for (int digit = 1; digit <= 9 && digit <= sum; ++digit)
                    digitWeight[length][sum] += (long long)digit * ways[length - 1][sum - digit];
        pow10[0] = 1;
        for (int exponent = 1; exponent <= 14; ++exponent) pow10[exponent] = pow10[exponent - 1] * 10;
        for (int remain = 0; remain <= halfCount; ++remain) {
            long long firstGeometric = (pow10[halfCount + remain] - pow10[halfCount]) / 9;
            long long secondGeometric = (pow10[halfCount] - 1) / 9;
            for (int base = 0; base <= 9 * halfCount; ++base) {
                i128 countTotal = 0, firstTotal = 0, secondTotal = 0;
                for (int value = 0; value <= 9 * remain; ++value) {
                    if (ways[remain][value] == 0) continue;
                    int needed = base + value;
                    if (needed > 9 * halfCount) continue;
                    countTotal += (i128)ways[remain][value] * ways[halfCount][needed];
                    firstTotal += (i128)digitWeight[remain][value] * firstGeometric * ways[halfCount][needed];
                    secondTotal += (i128)ways[remain][value] * digitWeight[halfCount][needed] * secondGeometric;
                }
                completionCount[remain][base] = countTotal;
                completionFirst[remain][base] = firstTotal;
                completionSecond[remain][base] = secondTotal;
            }
        }
    }

    pair<long long, i128> prefixStats(long long upper) {
        if (upper < 0) return {0, 0};
        int digits[16];
        long long value = upper;
        for (int position = digitCount - 1; position >= 0; --position) {
            digits[position] = (int)(value % 10);
            value /= 10;
        }
        long long count = 0;
        i128 sumValue = 0;
        int firstSum = 0, secondSum = 0;
        long long prefixValue = 0;
        for (int position = 0; position < digitCount; ++position) {
            int current = digits[position];
            int remain = digitCount - 1 - position;
            for (int chosen = 0; chosen < current; ++chosen) {
                if (position < halfCount) {
                    int leftRemain = halfCount - 1 - position;
                    int base = firstSum + chosen;
                    if (base > 9 * halfCount) continue;
                    i128 blockCount = completionCount[leftRemain][base];
                    if (blockCount == 0) continue;
                    i128 suffix = completionFirst[leftRemain][base] + completionSecond[leftRemain][base];
                    sumValue += ((i128)prefixValue * 10 + chosen) * pow10[remain] * blockCount + suffix;
                    count += (long long)blockCount;
                } else {
                    int rightRemain = digitCount - 1 - position;
                    int needed = firstSum - (secondSum + chosen);
                    if (needed < 0 || needed > 9 * rightRemain) continue;
                    i128 blockCount = ways[rightRemain][needed];
                    if (blockCount == 0) continue;
                    long long geometric = (pow10[rightRemain] - 1) / 9;
                    i128 suffix = (i128)digitWeight[rightRemain][needed] * geometric;
                    sumValue += ((i128)prefixValue * 10 + chosen) * pow10[rightRemain] * blockCount + suffix;
                    count += (long long)blockCount;
                }
            }
            if (position < halfCount) firstSum += current;
            else secondSum += current;
            prefixValue = prefixValue * 10 + current;
        }
        if (firstSum == secondSum) {
            count += 1;
            sumValue += upper;
        }
        return {count, sumValue};
    }
};

int main() {
    string inputData;
    {
        char buffer[1 << 16];
        size_t got;
        while ((got = fread(buffer, 1, sizeof(buffer), stdin)) > 0) inputData.append(buffer, got);
    }
    size_t scanPos = 0;
    auto nextToken = [&]() -> string {
        while (scanPos < inputData.size() && isspace((unsigned char)inputData[scanPos])) ++scanPos;
        size_t start = scanPos;
        while (scanPos < inputData.size() && !isspace((unsigned char)inputData[scanPos])) ++scanPos;
        return inputData.substr(start, scanPos - start);
    };
    string countToken = nextToken();
    if (countToken.empty()) return 0;
    int testCount = stoi(countToken);
    vector<unique_ptr<DigitCounter>> counters(14);
    string outputData;
    outputData.reserve(1 << 16);
    auto flushOutput = [&]() {
        fwrite(outputData.data(), 1, outputData.size(), stdout);
        outputData.clear();
    };
    for (int test = 0; test < testCount; ++test) {
        string lowToken = nextToken();
        string highToken = nextToken();
        string packToken = nextToken();
        if (lowToken.empty()) break;
        int digits = (int)lowToken.size();
        long long low = stoll(lowToken);
        long long high = stoll(highToken);
        long long pack = stoll(packToken);
        if (!counters[digits]) counters[digits].reset(new DigitCounter(digits));
        DigitCounter &counter = *counters[digits];
        auto doublePrefix = [&](long long bound) -> i128 {
            if (bound < 0) return 0;
            pair<long long, i128> stats = counter.prefixStats(bound);
            return (i128)(bound + 1) * stats.first - stats.second;
        };
        i128 numerator = (doublePrefix(high + pack - 1) - doublePrefix(low + pack - 2))
                       - (doublePrefix(high - 1) - doublePrefix(low - 2));
        long long denominator = high - low + 1;
        long long numeratorValue = (long long)numerator;
        long long divisor = std::gcd(numeratorValue, denominator);
        long long reducedNumerator = numeratorValue / divisor;
        long long reducedDenominator = denominator / divisor;
        outputData += to_string(reducedNumerator);
        if (reducedDenominator != 1) {
            outputData += '/';
            outputData += to_string(reducedDenominator);
        }
        outputData += '\n';
        if (outputData.size() >= (1 << 16)) flushOutput();
    }
    flushOutput();
    return 0;
}
