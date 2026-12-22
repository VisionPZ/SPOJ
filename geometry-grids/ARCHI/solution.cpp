#include <cstdio>
#include <cctype>
#include <string>
#include <vector>
#include <algorithm>

typedef unsigned __int128 u128;

static std::string inputData;
static size_t scanPos = 0;

static bool nextToken(std::string &token) {
    while (scanPos < inputData.size() && std::isspace((unsigned char)inputData[scanPos])) scanPos++;
    if (scanPos >= inputData.size()) return false;
    size_t start = scanPos;
    while (scanPos < inputData.size() && !std::isspace((unsigned char)inputData[scanPos])) scanPos++;
    token.assign(inputData, start, scanPos - start);
    return true;
}

static u128 parseBase26(const std::string &token) {
    u128 value = 0;
    for (char ch : token) value = value * 26 + (u128)(ch - 'A');
    return value;
}

static int parseDecimal(const std::string &token) {
    int value = 0;
    for (char ch : token) value = value * 10 + (ch - '0');
    return value;
}

struct Wall {
    u128 x1, y1, x2, y2;
};

int main() {
    char chunk[1 << 16];
    size_t got;
    while ((got = fread(chunk, 1, sizeof chunk, stdin)) > 0) inputData.append(chunk, got);

    std::vector<Wall> walls;
    std::string token;
    std::string outputBuffer;

    while (true) {
        if (!nextToken(token)) break;
        u128 side = parseBase26(token);
        if (!nextToken(token)) break;
        int wallCount = parseDecimal(token);
        if (side == 0 && wallCount == 0) break;

        walls.clear();
        for (int wallIndex = 0; wallIndex < wallCount; wallIndex++) {
            Wall wall;
            nextToken(token); wall.x1 = parseBase26(token);
            nextToken(token); wall.y1 = parseBase26(token);
            nextToken(token); wall.x2 = parseBase26(token);
            nextToken(token); wall.y2 = parseBase26(token);
            walls.push_back(wall);
        }

        if (side == 0) {
            outputBuffer += "0\n";
            continue;
        }

        std::vector<u128> xBreaks;
        std::vector<u128> yBreaks;
        xBreaks.push_back(0); xBreaks.push_back(side);
        yBreaks.push_back(0); yBreaks.push_back(side);
        for (const Wall &wall : walls) {
            xBreaks.push_back(wall.x1); xBreaks.push_back(wall.x1 + 1);
            xBreaks.push_back(wall.x2); xBreaks.push_back(wall.x2 + 1);
            yBreaks.push_back(wall.y1); yBreaks.push_back(wall.y1 + 1);
            yBreaks.push_back(wall.y2); yBreaks.push_back(wall.y2 + 1);
        }
        std::sort(xBreaks.begin(), xBreaks.end());
        xBreaks.erase(std::unique(xBreaks.begin(), xBreaks.end()), xBreaks.end());
        std::sort(yBreaks.begin(), yBreaks.end());
        yBreaks.erase(std::unique(yBreaks.begin(), yBreaks.end()), yBreaks.end());

        int columnCount = (int)xBreaks.size() - 1;
        int rowCount = (int)yBreaks.size() - 1;
        std::vector<unsigned char> blocked((size_t)rowCount * columnCount, 0);

        auto columnIndex = [&](u128 value) {
            return (int)(std::lower_bound(xBreaks.begin(), xBreaks.end(), value) - xBreaks.begin());
        };
        auto rowIndex = [&](u128 value) {
            return (int)(std::lower_bound(yBreaks.begin(), yBreaks.end(), value) - yBreaks.begin());
        };

        for (const Wall &wall : walls) {
            if (wall.y1 == wall.y2) {
                int row = rowIndex(wall.y1);
                int firstColumn = columnIndex(std::min(wall.x1, wall.x2));
                int lastColumn = columnIndex(std::max(wall.x1, wall.x2) + 1);
                for (int column = firstColumn; column < lastColumn; column++)
                    blocked[(size_t)row * columnCount + column] = 1;
            } else {
                int column = columnIndex(wall.x1);
                int firstRow = rowIndex(std::min(wall.y1, wall.y2));
                int lastRow = rowIndex(std::max(wall.y1, wall.y2) + 1);
                for (int row = firstRow; row < lastRow; row++)
                    blocked[(size_t)row * columnCount + column] = 1;
            }
        }

        std::vector<unsigned char> visited(((size_t)rowCount * columnCount + 7) / 8, 0);
        std::vector<int> queue;
        queue.reserve((size_t)rowCount * columnCount);
        int rooms = 0;
        for (int start = 0; start < rowCount * columnCount; start++) {
            if (blocked[start]) continue;
            if ((visited[start >> 3] >> (start & 7)) & 1) continue;
            rooms++;
            queue.clear();
            queue.push_back(start);
            visited[start >> 3] |= (unsigned char)(1 << (start & 7));
            for (size_t head = 0; head < queue.size(); head++) {
                int cell = queue[head];
                int cellRow = cell / columnCount;
                int cellColumn = cell % columnCount;
                int neighbors[4];
                int neighborCount = 0;
                if (cellRow > 0) neighbors[neighborCount++] = cell - columnCount;
                if (cellRow + 1 < rowCount) neighbors[neighborCount++] = cell + columnCount;
                if (cellColumn > 0) neighbors[neighborCount++] = cell - 1;
                if (cellColumn + 1 < columnCount) neighbors[neighborCount++] = cell + 1;
                for (int neighborIndex = 0; neighborIndex < neighborCount; neighborIndex++) {
                    int next = neighbors[neighborIndex];
                    if (blocked[next]) continue;
                    if ((visited[next >> 3] >> (next & 7)) & 1) continue;
                    visited[next >> 3] |= (unsigned char)(1 << (next & 7));
                    queue.push_back(next);
                }
            }
        }

        outputBuffer += std::to_string(rooms);
        outputBuffer += '\n';
        if (outputBuffer.size() >= (1 << 16)) {
            fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
            outputBuffer.clear();
        }
    }
    fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    return 0;
}
