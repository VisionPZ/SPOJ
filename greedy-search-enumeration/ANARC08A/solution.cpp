#include <cstdint>
#include <cstdio>
#include <vector>

namespace {

constexpr int kCells = 9;
constexpr int kTableBits = 20;
constexpr int kTableSize = 1 << kTableBits;
constexpr int kTableMask = kTableSize - 1;
constexpr int kStateCount = 362880;

const int kDials[4][4] = {
    {0, 1, 3, 4},
    {1, 2, 4, 5},
    {3, 4, 6, 7},
    {4, 5, 7, 8},
};

std::uint64_t gKeys[kTableSize];
std::int8_t gDistance[kTableSize];

int slotOf(std::uint64_t key) {
    std::uint64_t mixed = key * 0x9E3779B97F4A7C15ULL;
    return static_cast<int>(mixed >> (64 - kTableBits));
}

int find(std::uint64_t key) {
    int slot = slotOf(key);
    while (gKeys[slot] != 0) {
        if (gKeys[slot] == key) {
            return gDistance[slot];
        }
        slot = (slot + 1) & kTableMask;
    }
    return -1;
}

void insert(std::uint64_t key, int distance) {
    int slot = slotOf(key);
    while (gKeys[slot] != 0) {
        slot = (slot + 1) & kTableMask;
    }
    gKeys[slot] = key;
    gDistance[slot] = static_cast<std::int8_t>(distance);
}

int cell(std::uint64_t state, int index) {
    return static_cast<int>((state >> (4 * index)) & 15ULL);
}

std::uint64_t withCell(std::uint64_t state, int index, int value) {
    std::uint64_t mask = 15ULL << (4 * index);
    return (state & ~mask) | (static_cast<std::uint64_t>(value) << (4 * index));
}

std::uint64_t rotate(std::uint64_t state, int dial, bool clockwise) {
    int a = kDials[dial][0];
    int b = kDials[dial][1];
    int c = kDials[dial][2];
    int d = kDials[dial][3];
    int va = cell(state, a);
    int vb = cell(state, b);
    int vc = cell(state, c);
    int vd = cell(state, d);
    std::uint64_t next = state;
    if (clockwise) {
        next = withCell(next, a, vc);
        next = withCell(next, b, va);
        next = withCell(next, c, vd);
        next = withCell(next, d, vb);
    } else {
        next = withCell(next, a, vb);
        next = withCell(next, b, vd);
        next = withCell(next, c, va);
        next = withCell(next, d, vc);
    }
    return next;
}

void buildTable() {
    std::uint64_t start = 0;
    for (int index = 0; index < kCells; ++index) {
        start = withCell(start, index, index + 1);
    }
    std::vector<std::uint64_t> pending;
    pending.reserve(kStateCount);
    insert(start, 0);
    pending.push_back(start);
    for (std::size_t head = 0; head < pending.size(); ++head) {
        std::uint64_t state = pending[head];
        int distance = find(state);
        for (int dial = 0; dial < 4; ++dial) {
            for (int direction = 0; direction < 2; ++direction) {
                std::uint64_t next = rotate(state, dial, direction == 0);
                if (find(next) < 0) {
                    insert(next, distance + 1);
                    pending.push_back(next);
                }
            }
        }
    }
}

}

int main() {
    buildTable();
    int caseNumber = 0;
    char first = 0;
    while (std::scanf(" %c", &first) == 1) {
        int limit = first - '0';
        int digits[kCells];
        bool readable = true;
        bool allZero = limit == 0;
        for (int index = 0; index < kCells; ++index) {
            char ch = 0;
            if (std::scanf(" %c", &ch) != 1) {
                readable = false;
                break;
            }
            int value = ch - '0';
            if (value < 0 || value > 9) {
                value = 0;
            }
            digits[index] = value;
            if (value != 0) {
                allZero = false;
            }
        }
        if (!readable || allZero) {
            break;
        }
        std::uint64_t state = 0;
        int seen[10] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
        bool permutation = true;
        for (int index = 0; index < kCells; ++index) {
            int value = digits[index];
            state = withCell(state, index, value);
            if (value < 1 || value > 9 || seen[value] != 0) {
                permutation = false;
            } else {
                seen[value] = 1;
            }
        }
        int answer = -1;
        if (permutation) {
            int distance = find(state);
            if (distance >= 0 && distance <= limit) {
                answer = distance;
            }
        }
        ++caseNumber;
        std::printf("%d. %d\n", caseNumber, answer);
    }
    return 0;
}
