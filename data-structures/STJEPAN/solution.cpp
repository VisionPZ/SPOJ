#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <vector>

using namespace std;
using Int = long long;

static const Int infinityValue = (Int)4e18;

struct Line {
    int slope;
    int intercept;
};

struct NodeState {
    int lineStart;
    int leftSize;
    int rightSize;
    int leftPointer;
    int rightPointer;
};

static vector<Int> generateSequence(const Int parameters[4], int count) {
    vector<Int> values(count);
    Int currentValue = parameters[0];
    for (int index = 0; index < count; ++index) {
        currentValue = 1 + (currentValue * parameters[1] + parameters[2]) % parameters[3];
        values[index] = currentValue;
    }
    return values;
}

static int firstAtLeast(const vector<Int>& values, Int key) {
    return int(lower_bound(values.begin(), values.end(), key) - values.begin());
}

static int firstAbove(const vector<Int>& values, Int key) {
    return int(upper_bound(values.begin(), values.end(), key) - values.begin());
}

static int buildHull(const vector<int>& sourcePool, vector<Line>& destination,
                     int segmentOffset, int segmentCount, bool useNegativePosition,
                     const vector<Int>& machineTime, const vector<Int>& machinePosition) {
    int hullLength = 0;
    for (int entry = segmentOffset; entry < segmentOffset + segmentCount; ++entry) {
        int machine = sourcePool[entry];
        int slope = int(machineTime[machine]);
        int intercept = int(useNegativePosition ? -machinePosition[machine]
                                                : machinePosition[machine]);
        bool keepLine = true;
        while (hullLength > 0) {
            const Line& last = destination[segmentOffset + hullLength - 1];
            if (slope != last.slope) break;
            if (intercept >= last.intercept) {
                keepLine = false;
                break;
            }
            --hullLength;
        }
        if (!keepLine) continue;
        while (hullLength >= 2) {
            const Line& first = destination[segmentOffset + hullLength - 2];
            const Line& second = destination[segmentOffset + hullLength - 1];
            if (((Int)first.intercept - second.intercept) * (slope - second.slope) <=
                ((Int)second.intercept - intercept) * (second.slope - first.slope)) {
                --hullLength;
            } else {
                break;
            }
        }
        destination[segmentOffset + hullLength] = Line{slope, intercept};
        ++hullLength;
    }
    return hullLength;
}

int main() {
    int machineCount = 0;
    int touristCount = 0;
    if (scanf("%d %d", &machineCount, &touristCount) != 2) return 0;
    Int generatorParameters[5][4];
    for (int arrayIndex = 0; arrayIndex < 5; ++arrayIndex) {
        for (int parameterIndex = 0; parameterIndex < 4; ++parameterIndex) {
            if (scanf("%lld", &generatorParameters[arrayIndex][parameterIndex]) != 1) return 0;
        }
    }

    vector<Int> machinePosition = generateSequence(generatorParameters[0], machineCount);
    vector<Int> machineTime = generateSequence(generatorParameters[1], machineCount);
    vector<Int> touristPosition = generateSequence(generatorParameters[2], touristCount);
    vector<Int> touristLiters = generateSequence(generatorParameters[3], touristCount);
    vector<Int> touristWalk = generateSequence(generatorParameters[4], touristCount);

    vector<int> orderByPosition(machineCount);
    vector<int> orderByTime(machineCount);
    for (int index = 0; index < machineCount; ++index) {
        orderByPosition[index] = index;
        orderByTime[index] = index;
    }
    sort(orderByPosition.begin(), orderByPosition.end(), [&](int leftIndex, int rightIndex) {
        if (machinePosition[leftIndex] != machinePosition[rightIndex])
            return machinePosition[leftIndex] < machinePosition[rightIndex];
        return machineTime[leftIndex] < machineTime[rightIndex];
    });
    sort(orderByTime.begin(), orderByTime.end(), [&](int leftIndex, int rightIndex) {
        if (machineTime[leftIndex] != machineTime[rightIndex])
            return machineTime[leftIndex] < machineTime[rightIndex];
        return machinePosition[leftIndex] < machinePosition[rightIndex];
    });

    vector<Int> sortedPosition(machineCount);
    vector<int> leafOf(machineCount);
    for (int rank = 0; rank < machineCount; ++rank) {
        sortedPosition[rank] = machinePosition[orderByPosition[rank]];
        leafOf[orderByPosition[rank]] = rank;
    }

    int segmentBase = 1;
    while (segmentBase < machineCount) segmentBase <<= 1;
    int nodeCount = segmentBase << 1;

    vector<int> lineCount(nodeCount, 0);
    for (int timeRank = 0; timeRank < machineCount; ++timeRank) {
        int machine = orderByTime[timeRank];
        for (int node = segmentBase + leafOf[machine]; node >= 1; node >>= 1) ++lineCount[node];
    }
    vector<int> lineOffset(nodeCount + 1, 0);
    for (int node = 0; node < nodeCount; ++node) lineOffset[node + 1] = lineOffset[node] + lineCount[node];
    vector<int> lineCursor(lineOffset.begin(), lineOffset.end() - 1);
    vector<int> linePool(lineOffset[nodeCount]);
    for (int timeRank = 0; timeRank < machineCount; ++timeRank) {
        int machine = orderByTime[timeRank];
        for (int node = segmentBase + leafOf[machine]; node >= 1; node >>= 1)
            linePool[lineCursor[node]++] = machine;
    }

    vector<Line> leftHull(linePool.size());
    vector<Line> rightHull(linePool.size());
    vector<NodeState> state(nodeCount);
    for (int node = 1; node < nodeCount; ++node) {
        state[node].lineStart = lineOffset[node];
        if (lineCount[node] == 0) continue;
        state[node].leftSize = buildHull(linePool, leftHull, lineOffset[node], lineCount[node],
                                         true, machineTime, machinePosition);
        state[node].rightSize = buildHull(linePool, rightHull, lineOffset[node], lineCount[node],
                                         false, machineTime, machinePosition);
    }

    vector<int> queryOrder(touristCount);
    for (int query = 0; query < touristCount; ++query) queryOrder[query] = query;
    sort(queryOrder.begin(), queryOrder.end(), [&](int leftQuery, int rightQuery) {
        if (touristLiters[leftQuery] != touristLiters[rightQuery])
            return touristLiters[leftQuery] > touristLiters[rightQuery];
        return leftQuery < rightQuery;
    });

    auto hullValue = [&](const vector<Line>& hull, int hullLength,
                         int& pointer, int hullStart, Int liters) -> Int {
        Int current = hull[hullStart + pointer].slope * liters + hull[hullStart + pointer].intercept;
        while (pointer + 1 < hullLength) {
            Int next = hull[hullStart + pointer + 1].slope * liters +
                       hull[hullStart + pointer + 1].intercept;
            if (next > current) break;
            ++pointer;
            current = next;
        }
        return current;
    };
    vector<Int> bestCost(touristCount, infinityValue);
    for (int orderIndex = 0; orderIndex < touristCount; ++orderIndex) {
        int query = queryOrder[orderIndex];
        Int liters = touristLiters[query];
        Int position = touristPosition[query];
        Int walk = touristWalk[query];
        Int best = infinityValue;
        for (int node = firstAtLeast(sortedPosition, position - walk) + segmentBase,
                 stop = firstAbove(sortedPosition, position) + segmentBase;
             node < stop;) {
            if (node & 1) {
                NodeState& nodeState = state[node];
                if (nodeState.leftSize > 0) {
                    Int candidate = position + hullValue(leftHull, nodeState.leftSize,
                                                         nodeState.leftPointer, nodeState.lineStart, liters);
                    if (candidate < best) best = candidate;
                }
                ++node;
            }
            if (stop & 1) {
                --stop;
                NodeState& stopState = state[stop];
                if (stopState.leftSize > 0) {
                    Int candidate = position + hullValue(leftHull, stopState.leftSize,
                                                         stopState.leftPointer, stopState.lineStart, liters);
                    if (candidate < best) best = candidate;
                }
            }
            node >>= 1;
            stop >>= 1;
        }
        for (int node = firstAtLeast(sortedPosition, position) + segmentBase,
                 stop = firstAbove(sortedPosition, position + walk) + segmentBase;
             node < stop;) {
            if (node & 1) {
                NodeState& nodeState = state[node];
                if (nodeState.rightSize > 0) {
                    Int candidate = -position + hullValue(rightHull, nodeState.rightSize,
                                                          nodeState.rightPointer, nodeState.lineStart, liters);
                    if (candidate < best) best = candidate;
                }
                ++node;
            }
            if (stop & 1) {
                --stop;
                NodeState& stopState = state[stop];
                if (stopState.rightSize > 0) {
                    Int candidate = -position + hullValue(rightHull, stopState.rightSize,
                                                          stopState.rightPointer, stopState.lineStart, liters);
                    if (candidate < best) best = candidate;
                }
            }
            node >>= 1;
            stop >>= 1;
        }
        bestCost[query] = best;
    }

    Int totalTime = 0;
    for (int query = 0; query < touristCount; ++query) {
        if (bestCost[query] < infinityValue) totalTime += bestCost[query];
    }
    printf("%lld\n", totalTime);
    return 0;
}
