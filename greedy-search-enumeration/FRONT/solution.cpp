#pragma GCC optimize("O3")
#include <algorithm>
#include <climits>
#include <cstdio>
#include <cstdlib>

struct Soldier {
    int coordX;
    int coordY;
};

static char *inputData = nullptr;
static size_t inputLength = 0;
static size_t inputCursor = 0;

static void loadInput() {
    size_t capacity = 1u << 21;
    inputData = static_cast<char *>(std::malloc(capacity));
    if (inputData == nullptr) {
        std::exit(1);
    }
    for (;;) {
        if (inputLength == capacity) {
            capacity *= 2;
            char *grown = static_cast<char *>(std::realloc(inputData, capacity));
            if (grown == nullptr) {
                std::exit(1);
            }
            inputData = grown;
        }
        size_t got = std::fread(inputData + inputLength, 1, capacity - inputLength, stdin);
        if (got == 0) {
            break;
        }
        inputLength += got;
    }
}

static int nextInteger() {
    while (inputCursor < inputLength &&
           (inputData[inputCursor] < '0' || inputData[inputCursor] > '9') &&
           inputData[inputCursor] != '-') {
        ++inputCursor;
    }
    bool negative = false;
    if (inputCursor < inputLength && inputData[inputCursor] == '-') {
        negative = true;
        ++inputCursor;
    }
    long long value = 0;
    while (inputCursor < inputLength &&
           inputData[inputCursor] >= '0' && inputData[inputCursor] <= '9') {
        value = value * 10 + (inputData[inputCursor] - '0');
        ++inputCursor;
    }
    return negative ? static_cast<int>(-value) : static_cast<int>(value);
}

static char outputData[1u << 17];
static size_t outputLength = 0;

static void flushOutput() {
    if (outputLength > 0) {
        std::fwrite(outputData, 1, outputLength, stdout);
        outputLength = 0;
    }
}

static void writeInteger(long long value) {
    if (outputLength + 32 > sizeof(outputData)) {
        flushOutput();
    }
    char digits[24];
    int digitCount = 0;
    bool negative = value < 0;
    unsigned long long magnitude = negative
        ? static_cast<unsigned long long>(-value)
        : static_cast<unsigned long long>(value);
    if (magnitude == 0) {
        digits[digitCount++] = '0';
    }
    while (magnitude > 0) {
        digits[digitCount++] = static_cast<char>('0' + magnitude % 10);
        magnitude /= 10;
    }
    if (negative) {
        digits[digitCount++] = '-';
    }
    while (digitCount > 0) {
        outputData[outputLength++] = digits[--digitCount];
    }
    outputData[outputLength++] = '\n';
}

int main() {
    loadInput();
    int soldierCount = nextInteger();
    if (soldierCount <= 0) {
        writeInteger(0);
        flushOutput();
        return 0;
    }
    Soldier *soldiers = static_cast<Soldier *>(
        std::malloc(sizeof(Soldier) * static_cast<size_t>(soldierCount)));
    if (soldiers == nullptr) {
        std::exit(1);
    }
    bool orderedByX = true;
    for (int index = 0; index < soldierCount; ++index) {
        soldiers[index].coordX = nextInteger();
        soldiers[index].coordY = nextInteger();
        if (index > 0 && soldiers[index].coordX < soldiers[index - 1].coordX) {
            orderedByX = false;
        }
    }
    if (!orderedByX) {
        std::sort(soldiers, soldiers + soldierCount,
                  [](const Soldier &left, const Soldier &right) {
                      return left.coordX < right.coordX;
                  });
    }
    long long frontlineCount = 0;
    int bestRightHeight = INT_MIN;
    int scanIndex = soldierCount - 1;
    while (scanIndex >= 0) {
        int groupX = soldiers[scanIndex].coordX;
        int groupHeight = INT_MIN;
        while (scanIndex >= 0 && soldiers[scanIndex].coordX == groupX) {
            if (soldiers[scanIndex].coordY > groupHeight) {
                groupHeight = soldiers[scanIndex].coordY;
            }
            --scanIndex;
        }
        if (groupHeight > bestRightHeight) {
            ++frontlineCount;
            bestRightHeight = groupHeight;
        }
    }
    writeInteger(frontlineCount);
    flushOutput();
    std::free(soldiers);
    return 0;
}
