#include <algorithm>
#include <cstdio>
#include <vector>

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

struct FenwickTree {
    std::vector<int> tree;
    int size;

    void initialize(int newSize) {
        size = newSize;
        tree.assign(size + 1, 0);
    }

    void add(int position, int value) {
        while (position <= size) {
            tree[position] += value;
            position += position & -position;
        }
    }

    int prefixSum(int position) const {
        int result = 0;
        while (position > 0) {
            result += tree[position];
            position -= position & -position;
        }
        return result;
    }

    int rangeSum(int leftPosition, int rightPosition) const {
        if (leftPosition > rightPosition) {
            return 0;
        }
        return prefixSum(rightPosition) - prefixSum(leftPosition - 1);
    }
};

}

int main() {
    long long rowCount = 0;
    long long columnCount = 0;
    if (!nextInteger(rowCount) || !nextInteger(columnCount)) {
        return 0;
    }
    std::vector<std::vector<long long> > matrix(
        static_cast<size_t>(rowCount), std::vector<long long>(static_cast<size_t>(columnCount)));
    for (long long row = 0; row < rowCount; ++row) {
        for (long long column = 0; column < columnCount; ++column) {
            nextInteger(matrix[row][column]);
        }
    }
    long long lowerBound = 0;
    long long upperBound = 0;
    nextInteger(lowerBound);
    nextInteger(upperBound);
    if (rowCount > columnCount) {
        std::vector<std::vector<long long> > transposed(
            static_cast<size_t>(columnCount), std::vector<long long>(static_cast<size_t>(rowCount)));
        for (long long row = 0; row < rowCount; ++row) {
            for (long long column = 0; column < columnCount; ++column) {
                transposed[column][row] = matrix[row][column];
            }
        }
        matrix.swap(transposed);
        std::swap(rowCount, columnCount);
    }
    long long answer = 0;
    std::vector<long long> columnSum(static_cast<size_t>(columnCount));
    std::vector<long long> prefix(static_cast<size_t>(columnCount) + 1);
    std::vector<long long> sortedPrefix(static_cast<size_t>(columnCount) + 1);
    FenwickTree fenwick;
    for (long long topRow = 0; topRow < rowCount; ++topRow) {
        std::fill(columnSum.begin(), columnSum.end(), 0);
        for (long long bottomRow = topRow; bottomRow < rowCount; ++bottomRow) {
            for (long long column = 0; column < columnCount; ++column) {
                columnSum[column] += matrix[bottomRow][column];
            }
            prefix[0] = 0;
            for (long long column = 0; column < columnCount; ++column) {
                prefix[column + 1] = prefix[column] + columnSum[column];
            }
            sortedPrefix.assign(prefix.begin(), prefix.end());
            std::sort(sortedPrefix.begin(), sortedPrefix.end());
            sortedPrefix.erase(
                std::unique(sortedPrefix.begin(), sortedPrefix.end()), sortedPrefix.end());
            fenwick.initialize(static_cast<int>(sortedPrefix.size()));
            for (long long column = 0; column <= columnCount; ++column) {
                long long lowValue = prefix[column] - upperBound;
                long long highValue = prefix[column] - lowerBound;
                int lowPosition = static_cast<int>(
                    std::lower_bound(sortedPrefix.begin(), sortedPrefix.end(), lowValue) -
                    sortedPrefix.begin()) + 1;
                int highPosition = static_cast<int>(
                    std::upper_bound(sortedPrefix.begin(), sortedPrefix.end(), highValue) -
                    sortedPrefix.begin());
                answer += fenwick.rangeSum(lowPosition, highPosition);
                int currentPosition = static_cast<int>(
                    std::lower_bound(sortedPrefix.begin(), sortedPrefix.end(), prefix[column]) -
                    sortedPrefix.begin()) + 1;
                fenwick.add(currentPosition, 1);
            }
        }
    }
    writeInteger(answer);
    flushOutput();
    return 0;
}
