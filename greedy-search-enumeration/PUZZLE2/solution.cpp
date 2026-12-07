#pragma GCC optimize("O3")
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

struct ColumnKey {
    std::uint64_t lowWord;
    std::uint64_t highWord;
};

static inline bool isSpaceByte(unsigned char byte) {
    return byte <= 32;
}

static bool nextToken(const std::string &source, std::size_t &position,
                      const char *&tokenStart, std::size_t &tokenLength) {
    const std::size_t sourceLength = source.size();
    while (position < sourceLength &&
           isSpaceByte(static_cast<unsigned char>(source[position]))) {
        ++position;
    }
    if (position >= sourceLength) {
        tokenStart = source.data() + sourceLength;
        tokenLength = 0;
        return false;
    }
    tokenStart = source.data() + position;
    while (position < sourceLength &&
           !isSpaceByte(static_cast<unsigned char>(source[position]))) {
        ++position;
    }
    tokenLength = static_cast<std::size_t>(source.data() + position - tokenStart);
    return true;
}

static long long parseIntegerToken(const char *tokenStart, std::size_t tokenLength) {
    std::size_t tokenIndex = 0;
    bool negative = false;
    if (tokenIndex < tokenLength &&
        (tokenStart[tokenIndex] == '-' || tokenStart[tokenIndex] == '+')) {
        negative = tokenStart[tokenIndex] == '-';
        ++tokenIndex;
    }
    long long value = 0;
    while (tokenIndex < tokenLength &&
           tokenStart[tokenIndex] >= '0' && tokenStart[tokenIndex] <= '9') {
        value = value * 10 + (tokenStart[tokenIndex] - '0');
        ++tokenIndex;
    }
    return negative ? -value : value;
}

static inline void setColumnBit(ColumnKey &column, int rowIndex) {
    if (rowIndex < 64) {
        column.lowWord |= std::uint64_t(1) << rowIndex;
    } else {
        column.highWord |= std::uint64_t(1) << (rowIndex - 64);
    }
}

static bool keyLess(const ColumnKey &leftKey, const ColumnKey &rightKey) {
    if (leftKey.highWord != rightKey.highWord) {
        return leftKey.highWord < rightKey.highWord;
    }
    return leftKey.lowWord < rightKey.lowWord;
}

static bool keyEqual(const ColumnKey &leftKey, const ColumnKey &rightKey) {
    return leftKey.highWord == rightKey.highWord &&
           leftKey.lowWord == rightKey.lowWord;
}

static void fillKeys(const std::vector<ColumnKey> &columns, std::size_t anchorIndex,
                     std::vector<ColumnKey> &keys) {
    const ColumnKey anchor = columns[anchorIndex];
    keys.resize(columns.size());
    for (std::size_t columnIndex = 0; columnIndex < columns.size(); ++columnIndex) {
        keys[columnIndex].lowWord = columns[columnIndex].lowWord ^ anchor.lowWord;
        keys[columnIndex].highWord = columns[columnIndex].highWord ^ anchor.highWord;
    }
    std::sort(keys.begin(), keys.end(), keyLess);
}

static bool transformable(const std::vector<ColumnKey> &initialColumns,
                          const std::vector<ColumnKey> &finalColumns) {
    if (initialColumns.size() != finalColumns.size()) {
        return false;
    }
    if (initialColumns.empty()) {
        return true;
    }
    std::vector<ColumnKey> initialKeys;
    std::vector<ColumnKey> finalKeys;
    fillKeys(initialColumns, 0, initialKeys);
    for (std::size_t anchorIndex = 0; anchorIndex < finalColumns.size(); ++anchorIndex) {
        fillKeys(finalColumns, anchorIndex, finalKeys);
        if (std::equal(finalKeys.begin(), finalKeys.end(), initialKeys.begin(), keyEqual)) {
            return true;
        }
    }
    return false;
}

static void readGrid(const std::string &source, std::size_t &position,
                     int rowCount, int columnCount,
                     std::vector<ColumnKey> &columns) {
    columns.assign(static_cast<std::size_t>(columnCount), ColumnKey{0, 0});
    for (int rowIndex = 0; rowIndex < rowCount; ++rowIndex) {
        for (int columnIndex = 0; columnIndex < columnCount; ++columnIndex) {
            const char *tokenStart = nullptr;
            std::size_t tokenLength = 0;
            if (!nextToken(source, position, tokenStart, tokenLength) || tokenLength == 0) {
                return;
            }
            const char firstByte = tokenStart[0];
            if (firstByte == 'B' || firstByte == 'b') {
                setColumnBit(columns[static_cast<std::size_t>(columnIndex)], rowIndex);
            }
        }
    }
}

static char outputBuffer[1 << 17];
static std::size_t outputLength = 0;

static inline void appendAnswer(bool reachable) {
    if (outputLength + 4 > sizeof(outputBuffer)) {
        std::fwrite(outputBuffer, 1, outputLength, stdout);
        outputLength = 0;
    }
    if (reachable) {
        outputBuffer[outputLength++] = 'Y';
        outputBuffer[outputLength++] = 'E';
        outputBuffer[outputLength++] = 'S';
        outputBuffer[outputLength++] = '\n';
    } else {
        outputBuffer[outputLength++] = 'N';
        outputBuffer[outputLength++] = 'O';
        outputBuffer[outputLength++] = '\n';
    }
}

int main() {
    std::string source;
    char chunk[1 << 16];
    std::size_t bytesRead = 0;
    while ((bytesRead = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
        source.append(chunk, bytesRead);
    }
    std::size_t position = 0;
    const char *tokenStart = nullptr;
    std::size_t tokenLength = 0;
    if (!nextToken(source, position, tokenStart, tokenLength)) {
        return 0;
    }
    const long long blockCount = parseIntegerToken(tokenStart, tokenLength);
    std::vector<ColumnKey> initialColumns;
    std::vector<ColumnKey> finalColumns;
    for (long long blockIndex = 0; blockIndex < blockCount; ++blockIndex) {
        if (!nextToken(source, position, tokenStart, tokenLength)) {
            break;
        }
        const int rowCount = static_cast<int>(parseIntegerToken(tokenStart, tokenLength));
        if (!nextToken(source, position, tokenStart, tokenLength)) {
            break;
        }
        const int columnCount = static_cast<int>(parseIntegerToken(tokenStart, tokenLength));
        readGrid(source, position, rowCount, columnCount, initialColumns);
        readGrid(source, position, rowCount, columnCount, finalColumns);
        appendAnswer(transformable(initialColumns, finalColumns));
    }
    if (outputLength > 0) {
        std::fwrite(outputBuffer, 1, outputLength, stdout);
        outputLength = 0;
    }
    return 0;
}
