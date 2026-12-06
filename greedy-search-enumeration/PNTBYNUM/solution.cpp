#include <cstdio>
#include <cstring>
#include <vector>

namespace {

const int maxSide = 32;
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

bool nextInteger(int &value) {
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
    int result = 0;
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

void writeByte(char value) {
    if (outputFilled == outputBlockBytes) {
        flushOutput();
    }
    outputBlock[outputFilled++] = value;
}

int rowCount;
int columnCount;
std::vector<int> rowClues[maxSide];
std::vector<int> columnClues[maxSide];
int grid[maxSide][maxSide];

struct LineState {
    int length;
    std::vector<int> blocks;
    int known[maxSide];
    int forced[maxSide];
    bool forward[maxSide + 2][maxSide + 2];
    bool backward[maxSide + 2][maxSide + 2];
    bool prefixFeasible[maxSide + 2][maxSide + 2];
    bool blockAllowed[maxSide + 2][maxSide + 2];
    long long forwardCount[maxSide + 2][maxSide + 2];
    long long backwardCount[maxSide + 2][maxSide + 2];
    static const long long countCap = 1000000000LL;

    long long addCapped(long long leftValue, long long rightValue) {
        __int128 sum = static_cast<__int128>(leftValue) + rightValue;
        return sum > countCap ? countCap : static_cast<long long>(sum);
    }

    long long multiplyCapped(long long leftValue, long long rightValue) {
        if (leftValue == 0 || rightValue == 0) {
            return 0;
        }
        __int128 product = static_cast<__int128>(leftValue) * rightValue;
        return product > countCap ? countCap : static_cast<long long>(product);
    }

    long long prepareCounts() {
        int blockCount = static_cast<int>(blocks.size());
        for (int position = 0; position <= length + 1; ++position) {
            for (int used = 0; used <= blockCount; ++used) {
                forwardCount[position][used] = 0;
                backwardCount[position][used] = 0;
            }
        }
        forwardCount[0][0] = 1;
        for (int position = 0; position <= length; ++position) {
            for (int used = 0; used <= blockCount; ++used) {
                long long current = forwardCount[position][used];
                if (current == 0) {
                    continue;
                }
                if (position == length) {
                    forwardCount[position + 1][used] =
                        addCapped(forwardCount[position + 1][used], current);
                    continue;
                }
                if (known[position] != 1) {
                    forwardCount[position + 1][used] =
                        addCapped(forwardCount[position + 1][used], current);
                }
                if (used < blockCount) {
                    int blockLength = blocks[used];
                    if (position + blockLength <= length && blockAllowed[position][used]) {
                        int endPosition = position + blockLength;
                        if (endPosition == length) {
                            forwardCount[length + 1][used + 1] =
                                addCapped(forwardCount[length + 1][used + 1], current);
                        } else if (known[endPosition] != 1) {
                            forwardCount[endPosition + 1][used + 1] =
                                addCapped(forwardCount[endPosition + 1][used + 1], current);
                        }
                    }
                }
            }
        }
        for (int used = 0; used <= blockCount; ++used) {
            backwardCount[length][used] = (used == blockCount ? 1 : 0);
        }
        for (int position = length - 1; position >= 0; --position) {
            for (int used = 0; used <= blockCount; ++used) {
                long long total = 0;
                if (known[position] != 1) {
                    total = addCapped(total, backwardCount[position + 1][used]);
                }
                if (used < blockCount) {
                    int blockLength = blocks[used];
                    if (position + blockLength <= length && blockAllowed[position][used]) {
                        int endPosition = position + blockLength;
                        if (endPosition == length) {
                            if (used + 1 == blockCount) {
                                total = addCapped(total, 1);
                            }
                        } else if (known[endPosition] != 1) {
                            total = addCapped(total, backwardCount[endPosition + 1][used + 1]);
                        }
                    }
                }
                backwardCount[position][used] = total;
            }
        }
        return forwardCount[length + 1][blockCount];
    }

    int chooseCell(long long total, bool &starFirst) {
        int blockCount = static_cast<int>(blocks.size());
        int bestPosition = -1;
        long long bestRare = countCap + 1;
        starFirst = true;
        for (int position = 0; position < length; ++position) {
            if (known[position] != 0) {
                continue;
            }
            long long starCount = 0;
            for (int used = 0; used < blockCount && starCount < bestRare; ++used) {
                int blockLength = blocks[used];
                int firstStart = position - blockLength + 1;
                if (firstStart < 0) {
                    firstStart = 0;
                }
                int lastStart = position;
                if (lastStart > length - blockLength) {
                    lastStart = length - blockLength;
                }
                for (int start = firstStart; start <= lastStart; ++start) {
                    if (forwardCount[start][used] == 0 || !blockAllowed[start][used]) {
                        continue;
                    }
                    int endPosition = start + blockLength;
                    long long suffixCount = 0;
                    if (endPosition == length) {
                        if (used + 1 == blockCount) {
                            suffixCount = 1;
                        }
                    } else if (known[endPosition] != 1) {
                        suffixCount = backwardCount[endPosition + 1][used + 1];
                    }
                    if (suffixCount != 0) {
                        starCount = addCapped(starCount, multiplyCapped(forwardCount[start][used], suffixCount));
                    }
                }
            }
            long long dotCount = total - starCount;
            long long rareCount = starCount < dotCount ? starCount : dotCount;
            if (rareCount == 0) {
                continue;
            }
            if (rareCount < bestRare) {
                bestRare = rareCount;
                bestPosition = position;
                starFirst = starCount < dotCount;
            }
        }
        return bestPosition;
    }

    bool solve() {
        int blockCount = static_cast<int>(blocks.size());
        for (int position = 0; position <= length + 1; ++position) {
            for (int used = 0; used <= blockCount; ++used) {
                forward[position][used] = false;
                backward[position][used] = false;
                prefixFeasible[position][used] = false;
            }
        }
        for (int position = 0; position <= length; ++position) {
            for (int used = 0; used < blockCount; ++used) {
                blockAllowed[position][used] = false;
            }
        }
        for (int used = 0; used < blockCount; ++used) {
            int blockLength = blocks[used];
            for (int start = 0; start + blockLength <= length; ++start) {
                bool allowed = true;
                for (int cell = start; cell < start + blockLength; ++cell) {
                    if (known[cell] == -1) {
                        allowed = false;
                        break;
                    }
                }
                blockAllowed[start][used] = allowed;
            }
        }
        forward[0][0] = true;
        for (int position = 0; position <= length; ++position) {
            for (int used = 0; used <= blockCount; ++used) {
                if (!forward[position][used]) {
                    continue;
                }
                if (position == length) {
                    forward[position + 1][used] = true;
                    continue;
                }
                if (known[position] != 1) {
                    forward[position + 1][used] = true;
                }
                if (used < blockCount) {
                    int blockLength = blocks[used];
                    if (position + blockLength > length) {
                        continue;
                    }
                    if (!blockAllowed[position][used]) {
                        continue;
                    }
                    int endPosition = position + blockLength;
                    if (endPosition == length) {
                        forward[length + 1][used + 1] = true;
                    } else if (known[endPosition] != 1) {
                        forward[endPosition + 1][used + 1] = true;
                    }
                }
            }
        }
        for (int used = 0; used <= blockCount; ++used) {
            backward[length][used] = (used == blockCount);
        }
        for (int position = length - 1; position >= 0; --position) {
            for (int used = 0; used <= blockCount; ++used) {
                bool possible = false;
                if (known[position] != 1 && backward[position + 1][used]) {
                    possible = true;
                }
                if (!possible && used < blockCount) {
                    int blockLength = blocks[used];
                    if (position + blockLength <= length && blockAllowed[position][used]) {
                        int endPosition = position + blockLength;
                        if (endPosition == length) {
                            if (used + 1 == blockCount) {
                                possible = true;
                            }
                        } else if (known[endPosition] != 1 && backward[endPosition + 1][used + 1]) {
                            possible = true;
                        }
                    }
                }
                backward[position][used] = possible;
            }
        }
        if (!backward[0][0]) {
            return false;
        }
        prefixFeasible[0][0] = true;
        for (int position = 1; position <= length; ++position) {
            for (int used = 0; used <= blockCount; ++used) {
                bool possible = false;
                if (known[position - 1] != 1 && prefixFeasible[position - 1][used]) {
                    possible = true;
                }
                if (!possible && used > 0) {
                    int blockLength = blocks[used - 1];
                    int start = position - blockLength;
                    if (start >= 0 && forward[start][used - 1] && blockAllowed[start][used - 1]) {
                        possible = true;
                    }
                }
                prefixFeasible[position][used] = possible;
            }
        }
        for (int position = 0; position < length; ++position) {
            forced[position] = 0;
            bool canBeDot = false;
            if (known[position] != 1) {
                for (int used = 0; used <= blockCount; ++used) {
                    if (prefixFeasible[position][used] && backward[position + 1][used]) {
                        canBeDot = true;
                        break;
                    }
                }
            }
            bool canBeStar = false;
            if (known[position] != -1) {
                for (int used = 0; used < blockCount && !canBeStar; ++used) {
                    int blockLength = blocks[used];
                    int firstStart = position - blockLength + 1;
                    if (firstStart < 0) {
                        firstStart = 0;
                    }
                    int lastStart = position;
                    if (lastStart > length - blockLength) {
                        lastStart = length - blockLength;
                    }
                    for (int start = firstStart; start <= lastStart; ++start) {
                        if (!forward[start][used] || !blockAllowed[start][used]) {
                            continue;
                        }
                        int endPosition = start + blockLength;
                        bool suffixAllowed = false;
                        if (endPosition == length) {
                            suffixAllowed = (used + 1 == blockCount);
                        } else if (known[endPosition] != 1 && backward[endPosition + 1][used + 1]) {
                            suffixAllowed = true;
                        }
                        if (suffixAllowed) {
                            canBeStar = true;
                            break;
                        }
                    }
                }
            }
            if (!canBeDot && !canBeStar) {
                return false;
            }
            if (!canBeDot) {
                forced[position] = 1;
            } else if (!canBeStar) {
                forced[position] = -1;
            }
        }
        return true;
    }

    int countPlacements(int cap) {
        int blockCount = static_cast<int>(blocks.size());
        long long ways[maxSide + 2][maxSide + 2];
        for (int position = 0; position <= length + 1; ++position) {
            for (int used = 0; used <= blockCount; ++used) {
                ways[position][used] = 0;
            }
        }
        ways[0][0] = 1;
        for (int position = 0; position <= length; ++position) {
            for (int used = 0; used <= blockCount; ++used) {
                long long current = ways[position][used];
                if (current == 0) {
                    continue;
                }
                if (position == length) {
                    ways[position + 1][used] += current;
                    if (ways[position + 1][used] > cap) {
                        ways[position + 1][used] = cap;
                    }
                    continue;
                }
                if (known[position] != 1) {
                    ways[position + 1][used] += current;
                    if (ways[position + 1][used] > cap) {
                        ways[position + 1][used] = cap;
                    }
                }
                if (used < blockCount) {
                    int blockLength = blocks[used];
                    if (position + blockLength <= length && blockAllowed[position][used]) {
                        int endPosition = position + blockLength;
                        int targetPosition = endPosition == length ? length + 1 : endPosition + 1;
                        if (endPosition == length || known[endPosition] != 1) {
                            ways[targetPosition][used + 1] += current;
                            if (ways[targetPosition][used + 1] > cap) {
                                ways[targetPosition][used + 1] = cap;
                            }
                        }
                    }
                }
            }
        }
        long long total = ways[length + 1][blockCount];
        return total > cap ? cap : static_cast<int>(total);
    }
};

LineState lineState;

bool propagate() {
    bool changed = true;
    while (changed) {
        changed = false;
        for (int row = 0; row < rowCount; ++row) {
            lineState.length = columnCount;
            lineState.blocks = rowClues[row];
            for (int column = 0; column < columnCount; ++column) {
                lineState.known[column] = grid[row][column];
            }
            if (!lineState.solve()) {
                return false;
            }
            for (int column = 0; column < columnCount; ++column) {
                if (lineState.forced[column] != 0 && grid[row][column] == 0) {
                    grid[row][column] = lineState.forced[column];
                    changed = true;
                }
            }
        }
        for (int column = 0; column < columnCount; ++column) {
            lineState.length = rowCount;
            lineState.blocks = columnClues[column];
            for (int row = 0; row < rowCount; ++row) {
                lineState.known[row] = grid[row][column];
            }
            if (!lineState.solve()) {
                return false;
            }
            for (int row = 0; row < rowCount; ++row) {
                if (lineState.forced[row] != 0 && grid[row][column] == 0) {
                    grid[row][column] = lineState.forced[row];
                    changed = true;
                }
            }
        }
    }
    return true;
}

bool lineMatches(const int *line, int length, const std::vector<int> &blocks) {
    std::vector<int> runs;
    int currentRun = 0;
    for (int position = 0; position < length; ++position) {
        if (line[position] == 1) {
            ++currentRun;
        } else if (currentRun > 0) {
            runs.push_back(currentRun);
            currentRun = 0;
        }
    }
    if (currentRun > 0) {
        runs.push_back(currentRun);
    }
    if (runs.size() != blocks.size()) {
        return false;
    }
    for (size_t index = 0; index < runs.size(); ++index) {
        if (runs[index] != blocks[index]) {
            return false;
        }
    }
    return true;
}

bool validate() {
    int line[maxSide];
    for (int row = 0; row < rowCount; ++row) {
        for (int column = 0; column < columnCount; ++column) {
            line[column] = grid[row][column];
            if (line[column] == 0) {
                return false;
            }
        }
        if (!lineMatches(line, columnCount, rowClues[row])) {
            return false;
        }
    }
    for (int column = 0; column < columnCount; ++column) {
        for (int row = 0; row < rowCount; ++row) {
            line[row] = grid[row][column];
        }
        if (!lineMatches(line, rowCount, columnClues[column])) {
            return false;
        }
    }
    return true;
}

bool search() {
    if (!propagate()) {
        return false;
    }
    bool hasUnknown = false;
    for (int row = 0; row < rowCount && !hasUnknown; ++row) {
        for (int column = 0; column < columnCount; ++column) {
            if (grid[row][column] == 0) {
                hasUnknown = true;
                break;
            }
        }
    }
    if (!hasUnknown) {
        return validate();
    }
    int bestCount = 1000000000;
    int bestType = -1;
    int bestIndex = -1;
    for (int row = 0; row < rowCount; ++row) {
        bool unknown = false;
        for (int column = 0; column < columnCount; ++column) {
            if (grid[row][column] == 0) {
                unknown = true;
                break;
            }
        }
        if (!unknown) {
            continue;
        }
        lineState.length = columnCount;
        lineState.blocks = rowClues[row];
        for (int column = 0; column < columnCount; ++column) {
            lineState.known[column] = grid[row][column];
        }
        if (!lineState.solve()) {
            return false;
        }
        int count = lineState.countPlacements(1000000000);
        if (count == 0) {
            return false;
        }
        if (count < bestCount) {
            bestCount = count;
            bestType = 0;
            bestIndex = row;
        }
    }
    for (int column = 0; column < columnCount; ++column) {
        bool unknown = false;
        for (int row = 0; row < rowCount; ++row) {
            if (grid[row][column] == 0) {
                unknown = true;
                break;
            }
        }
        if (!unknown) {
            continue;
        }
        lineState.length = rowCount;
        lineState.blocks = columnClues[column];
        for (int row = 0; row < rowCount; ++row) {
            lineState.known[row] = grid[row][column];
        }
        if (!lineState.solve()) {
            return false;
        }
        int count = lineState.countPlacements(1000000000);
        if (count == 0) {
            return false;
        }
        if (count < bestCount) {
            bestCount = count;
            bestType = 1;
            bestIndex = column;
        }
    }
    if (bestType < 0) {
        return validate();
    }
    if (bestType == 0) {
        lineState.length = columnCount;
        lineState.blocks = rowClues[bestIndex];
        for (int column = 0; column < columnCount; ++column) {
            lineState.known[column] = grid[bestIndex][column];
        }
    } else {
        lineState.length = rowCount;
        lineState.blocks = columnClues[bestIndex];
        for (int row = 0; row < rowCount; ++row) {
            lineState.known[row] = grid[row][bestIndex];
        }
    }
    lineState.solve();
    long long totalPlacements = lineState.prepareCounts();
    bool starFirst = true;
    int branchPosition = lineState.chooseCell(totalPlacements, starFirst);
    if (branchPosition < 0) {
        int lineLength = bestType == 0 ? columnCount : rowCount;
        for (int position = 0; position < lineLength; ++position) {
            int cellValue = bestType == 0 ? grid[bestIndex][position] : grid[position][bestIndex];
            if (cellValue == 0) {
                branchPosition = position;
                starFirst = true;
                break;
            }
        }
    }
    if (branchPosition < 0) {
        return validate();
    }
    int savedGrid[maxSide][maxSide];
    std::memcpy(savedGrid, grid, sizeof(grid));
    int branchRow;
    int branchColumn;
    if (bestType == 0) {
        branchRow = bestIndex;
        branchColumn = branchPosition;
    } else {
        branchRow = branchPosition;
        branchColumn = bestIndex;
    }
    grid[branchRow][branchColumn] = starFirst ? 1 : -1;
    if (search()) {
        return true;
    }
    std::memcpy(grid, savedGrid, sizeof(grid));
    grid[branchRow][branchColumn] = starFirst ? -1 : 1;
    if (search()) {
        return true;
    }
    std::memcpy(grid, savedGrid, sizeof(grid));
    return false;
}

}

int main() {
    int caseCount = 0;
    nextInteger(caseCount);
    for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
        nextInteger(rowCount);
        nextInteger(columnCount);
        for (int row = 0; row < rowCount; ++row) {
            rowClues[row].clear();
            int value = 0;
            while (nextInteger(value) && value != 0) {
                rowClues[row].push_back(value);
            }
        }
        for (int column = 0; column < columnCount; ++column) {
            columnClues[column].clear();
            int value = 0;
            while (nextInteger(value) && value != 0) {
                columnClues[column].push_back(value);
            }
        }
        std::memset(grid, 0, sizeof(grid));
        search();
        for (int row = 0; row < rowCount; ++row) {
            for (int column = 0; column < columnCount; ++column) {
                writeByte(grid[row][column] == 1 ? '*' : '.');
            }
            writeByte('\n');
        }
        if (caseIndex + 1 < caseCount) {
            writeByte('\n');
        }
    }
    flushOutput();
    return 0;
}
