#include <cstddef>
#include <cstdio>
#include <vector>

static const std::size_t kChunkBytes = 65536;
static const std::size_t kOutputFlushBytes = 65536;
static const unsigned long kDecimalBase = 1000000000UL;

static void readAllInput(std::vector<unsigned char>& inputBytes) {
    unsigned char chunk[kChunkBytes];
    for (;;) {
        const std::size_t bytesRead = std::fread(chunk, 1, kChunkBytes, stdin);
        if (bytesRead == 0) {
            break;
        }
        inputBytes.insert(inputBytes.end(), chunk, chunk + bytesRead);
    }
}

static void flushOutput(std::vector<char>& outputBuffer) {
    if (!outputBuffer.empty()) {
        std::fwrite(&outputBuffer[0], 1, outputBuffer.size(), stdout);
        outputBuffer.clear();
    }
}

static void appendNumber(std::vector<char>& outputBuffer, unsigned long value) {
    char digits[16];
    std::size_t digitCount = 0;
    if (value == 0UL) {
        outputBuffer.push_back('0');
        return;
    }
    while (value > 0UL) {
        digits[digitCount] = static_cast<char>('0' + (value % 10UL));
        value /= 10UL;
        ++digitCount;
    }
    while (digitCount > 0) {
        --digitCount;
        outputBuffer.push_back(digits[digitCount]);
    }
}

static void appendNineDigits(std::vector<char>& outputBuffer, unsigned long value) {
    char digits[9];
    for (int pos = 8; pos >= 0; --pos) {
        digits[pos] = static_cast<char>('0' + (value % 10UL));
        value /= 10UL;
    }
    outputBuffer.insert(outputBuffer.end(), digits, digits + 9);
}

static void appendWinLine(std::vector<char>& outputBuffer,
                          unsigned long highPart,
                          unsigned long lowPart) {
    outputBuffer.push_back('W');
    outputBuffer.push_back('I');
    outputBuffer.push_back('N');
    outputBuffer.push_back(' ');
    if (highPart > 0UL) {
        appendNumber(outputBuffer, highPart);
        appendNineDigits(outputBuffer, lowPart);
    } else {
        appendNumber(outputBuffer, lowPart);
    }
    outputBuffer.push_back('\n');
    if (outputBuffer.size() >= kOutputFlushBytes) {
        flushOutput(outputBuffer);
    }
}

static void skipWhitespace(const std::vector<unsigned char>& inputBytes,
                           std::size_t& scanPos) {
    const std::size_t totalBytes = inputBytes.size();
    while (scanPos < totalBytes && inputBytes[scanPos] <= ' ') {
        ++scanPos;
    }
}

static unsigned long readUnsigned(const std::vector<unsigned char>& inputBytes,
                                  std::size_t& scanPos) {
    skipWhitespace(inputBytes, scanPos);
    const std::size_t totalBytes = inputBytes.size();
    unsigned long value = 0UL;
    while (scanPos < totalBytes) {
        const unsigned char byte = inputBytes[scanPos];
        if (byte < '0' || byte > '9') {
            break;
        }
        value = value * 10UL + static_cast<unsigned long>(byte - '0');
        ++scanPos;
    }
    return value;
}

int main() {
    std::vector<unsigned char> inputBytes;
    inputBytes.reserve(kChunkBytes);
    readAllInput(inputBytes);

    std::vector<char> outputBuffer;
    outputBuffer.reserve(kOutputFlushBytes + 64);

    std::size_t scanPos = 0;
    const std::size_t totalBytes = inputBytes.size();
    const unsigned long testCaseCount = readUnsigned(inputBytes, scanPos);

    for (unsigned long caseIndex = 0UL; caseIndex < testCaseCount; ++caseIndex) {
        skipWhitespace(inputBytes, scanPos);
        unsigned long highPart = 0UL;
        unsigned long lowPart = 0UL;
        while (scanPos < totalBytes) {
            const unsigned char byte = inputBytes[scanPos];
            if (byte != '0' && byte != '1') {
                break;
            }
            const unsigned long invertedBit = (byte == '0') ? 1UL : 0UL;
            lowPart = lowPart * 2UL + invertedBit;
            unsigned long carry = 0UL;
            if (lowPart >= kDecimalBase) {
                lowPart -= kDecimalBase;
                carry = 1UL;
            }
            highPart = highPart * 2UL + carry;
            ++scanPos;
        }
        lowPart += 1UL;
        if (lowPart >= kDecimalBase) {
            lowPart -= kDecimalBase;
            highPart += 1UL;
        }
        appendWinLine(outputBuffer, highPart, lowPart);
    }

    flushOutput(outputBuffer);
    return 0;
}
