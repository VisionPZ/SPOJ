#include <cstdio>
#include <string>
#include <vector>

int main() {
    std::string inputData;
    char readBuffer[1 << 16];
    size_t readCount;
    while ((readCount = fread(readBuffer, 1, sizeof readBuffer, stdin)) > 0) {
        inputData.append(readBuffer, readCount);
    }

    size_t scanPos = 0;

    auto nextInt = [&]() {
        while (scanPos < inputData.size()
               && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
            ++scanPos;
        }
        int value = 0;
        while (scanPos < inputData.size()
               && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
            value = value * 10 + (inputData[scanPos] - '0');
            ++scanPos;
        }
        return value;
    };

    int villageCount = nextInt();
    int oldCapital = nextInt();
    int newCapital = nextInt();

    std::vector<std::vector<int>> adjacency(villageCount + 1);
    for (int village = 1; village <= villageCount; ++village) {
        if (village == oldCapital) {
            continue;
        }
        int oldParent = nextInt();
        adjacency[village].push_back(oldParent);
        adjacency[oldParent].push_back(village);
    }

    std::vector<int> newParent(villageCount + 1);
    std::vector<int> queue(villageCount);
    int queueHead = 0;
    int queueTail = 0;
    newParent[newCapital] = -1;
    queue[queueTail] = newCapital;
    ++queueTail;
    while (queueHead < queueTail) {
        int village = queue[queueHead];
        ++queueHead;
        for (int neighbor : adjacency[village]) {
            if (newParent[neighbor] == 0) {
                newParent[neighbor] = village;
                queue[queueTail] = neighbor;
                ++queueTail;
            }
        }
    }

    std::string outputBuffer;
    bool firstOutput = true;
    for (int village = 1; village <= villageCount; ++village) {
        if (village == newCapital) {
            continue;
        }
        if (firstOutput) {
            firstOutput = false;
        } else {
            outputBuffer.push_back(' ');
        }
        outputBuffer += std::to_string(newParent[village]);
    }
    outputBuffer.push_back('\n');
    fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    return 0;
}
