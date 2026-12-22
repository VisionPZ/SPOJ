#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <vector>

static const std::size_t readChunkBytes = 65536;
static const std::size_t flushBlockBytes = 131072;
static const int unreachableTime = 1 << 29;

static std::vector<char> inputBuffer;
static std::size_t scanPos = 0;
static char outputBuffer[flushBlockBytes];
static std::size_t outputLen = 0;

static void readAllInput() {
    std::size_t totalRead = 0;
    for (;;) {
        inputBuffer.resize(totalRead + readChunkBytes);
        const std::size_t got = std::fread(&inputBuffer[totalRead], 1, readChunkBytes, stdin);
        totalRead += got;
        if (got < readChunkBytes) {
            break;
        }
    }
    inputBuffer.resize(totalRead);
}

static bool readNextInt(int& value) {
    const std::size_t totalSize = inputBuffer.size();
    while (scanPos < totalSize && (inputBuffer[scanPos] < '0' || inputBuffer[scanPos] > '9')) {
        scanPos += 1;
    }
    if (scanPos >= totalSize) {
        return false;
    }
    int parsed = 0;
    while (scanPos < totalSize && inputBuffer[scanPos] >= '0' && inputBuffer[scanPos] <= '9') {
        parsed = parsed * 10 + (inputBuffer[scanPos] - '0');
        scanPos += 1;
    }
    value = parsed;
    return true;
}

static char readNextDirection() {
    const std::size_t totalSize = inputBuffer.size();
    while (scanPos < totalSize && static_cast<unsigned char>(inputBuffer[scanPos]) <= ' ') {
        scanPos += 1;
    }
    if (scanPos >= totalSize) {
        return '\0';
    }
    const char direction = inputBuffer[scanPos];
    scanPos += 1;
    return direction;
}

static void flushOutput() {
    if (outputLen > 0) {
        std::fwrite(outputBuffer, 1, outputLen, stdout);
        outputLen = 0;
    }
}

static void appendChar(char ch) {
    if (outputLen >= flushBlockBytes) {
        flushOutput();
    }
    outputBuffer[outputLen] = ch;
    outputLen += 1;
}

static void appendIntLine(int value) {
    if (outputLen + 16 > flushBlockBytes) {
        flushOutput();
    }
    if (value < 0) {
        outputBuffer[outputLen] = '-';
        outputLen += 1;
        value = -value;
    }
    if (value == 0) {
        outputBuffer[outputLen] = '0';
        outputLen += 1;
    } else {
        char digits[16];
        int digitCount = 0;
        while (value > 0) {
            digits[digitCount] = static_cast<char>('0' + (value % 10));
            value /= 10;
            digitCount += 1;
        }
        while (digitCount > 0) {
            digitCount -= 1;
            outputBuffer[outputLen] = digits[digitCount];
            outputLen += 1;
        }
    }
    appendChar('\n');
}

static int minValue(int first, int second) {
    return first < second ? first : second;
}

static int computeArrivalTime(
    int rowCount,
    int colCount,
    int startRow,
    int startCol,
    int endRow,
    int endCol,
    char direction
) {
    int prevRow = endRow;
    int prevCol = endCol;
    if (direction == 'U') {
        prevRow += 1;
    } else if (direction == 'D') {
        prevRow -= 1;
    } else if (direction == 'L') {
        prevCol += 1;
    } else if (direction == 'R') {
        prevCol -= 1;
    } else {
        return unreachableTime;
    }
    if (prevRow < 0 || prevRow >= rowCount || prevCol < 0 || prevCol >= colCount) {
        return unreachableTime;
    }
    return std::abs(prevRow - startRow) + std::abs(prevCol - startCol) + 1;
}

int main() {
    readAllInput();
    int testCount = 0;
    if (!readNextInt(testCount)) {
        return 0;
    }
    for (int testIndex = 0; testIndex < testCount; testIndex += 1) {
        int rowCount = 0;
        int colCount = 0;
        int startRow = 0;
        int startCol = 0;
        int endRow = 0;
        int endCol = 0;
        readNextInt(rowCount);
        readNextInt(colCount);
        readNextInt(startRow);
        readNextInt(startCol);
        readNextInt(endRow);
        readNextInt(endCol);
        const char firstTypeFirstDir = readNextDirection();
        const char firstTypeSecondDir = readNextDirection();
        const char secondTypeFirstDir = readNextDirection();
        const char secondTypeSecondDir = readNextDirection();
        if (startRow == endRow && startCol == endCol) {
            appendIntLine(0);
        } else {
            const int firstTypeTime = minValue(
                computeArrivalTime(rowCount, colCount, startRow, startCol, endRow, endCol, firstTypeFirstDir),
                computeArrivalTime(rowCount, colCount, startRow, startCol, endRow, endCol, firstTypeSecondDir)
            );
            const int secondTypeTime = minValue(
                computeArrivalTime(rowCount, colCount, startRow, startCol, endRow, endCol, secondTypeFirstDir),
                computeArrivalTime(rowCount, colCount, startRow, startCol, endRow, endCol, secondTypeSecondDir)
            );
            if (firstTypeTime >= unreachableTime || secondTypeTime >= unreachableTime) {
                appendIntLine(-1);
            } else {
                appendIntLine(firstTypeTime + secondTypeTime);
            }
        }
    }
    flushOutput();
    return 0;
}
