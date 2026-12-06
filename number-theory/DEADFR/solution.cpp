#include <cstdio>
#include <string>

namespace {

const int maxDigits = 18;
const int outputBlockBytes = 1 << 16;

char outputBlock[outputBlockBytes];
int outputFilled = 0;

void flushOutput() {
    if (outputFilled > 0) {
        std::fwrite(outputBlock, 1, outputFilled, stdout);
        outputFilled = 0;
    }
}

void writeByte(char value) {
    if (outputFilled == outputBlockBytes) {
        flushOutput();
    }
    outputBlock[outputFilled++] = value;
}

void writeValue(unsigned long long value) {
    if (value == 0) {
        writeByte('0');
        return;
    }
    char digits[24];
    int digitCount = 0;
    while (value > 0) {
        digits[digitCount++] = static_cast<char>('0' + value % 10);
        value /= 10;
    }
    while (digitCount > 0) {
        writeByte(digits[--digitCount]);
    }
}

unsigned long long greatestCommonDivisor(unsigned long long leftValue, unsigned long long rightValue) {
    while (rightValue != 0) {
        unsigned long long remainder = leftValue % rightValue;
        leftValue = rightValue;
        rightValue = remainder;
    }
    return leftValue;
}

}

int main() {
    unsigned long long powerOfTen[maxDigits + 1];
    powerOfTen[0] = 1;
    for (int exponent = 1; exponent <= maxDigits; ++exponent) {
        powerOfTen[exponent] = powerOfTen[exponent - 1] * 10;
    }
    char lineBuffer[256];
    while (std::fgets(lineBuffer, sizeof(lineBuffer), stdin) != NULL) {
        std::string line(lineBuffer);
        while (!line.empty() && (line.back() == '\n' || line.back() == '\r' || line.back() == ' ')) {
            line.pop_back();
        }
        if (line == "0") {
            break;
        }
        size_t start = line.find("0.");
        if (start == std::string::npos) {
            continue;
        }
        int digitCount = 0;
        unsigned long long fullValue = 0;
        for (size_t index = start + 2; index < line.size(); ++index) {
            char character = line[index];
            if (character < '0' || character > '9') {
                break;
            }
            fullValue = fullValue * 10 + static_cast<unsigned long long>(character - '0');
            ++digitCount;
        }
        unsigned long long prefixValue = 0;
        unsigned long long bestNumerator = 0;
        unsigned long long bestDenominator = 0;
        for (int splitIndex = 0; splitIndex < digitCount; ++splitIndex) {
            if (splitIndex > 0) {
                prefixValue = prefixValue * 10 + static_cast<unsigned long long>(line[start + 1 + splitIndex] - '0');
            }
            unsigned long long numerator = fullValue - prefixValue;
            unsigned long long denominator = powerOfTen[digitCount] - powerOfTen[splitIndex];
            unsigned long long divisor = greatestCommonDivisor(numerator, denominator);
            numerator /= divisor;
            denominator /= divisor;
            if (bestDenominator == 0 || denominator < bestDenominator) {
                bestDenominator = denominator;
                bestNumerator = numerator;
            }
        }
        writeValue(bestNumerator);
        writeByte('/');
        writeValue(bestDenominator);
        writeByte('\n');
    }
    flushOutput();
    return 0;
}
