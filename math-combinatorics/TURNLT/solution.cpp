#include <cstdio>

namespace {

const int side = 8;
const int cellCount = side * side;

const char statementBoard[side][side + 1] = {
    "10110100",
    "11100101",
    "10011100",
    "00011100",
    "11101011",
    "11000110",
    "11111111",
    "11011011",
};

int offBoard[side][side];

int solveBoard() {
    int bestClicks = cellCount + 1;
    int bestScore = 0;
    for (int firstMask = 0; firstMask < (1 << side); ++firstMask) {
        int press[side][side] = {};
        for (int column = 0; column < side; ++column) {
            press[0][column] = (firstMask >> column) & 1;
        }
        for (int row = 0; row + 1 < side; ++row) {
            for (int column = 0; column < side; ++column) {
                int pending = offBoard[row][column] ^ press[row][column];
                if (row > 0) pending ^= press[row - 1][column];
                if (column > 0) pending ^= press[row][column - 1];
                if (column + 1 < side) pending ^= press[row][column + 1];
                press[row + 1][column] = pending;
            }
        }
        bool solved = true;
        for (int column = 0; column < side && solved; ++column) {
            int pending = offBoard[side - 1][column] ^ press[side - 1][column]
                ^ press[side - 2][column];
            if (column > 0) pending ^= press[side - 1][column - 1];
            if (column + 1 < side) pending ^= press[side - 1][column + 1];
            if (pending != 0) solved = false;
        }
        if (!solved) continue;
        int clicks = 0;
        int score = 0;
        for (int row = 0; row < side; ++row) {
            for (int column = 0; column < side; ++column) {
                if (press[row][column] != 0) {
                    ++clicks;
                    score += (column + 1) * (row + 1);
                }
            }
        }
        if (clicks < bestClicks || (clicks == bestClicks && score < bestScore)) {
            bestClicks = clicks;
            bestScore = score;
        }
    }
    return bestScore;
}

}

int main() {
    char input[4096];
    size_t inputBytes = fread(input, 1, sizeof input, stdin);
    int digits[cellCount];
    int digitCount = 0;
    for (size_t index = 0; index < inputBytes && digitCount < cellCount; ++index) {
        if (input[index] == '0' || input[index] == '1') {
            digits[digitCount] = input[index] - '0';
            ++digitCount;
        }
    }
    if (digitCount == cellCount) {
        for (int row = 0; row < side; ++row) {
            for (int column = 0; column < side; ++column) {
                offBoard[row][column] = digits[row * side + column];
            }
        }
    } else {
        for (int row = 0; row < side; ++row) {
            for (int column = 0; column < side; ++column) {
                offBoard[row][column] = statementBoard[row][column] == '0' ? 1 : 0;
            }
        }
    }
    printf("%d\n", solveBoard());
    return 0;
}
