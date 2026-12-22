#include <cstdio>

namespace {

const int inputBufferCapacity = 1 << 18;
const int outputBufferCapacity = 1 << 18;
const int maxGridDim = 20;
const int maxCells = maxGridDim * maxGridDim;
const int maxNeighbors = 9;

char inputBuffer[inputBufferCapacity];
int inputPos = 0;
int inputEnd = 0;

char outputBuffer[outputBufferCapacity];
int outputPos = 0;

int prevRows[maxCells];
int prevCols[maxCells];
int presentStamp[maxGridDim][maxGridDim];
int neighborCells[maxCells][maxNeighbors];
int neighborCount[maxCells];
int matchOwner[maxCells];
int matchStamp[maxCells];
int visitedStamp[maxCells];
int currentCaseStamp = 0;
int currentDfsStamp = 0;

int readByte() {
    if (inputPos >= inputEnd) {
        inputEnd = static_cast<int>(fread(inputBuffer, 1, inputBufferCapacity, stdin));
        inputPos = 0;
        if (inputEnd == 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(inputBuffer[inputPos++]);
}

bool readInt(int& value) {
    int ch = readByte();
    while (ch >= 0 && ch <= ' ') {
        ch = readByte();
    }
    if (ch < 0) {
        return false;
    }
    int result = 0;
    while (ch >= '0' && ch <= '9') {
        result = result * 10 + (ch - '0');
        ch = readByte();
    }
    value = result;
    return true;
}

bool readCell(bool& hasZombie) {
    int ch = readByte();
    while (ch >= 0 && ch <= ' ') {
        ch = readByte();
    }
    if (ch < 0) {
        return false;
    }
    hasZombie = (ch == '*');
    return true;
}

bool readSeparator() {
    int ch = readByte();
    while (ch >= 0 && ch <= ' ') {
        ch = readByte();
    }
    return ch == 'N';
}

void flushOutput() {
    if (outputPos > 0) {
        fwrite(outputBuffer, 1, static_cast<size_t>(outputPos), stdout);
        outputPos = 0;
    }
}

void appendOutput(const char* text, int length) {
    if (outputPos + length > outputBufferCapacity) {
        flushOutput();
    }
    for (int idx = 0; idx < length; ++idx) {
        outputBuffer[outputPos++] = text[idx];
    }
}

bool tryMatchZombie(int prevIndex) {
    const int adjCount = neighborCount[prevIndex];
    for (int adjIndex = 0; adjIndex < adjCount; ++adjIndex) {
        const int cell = neighborCells[prevIndex][adjIndex];
        if (visitedStamp[cell] == currentDfsStamp) {
            continue;
        }
        visitedStamp[cell] = currentDfsStamp;
        if (matchStamp[cell] != currentCaseStamp || tryMatchZombie(matchOwner[cell])) {
            matchStamp[cell] = currentCaseStamp;
            matchOwner[cell] = prevIndex;
            return true;
        }
    }
    return false;
}

}

int main() {
    const char validText[] = "VALID\n";
    const char invalidText[] = "NOT VALID\n";
    int rows = 0;
    int cols = 0;
    while (readInt(rows) && readInt(cols)) {
        if (rows == 0 && cols == 0) {
            break;
        }
        ++currentCaseStamp;
        int prevCount = 0;
        bool ok = true;
        for (int rowIndex = 0; rowIndex < rows && ok; ++rowIndex) {
            for (int colIndex = 0; colIndex < cols; ++colIndex) {
                bool hasZombie = false;
                if (!readCell(hasZombie)) {
                    ok = false;
                    break;
                }
                if (hasZombie) {
                    prevRows[prevCount] = rowIndex;
                    prevCols[prevCount] = colIndex;
                    ++prevCount;
                }
            }
        }
        if (!ok || !readSeparator()) {
            break;
        }
        int currCount = 0;
        for (int rowIndex = 0; rowIndex < rows && ok; ++rowIndex) {
            for (int colIndex = 0; colIndex < cols; ++colIndex) {
                bool hasZombie = false;
                if (!readCell(hasZombie)) {
                    ok = false;
                    break;
                }
                if (hasZombie) {
                    presentStamp[rowIndex][colIndex] = currentCaseStamp;
                    ++currCount;
                }
            }
        }
        if (!ok) {
            break;
        }
        bool valid = (currCount >= prevCount);
        if (valid) {
            for (int prevIndex = 0; prevIndex < prevCount; ++prevIndex) {
                const int baseRow = prevRows[prevIndex];
                const int baseCol = prevCols[prevIndex];
                const int rowLow = baseRow > 0 ? baseRow - 1 : 0;
                const int rowHigh = baseRow + 1 < rows ? baseRow + 1 : rows - 1;
                const int colLow = baseCol > 0 ? baseCol - 1 : 0;
                const int colHigh = baseCol + 1 < cols ? baseCol + 1 : cols - 1;
                int adjCount = 0;
                for (int nearRow = rowLow; nearRow <= rowHigh; ++nearRow) {
                    for (int nearCol = colLow; nearCol <= colHigh; ++nearCol) {
                        if (presentStamp[nearRow][nearCol] == currentCaseStamp) {
                            neighborCells[prevIndex][adjCount++] = nearRow * cols + nearCol;
                        }
                    }
                }
                neighborCount[prevIndex] = adjCount;
                if (adjCount == 0) {
                    valid = false;
                    break;
                }
            }
        }
        if (valid) {
            for (int prevIndex = 0; prevIndex < prevCount; ++prevIndex) {
                ++currentDfsStamp;
                if (!tryMatchZombie(prevIndex)) {
                    valid = false;
                    break;
                }
            }
        }
        if (valid) {
            appendOutput(validText, 6);
        } else {
            appendOutput(invalidText, 10);
        }
    }
    flushOutput();
    return 0;
}
