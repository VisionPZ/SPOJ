#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <unordered_map>
#include <vector>

static long long integerSquareRoot(long long value) {
    long long low = 0;
    long long high = 400000;
    long long root = 0;
    while (low <= high) {
        long long middle = (low + high) >> 1;
        if (middle * middle <= value) {
            root = middle;
            low = middle + 1;
        } else {
            high = middle - 1;
        }
    }
    return root;
}

const int inverseBound = 316300;
static double inverseTable[inverseBound + 1];

static void buildInverseTable() {
    for (int denominator = 1; denominator <= inverseBound; ++denominator) {
        inverseTable[denominator] = 1.0 / (double)denominator;
    }
}

static inline long long fastQuotient(long long numerator, long long denominator) {
    long long guess = (long long)((double)numerator * inverseTable[denominator]);
    long long product = guess * denominator;
    if (product > numerator) {
        --guess;
    } else if (product + denominator <= numerator) {
        ++guess;
    }
    return guess;
}

static long long integerCubeRoot(long long value) {
    long long low = 0;
    long long high = 100000;
    long long root = 0;
    while (low <= high) {
        long long middle = (low + high) >> 1;
        if (middle * middle * middle <= value) {
            root = middle;
            low = middle + 1;
        } else {
            high = middle - 1;
        }
    }
    return root;
}

static long long countOrderedTriples(long long limit) {
    long long smallestLimit = integerCubeRoot(limit);
    long long total = 0;
    for (long long smallest = 1; smallest <= smallestLimit; ++smallest) {
        long long reducedValue = limit / smallest;
        long long middleBound = integerSquareRoot(reducedValue);
        long long quotientSum = 0;
        for (long long middle = smallest + 1; middle <= middleBound; ++middle) {
            quotientSum += fastQuotient(reducedValue, middle) - middle;
        }
        total += 1;
        total += 3 * (fastQuotient(reducedValue, smallest) - smallest);
        total += 3 * (middleBound - smallest);
        total += 6 * quotientSum;
    }
    return total;
}

static char *readAllInput(size_t &length) {
    size_t capacity = 1u << 20;
    char *data = (char *)std::malloc(capacity);
    length = 0;
    while (true) {
        if (length + (1u << 16) > capacity) {
            capacity <<= 1;
            data = (char *)std::realloc(data, capacity);
        }
        size_t received = std::fread(data + length, 1, capacity - length, stdin);
        length += received;
        if (received == 0) {
            break;
        }
    }
    return data;
}

static long long nextInteger(const char *data, size_t length, size_t &position) {
    while (position < length && (data[position] < '0' || data[position] > '9')
           && data[position] != '-') {
        ++position;
    }
    bool negative = false;
    if (position < length && data[position] == '-') {
        negative = true;
        ++position;
    }
    long long value = 0;
    while (position < length && data[position] >= '0' && data[position] <= '9') {
        value = value * 10 + (data[position] - '0');
        ++position;
    }
    return negative ? -value : value;
}

static void appendNumber(std::vector<char> &buffer, long long value) {
    char digits[24];
    int count = 0;
    if (value == 0) {
        digits[count++] = '0';
    }
    while (value > 0) {
        digits[count++] = (char)('0' + value % 10);
        value /= 10;
    }
    while (count > 0) {
        buffer.push_back(digits[--count]);
    }
}

static void flushOutput(std::vector<char> &buffer) {
    if (!buffer.empty()) {
        std::fwrite(buffer.data(), 1, buffer.size(), stdout);
        buffer.clear();
    }
}

int main() {
    buildInverseTable();
    size_t length = 0;
    char *data = readAllInput(length);
    size_t position = 0;
    long long caseIndex = 0;
    std::vector<char> outputBuffer;
    outputBuffer.reserve(1u << 18);
    std::unordered_map<long long, long long> answerCache;
    answerCache.reserve(1u << 16);
    answerCache.max_load_factor(0.7f);
    while (position < length) {
        long long limit = nextInteger(data, length, position);
        if (limit < 1) {
            continue;
        }
        ++caseIndex;
        long long answer;
        auto found = answerCache.find(limit);
        if (found != answerCache.end()) {
            answer = found->second;
        } else {
            answer = countOrderedTriples(limit);
            answerCache.emplace(limit, answer);
        }
        const char *label = "Case ";
        while (*label) {
            outputBuffer.push_back(*label++);
        }
        appendNumber(outputBuffer, caseIndex);
        outputBuffer.push_back(':');
        outputBuffer.push_back(' ');
        appendNumber(outputBuffer, answer);
        outputBuffer.push_back('\n');
        if (outputBuffer.size() >= (1u << 17)) {
            flushOutput(outputBuffer);
        }
    }
    flushOutput(outputBuffer);
    std::free(data);
    return 0;
}
