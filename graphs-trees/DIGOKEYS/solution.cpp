#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <string>
#include <vector>

namespace {

char inputBuffer[1 << 16];
std::size_t inputPosition = 0;
std::size_t inputLength = 0;

bool readInt(int &value) {
    int c;
    do {
        if (inputPosition == inputLength) {
            inputLength = std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
            inputPosition = 0;
            if (inputLength == 0) {
                return false;
            }
        }
        c = static_cast<unsigned char>(inputBuffer[inputPosition++]);
    } while (c <= ' ');
    value = 0;
    while (c >= '0' && c <= '9') {
        value = value * 10 + (c - '0');
        if (inputPosition == inputLength) {
            inputLength = std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
            inputPosition = 0;
            if (inputLength == 0) {
                return true;
            }
        }
        c = static_cast<unsigned char>(inputBuffer[inputPosition++]);
    }
    return true;
}

void appendInt(std::string &out, int value) {
    char digits[12];
    int count = 0;
    do {
        digits[count++] = static_cast<char>('0' + value % 10);
        value /= 10;
    } while (value > 0);
    while (count > 0) {
        out.push_back(digits[--count]);
    }
}

}

int main() {
    int testCount = 0;
    if (!readInt(testCount)) {
        return 0;
    }
    std::string output;
    std::vector<int> edgeStart;
    std::vector<int> edges;
    std::vector<int> reverseStart;
    std::vector<int> reverseEdges;
    std::vector<int> distance;
    std::vector<int> order;
    std::vector<int> cursor;
    for (int test = 0; test < testCount; ++test) {
        int n = 0;
        if (!readInt(n)) {
            return 0;
        }
        edgeStart.assign(n + 1, 0);
        edges.clear();
        for (int box = 1; box < n; ++box) {
            int m = 0;
            if (!readInt(m)) {
                return 0;
            }
            edgeStart[box] = static_cast<int>(edges.size());
            for (int k = 0; k < m; ++k) {
                int target = 0;
                if (!readInt(target)) {
                    return 0;
                }
                edges.push_back(target);
            }
        }
        edgeStart[n] = static_cast<int>(edges.size());
        for (int box = 1; box < n; ++box) {
            std::sort(edges.begin() + edgeStart[box], edges.begin() + edgeStart[box + 1]);
        }
        const int edgeCount = static_cast<int>(edges.size());
        reverseStart.assign(n + 2, 0);
        for (int index = 0; index < edgeCount; ++index) {
            ++reverseStart[edges[index] + 1];
        }
        for (int box = 1; box <= n + 1; ++box) {
            reverseStart[box] += reverseStart[box - 1];
        }
        reverseEdges.resize(edgeCount);
        cursor.assign(n + 1, 0);
        for (int box = 1; box <= n; ++box) {
            cursor[box] = reverseStart[box];
        }
        for (int box = 1; box < n; ++box) {
            for (int index = edgeStart[box]; index < edgeStart[box + 1]; ++index) {
                reverseEdges[cursor[edges[index]]++] = box;
            }
        }
        distance.assign(n + 1, -1);
        order.assign(n, 0);
        int head = 0;
        int tail = 0;
        distance[n] = 0;
        order[tail++] = n;
        while (head < tail) {
            const int current = order[head++];
            for (int index = reverseStart[current]; index < reverseStart[current + 1]; ++index) {
                const int source = reverseEdges[index];
                if (distance[source] < 0) {
                    distance[source] = distance[current] + 1;
                    order[tail++] = source;
                }
            }
        }
        if (distance[1] < 0) {
            output.append("-1\n\n");
        } else {
            appendInt(output, distance[1]);
            output.push_back('\n');
            int current = 1;
            appendInt(output, current);
            while (distance[current] > 1) {
                for (int index = edgeStart[current]; index < edgeStart[current + 1]; ++index) {
                    const int next = edges[index];
                    if (distance[next] == distance[current] - 1) {
                        current = next;
                        break;
                    }
                }
                output.push_back(' ');
                appendInt(output, current);
            }
            output.append("\n\n");
        }
    }
    std::fwrite(output.data(), 1, output.size(), stdout);
    return 0;
}
