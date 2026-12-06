#include <cstdio>
#include <cstdint>

namespace {

const int inputBlockBytes = 1 << 16;
const int outputBlockBytes = 1 << 16;
const int bitCount = 32;

char inputBlock[inputBlockBytes];
int inputFilled = 0;
int inputCursor = 0;

int nextByte() {
    if (inputCursor == inputFilled) {
        inputFilled = static_cast<int>(std::fread(inputBlock, 1, inputBlockBytes, stdin));
        inputCursor = 0;
        if (inputFilled <= 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(inputBlock[inputCursor++]);
}

bool nextInteger(long long &value) {
    int current = nextByte();
    while (current != -1 && (current < '0' || current > '9') && current != '-') {
        current = nextByte();
    }
    if (current == -1) {
        return false;
    }
    int sign = 1;
    if (current == '-') {
        sign = -1;
        current = nextByte();
    }
    long long result = 0;
    while (current >= '0' && current <= '9') {
        result = result * 10 + (current - '0');
        current = nextByte();
    }
    value = sign * result;
    return true;
}

char outputBlock[outputBlockBytes];
int outputFilled = 0;

void flushOutput() {
    if (outputFilled > 0) {
        std::fwrite(outputBlock, 1, outputFilled, stdout);
        outputFilled = 0;
    }
}

void writeInteger(long long value) {
    if (outputFilled + 32 > outputBlockBytes) {
        flushOutput();
    }
    if (value < 0) {
        outputBlock[outputFilled++] = '-';
        value = -value;
    }
    char digits[24];
    int digitCount = 0;
    do {
        digits[digitCount++] = static_cast<char>('0' + value % 10);
        value /= 10;
    } while (value > 0);
    while (digitCount > 0) {
        outputBlock[outputFilled++] = digits[--digitCount];
    }
    outputBlock[outputFilled++] = '\n';
}

long long combinations[bitCount + 1][bitCount + 1];

void buildCombinations() {
    for (int total = 0; total <= bitCount; ++total) {
        combinations[total][0] = 1;
        combinations[total][total] = 1;
        for (int chosen = 1; chosen < total; ++chosen) {
            combinations[total][chosen] =
                combinations[total - 1][chosen - 1] + combinations[total - 1][chosen];
        }
    }
}

long long countUpTo(std::uint32_t value, int ones) {
    if (ones > bitCount) {
        return 0;
    }
    long long result = 0;
    int remaining = ones;
    for (int bit = bitCount - 1; bit >= 0; --bit) {
        if ((value >> bit) & 1u) {
            if (remaining <= bit) {
                result += combinations[bit][remaining];
            }
            --remaining;
            if (remaining < 0) {
                break;
            }
        }
    }
    if (remaining == 0) {
        ++result;
    }
    return result;
}

long long countInRange(std::uint32_t low, std::uint32_t high, int ones) {
    if (low > high) {
        return 0;
    }
    long long highCount = countUpTo(high, ones);
    long long lowCount = low == 0 ? 0 : countUpTo(low - 1, ones);
    return highCount - lowCount;
}

std::int32_t findKth(long long lowValue, long long highValue, long long rank) {
    if (lowValue < 0 && highValue == 0) {
        if (rank == 1) {
            return 0;
        }
        highValue = -1;
        --rank;
    }
    std::uint32_t low = static_cast<std::uint32_t>(lowValue);
    std::uint32_t high = static_cast<std::uint32_t>(highValue);
    long long remaining = rank;
    for (int ones = 0; ones <= bitCount; ++ones) {
        long long blockCount = countInRange(low, high, ones);
        if (remaining > blockCount) {
            remaining -= blockCount;
            continue;
        }
        long long beforeLow = low == 0 ? 0 : countUpTo(low - 1, ones);
        long long target = beforeLow + remaining;
        std::uint32_t left = low;
        std::uint32_t right = high;
        while (left < right) {
            std::uint32_t middle = left + (right - left) / 2;
            if (countUpTo(middle, ones) >= target) {
                right = middle;
            } else {
                left = middle + 1;
            }
        }
        return static_cast<std::int32_t>(left);
    }
    return 0;
}

}

int main() {
    buildCombinations();
    long long caseCount = 0;
    nextInteger(caseCount);
    for (long long caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
        long long lowValue = 0;
        long long highValue = 0;
        long long rank = 0;
        nextInteger(lowValue);
        nextInteger(highValue);
        nextInteger(rank);
        writeInteger(findKth(lowValue, highValue, rank));
    }
    flushOutput();
    return 0;
}
