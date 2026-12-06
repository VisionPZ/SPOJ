#include <cstdio>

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

void writeByte(char value) {
    if (outputFilled == outputBlockBytes) {
        flushOutput();
    }
    outputBlock[outputFilled++] = value;
}

void writeInteger(long long value) {
    if (value < 0) {
        writeByte('-');
        value = -value;
    }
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

void writeDecimal(long long value) {
    writeInteger(value);
    writeByte('.');
    writeByte('0');
}

}

int main() {
    long long centerX;
    long long centerY;
    long long sideLength;
    long long pointX;
    long long pointY;
    while (nextInteger(centerX) && nextInteger(centerY) && nextInteger(sideLength) &&
           nextInteger(pointX) && nextInteger(pointY)) {
        long long answerX = centerX - (pointY - centerY);
        long long answerY = centerY + (pointX - centerX);
        writeByte('Y');
        writeByte('E');
        writeByte('S');
        writeByte('\n');
        writeDecimal(answerX);
        writeByte(' ');
        writeDecimal(answerY);
        writeByte('\n');
    }
    flushOutput();
    return 0;
}
