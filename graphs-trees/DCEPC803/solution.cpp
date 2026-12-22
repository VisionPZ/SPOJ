#include <cstdio>
#include <vector>

const int maxPlaces = 20;
const int maxDirectDistance = 100;
const int infiniteDistance = 100000000;
const size_t readChunkBytes = 1u << 16;

struct FastReader {
    std::vector<char> inputData;
    size_t scanPos;

    FastReader() : scanPos(0) {
        char chunk[readChunkBytes];
        size_t bytesRead = 0;
        while ((bytesRead = std::fread(chunk, 1, readChunkBytes, stdin)) > 0) {
            inputData.insert(inputData.end(), chunk, chunk + bytesRead);
        }
    }

    int nextInt() {
        size_t totalBytes = inputData.size();
        while (scanPos < totalBytes) {
            char current = inputData[scanPos];
            if (current == '-' || (current >= '0' && current <= '9')) {
                break;
            }
            ++scanPos;
        }
        int sign = 1;
        if (scanPos < totalBytes && inputData[scanPos] == '-') {
            sign = -1;
            ++scanPos;
        }
        int value = 0;
        while (scanPos < totalBytes) {
            char current = inputData[scanPos];
            if (current < '0' || current > '9') {
                break;
            }
            value = value * 10 + (current - '0');
            ++scanPos;
        }
        return sign * value;
    }
};

void computeShortestWithoutMissing(
    int placeCount,
    int distWithoutEdge[maxPlaces][maxPlaces]
) {
    for (int mid = 0; mid < placeCount; ++mid) {
        for (int src = 0; src < placeCount; ++src) {
            int firstLeg = distWithoutEdge[src][mid];
            if (firstLeg >= infiniteDistance) {
                continue;
            }
            for (int dst = 0; dst < placeCount; ++dst) {
                int secondLeg = distWithoutEdge[mid][dst];
                if (secondLeg >= infiniteDistance) {
                    continue;
                }
                int candidate = firstLeg + secondLeg;
                if (candidate < distWithoutEdge[src][dst]) {
                    distWithoutEdge[src][dst] = candidate;
                }
            }
        }
    }
}

int countValidMissingWeights(
    int placeCount,
    int missingRow,
    int missingCol,
    int distWithoutEdge[maxPlaces][maxPlaces],
    int shortestDistance[maxPlaces][maxPlaces]
) {
    if (missingRow < 0 || missingCol < 0) {
        return 0;
    }
    int lowerBound = 0;
    int upperBound = maxDirectDistance;
    for (int src = 0; src < placeCount; ++src) {
        int toMissing = distWithoutEdge[src][missingRow];
        for (int dst = 0; dst < placeCount; ++dst) {
            int baseDist = distWithoutEdge[src][dst];
            int targetDist = shortestDistance[src][dst];
            if (baseDist < targetDist) {
                return 0;
            }
            int fromMissing = distWithoutEdge[missingCol][dst];
            bool hasViaPath = (toMissing < infiniteDistance && fromMissing < infiniteDistance);
            int viaBase = hasViaPath ? (toMissing + fromMissing) : infiniteDistance;
            if (baseDist == targetDist) {
                if (hasViaPath) {
                    int minWeight = targetDist - viaBase;
                    if (minWeight > lowerBound) {
                        lowerBound = minWeight;
                    }
                }
            } else {
                if (!hasViaPath) {
                    return 0;
                }
                int exactWeight = targetDist - viaBase;
                if (exactWeight > lowerBound) {
                    lowerBound = exactWeight;
                }
                if (exactWeight < upperBound) {
                    upperBound = exactWeight;
                }
            }
        }
    }
    if (lowerBound > upperBound) {
        return 0;
    }
    return upperBound - lowerBound + 1;
}

void writeIntLine(int value) {
    char outputBuffer[16];
    int digitCount = 0;
    if (value == 0) {
        outputBuffer[digitCount++] = '0';
    } else {
        char reversedDigits[16];
        int remaining = value;
        while (remaining > 0) {
            reversedDigits[digitCount++] = static_cast<char>('0' + (remaining % 10));
            remaining /= 10;
        }
        for (int i = 0; i < digitCount / 2; ++i) {
            char swapChar = reversedDigits[i];
            reversedDigits[i] = reversedDigits[digitCount - 1 - i];
            reversedDigits[digitCount - 1 - i] = swapChar;
        }
        for (int i = 0; i < digitCount; ++i) {
            outputBuffer[i] = reversedDigits[i];
        }
    }
    outputBuffer[digitCount++] = '\n';
    std::fwrite(outputBuffer, 1, static_cast<size_t>(digitCount), stdout);
}

int main() {
    FastReader reader;
    int placeCount = reader.nextInt();
    int distWithoutEdge[maxPlaces][maxPlaces];
    int shortestDistance[maxPlaces][maxPlaces];
    int missingRow = -1;
    int missingCol = -1;
    for (int row = 0; row < placeCount; ++row) {
        for (int col = 0; col < placeCount; ++col) {
            int entry = reader.nextInt();
            if (entry == -1) {
                missingRow = row;
                missingCol = col;
                distWithoutEdge[row][col] = (row == col) ? 0 : infiniteDistance;
            } else {
                distWithoutEdge[row][col] = entry;
            }
        }
    }
    for (int row = 0; row < placeCount; ++row) {
        for (int col = 0; col < placeCount; ++col) {
            shortestDistance[row][col] = reader.nextInt();
        }
    }
    computeShortestWithoutMissing(placeCount, distWithoutEdge);
    int answer = countValidMissingWeights(
        placeCount,
        missingRow,
        missingCol,
        distWithoutEdge,
        shortestDistance
    );
    writeIntLine(answer);
    return 0;
}
