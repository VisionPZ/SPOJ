#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

using namespace std;

static const int modValue = 1000000007;
static const int maxWidth = 8;
static const int maxStateCount = 1 << (2 * maxWidth);

static vector<int> dpBuffer(maxStateCount, 0);
static vector<int> nextBuffer(maxStateCount, 0);
static vector<int> activeBuffer;
static vector<int> nextActiveBuffer;

static int solveCase(int rows, int cols, const vector<string>& grid) {
    int height = rows;
    int width = cols;
    vector<string> cells = grid;
    if (width > height) {
        vector<string> transposed(width);
        for (int r = 0; r < width; ++r) {
            string line;
            for (int c = 0; c < height; ++c) line.push_back(cells[c][r]);
            transposed[r] = line;
        }
        cells = transposed;
        swap(height, width);
    }
    int* dp = dpBuffer.data();
    int* next = nextBuffer.data();
    activeBuffer.clear();
    nextActiveBuffer.clear();
    dp[0] = 2;
    activeBuffer.push_back(0);
    for (int row = 0; row < height; ++row) {
        for (int column = 0; column < width; ++column) {
            const int columnShift = 2 * column;
            const int columnMask = 3 << columnShift;
            const char fixed = cells[row][column];
            nextActiveBuffer.clear();
            const bool canChooseO = fixed != 'S';
            const bool canChooseS = fixed != 'O';
            for (int state : activeBuffer) {
                const int ways = dp[state] - 1;
                const int columnBits = (state >> columnShift) & 3;
                int rowBits = 0;
                if (column >= 1) rowBits = (state >> (columnShift - 2)) & 1;
                if (column >= 2) rowBits |= (((state >> (columnShift - 4)) & 1) << 1);
                const int baseState = state & ~columnMask;
                const int shiftedColumn = ((columnBits << 1) & 3) << columnShift;
                if (canChooseO) {
                    const int newState = baseState | shiftedColumn;
                    const int stored = next[newState];
                    int value = (stored == 0 ? 0 : stored - 1) + ways;
                    if (value >= modValue) value -= modValue;
                    next[newState] = value + 1;
                    if (stored == 0) nextActiveBuffer.push_back(newState);
                }
                if (canChooseS && columnBits != 2 && rowBits != 2) {
                    const int newState = baseState | shiftedColumn | (1 << columnShift);
                    const int stored = next[newState];
                    int value = (stored == 0 ? 0 : stored - 1) + ways;
                    if (value >= modValue) value -= modValue;
                    next[newState] = value + 1;
                    if (stored == 0) nextActiveBuffer.push_back(newState);
                }
            }
            for (int state : activeBuffer) dp[state] = 0;
            swap(dp, next);
            activeBuffer.swap(nextActiveBuffer);
        }
    }
    int total = 0;
    for (int state : activeBuffer) {
        total += dp[state] - 1;
        if (total >= modValue) total -= modValue;
        dp[state] = 0;
    }
    return total;
}

int main() {
    activeBuffer.reserve(maxStateCount);
    nextActiveBuffer.reserve(maxStateCount);
    int testCount = 0;
    if (scanf("%d", &testCount) != 1) return 0;
    for (int test = 0; test < testCount; ++test) {
        int rows = 0;
        int cols = 0;
        if (scanf("%d %d", &rows, &cols) != 2) return 0;
        vector<string> grid(rows);
        char buffer[16];
        for (int r = 0; r < rows; ++r) {
            if (scanf("%15s", buffer) != 1) return 0;
            grid[r] = buffer;
        }
        printf("%d\n", solveCase(rows, cols, grid));
    }
    return 0;
}
