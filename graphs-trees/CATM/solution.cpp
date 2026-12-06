#include <cstdio>
#include <cstring>
#include <queue>

namespace {

const int maxSide = 105;
const int inputBlockBytes = 1 << 16;
const int outputBlockBytes = 1 << 16;
const int infinity = 1 << 29;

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

long long nextInteger() {
    int current = nextByte();
    while (current != -1 && (current < '0' || current > '9') && current != '-') {
        current = nextByte();
    }
    if (current == -1) {
        return 0;
    }
    int sign = 1;
    if (current == '-') {
        sign = -1;
        current = nextByte();
    }
    long long value = 0;
    while (current >= '0' && current <= '9') {
        value = value * 10 + (current - '0');
        current = nextByte();
    }
    return sign * value;
}

char outputBlock[outputBlockBytes];
int outputFilled = 0;

void flushOutput() {
    if (outputFilled > 0) {
        std::fwrite(outputBlock, 1, outputFilled, stdout);
        outputFilled = 0;
    }
}

void writeText(const char *text) {
    while (*text != '\0') {
        if (outputFilled == outputBlockBytes) {
            flushOutput();
        }
        outputBlock[outputFilled++] = *text++;
    }
}

int rows;
int columns;
int mouseRow;
int mouseColumn;
int firstCatRow;
int firstCatColumn;
int secondCatRow;
int secondCatColumn;

int mouseDistance[maxSide][maxSide];
int firstCatDistance[maxSide][maxSide];
int secondCatDistance[maxSide][maxSide];

const int rowStep[4] = {-1, 1, 0, 0};
const int columnStep[4] = {0, 0, -1, 1};

void computeDistances(int startRow, int startColumn, int distance[maxSide][maxSide]) {
    for (int row = 0; row < rows; ++row) {
        for (int column = 0; column < columns; ++column) {
            distance[row][column] = infinity;
        }
    }
    std::queue<int> pending;
    distance[startRow][startColumn] = 0;
    pending.push(startRow * columns + startColumn);
    while (!pending.empty()) {
        int cell = pending.front();
        pending.pop();
        int row = cell / columns;
        int column = cell % columns;
        int nextDistance = distance[row][column] + 1;
        for (int direction = 0; direction < 4; ++direction) {
            int nextRow = row + rowStep[direction];
            int nextColumn = column + columnStep[direction];
            if (nextRow < 0 || nextRow >= rows || nextColumn < 0 || nextColumn >= columns) {
                continue;
            }
            if (distance[nextRow][nextColumn] != infinity) {
                continue;
            }
            distance[nextRow][nextColumn] = nextDistance;
            pending.push(nextRow * columns + nextColumn);
        }
    }
}

bool mouseEscapes() {
    for (int row = 0; row < rows; ++row) {
        for (int column = 0; column < columns; ++column) {
            if (row != 0 && row != rows - 1 && column != 0 && column != columns - 1) {
                continue;
            }
            if (mouseDistance[row][column] < firstCatDistance[row][column] &&
                mouseDistance[row][column] < secondCatDistance[row][column]) {
                return true;
            }
        }
    }
    return false;
}

}

int main() {
    rows = static_cast<int>(nextInteger());
    columns = static_cast<int>(nextInteger());
    int caseCount = static_cast<int>(nextInteger());
    for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
        mouseRow = static_cast<int>(nextInteger()) - 1;
        mouseColumn = static_cast<int>(nextInteger()) - 1;
        firstCatRow = static_cast<int>(nextInteger()) - 1;
        firstCatColumn = static_cast<int>(nextInteger()) - 1;
        secondCatRow = static_cast<int>(nextInteger()) - 1;
        secondCatColumn = static_cast<int>(nextInteger()) - 1;
        computeDistances(mouseRow, mouseColumn, mouseDistance);
        computeDistances(firstCatRow, firstCatColumn, firstCatDistance);
        computeDistances(secondCatRow, secondCatColumn, secondCatDistance);
        writeText(mouseEscapes() ? "YES\n" : "NO\n");
    }
    flushOutput();
    return 0;
}
