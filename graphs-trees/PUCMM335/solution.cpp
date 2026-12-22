#include <cstdio>
#include <vector>

namespace {

const int boardSide = 8;
const int boardArea = boardSide * boardSide;
const int inputChunkBytes = 65536;
const int inputInitialBytes = 256;
const int outputCapacityBytes = 32;
const int rowOffsets[4] = {-1, 1, 0, 0};
const int colOffsets[4] = {0, 0, -1, 1};

struct InputReader {
    std::vector<char> inputBuffer;
    std::size_t scanPos;

    InputReader() : scanPos(0) {
        inputBuffer.resize(inputInitialBytes);
        std::size_t totalBytes = 0;
        for (;;) {
            if (totalBytes + inputChunkBytes > inputBuffer.size()) {
                std::size_t nextSize = inputBuffer.size() * 2;
                if (nextSize < totalBytes + inputChunkBytes) {
                    nextSize = totalBytes + inputChunkBytes;
                }
                inputBuffer.resize(nextSize);
            }
            std::size_t readBytes = std::fread(
                &inputBuffer[totalBytes],
                1,
                inputChunkBytes,
                stdin
            );
            totalBytes += readBytes;
            if (readBytes < static_cast<std::size_t>(inputChunkBytes)) {
                break;
            }
        }
        inputBuffer.resize(totalBytes);
    }

    char nextBoardSymbol() {
        while (scanPos < inputBuffer.size()) {
            unsigned char byteValue = static_cast<unsigned char>(inputBuffer[scanPos]);
            ++scanPos;
            if (byteValue > ' ') {
                return static_cast<char>(byteValue);
            }
        }
        return '\0';
    }

    bool readNextInt(int &value) {
        while (scanPos < inputBuffer.size()) {
            unsigned char byteValue = static_cast<unsigned char>(inputBuffer[scanPos]);
            if (byteValue >= '0' && byteValue <= '9') {
                break;
            }
            ++scanPos;
        }
        if (scanPos >= inputBuffer.size()) {
            return false;
        }
        int parsed = 0;
        while (scanPos < inputBuffer.size()) {
            unsigned char byteValue = static_cast<unsigned char>(inputBuffer[scanPos]);
            if (byteValue < '0' || byteValue > '9') {
                break;
            }
            parsed = parsed * 10 + static_cast<int>(byteValue - '0');
            ++scanPos;
        }
        value = parsed;
        return true;
    }
};

void computeAllDistances(
    const unsigned char blockedCells[boardArea],
    int originCell,
    int distances[boardArea]
) {
    for (int cellIndex = 0; cellIndex < boardArea; ++cellIndex) {
        distances[cellIndex] = -1;
    }
    if (originCell < 0 || originCell >= boardArea || blockedCells[originCell] != 0) {
        return;
    }
    int bfsQueue[boardArea];
    int queueHead = 0;
    int queueTail = 0;
    distances[originCell] = 0;
    bfsQueue[queueTail] = originCell;
    ++queueTail;
    while (queueHead < queueTail) {
        int currentCell = bfsQueue[queueHead];
        ++queueHead;
        int currentRow = currentCell / boardSide;
        int currentCol = currentCell - currentRow * boardSide;
        int nextDistance = distances[currentCell] + 1;
        for (int dirIndex = 0; dirIndex < 4; ++dirIndex) {
            int nextRow = currentRow + rowOffsets[dirIndex];
            int nextCol = currentCol + colOffsets[dirIndex];
            if (nextRow < 0 || nextRow >= boardSide || nextCol < 0 || nextCol >= boardSide) {
                continue;
            }
            int nextCell = nextRow * boardSide + nextCol;
            if (blockedCells[nextCell] != 0 || distances[nextCell] >= 0) {
                continue;
            }
            distances[nextCell] = nextDistance;
            bfsQueue[queueTail] = nextCell;
            ++queueTail;
        }
    }
}

int shortestPathDistance(
    const unsigned char blockedCells[boardArea],
    int startCell,
    int goalCell
) {
    if (startCell < 0 || goalCell < 0) {
        return -1;
    }
    if (startCell == goalCell) {
        return 0;
    }
    int distances[boardArea];
    for (int cellIndex = 0; cellIndex < boardArea; ++cellIndex) {
        distances[cellIndex] = -1;
    }
    int bfsQueue[boardArea];
    int queueHead = 0;
    int queueTail = 0;
    distances[startCell] = 0;
    bfsQueue[queueTail] = startCell;
    ++queueTail;
    while (queueHead < queueTail) {
        int currentCell = bfsQueue[queueHead];
        ++queueHead;
        int currentRow = currentCell / boardSide;
        int currentCol = currentCell - currentRow * boardSide;
        int nextDistance = distances[currentCell] + 1;
        for (int dirIndex = 0; dirIndex < 4; ++dirIndex) {
            int nextRow = currentRow + rowOffsets[dirIndex];
            int nextCol = currentCol + colOffsets[dirIndex];
            if (nextRow < 0 || nextRow >= boardSide || nextCol < 0 || nextCol >= boardSide) {
                continue;
            }
            int nextCell = nextRow * boardSide + nextCol;
            if (blockedCells[nextCell] != 0 || distances[nextCell] >= 0) {
                continue;
            }
            if (nextCell == goalCell) {
                return nextDistance;
            }
            distances[nextCell] = nextDistance;
            bfsQueue[queueTail] = nextCell;
            ++queueTail;
        }
    }
    return -1;
}

void writeAnswer(int answerValue) {
    char outputBuffer[outputCapacityBytes];
    int outputLen = 0;
    if (answerValue < 0) {
        outputBuffer[outputLen] = '-';
        ++outputLen;
        answerValue = -answerValue;
    }
    char digits[outputCapacityBytes];
    int digitCount = 0;
    do {
        digits[digitCount] = static_cast<char>('0' + (answerValue % 10));
        ++digitCount;
        answerValue /= 10;
    } while (answerValue > 0);
    while (digitCount > 0) {
        --digitCount;
        outputBuffer[outputLen] = digits[digitCount];
        ++outputLen;
    }
    outputBuffer[outputLen] = '\n';
    ++outputLen;
    std::fwrite(outputBuffer, 1, static_cast<std::size_t>(outputLen), stdout);
}

}

int main() {
    InputReader reader;
    unsigned char blockedCells[boardArea];
    int startCell = -1;
    int goalCell = -1;
    for (int cellIndex = 0; cellIndex < boardArea; ++cellIndex) {
        char symbol = reader.nextBoardSymbol();
        if (symbol == '\0') {
            return 0;
        }
        if (symbol == '#') {
            blockedCells[cellIndex] = 1;
        } else {
            blockedCells[cellIndex] = 0;
            if (symbol == '$') {
                startCell = cellIndex;
            } else if (symbol == '?') {
                goalCell = cellIndex;
            }
        }
    }

    int distFromStart[boardArea];
    int distFromGoal[boardArea];
    computeAllDistances(blockedCells, startCell, distFromStart);
    computeAllDistances(blockedCells, goalCell, distFromGoal);

    int baseDistance = (goalCell >= 0) ? distFromStart[goalCell] : -1;
    int bestDistance = baseDistance;

    int candidateCount = 0;
    if (!reader.readNextInt(candidateCount)) {
        candidateCount = 0;
    }

    unsigned char testedCells[boardArea];
    for (int cellIndex = 0; cellIndex < boardArea; ++cellIndex) {
        testedCells[cellIndex] = 0;
    }

    for (int candIndex = 0; candIndex < candidateCount; ++candIndex) {
        int candRow = 0;
        int candCol = 0;
        if (!reader.readNextInt(candRow) || !reader.readNextInt(candCol)) {
            break;
        }
        if (candRow < 0 || candRow >= boardSide || candCol < 0 || candCol >= boardSide) {
            continue;
        }
        int candCell = candRow * boardSide + candCol;
        if (blockedCells[candCell] != 0 || candCell == startCell || candCell == goalCell) {
            continue;
        }
        if (testedCells[candCell] != 0) {
            continue;
        }
        testedCells[candCell] = 1;
        if (distFromStart[candCell] < 0 || distFromGoal[candCell] < 0) {
            continue;
        }
        if (distFromStart[candCell] + distFromGoal[candCell] != baseDistance) {
            continue;
        }
        blockedCells[candCell] = 1;
        int candDistance = shortestPathDistance(blockedCells, startCell, goalCell);
        blockedCells[candCell] = 0;
        if (candDistance > bestDistance) {
            bestDistance = candDistance;
        }
    }

    writeAnswer(bestDistance);
    return 0;
}
