#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <utility>
#include <vector>

namespace {

constexpr std::size_t kBufferSize = 1u << 20;

char gInput[kBufferSize];
std::size_t gInputLength = 0;
std::size_t gInputPosition = 0;

int nextChar() {
    if (gInputPosition == gInputLength) {
        gInputLength = std::fread(gInput, 1, kBufferSize, stdin);
        gInputPosition = 0;
        if (gInputLength == 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(gInput[gInputPosition++]);
}

bool nextInt(int &value) {
    int current = nextChar();
    while (current != -1 && (current < '0' || current > '9') && current != '-') {
        current = nextChar();
    }
    if (current == -1) {
        return false;
    }
    const bool negative = current == '-';
    if (negative) {
        current = nextChar();
    }
    long long result = 0;
    while (current >= '0' && current <= '9') {
        result = result * 10 + (current - '0');
        current = nextChar();
    }
    value = static_cast<int>(negative ? -result : result);
    return true;
}

char gOutput[kBufferSize];
std::size_t gOutputLength = 0;

void flushOutput() {
    if (gOutputLength != 0) {
        std::fwrite(gOutput, 1, gOutputLength, stdout);
        gOutputLength = 0;
    }
}

void writeChar(char value) {
    if (gOutputLength == kBufferSize) {
        flushOutput();
    }
    gOutput[gOutputLength++] = value;
}

void writeInt(int value) {
    char digits[12];
    int count = 0;
    do {
        digits[count++] = static_cast<char>('0' + value % 10);
        value /= 10;
    } while (value != 0);
    while (count != 0) {
        writeChar(digits[--count]);
    }
}

}

int main() {
    int testCount = 0;
    if (!nextInt(testCount)) {
        return 0;
    }
    std::vector<int> heights;
    std::vector<std::pair<int, int>> order;
    std::vector<char> active;
    for (int test = 0; test < testCount; ++test) {
        int count = 0;
        int queryCount = 0;
        if (!nextInt(count) || !nextInt(queryCount)) {
            return 0;
        }
        heights.assign(static_cast<std::size_t>(count), 0);
        for (int index = 0; index < count; ++index) {
            if (!nextInt(heights[static_cast<std::size_t>(index)])) {
                return 0;
            }
        }
        order.resize(static_cast<std::size_t>(count));
        for (int index = 0; index < count; ++index) {
            order[static_cast<std::size_t>(index)] = std::make_pair(
                heights[static_cast<std::size_t>(index)], index);
        }
        std::sort(order.begin(), order.end());
        active.assign(static_cast<std::size_t>(count), 1);
        int regions = 1;
        std::size_t pointer = 0;
        for (int query = 0; query < queryCount; ++query) {
            int day = 0;
            if (!nextInt(day)) {
                return 0;
            }
            while (pointer < order.size() && order[pointer].first <= day) {
                const int position = order[pointer].second;
                active[static_cast<std::size_t>(position)] = 0;
                const bool left =
                    position > 0 &&
                    active[static_cast<std::size_t>(position - 1)] != 0;
                const bool right =
                    position + 1 < count &&
                    active[static_cast<std::size_t>(position + 1)] != 0;
                if (left && right) {
                    ++regions;
                } else if (!left && !right) {
                    --regions;
                }
                ++pointer;
            }
            if (query != 0) {
                writeChar(' ');
            }
            writeInt(regions);
        }
        writeChar('\n');
    }
    flushOutput();
    return 0;
}
