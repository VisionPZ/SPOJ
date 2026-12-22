#include <cstdio>

const int MAX_COORD = 100;
const int BOARD_PAD = 2;
const int BOARD_SIDE = MAX_COORD + 2 * BOARD_PAD + 1;
const int BOARD_CELLS = BOARD_SIDE * BOARD_SIDE;
const int IO_BUFFER_SIZE = 1 << 16;

const int KNIGHT_OFFSETS[8] = {
    -2 * BOARD_SIDE - 1,
    -2 * BOARD_SIDE + 1,
    -BOARD_SIDE - 2,
    -BOARD_SIDE + 2,
    BOARD_SIDE - 2,
    BOARD_SIDE + 2,
    2 * BOARD_SIDE - 1,
    2 * BOARD_SIDE + 1
};

static unsigned char inputBuffer[IO_BUFFER_SIZE];
static char outputBuffer[IO_BUFFER_SIZE];
static int inputPos = 0;
static int inputLen = 0;
static int outputLen = 0;
static int seenStamp[BOARD_CELLS];
static int neighborCount[BOARD_CELLS];

static int nextByte() {
    if (inputPos >= inputLen) {
        inputLen = static_cast<int>(fread(inputBuffer, 1, IO_BUFFER_SIZE, stdin));
        inputPos = 0;
        if (inputLen == 0) {
            return -1;
        }
    }
    return inputBuffer[inputPos++];
}

static bool readInt(int &value) {
    int currentByte = nextByte();
    while (currentByte != -1 && (currentByte < '0' || currentByte > '9')) {
        currentByte = nextByte();
    }
    if (currentByte == -1) {
        return false;
    }
    int parsedValue = 0;
    while (currentByte >= '0' && currentByte <= '9') {
        parsedValue = parsedValue * 10 + (currentByte - '0');
        currentByte = nextByte();
    }
    value = parsedValue;
    return true;
}

static void flushOutput() {
    if (outputLen > 0) {
        fwrite(outputBuffer, 1, outputLen, stdout);
        outputLen = 0;
    }
}

static void writeDigitLine(int value) {
    if (outputLen + 2 > IO_BUFFER_SIZE) {
        flushOutput();
    }
    outputBuffer[outputLen++] = static_cast<char>('0' + value);
    outputBuffer[outputLen++] = '\n';
}

int main() {
    int testCases = 0;
    if (!readInt(testCases)) {
        return 0;
    }
    for (int caseStamp = 1; caseStamp <= testCases; ++caseStamp) {
        int knightCount = 0;
        if (!readInt(knightCount)) {
            break;
        }
        int maxColors = 0;
        for (int i = 0; i < knightCount; ++i) {
            int row = 0;
            int col = 0;
            if (!readInt(row) || !readInt(col)) {
                break;
            }
            int cellIndex = (row + BOARD_PAD) * BOARD_SIDE + (col + BOARD_PAD);
            if (seenStamp[cellIndex] == caseStamp) {
                continue;
            }
            seenStamp[cellIndex] = caseStamp;
            int currentDegree = 0;
            for (int moveIndex = 0; moveIndex < 8; ++moveIndex) {
                int neighborIndex = cellIndex + KNIGHT_OFFSETS[moveIndex];
                if (seenStamp[neighborIndex] == caseStamp) {
                    ++currentDegree;
                    int updatedDegree = ++neighborCount[neighborIndex];
                    if (updatedDegree > maxColors) {
                        maxColors = updatedDegree;
                    }
                }
            }
            neighborCount[cellIndex] = currentDegree;
            if (currentDegree > maxColors) {
                maxColors = currentDegree;
            }
        }
        writeDigitLine(maxColors);
    }
    flushOutput();
    return 0;
}
