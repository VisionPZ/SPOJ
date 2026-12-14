#include <charconv>
#include <cstdio>
#include <iterator>
#include <set>
#include <string>

namespace {

char inputBuffer[1 << 16];
int inputPosition = 0;
int inputLength = 0;

bool refill() {
    inputPosition = 0;
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
    return inputLength > 0;
}

int readInt() {
    while (true) {
        if (inputPosition == inputLength && !refill()) {
            return -1;
        }
        char current = inputBuffer[inputPosition];
        if (current == ' ' || current == '\n' || current == '\r' || current == '\t') {
            ++inputPosition;
            continue;
        }
        break;
    }
    int value = 0;
    while (true) {
        if (inputPosition == inputLength && !refill()) {
            break;
        }
        char current = inputBuffer[inputPosition];
        if (current < '0' || current > '9') {
            break;
        }
        value = value * 10 + (current - '0');
        ++inputPosition;
    }
    return value;
}

}

int main() {
    int testCount = readInt();
    std::string output;
    output.reserve(1 << 22);
    char line[24];
    while (testCount-- > 0) {
        int width = readInt();
        int height = readInt();
        int queryCount = readInt();
        if (width < 0 || height < 0 || queryCount < 0) {
            return 0;
        }
        std::set<int> verticalCuts;
        std::set<int> horizontalCuts;
        std::multiset<int> verticalGaps;
        std::multiset<int> horizontalGaps;
        verticalCuts.insert(0);
        verticalCuts.insert(width);
        verticalGaps.insert(width);
        horizontalCuts.insert(0);
        horizontalCuts.insert(height);
        horizontalGaps.insert(height);
        while (queryCount-- > 0) {
            int type = readInt();
            int coordinate = readInt();
            std::set<int> &cuts = type == 0 ? verticalCuts : horizontalCuts;
            std::multiset<int> &gaps = type == 0 ? verticalGaps : horizontalGaps;
            std::set<int>::iterator position = cuts.lower_bound(coordinate);
            if (position == cuts.end() || *position != coordinate) {
                int high = *position;
                int low = *std::prev(position);
                gaps.erase(gaps.find(high - low));
                gaps.insert(coordinate - low);
                gaps.insert(high - coordinate);
                cuts.insert(position, coordinate);
            }
            long long area = static_cast<long long>(*verticalGaps.rbegin()) *
                             static_cast<long long>(*horizontalGaps.rbegin());
            std::to_chars_result written = std::to_chars(line, line + sizeof(line), area);
            *written.ptr = '\n';
            output.append(line, static_cast<std::size_t>(written.ptr - line + 1));
        }
    }
    std::size_t written = std::fwrite(output.data(), 1, output.size(), stdout);
    return written == output.size() ? 0 : 1;
}
