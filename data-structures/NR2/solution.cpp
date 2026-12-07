#pragma GCC optimize("O3")
#pragma GCC optimize("unroll-loops")
#include <cstdio>
#include <cstddef>

namespace {

constexpr std::size_t inputChunkBytes = 1u << 20;
constexpr std::size_t outputChunkBytes = 1u << 17;

char inputChunk[inputChunkBytes];
std::size_t inputLength = 0;
std::size_t inputOffset = 0;

inline int nextInputByte() {
    if (inputOffset == inputLength) {
        inputLength = std::fread(inputChunk, 1, inputChunkBytes, stdin);
        inputOffset = 0;
        if (inputLength == 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(inputChunk[inputOffset++]);
}

inline bool readUnsignedValue(unsigned long long &target) {
    int symbol = nextInputByte();
    while (symbol != -1 && (symbol < '0' || symbol > '9')) {
        symbol = nextInputByte();
    }
    if (symbol == -1) {
        return false;
    }
    unsigned long long value = 0;
    while (symbol >= '0' && symbol <= '9') {
        value = value * 10u + static_cast<unsigned long long>(symbol - '0');
        symbol = nextInputByte();
    }
    target = value;
    return true;
}

char outputChunk[outputChunkBytes];
std::size_t outputLength = 0;

inline void flushOutput() {
    if (outputLength != 0) {
        std::fwrite(outputChunk, 1, outputLength, stdout);
        outputLength = 0;
    }
}

inline void appendOutputByte(char symbol) {
    if (outputLength == outputChunkBytes) {
        flushOutput();
    }
    outputChunk[outputLength++] = symbol;
}

void appendOutputNumber(unsigned long long value) {
    char decimalDigits[24];
    std::size_t digitCount = 0;
    do {
        decimalDigits[digitCount++] = static_cast<char>('0' + value % 10u);
        value /= 10u;
    } while (value != 0);
    while (digitCount != 0) {
        appendOutputByte(decimalDigits[--digitCount]);
    }
}

}

int main() {
    unsigned long long numberCount = 0;
    if (!readUnsignedValue(numberCount)) {
        std::fputc('\n', stdout);
        return 0;
    }
    unsigned long long unionBits = 0;
    unsigned long long intersectionBits = ~0ull;
    unsigned long long currentNumber = 0;
    unsigned long long readCount = 0;
    for (unsigned long long index = 0; index < numberCount; ++index) {
        if (!readUnsignedValue(currentNumber)) {
            break;
        }
        unionBits |= currentNumber;
        intersectionBits &= currentNumber;
        ++readCount;
    }
    if (readCount == 0) {
        unionBits = 0;
        intersectionBits = 0;
    }
    appendOutputNumber(unionBits ^ intersectionBits);
    appendOutputByte('\n');
    flushOutput();
    return 0;
}
