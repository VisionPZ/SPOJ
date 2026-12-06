#include <cstdio>
#include <vector>
#include <algorithm>
#include <climits>

int main() {
    const int initialBufferSize = 1 << 18;
    std::vector<char> inputData(initialBufferSize);
    size_t inputLength = 0;
    while (true) {
        size_t bytesRead = fread(inputData.data() + inputLength, 1, inputData.size() - inputLength, stdin);
        inputLength += bytesRead;
        if (bytesRead < inputData.size() - inputLength + bytesRead) break;
        if (inputData.size() >= (1 << 22)) break;
        inputData.resize(inputData.size() * 2);
    }
    size_t readPos = 0;

    auto nextInt = [&]() -> int {
        while (readPos < inputLength && (inputData[readPos] < '0' || inputData[readPos] > '9')) {
            ++readPos;
        }
        int value = 0;
        while (readPos < inputLength && inputData[readPos] >= '0' && inputData[readPos] <= '9') {
            value = value * 10 + (inputData[readPos] - '0');
            ++readPos;
        }
        return value;
    };

    int testCases = nextInt();
    char outputBuffer[1048576];
    size_t writePos = 0;

    auto flushOutput = [&]() {
        fwrite(outputBuffer, 1, writePos, stdout);
        writePos = 0;
    };

    auto writeInt = [&](int value) {
        if (value == -1) {
            outputBuffer[writePos++] = '-';
            outputBuffer[writePos++] = '1';
            return;
        }
        char temp[12];
        int tempPos = 0;
        if (value == 0) {
            temp[tempPos++] = '0';
        } else {
            while (value > 0) {
                temp[tempPos++] = '0' + (value % 10);
                value /= 10;
            }
        }
        for (int i = tempPos - 1; i >= 0; --i) {
            outputBuffer[writePos++] = temp[i];
        }
    };

    while (testCases--) {
        int stationCount = nextInt();
        int timeLimit = nextInt();

        std::vector<std::vector<int>> travelTime(stationCount, std::vector<int>(stationCount));
        for (int i = 0; i < stationCount; ++i) {
            for (int j = 0; j < stationCount; ++j) {
                travelTime[i][j] = nextInt();
            }
        }

        std::vector<std::vector<int>> travelRisk(stationCount, std::vector<int>(stationCount));
        for (int i = 0; i < stationCount; ++i) {
            for (int j = 0; j < stationCount; ++j) {
                travelRisk[i][j] = nextInt();
            }
        }

        const int infiniteRisk = 1000000000;
        std::vector<std::vector<int>> bestRisk(timeLimit + 1, std::vector<int>(stationCount, infiniteRisk));
        bestRisk[0][0] = 0;

        for (int currentTime = 0; currentTime <= timeLimit; ++currentTime) {
            for (int currentStation = 0; currentStation < stationCount; ++currentStation) {
                int currentRisk = bestRisk[currentTime][currentStation];
                if (currentRisk >= infiniteRisk) continue;
                for (int nextStation = 0; nextStation < stationCount; ++nextStation) {
                    int moveTime = travelTime[currentStation][nextStation];
                    int nextTime = currentTime + moveTime;
                    if (nextTime > timeLimit) continue;
                    int nextRisk = currentRisk + travelRisk[currentStation][nextStation];
                    if (nextRisk < bestRisk[nextTime][nextStation]) {
                        bestRisk[nextTime][nextStation] = nextRisk;
                    }
                }
            }
        }

        int minimumRisk = infiniteRisk;
        int minimumTime = timeLimit;
        for (int t = 0; t <= timeLimit; ++t) {
            if (bestRisk[t][stationCount - 1] < minimumRisk) {
                minimumRisk = bestRisk[t][stationCount - 1];
                minimumTime = t;
            }
        }

        if (minimumRisk >= infiniteRisk) {
            writeInt(-1);
        } else {
            writeInt(minimumRisk);
            outputBuffer[writePos++] = ' ';
            writeInt(minimumTime);
        }
        outputBuffer[writePos++] = '\n';

        if (writePos > 1000000) {
            flushOutput();
        }
    }

    flushOutput();
    return 0;
}