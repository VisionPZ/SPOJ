#include <cstdio>
#include <cstring>

static const int MAX_PEARLS = 14;
static const int MAX_STATE_CODE = 4782969;
static const int MAX_LAYER_SIZE = 260000;
static const int IO_BUFFER_BYTES = 1 << 16;

static unsigned char inputBuffer[IO_BUFFER_BYTES];
static size_t inputPos = 0;
static size_t inputEnd = 0;

static char outputBuffer[IO_BUFFER_BYTES];
static size_t outputPos = 0;

static unsigned int powerOfThree[MAX_PEARLS + 1];
static unsigned char visitMark[MAX_STATE_CODE];
static unsigned int fwdQueue[2][MAX_LAYER_SIZE];
static unsigned int bwdQueue[2][MAX_LAYER_SIZE];
static unsigned char currentStamp = 0;

static int nextByte() {
    if (inputPos == inputEnd) {
        inputEnd = fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
        inputPos = 0;
        if (inputEnd == 0) {
            return -1;
        }
    }
    return (int)inputBuffer[inputPos++];
}

static int nextInt() {
    int ch = nextByte();
    while (ch >= 0 && (ch < '0' || ch > '9')) {
        ch = nextByte();
    }
    int value = 0;
    while (ch >= '0' && ch <= '9') {
        value = value * 10 + (ch - '0');
        ch = nextByte();
    }
    return value;
}

static void flushOutput() {
    if (outputPos > 0) {
        size_t written = fwrite(outputBuffer, 1, outputPos, stdout);
        (void)written;
        outputPos = 0;
    }
}

static void writeIntLine(int value) {
    if (outputPos + 32 > sizeof(outputBuffer)) {
        flushOutput();
    }
    if (value < 0) {
        outputBuffer[outputPos++] = '-';
        value = -value;
    }
    char digits[16];
    int digitCount = 0;
    if (value == 0) {
        digits[digitCount++] = '0';
    } else {
        while (value > 0) {
            digits[digitCount++] = (char)('0' + (value % 10));
            value /= 10;
        }
    }
    while (digitCount > 0) {
        outputBuffer[outputPos++] = digits[--digitCount];
    }
    outputBuffer[outputPos++] = '\n';
}

static int computeGcd(int first, int second) {
    while (second != 0) {
        int remainder = first % second;
        first = second;
        second = remainder;
    }
    return first;
}

static int minCycleSwaps(int cycleLength, const int* startColors, const int* targetColors) {
    unsigned int startCode = 0;
    unsigned int targetCode = 0;
    for (int pos = 0; pos < cycleLength; ++pos) {
        startCode += (unsigned int)startColors[pos] * powerOfThree[pos];
        targetCode += (unsigned int)targetColors[pos] * powerOfThree[pos];
    }
    if (startCode == targetCode) {
        return 0;
    }
    if (cycleLength == 2) {
        return 1;
    }

    if (currentStamp >= 254) {
        memset(visitMark, 0, sizeof(visitMark));
        currentStamp = 0;
    }
    currentStamp = (unsigned char)(currentStamp + 2);
    unsigned char fwdStamp = currentStamp;
    unsigned char bwdStamp = (unsigned char)(currentStamp + 1);

    int stepDiff[MAX_PEARLS];
    int nextIndex[MAX_PEARLS];
    for (int pos = 0; pos < cycleLength; ++pos) {
        int nextPos = (pos + 1 == cycleLength) ? 0 : pos + 1;
        nextIndex[pos] = nextPos;
        stepDiff[pos] = (int)powerOfThree[pos] - (int)powerOfThree[nextPos];
    }

    int fwdLayer = 0;
    int bwdLayer = 0;
    int fwdSize = 1;
    int bwdSize = 1;
    int fwdDist = 0;
    int bwdDist = 0;
    fwdQueue[0][0] = startCode;
    bwdQueue[0][0] = targetCode;
    visitMark[startCode] = fwdStamp;
    visitMark[targetCode] = bwdStamp;

    int digits[MAX_PEARLS];
    while (fwdSize > 0 && bwdSize > 0) {
        bool expandFwd = (fwdSize <= bwdSize);
        unsigned int* curQueue = expandFwd ? fwdQueue[fwdLayer] : bwdQueue[bwdLayer];
        unsigned int* nxtQueue = expandFwd ? fwdQueue[1 - fwdLayer] : bwdQueue[1 - bwdLayer];
        int curSize = expandFwd ? fwdSize : bwdSize;
        unsigned char myStamp = expandFwd ? fwdStamp : bwdStamp;
        unsigned char otherStamp = expandFwd ? bwdStamp : fwdStamp;
        int nxtSize = 0;

        for (int item = 0; item < curSize; ++item) {
            unsigned int code = curQueue[item];
            unsigned int remain = code;
            for (int pos = 0; pos < cycleLength; ++pos) {
                digits[pos] = (int)(remain % 3);
                remain /= 3;
            }
            for (int pos = 0; pos < cycleLength; ++pos) {
                int diff = digits[nextIndex[pos]] - digits[pos];
                if (diff == 0) {
                    continue;
                }
                unsigned int nextCode = (unsigned int)((int)code + diff * stepDiff[pos]);
                unsigned char mark = visitMark[nextCode];
                if (mark == otherStamp) {
                    return fwdDist + bwdDist + 1;
                }
                if (mark != myStamp) {
                    visitMark[nextCode] = myStamp;
                    nxtQueue[nxtSize++] = nextCode;
                }
            }
        }

        if (expandFwd) {
            fwdLayer = 1 - fwdLayer;
            fwdSize = nxtSize;
            ++fwdDist;
        } else {
            bwdLayer = 1 - bwdLayer;
            bwdSize = nxtSize;
            ++bwdDist;
        }
    }
    return -1;
}

int main() {
    powerOfThree[0] = 1;
    for (int pos = 1; pos <= MAX_PEARLS; ++pos) {
        powerOfThree[pos] = powerOfThree[pos - 1] * 3;
    }

    int testCount = nextInt();
    for (int caseIndex = 0; caseIndex < testCount; ++caseIndex) {
        int pearlCount = nextInt();
        int swapDistance = nextInt();

        int pearlValues[MAX_PEARLS];
        int sortedValues[MAX_PEARLS];
        int weights[MAX_PEARLS];
        int orderIndices[MAX_PEARLS];

        for (int pos = 0; pos < pearlCount; ++pos) {
            int value = nextInt();
            pearlValues[pos] = value;
            sortedValues[pos] = value;
            orderIndices[pos] = pos;
        }

        (void)nextInt();
        int prevWeight = nextInt();
        weights[0] = -prevWeight;
        for (int pos = 2; pos < pearlCount; ++pos) {
            int curWeight = nextInt();
            weights[pos - 1] = prevWeight - curWeight;
            prevWeight = curWeight;
        }
        weights[pearlCount - 1] = prevWeight;

        for (int pos = 1; pos < pearlCount; ++pos) {
            int keyValue = sortedValues[pos];
            int scanPos = pos - 1;
            while (scanPos >= 0 && sortedValues[scanPos] > keyValue) {
                sortedValues[scanPos + 1] = sortedValues[scanPos];
                --scanPos;
            }
            sortedValues[scanPos + 1] = keyValue;
        }

        for (int pos = 1; pos < pearlCount; ++pos) {
            int keyIndex = orderIndices[pos];
            int keyWeight = weights[keyIndex];
            int scanPos = pos - 1;
            while (scanPos >= 0) {
                int otherIndex = orderIndices[scanPos];
                int otherWeight = weights[otherIndex];
                if (otherWeight > keyWeight || (otherWeight == keyWeight && otherIndex > keyIndex)) {
                    orderIndices[scanPos + 1] = otherIndex;
                    --scanPos;
                } else {
                    break;
                }
            }
            orderIndices[scanPos + 1] = keyIndex;
        }

        int targetValues[MAX_PEARLS];
        for (int pos = 0; pos < pearlCount; ++pos) {
            targetValues[orderIndices[pos]] = sortedValues[pos];
        }

        int distinctValues[3];
        int distinctCount = 0;
        for (int pos = 0; pos < pearlCount; ++pos) {
            if (distinctCount == 0 || sortedValues[pos] != distinctValues[distinctCount - 1]) {
                distinctValues[distinctCount++] = sortedValues[pos];
            }
        }

        int startColors[MAX_PEARLS];
        int targetColors[MAX_PEARLS];
        for (int pos = 0; pos < pearlCount; ++pos) {
            int startColor = 0;
            while (distinctValues[startColor] != pearlValues[pos]) {
                ++startColor;
            }
            startColors[pos] = startColor;

            int targetColor = 0;
            while (distinctValues[targetColor] != targetValues[pos]) {
                ++targetColor;
            }
            targetColors[pos] = targetColor;
        }

        int cycleCount = computeGcd(pearlCount, swapDistance);
        int cycleLength = pearlCount / cycleCount;
        int totalMoves = 0;
        bool possible = true;

        for (int cycleStart = 0; cycleStart < cycleCount; ++cycleStart) {
            int cycleStartColors[MAX_PEARLS];
            int cycleTargetColors[MAX_PEARLS];
            int countDiff[3];
            countDiff[0] = 0;
            countDiff[1] = 0;
            countDiff[2] = 0;

            int pearlIndex = cycleStart;
            for (int step = 0; step < cycleLength; ++step) {
                int startColor = startColors[pearlIndex];
                int targetColor = targetColors[pearlIndex];
                cycleStartColors[step] = startColor;
                cycleTargetColors[step] = targetColor;
                ++countDiff[startColor];
                --countDiff[targetColor];
                pearlIndex += swapDistance;
                if (pearlIndex >= pearlCount) {
                    pearlIndex -= pearlCount;
                }
            }

            if (countDiff[0] != 0 || countDiff[1] != 0 || countDiff[2] != 0) {
                possible = false;
                break;
            }
            totalMoves += minCycleSwaps(cycleLength, cycleStartColors, cycleTargetColors);
        }

        writeIntLine(possible ? totalMoves : -1);
    }

    flushOutput();
    return 0;
}
