#include <cstdio>
#include <cstring>
#include <string>

static const int maxItems = 13;
static const int maxStateCount = 1 << maxItems;
static const int flushBlockBytes = 1 << 18;

static char inputBuffer[1 << 23];
static int inputLength = 0;
static int inputPos = 0;

static long long dpCurrent[maxStateCount];
static long long dpNext[maxStateCount];
static int bitCount[maxStateCount];

static std::string outputBuffer;

static void flushOutput() {
    if (!outputBuffer.empty()) {
        fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
        outputBuffer.clear();
    }
}

static void appendNumber(long long value) {
    char digits[24];
    int length = 0;
    if (value == 0) {
        outputBuffer.push_back('0');
    } else {
        while (value > 0) {
            digits[length] = char('0' + int(value % 10));
            ++length;
            value /= 10;
        }
        while (length > 0) {
            --length;
            outputBuffer.push_back(digits[length]);
        }
    }
    outputBuffer.push_back('\n');
    if (outputBuffer.size() >= flushBlockBytes) {
        flushOutput();
    }
}

static int nextInteger() {
    while (inputPos < inputLength &&
           (inputBuffer[inputPos] < '0' || inputBuffer[inputPos] > '9')) {
        ++inputPos;
    }
    int value = 0;
    while (inputPos < inputLength &&
           inputBuffer[inputPos] >= '0' && inputBuffer[inputPos] <= '9') {
        value = value * 10 + (inputBuffer[inputPos] - '0');
        ++inputPos;
    }
    return value;
}

static int nextMatrixBit() {
    while (inputPos < inputLength &&
           inputBuffer[inputPos] != '0' && inputBuffer[inputPos] != '1') {
        ++inputPos;
    }
    if (inputPos >= inputLength) {
        return 0;
    }
    int bit = inputBuffer[inputPos] - '0';
    ++inputPos;
    return bit;
}

int main() {
    inputLength = int(fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
    for (int mask = 1; mask < maxStateCount; ++mask) {
        bitCount[mask] = bitCount[mask >> 1] + (mask & 1);
    }
    int testCount = nextInteger();
    for (int test = 0; test < testCount; ++test) {
        int shopperCount = nextInteger();
        int itemCount = nextInteger();
        int wantedItems = nextInteger();
        int likedMask[maxItems];
        for (int shopper = 0; shopper < shopperCount; ++shopper) {
            int mask = 0;
            for (int item = 0; item < itemCount; ++item) {
                if (nextMatrixBit() == 1) {
                    mask |= 1 << item;
                }
            }
            likedMask[shopper] = mask;
        }
        long long answer = 0;
        if (wantedItems >= 0 && wantedItems <= shopperCount && wantedItems <= itemCount) {
            int stateCount = 1 << itemCount;
            for (int mask = 0; mask < stateCount; ++mask) {
                dpCurrent[mask] = 0;
            }
            dpCurrent[0] = 1;
            long long *current = dpCurrent;
            long long *following = dpNext;
            for (int shopper = 0; shopper < shopperCount; ++shopper) {
                memcpy(following, current, sizeof(long long) * size_t(stateCount));
                int liked = likedMask[shopper];
                for (int mask = 0; mask < stateCount; ++mask) {
                    long long ways = current[mask];
                    if (ways == 0 || bitCount[mask] >= wantedItems) {
                        continue;
                    }
                    int available = liked & ~mask;
                    while (available != 0) {
                        int bit = available & (-available);
                        following[mask | bit] += ways;
                        available -= bit;
                    }
                }
                long long *swap = current;
                current = following;
                following = swap;
            }
            for (int mask = 0; mask < stateCount; ++mask) {
                if (bitCount[mask] == wantedItems) {
                    answer += current[mask];
                }
            }
        }
        appendNumber(answer);
    }
    flushOutput();
    return 0;
}
