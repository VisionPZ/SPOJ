#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

namespace {

const long long infiniteCost = 1000000000000000000LL;
const int flushBlockBytes = 1 << 17;
const int loadStride = 1001;
const int maxFloors = 32;

char *inputCursor = nullptr;
char *inputEnd = nullptr;

void readWholeInput(std::vector<char> &storage) {
    char block[1 << 16];
    size_t got;
    while ((got = fread(block, 1, sizeof(block), stdin)) > 0) {
        storage.insert(storage.end(), block, block + got);
    }
}

long long nextInteger() {
    while (inputCursor < inputEnd && (*inputCursor < '0' || *inputCursor > '9')) {
        ++inputCursor;
    }
    long long value = 0;
    while (inputCursor < inputEnd && *inputCursor >= '0' && *inputCursor <= '9') {
        value = value * 10 + (*inputCursor - '0');
        ++inputCursor;
    }
    return value;
}

char outputBlock[flushBlockBytes];
int outputUsed = 0;

void flushOutput() {
    if (outputUsed > 0) {
        fwrite(outputBlock, 1, outputUsed, stdout);
        outputUsed = 0;
    }
}

void writeInteger(long long value) {
    if (outputUsed > flushBlockBytes - 32) {
        flushOutput();
    }
    char digits[24];
    int digitCount = 0;
    if (value == 0) {
        digits[digitCount++] = '0';
    } else {
        while (value > 0) {
            digits[digitCount++] = char('0' + int(value % 10));
            value /= 10;
        }
    }
    while (digitCount > 0) {
        outputBlock[outputUsed++] = digits[--digitCount];
    }
}

}

int main() {
    std::vector<char> inputStorage;
    readWholeInput(inputStorage);
    if (inputStorage.empty()) {
        return 0;
    }
    inputCursor = inputStorage.data();
    inputEnd = inputStorage.data() + inputStorage.size();

    std::vector<long long> elevatorA(maxFloors);
    std::vector<long long> elevatorB(maxFloors);
    std::vector<long long> peoplePrefix(maxFloors);
    std::vector<long long> sameState(loadStride);
    std::vector<long long> currentA(size_t(maxFloors) * loadStride, infiniteCost);
    std::vector<long long> currentB(size_t(maxFloors) * loadStride, infiniteCost);
    std::vector<long long> nextA(size_t(maxFloors) * loadStride, infiniteCost);
    std::vector<long long> nextB(size_t(maxFloors) * loadStride, infiniteCost);
    std::vector<long long> onlyA(maxFloors, infiniteCost);
    std::vector<long long> onlyB(maxFloors, infiniteCost);

    int caseCount = int(nextInteger());
    for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
        int floorCount = int(nextInteger());
        for (int floor = 0; floor <= floorCount; ++floor) {
            elevatorA[floor] = nextInteger();
        }
        for (int floor = 0; floor <= floorCount; ++floor) {
            elevatorB[floor] = nextInteger();
        }
        peoplePrefix[0] = 0;
        for (int floor = 0; floor < floorCount; ++floor) {
            peoplePrefix[floor + 1] = peoplePrefix[floor] + nextInteger();
        }
        long long totalPeople = peoplePrefix[floorCount];

        for (long long loadA = 0; loadA <= peoplePrefix[1]; ++loadA) {
            sameState[loadA] = 0;
        }
        for (int floor = 0; floor < floorCount; ++floor) {
            onlyA[floor] = infiniteCost;
            onlyB[floor] = infiniteCost;
        }
        onlyA[0] = 0;
        onlyB[0] = 0;

        for (int floor = 1; floor < floorCount; ++floor) {
            long long before = peoplePrefix[floor];
            long long here = peoplePrefix[floor + 1] - peoplePrefix[floor];
            long long after = peoplePrefix[floor + 1];
            int stepA = int(elevatorA[floor - 1] ^ elevatorA[floor]);
            int stepB = int(elevatorB[floor - 1] ^ elevatorB[floor]);

            for (int row = 0; row < floor; ++row) {
                long long *rowA = nextA.data() + size_t(row) * loadStride;
                long long *rowB = nextB.data() + size_t(row) * loadStride;
                for (long long loadA = 0; loadA <= after; ++loadA) {
                    rowA[loadA] = infiniteCost;
                    rowB[loadA] = infiniteCost;
                }
            }
            long long bestBoth = infiniteCost;

            {
                long long *rowA = nextA.data() + size_t(floor - 1) * loadStride;
                long long *rowB = nextB.data() + size_t(floor - 1) * loadStride;
                for (long long loadA = 0; loadA <= before; ++loadA) {
                    long long cost = sameState[loadA];
                    if (cost >= infiniteCost) {
                        continue;
                    }
                    long long loadB = before - loadA;
                    long long movedA = cost + (stepA ^ loadA);
                    long long movedB = cost + (stepB ^ loadB);
                    long long both = movedA + (stepB ^ loadB);
                    if (both < bestBoth) {
                        bestBoth = both;
                    }
                    if (movedA < rowA[loadA + here]) {
                        rowA[loadA + here] = movedA;
                    }
                    if (movedB < rowB[loadA]) {
                        rowB[loadA] = movedB;
                    }
                }
            }

            for (int otherStop = 0; otherStop < floor - 1; ++otherStop) {
                long long *table = currentA.data() + size_t(otherStop) * loadStride;
                long long *rowA = nextA.data() + size_t(otherStop) * loadStride;
                long long *rowB = nextB.data() + size_t(floor - 1) * loadStride;
                int legB = int(elevatorB[otherStop] ^ elevatorB[floor]);
                for (long long loadA = 0; loadA <= before; ++loadA) {
                    long long cost = table[loadA];
                    if (cost >= infiniteCost) {
                        continue;
                    }
                    long long loadB = before - loadA;
                    long long movedA = cost + (stepA ^ loadA);
                    long long both = movedA + (legB ^ loadB);
                    if (both < bestBoth) {
                        bestBoth = both;
                    }
                    if (movedA < rowA[loadA + here]) {
                        rowA[loadA + here] = movedA;
                    }
                    long long movedB = cost + (legB ^ loadB);
                    if (movedB < rowB[loadA]) {
                        rowB[loadA] = movedB;
                    }
                }
            }

            for (int otherStop = 0; otherStop < floor - 1; ++otherStop) {
                long long *table = currentB.data() + size_t(otherStop) * loadStride;
                long long *rowA = nextA.data() + size_t(floor - 1) * loadStride;
                long long *rowB = nextB.data() + size_t(otherStop) * loadStride;
                int legA = int(elevatorA[otherStop] ^ elevatorA[floor]);
                for (long long loadA = 0; loadA <= before; ++loadA) {
                    long long cost = table[loadA];
                    if (cost >= infiniteCost) {
                        continue;
                    }
                    long long loadB = before - loadA;
                    long long movedA = cost + (legA ^ loadA);
                    long long both = movedA + (stepB ^ loadB);
                    if (both < bestBoth) {
                        bestBoth = both;
                    }
                    if (movedA < rowA[loadA + here]) {
                        rowA[loadA + here] = movedA;
                    }
                    long long movedB = cost + (stepB ^ loadB);
                    if (movedB < rowB[loadA]) {
                        rowB[loadA] = movedB;
                    }
                }
            }

            long long bestOnlyA = infiniteCost;
            long long bestOnlyB = infiniteCost;
            if (onlyA[floor - 1] < infiniteCost) {
                bestOnlyA = onlyA[floor - 1] + ((elevatorA[floor - 1] ^ elevatorA[floor]) ^ before);
            }
            if (onlyB[floor - 1] < infiniteCost) {
                bestOnlyB = onlyB[floor - 1] + ((elevatorB[floor - 1] ^ elevatorB[floor]) ^ before);
            }
            if (bestBoth < bestOnlyA) {
                bestOnlyA = bestBoth;
            }
            if (bestBoth < bestOnlyB) {
                bestOnlyB = bestBoth;
            }
            onlyA[floor] = bestOnlyA;
            onlyB[floor] = bestOnlyB;

            for (long long loadA = 0; loadA <= after; ++loadA) {
                sameState[loadA] = bestBoth;
            }
            currentA.swap(nextA);
            currentB.swap(nextB);
        }

        int topFloor = floorCount - 1;
        int finalStepA = int(elevatorA[topFloor] ^ elevatorA[floorCount]);
        int finalStepB = int(elevatorB[topFloor] ^ elevatorB[floorCount]);
        long long answer = infiniteCost;
        if (onlyA[topFloor] < infiniteCost) {
            long long candidate = onlyA[topFloor] +
                ((elevatorA[topFloor] ^ elevatorA[floorCount]) ^ totalPeople);
            if (candidate < answer) {
                answer = candidate;
            }
        }
        if (onlyB[topFloor] < infiniteCost) {
            long long candidate = onlyB[topFloor] +
                ((elevatorB[topFloor] ^ elevatorB[floorCount]) ^ totalPeople);
            if (candidate < answer) {
                answer = candidate;
            }
        }
        for (long long loadA = 0; loadA <= totalPeople; ++loadA) {
            long long cost = sameState[loadA];
            if (cost >= infiniteCost) {
                continue;
            }
            long long candidate = cost + (finalStepA ^ loadA) +
                (finalStepB ^ (totalPeople - loadA));
            if (candidate < answer) {
                answer = candidate;
            }
        }
        for (int otherStop = 0; otherStop < topFloor; ++otherStop) {
            long long *tableA = currentA.data() + size_t(otherStop) * loadStride;
            int legB = int(elevatorB[otherStop] ^ elevatorB[floorCount]);
            for (long long loadA = 0; loadA <= totalPeople; ++loadA) {
                long long cost = tableA[loadA];
                if (cost >= infiniteCost) {
                    continue;
                }
                long long candidate = cost + (finalStepA ^ loadA) +
                    (legB ^ (totalPeople - loadA));
                if (candidate < answer) {
                    answer = candidate;
                }
            }
            long long *tableB = currentB.data() + size_t(otherStop) * loadStride;
            int legA = int(elevatorA[otherStop] ^ elevatorA[floorCount]);
            for (long long loadA = 0; loadA <= totalPeople; ++loadA) {
                long long cost = tableB[loadA];
                if (cost >= infiniteCost) {
                    continue;
                }
                long long candidate = cost + (legA ^ loadA) +
                    (finalStepB ^ (totalPeople - loadA));
                if (candidate < answer) {
                    answer = candidate;
                }
            }
        }
        writeInteger(answer);
        outputBlock[outputUsed++] = '\n';
    }
    flushOutput();
    return 0;
}
