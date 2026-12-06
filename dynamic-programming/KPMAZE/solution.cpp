#include <cstdio>
#include <cstring>

namespace {

const int maxSide = 5;
const int maxPlates = maxSide * maxSide;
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

void writeInteger(long long value) {
    if (outputFilled + 32 > outputBlockBytes) {
        flushOutput();
    }
    if (value < 0) {
        outputBlock[outputFilled++] = '-';
        value = -value;
    }
    char digits[24];
    int digitCount = 0;
    do {
        digits[digitCount++] = static_cast<char>('0' + value % 10);
        value /= 10;
    } while (value > 0);
    while (digitCount > 0) {
        outputBlock[outputFilled++] = digits[--digitCount];
    }
    outputBlock[outputFilled++] = '\n';
}

bool verticalWall[maxSide][maxSide];
bool horizontalWall[maxSide][maxSide];
long long laplacian[maxPlates][maxPlates];
long long reduced[maxPlates][maxPlates];

void connect(int first, int second) {
    laplacian[first][first] += 1;
    laplacian[second][second] += 1;
    laplacian[first][second] -= 1;
    laplacian[second][first] -= 1;
}

long long bareissDeterminant(int size) {
    if (size == 0) {
        return 1;
    }
    long long previousPivot = 1;
    for (int step = 0; step < size; ++step) {
        long long pivot = reduced[step][step];
        if (pivot == 0) {
            return 0;
        }
        for (int row = step + 1; row < size; ++row) {
            for (int column = step + 1; column < size; ++column) {
                __int128 numerator = static_cast<__int128>(reduced[row][column]) * pivot -
                                     static_cast<__int128>(reduced[row][step]) * reduced[step][column];
                reduced[row][column] = static_cast<long long>(numerator / previousPivot);
            }
        }
        previousPivot = pivot;
    }
    return reduced[size - 1][size - 1];
}

}

int main() {
    long long widthValue = 0;
    long long heightValue = 0;
    while (nextInteger(widthValue) && nextInteger(heightValue)) {
        int width = static_cast<int>(widthValue);
        int height = static_cast<int>(heightValue);
        std::memset(verticalWall, 0, sizeof(verticalWall));
        std::memset(horizontalWall, 0, sizeof(horizontalWall));
        long long wallCount = 0;
        nextInteger(wallCount);
        for (long long wallIndex = 0; wallIndex < wallCount; ++wallIndex) {
            long long firstRow = 0;
            long long firstColumn = 0;
            long long secondRow = 0;
            long long secondColumn = 0;
            nextInteger(firstRow);
            nextInteger(firstColumn);
            nextInteger(secondRow);
            nextInteger(secondColumn);
            if (firstRow == secondRow) {
                int row = static_cast<int>(firstRow) - 1;
                int leftColumn = static_cast<int>(firstColumn) - 1;
                int rightColumn = static_cast<int>(secondColumn) - 1;
                if (leftColumn > rightColumn) {
                    int temporary = leftColumn;
                    leftColumn = rightColumn;
                    rightColumn = temporary;
                }
                verticalWall[row][leftColumn] = true;
            } else {
                int column = static_cast<int>(firstColumn) - 1;
                int upperRow = static_cast<int>(firstRow) - 1;
                int lowerRow = static_cast<int>(secondRow) - 1;
                if (upperRow > lowerRow) {
                    int temporary = upperRow;
                    upperRow = lowerRow;
                    lowerRow = temporary;
                }
                horizontalWall[upperRow][column] = true;
            }
        }
        int plateCount = width * height;
        std::memset(laplacian, 0, sizeof(laplacian));
        for (int row = 0; row < height; ++row) {
            for (int column = 0; column < width; ++column) {
                int plate = row * width + column;
                if (column + 1 < width && !verticalWall[row][column]) {
                    connect(plate, plate + 1);
                }
                if (row + 1 < height && !horizontalWall[row][column]) {
                    connect(plate, plate + width);
                }
            }
        }
        int reducedSize = plateCount - 1;
        for (int row = 0; row < reducedSize; ++row) {
            for (int column = 0; column < reducedSize; ++column) {
                reduced[row][column] = laplacian[row][column];
            }
        }
        writeInteger(bareissDeterminant(reducedSize));
    }
    flushOutput();
    return 0;
}
