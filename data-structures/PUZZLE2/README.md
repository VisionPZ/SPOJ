# PUZZLE2 — Puzzle (SPOJ)

<https://www.spoj.com/problems/PUZZLE2/>

## Problem

Decide whether a pebble grid can be changed into a target grid using row flips and column swaps. A black button flips every pebble in one row. Two white buttons exchange two whole columns.

Input begins with K blocks. Each block gives N and M, then N rows of initial colors, one blank line, and N rows of final colors. Colors are the words BLUE and RED. Print YES or NO on one line per block.

| item | bound |
|---|---|
| blocks K | read from the first line, no explicit bound |
| rows N | 1 to 100 |
| columns M | 1 to 100 |
| judge limit | 500 ms, 1536 MB |

A row flip toggles a whole row. A white-button press exchanges two whole columns.

Sample input:

```
2
3 4
BLUE RED BLUE RED
RED BLUE BLUE RED
BLUE BLUE BLUE BLUE

BLUE RED BLUE RED
RED RED BLUE BLUE
BLUE BLUE BLUE BLUE
2 2
BLUE BLUE
BLUE RED

RED RED
RED RED
```

Sample output:

```
YES
NO
```

## Idea

A row flip is one rubber stamp pressed on the whole sheet: the same N-bit mask reaches every column, and a column becomes the XOR of itself and that mask. Column swaps only reorder columns, and swaps commute with flips. So the question is whether one mask and one reordering turn the initial column multiset into the final column multiset.

The unknown mask is removed by comparing differences. Pick one column of each grid as an anchor. Replace every column by its XOR with the anchor. If a common mask and a permutation exist, the mask cancels inside each difference, and the two sorted difference lists agree.

The initial side uses column zero as its anchor. The final side cannot know which final column is the image of that anchor, so every final column takes a turn. One matching sorted list answers YES. Taken literally, the search would try every row mask (2^N) or every column order (M!), which is far too slow; the anchor differences need only M^2 log M work.

The decision uses four values.

| term | meaning |
|---|---|
| `ColumnKey` | one column stored as two 64-bit words |
| `initialKeys` | sorted XOR differences from the initial anchor |
| `finalKeys` | sorted XOR differences from one final anchor |
| `transformable` | whether some final anchor reproduces `initialKeys` |

For a three-row example, the initial grid is below.

| row | colors |
|---|---|
| 0 | BLUE RED BLUE |
| 1 | BLUE RED RED |
| 2 | RED BLUE RED |

Its columns are `110`, `001`, `100`, read from the top row down. The anchor is `110`, so `initialKeys` is `000`, `010`, `111` after sorting.

The final grid is below.

| row | colors |
|---|---|
| 0 | BLUE BLUE RED |
| 1 | RED BLUE RED |
| 2 | BLUE BLUE RED |

Its columns are `101`, `111`, `000`. Anchor `111` gives differences `000`, `010`, `111`, which equal `initialKeys`, so the answer is YES. The mask here flips the last row only, a mask that is neither empty nor all rows.

## Why It Works

1. Write BLUE as 1 and RED as 0, so a row flip toggles every bit in one row.
2. The chosen rows form one N-bit mask, and a flip XORs that mask into every column of the grid.
3. White buttons only reorder whole columns, and flips commute with swaps.
4. A transform exists exactly when some mask and some column order turn every initial column into its final column.
5. XOR both sides with the anchor column: the mask cancels, and the multiset of anchor differences must agree.
6. The initial grid fixes its anchor at column zero, while the final grid tries every column, because the image of column zero is not known in advance.
7. Two grids match when some final anchor reproduces the sorted key list of the initial anchor.

The initial keys are built once. Each final anchor needs one fill and one sort, so the outer loop over anchors carries the M^2 log M term.

## Code

**Reading and tokenizing.** The whole stream is loaded at once, then split on any byte at or below 32, which covers spaces, tabs, CRLF and blank lines.

```cpp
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
```

Reading a color is one look at its first byte, so `BLUE` and `blue` both count as blue, and any other word counts as red. The integer token reader accepts a leading sign, so the stream stays aligned even if a bound carries one.

**Column keys and the decision.** Each column becomes two words, and every comparison costs constant time.

```cpp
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
```

`fillKeys` writes the XOR differences and sorts them. `transformable` builds `initialKeys` once from column zero, then rebuilds `finalKeys` for each final anchor and compares with `keyEqual`. The empty case covers a zero-column grid, and the size check keeps the two lists aligned.

**Grid reading.** Rows and columns are both walked once.

```cpp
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
```

`readGrid` stores color by color into the column that owns the current cell. Row index 64 and above moves into `highWord`, which covers the statement bound of 100 rows.

**Block loop and output.** Answers collect in one byte buffer and leave in large writes.

```cpp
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
```

Each block reads both grids from the same cursor, so the blank line is skipped like any other separator. `appendAnswer` flushes before the buffer could overflow, and `main` flushes the remainder once.

## Complexity

Each block scans its two grids once and sorts at most M key lists.

| phase | time | space |
|---|---|---|
| input read | one pass over 2 N M colors | one input string |
| initial keys | M XORs and one sort | two key lists |
| anchor search | up to M sorts of M keys | two key lists |

A key is two 64-bit words, so a comparison costs constant time.

| measure | Big O |
|---|---|
| time per block | O(N M + M^2 log M) |
| space per block | O(M) keys plus the input text |
| time total | O(K (N M + M^2 log M)) |

Trying every row mask costs O(2^N N M) and every column order costs O(M!) time. Anchor keys reduce the decision to sorted lists.
