#include <cstdio>
#include <set>

namespace {

const int inputBlockBytes = 1 << 16;
const int outputBlockBytes = 1 << 16;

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

}

int main() {
    long long caseCount = 0;
    if (!nextInteger(caseCount)) {
        return 0;
    }
    for (long long caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
        long long length;
        long long minimumValue;
        long long modulus;
        nextInteger(length);
        nextInteger(minimumValue);
        nextInteger(modulus);
        std::set<long long> previousSums;
        previousSums.insert(0);
        long long prefixSum = 0;
        long long bestAnswer = modulus;
        for (long long elementIndex = 0; elementIndex < length; ++elementIndex) {
            long long elementValue;
            nextInteger(elementValue);
            prefixSum = (prefixSum + elementValue) % modulus;
            long long threshold = (prefixSum - (minimumValue % modulus) + modulus) % modulus;
            std::set<long long>::iterator position = previousSums.upper_bound(threshold);
            if (position == previousSums.begin()) {
                position = previousSums.end();
            }
            --position;
            long long difference = (prefixSum - *position + modulus) % modulus;
            if (difference >= minimumValue && difference < bestAnswer) {
                bestAnswer = difference;
            }
            previousSums.insert(prefixSum);
        }
        writeInteger(bestAnswer);
    }
    flushOutput();
    return 0;
}
