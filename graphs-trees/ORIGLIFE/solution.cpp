#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>

namespace {

const int maximumCells = 20;
const int maximumStates = 1 << maximumCells;
const int visitedWordCount = maximumStates / 32;
const int maximumRowValues = 32;
const int maximumRowTable = 1 << 15;

int32_t reverseHead[maximumStates];
int32_t reverseNext[maximumStates];
int32_t searchQueue[maximumStates];
uint32_t visitedWords[visitedWordCount];
uint8_t rowTransition[maximumRowTable];
uint8_t windowCount[maximumRowValues][maximumRowValues];

std::vector<char> inputText;
size_t inputPosition = 0;

void loadInput() {
    const size_t chunkBytes = 1 << 16;
    size_t usedBytes = 0;
    inputText.resize(chunkBytes);
    for (;;) {
        size_t gotBytes = std::fread(inputText.data() + usedBytes, 1, chunkBytes, stdin);
        usedBytes += gotBytes;
        if (gotBytes < chunkBytes) break;
        inputText.resize(usedBytes + chunkBytes);
    }
    inputText.resize(usedBytes);
}

bool readInteger(int &value) {
    const char *text = inputText.data();
    const size_t length = inputText.size();
    while (inputPosition < length) {
        char symbol = text[inputPosition];
        if ((symbol >= '0' && symbol <= '9') || symbol == '-') break;
        ++inputPosition;
    }
    if (inputPosition >= length) return false;
    int sign = 1;
    if (text[inputPosition] == '-') {
        sign = -1;
        ++inputPosition;
    }
    int result = 0;
    while (inputPosition < length) {
        char symbol = text[inputPosition];
        if (symbol < '0' || symbol > '9') break;
        result = result * 10 + (symbol - '0');
        ++inputPosition;
    }
    value = result * sign;
    return true;
}

char readCell() {
    const char *text = inputText.data();
    const size_t length = inputText.size();
    while (inputPosition < length) {
        char symbol = text[inputPosition++];
        if (symbol == '*' || symbol == '.') return symbol;
    }
    return '.';
}

void buildRowTransition(int columns, int surviveLow, int surviveHigh, int birthLimit) {
    const int rowValues = 1 << columns;
    for (int row = 0; row < rowValues; ++row) {
        for (int column = 0; column < columns; ++column) {
            int liveNeighbours = 0;
            for (int offset = -1; offset <= 1; ++offset) {
                int neighbourColumn = column + offset;
                if (neighbourColumn >= 0 && neighbourColumn < columns) {
                    liveNeighbours += (row >> neighbourColumn) & 1;
                }
            }
            windowCount[row][column] = (uint8_t)liveNeighbours;
        }
    }
    for (int previousRow = 0; previousRow < rowValues; ++previousRow) {
        for (int currentRow = 0; currentRow < rowValues; ++currentRow) {
            for (int nextRow = 0; nextRow < rowValues; ++nextRow) {
                int newRow = 0;
                for (int column = 0; column < columns; ++column) {
                    int alive = (currentRow >> column) & 1;
                    int neighbours = windowCount[previousRow][column] + windowCount[nextRow][column]
                                   + windowCount[currentRow][column] - alive;
                    int nextAlive = alive ? (neighbours >= surviveLow && neighbours <= surviveHigh)
                                          : (neighbours > birthLimit);
                    newRow |= nextAlive << column;
                }
                rowTransition[(previousRow * rowValues + currentRow) * rowValues + nextRow] = (uint8_t)newRow;
            }
        }
    }
}

void buildReverseGraph(int rows, int columns, uint32_t cellMask) {
    const uint32_t rowValues = 1u << columns;
    const uint32_t topRowCount = rows >= 4 ? rowValues : 1u;
    const uint32_t thirdRowCount = rows >= 3 ? rowValues : 1u;
    const uint32_t secondRowCount = rows >= 2 ? rowValues : 1u;
    const uint32_t middleStride = rowValues * rowValues;
    for (uint32_t row3 = 0; row3 < topRowCount; ++row3) {
        for (uint32_t row2 = 0; row2 < thirdRowCount; ++row2) {
            for (uint32_t row1 = 0; row1 < secondRowCount; ++row1) {
                uint32_t highPart =
                    ((uint32_t)rowTransition[((row1 * rowValues) + row2) * rowValues + row3] << (2 * columns))
                    | ((uint32_t)rowTransition[((row2 * rowValues) + row3) * rowValues] << (3 * columns));
                uint32_t baseState = (row1 << columns) | (row2 << (2 * columns)) | (row3 << (3 * columns));
                uint32_t lowIndex = row1;
                uint32_t middleIndex = row1 * rowValues + row2;
                for (uint32_t row0 = 0; row0 < rowValues; ++row0) {
                    uint32_t successor = (highPart
                        | ((uint32_t)rowTransition[middleIndex] << columns)
                        | (uint32_t)rowTransition[lowIndex]) & cellMask;
                    uint32_t state = baseState | row0;
                    reverseNext[state] = reverseHead[successor];
                    reverseHead[successor] = (int32_t)state;
                    lowIndex += rowValues;
                    middleIndex += middleStride;
                }
            }
        }
    }
}

int searchBackwards(uint32_t targetState) {
    if (reverseHead[targetState] < 0) return 0;
    const int wordCount = maximumStates / 32;
    for (int wordIndex = 0; wordIndex < wordCount; ++wordIndex) visitedWords[wordIndex] = 0;
    visitedWords[targetState >> 5] |= 1u << (targetState & 31);
    searchQueue[0] = (int32_t)targetState;
    int32_t front = 0;
    int32_t back = 1;
    int distance = 0;
    while (front < back) {
        const int32_t levelEnd = back;
        while (front < levelEnd) {
            const int32_t state = searchQueue[front++];
            for (int32_t predecessor = reverseHead[state]; predecessor >= 0;
                 predecessor = reverseNext[predecessor]) {
                uint32_t wordIndex = (uint32_t)predecessor >> 5;
                uint32_t bitMask = 1u << ((uint32_t)predecessor & 31);
                if (visitedWords[wordIndex] & bitMask) continue;
                visitedWords[wordIndex] |= bitMask;
                if (reverseHead[predecessor] < 0) return distance + 1;
                searchQueue[back++] = predecessor;
            }
        }
        ++distance;
    }
    return -1;
}

void appendInteger(std::vector<char> &text, int value) {
    if (value < 0) {
        text.push_back('-');
        value = -value;
    }
    char digits[16];
    int digitCount = 0;
    do {
        digits[digitCount++] = (char)('0' + value % 10);
        value /= 10;
    } while (value != 0);
    while (digitCount > 0) text.push_back(digits[--digitCount]);
    text.push_back('\n');
}

}

int main() {
    loadInput();
    int testCount = 0;
    if (!readInteger(testCount)) return 0;
    std::vector<char> outputText;
    outputText.reserve((size_t)testCount * 8 + 16);
    for (int testIndex = 0; testIndex < testCount; ++testIndex) {
        int rows = 0;
        int columns = 0;
        int surviveLow = 0;
        int surviveHigh = 0;
        int birthLimit = 0;
        if (!readInteger(rows)) break;
        readInteger(columns);
        readInteger(surviveLow);
        readInteger(surviveHigh);
        readInteger(birthLimit);
        uint32_t targetState = 0;
        uint32_t cellBit = 1;
        for (int row = 0; row < rows; ++row) {
            for (int column = 0; column < columns; ++column) {
                if (readCell() == '*') targetState |= cellBit;
                cellBit <<= 1;
            }
        }
        const int cellCount = rows * columns;
        const uint32_t stateCount = 1u << cellCount;
        const uint32_t cellMask = stateCount - 1u;
        std::memset(reverseHead, 0xFF, sizeof(int32_t) * (size_t)stateCount);
        buildRowTransition(columns, surviveLow, surviveHigh, birthLimit);
        buildReverseGraph(rows, columns, cellMask);
        appendInteger(outputText, searchBackwards(targetState));
    }
    if (!outputText.empty()) {
        std::fwrite(outputText.data(), 1, outputText.size(), stdout);
    }
    return 0;
}
