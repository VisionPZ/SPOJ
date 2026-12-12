#include <cstdint>
#include <cstdio>
#include <cstring>

namespace {

constexpr int maxRows = 10;
constexpr int maxColumns = 10;
constexpr int maxCells = maxRows * maxColumns;
constexpr int moveRow[8] = {2, 2, -2, -2, 1, 1, -1, -1};
constexpr int moveColumn[8] = {1, -1, 1, -1, 2, -2, 2, -2};

struct Mask {
    std::uint64_t low;
    std::uint64_t high;

    Mask operator&(Mask other) const { return {low & other.low, high & other.high}; }
    Mask operator|(Mask other) const { return {low | other.low, high | other.high}; }
    Mask without(Mask other) const { return {low & ~other.low, high & ~other.high}; }
    bool empty() const { return (low | high) == 0; }
    int count() const { return __builtin_popcountll(low) + __builtin_popcountll(high); }
};

Mask bitOf(int index) {
    if (index < 64) {
        return {std::uint64_t{1} << index, 0};
    }
    return {0, std::uint64_t{1} << (index - 64)};
}

int lowestIndex(Mask mask) {
    if (mask.low != 0) {
        return __builtin_ctzll(mask.low);
    }
    return 64 + __builtin_ctzll(mask.high);
}

int cellId[maxRows][maxColumns];
int cellCount;
Mask adjacency[maxCells];
Mask occupied;
Mask evenColor;
Mask visited;
int bestPath;

Mask remainingCells() {
    return occupied.without(visited);
}

Mask reachableFrom(int cell) {
    Mask reach = adjacency[cell] & remainingCells();
    Mask frontier = reach;
    while (!frontier.empty()) {
        Mask next{0, 0};
        Mask bits = frontier;
        while (!bits.empty()) {
            int index = lowestIndex(bits);
            bits = bits.without(bitOf(index));
            next = next | adjacency[index];
        }
        next = next.without(visited).without(reach) & occupied;
        reach = reach | next;
        frontier = next;
    }
    return reach;
}

int upperBound(int cell) {
    Mask reach = reachableFrom(cell);
    int best = 0;
    bool cellEven = (evenColor & bitOf(cell)).count() == 1;
    while (!reach.empty()) {
        int seed = lowestIndex(reach);
        Mask component = bitOf(seed);
        reach = reach.without(component);
        Mask frontier = component;
        while (!frontier.empty()) {
            Mask next{0, 0};
            Mask bits = frontier;
            while (!bits.empty()) {
                int index = lowestIndex(bits);
                bits = bits.without(bitOf(index));
                next = next | adjacency[index];
            }
            next = next & reach;
            reach = reach.without(next);
            component = component | next;
            frontier = next;
        }
        int size = component.count();
        int even = (component & evenColor).count();
        int same = cellEven ? even : size - even;
        int opposite = size - same;
        int parity = 2 * opposite;
        if (2 * same + 1 < parity) {
            parity = 2 * same + 1;
        }
        int sizeBound = size;
        int leaves = 0;
        Mask bits = component;
        while (!bits.empty()) {
            int index = lowestIndex(bits);
            bits = bits.without(bitOf(index));
            if ((adjacency[index] & (component | bitOf(cell))).count() == 1) {
                ++leaves;
            }
        }
        if (leaves > 1) {
            sizeBound -= leaves - 1;
        }
        int bound = sizeBound < parity ? sizeBound : parity;
        if (bound > best) {
            best = bound;
        }
    }
    return best;
}

void search(int cell, int depth, int cap) {
    if (depth > bestPath) {
        bestPath = depth;
        if (bestPath == cellCount) {
            return;
        }
    }
    int bound = upperBound(cell);
    if (depth + bound < cap) {
        cap = depth + bound;
    }
    if (cap <= bestPath) {
        return;
    }
    int candidates[8];
    int degrees[8];
    int candidateCount = 0;
    Mask bits = adjacency[cell] & remainingCells();
    while (!bits.empty()) {
        int index = lowestIndex(bits);
        bits = bits.without(bitOf(index));
        candidates[candidateCount] = index;
        degrees[candidateCount] = (adjacency[index] & remainingCells()).count();
        ++candidateCount;
    }
    for (int i = 1; i < candidateCount; ++i) {
        int degree = degrees[i];
        int index = candidates[i];
        int j = i - 1;
        while (j >= 0 && degrees[j] > degree) {
            degrees[j + 1] = degrees[j];
            candidates[j + 1] = candidates[j];
            --j;
        }
        degrees[j + 1] = degree;
        candidates[j + 1] = index;
    }
    for (int i = 0; i < candidateCount; ++i) {
        if (bestPath == cellCount) {
            return;
        }
        int next = candidates[i];
        visited = visited | bitOf(next);
        search(next, depth + 1, cap);
        visited = visited.without(bitOf(next));
    }
}

}

int main() {
    int rowCount;
    int caseNumber = 0;
    while (std::scanf("%d", &rowCount) == 1 && rowCount != 0) {
        int rowStart[maxRows];
        int rowLength[maxRows];
        for (int row = 0; row < rowCount; ++row) {
            if (std::scanf("%d %d", &rowStart[row], &rowLength[row]) != 2) {
                return 0;
            }
        }
        ++caseNumber;
        std::memset(cellId, -1, sizeof(cellId));
        cellCount = 0;
        occupied = {0, 0};
        evenColor = {0, 0};
        for (int row = 0; row < rowCount; ++row) {
            for (int column = rowStart[row]; column < rowStart[row] + rowLength[row]; ++column) {
                cellId[row][column] = cellCount;
                occupied = occupied | bitOf(cellCount);
                if ((row + column) % 2 == 0) {
                    evenColor = evenColor | bitOf(cellCount);
                }
                ++cellCount;
            }
        }
        for (int index = 0; index < cellCount; ++index) {
            adjacency[index] = {0, 0};
        }
        for (int row = 0; row < rowCount; ++row) {
            for (int column = 0; column < maxColumns; ++column) {
                int from = cellId[row][column];
                if (from < 0) {
                    continue;
                }
                for (int move = 0; move < 8; ++move) {
                    int nextRow = row + moveRow[move];
                    int nextColumn = column + moveColumn[move];
                    if (nextRow < 0 || nextRow >= rowCount || nextColumn < 0 || nextColumn >= maxColumns) {
                        continue;
                    }
                    int to = cellId[nextRow][nextColumn];
                    if (to >= 0) {
                        adjacency[from] = adjacency[from] | bitOf(to);
                    }
                }
            }
        }
        int startCell = cellId[0][rowStart[0]];
        visited = bitOf(startCell);
        bestPath = 1;
        search(startCell, 1, 1 + upperBound(startCell));
        int unreachable = cellCount - bestPath;
        std::printf("Case %d, %d square%s can not be reached.\n",
                    caseNumber, unreachable, unreachable == 1 ? "" : "s");
    }
    return 0;
}
