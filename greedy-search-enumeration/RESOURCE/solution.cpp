#pragma GCC optimize("O3")

#include <cstdio>
#include <cstdint>
#include <cstring>
#include <vector>

static const int maxCells = 225;
static const int maxComponents = 225;
static const int maxNodes = 2 * maxComponents + 3;
static const int maxEdgeEntries = 8192;
static const int maxHeapEntries = 8192;
static const int flushBlockBytes = 1 << 17;
static const int largeCapacity = 1 << 20;
static const int64_t walkPenalty = 1000000000LL;
static const int64_t largeDistance = 1000000000000000LL;

static int heights[maxCells];
static int componentOf[maxCells];
static int componentHeights[maxComponents];
static int bfsQueue[maxCells];
static bool edgeAdded[maxComponents * maxComponents];

static int headEdge[maxNodes];
static int nextEdge[maxEdgeEntries];
static int edgeDestination[maxEdgeEntries];
static int edgeCapacity[maxEdgeEntries];
static int64_t edgeCost[maxEdgeEntries];
static int edgeCount;

static int64_t heapDistance[maxHeapEntries];
static int heapNode[maxHeapEntries];
static int heapSize;

static int64_t distance[maxNodes];
static int64_t potential[maxNodes];
static int parentEdge[maxNodes];
static int currentArc[maxNodes];
static uint8_t inStack[maxNodes];

static std::vector<char> inputData;
static size_t scanPos;

static char outputBuffer[flushBlockBytes];
static int outputLength;

static void addFlowEdge(int fromNode, int toNode, int capacityValue, int64_t costValue) {
    int forwardIndex = edgeCount;
    edgeDestination[forwardIndex] = toNode;
    edgeCapacity[forwardIndex] = capacityValue;
    edgeCost[forwardIndex] = costValue;
    nextEdge[forwardIndex] = headEdge[fromNode];
    headEdge[fromNode] = forwardIndex;
    edgeCount += 1;
    int backwardIndex = edgeCount;
    edgeDestination[backwardIndex] = fromNode;
    edgeCapacity[backwardIndex] = 0;
    edgeCost[backwardIndex] = -costValue;
    nextEdge[backwardIndex] = headEdge[toNode];
    headEdge[toNode] = backwardIndex;
    edgeCount += 1;
}

static void heapPush(int64_t distanceValue, int nodeIndex) {
    heapDistance[heapSize] = distanceValue;
    heapNode[heapSize] = nodeIndex;
    int child = heapSize;
    heapSize += 1;
    while (child > 0) {
        int parent = (child - 1) >> 1;
        if (heapDistance[child] < heapDistance[parent]) {
            int64_t swappedDistance = heapDistance[child];
            heapDistance[child] = heapDistance[parent];
            heapDistance[parent] = swappedDistance;
            int swappedNode = heapNode[child];
            heapNode[child] = heapNode[parent];
            heapNode[parent] = swappedNode;
            child = parent;
        } else {
            break;
        }
    }
}

static void heapPop(int64_t &distanceResult, int &nodeResult) {
    distanceResult = heapDistance[0];
    nodeResult = heapNode[0];
    heapSize -= 1;
    if (heapSize > 0) {
        heapDistance[0] = heapDistance[heapSize];
        heapNode[0] = heapNode[heapSize];
        int parent = 0;
        while (true) {
            int leftChild = parent * 2 + 1;
            if (leftChild >= heapSize) break;
            int rightChild = leftChild + 1;
            int smaller = leftChild;
            if (rightChild < heapSize && heapDistance[rightChild] < heapDistance[leftChild]) smaller = rightChild;
            if (heapDistance[smaller] < heapDistance[parent]) {
                int64_t swappedDistance = heapDistance[parent];
                heapDistance[parent] = heapDistance[smaller];
                heapDistance[smaller] = swappedDistance;
                int swappedNode = heapNode[parent];
                heapNode[parent] = heapNode[smaller];
                heapNode[smaller] = swappedNode;
                parent = smaller;
            } else {
                break;
            }
        }
    }
}

static int64_t augmentBlocking(int nodeIndex, int64_t limit, int sinkNode, int64_t &pushedCost) {
    if (nodeIndex == sinkNode) return limit;
    inStack[nodeIndex] = 1;
    int64_t pushedTotal = 0;
    for (int edgeIndex = currentArc[nodeIndex]; edgeIndex != -1; edgeIndex = nextEdge[edgeIndex]) {
        currentArc[nodeIndex] = edgeIndex;
        int toNode = edgeDestination[edgeIndex];
        if (edgeCapacity[edgeIndex] <= 0) continue;
        if (potential[nodeIndex] + edgeCost[edgeIndex] != potential[toNode]) continue;
        if (inStack[toNode]) continue;
        int64_t remaining = limit - pushedTotal;
        int64_t pushed = augmentBlocking(toNode, remaining < edgeCapacity[edgeIndex] ? remaining : int64_t(edgeCapacity[edgeIndex]), sinkNode, pushedCost);
        if (pushed > 0) {
            edgeCapacity[edgeIndex] -= int(pushed);
            edgeCapacity[edgeIndex ^ 1] += int(pushed);
            pushedCost += pushed * edgeCost[edgeIndex];
            pushedTotal += pushed;
            if (pushedTotal == limit) break;
        }
    }
    if (pushedTotal == 0) return 0;
    inStack[nodeIndex] = 0;
    return pushedTotal;
}

static int64_t cheapestFlow(int sourceNode, int sinkNode, int nodeCount) {
    for (int nodeIndex = 0; nodeIndex < nodeCount; nodeIndex += 1) {
        potential[nodeIndex] = 0;
    }
    int64_t totalCost = 0;
    while (true) {
        for (int nodeIndex = 0; nodeIndex < nodeCount; nodeIndex += 1) {
            distance[nodeIndex] = largeDistance;
            parentEdge[nodeIndex] = -1;
        }
        distance[sourceNode] = 0;
        heapSize = 0;
        heapPush(0, sourceNode);
        while (heapSize > 0) {
            int64_t poppedDistance;
            int currentNode;
            heapPop(poppedDistance, currentNode);
            if (poppedDistance != distance[currentNode]) continue;
            int64_t currentPotential = potential[currentNode];
            for (int edgeIndex = headEdge[currentNode]; edgeIndex != -1; edgeIndex = nextEdge[edgeIndex]) {
                if (edgeCapacity[edgeIndex] <= 0) continue;
                int toNode = edgeDestination[edgeIndex];
                int64_t reduced = poppedDistance + edgeCost[edgeIndex] + currentPotential - potential[toNode];
                if (reduced < distance[toNode]) {
                    distance[toNode] = reduced;
                    parentEdge[toNode] = edgeIndex;
                    heapPush(reduced, toNode);
                }
            }
        }
        if (distance[sinkNode] == largeDistance) break;
        for (int nodeIndex = 0; nodeIndex < nodeCount; nodeIndex += 1) {
            if (distance[nodeIndex] < largeDistance) potential[nodeIndex] += distance[nodeIndex];
        }
        for (int nodeIndex = 0; nodeIndex < nodeCount; nodeIndex += 1) {
            currentArc[nodeIndex] = headEdge[nodeIndex];
            inStack[nodeIndex] = 0;
        }
        while (true) {
            int64_t pushedCost = 0;
            int64_t pushed = augmentBlocking(sourceNode, largeCapacity, sinkNode, pushedCost);
            if (pushed == 0) break;
            totalCost += pushedCost;
        }
    }
    return totalCost;
}

static int nextInt() {
    while (scanPos < inputData.size() && inputData[scanPos] != '-' && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) scanPos += 1;
    int sign = 1;
    if (scanPos < inputData.size() && inputData[scanPos] == '-') {
        sign = -1;
        scanPos += 1;
    }
    int value = 0;
    while (scanPos < inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
        value = value * 10 + (inputData[scanPos] - '0');
        scanPos += 1;
    }
    return sign * value;
}

static void flushOutput() {
    if (outputLength > 0) {
        fwrite(outputBuffer, 1, outputLength, stdout);
        outputLength = 0;
    }
}

static void appendNumber(int64_t value) {
    if (outputLength >= flushBlockBytes - 32) flushOutput();
    if (value < 0) {
        outputBuffer[outputLength] = '-';
        outputLength += 1;
        value = -value;
    }
    char digits[24];
    int digitCount = 0;
    if (value == 0) {
        digits[digitCount] = '0';
        digitCount += 1;
    }
    while (value > 0) {
        digits[digitCount] = char('0' + int(value % 10));
        digitCount += 1;
        value /= 10;
    }
    while (digitCount > 0) {
        digitCount -= 1;
        outputBuffer[outputLength] = digits[digitCount];
        outputLength += 1;
    }
}

int main() {
    char chunk[1 << 16];
    size_t got;
    while ((got = fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
        inputData.insert(inputData.end(), chunk, chunk + got);
    }
    while (true) {
        int rowCount = nextInt();
        int columnCount = nextInt();
        int ticketCost = nextInt();
        if (rowCount == 0 && columnCount == 0 && ticketCost == 0) break;
        int cellCount = rowCount * columnCount;
        for (int cellIndex = 0; cellIndex < cellCount; cellIndex += 1) {
            heights[cellIndex] = nextInt();
            componentOf[cellIndex] = -1;
        }
        int compCount = 0;
        for (int startCell = 0; startCell < cellCount; startCell += 1) {
            if (componentOf[startCell] != -1) continue;
            int compId = compCount;
            int baseHeight = heights[startCell];
            componentHeights[compId] = baseHeight;
            compCount += 1;
            componentOf[startCell] = compId;
            int queueHead = 0;
            int queueTail = 0;
            bfsQueue[queueTail] = startCell;
            queueTail += 1;
            while (queueHead < queueTail) {
                int current = bfsQueue[queueHead];
                queueHead += 1;
                int rowIndex = current / columnCount;
                int columnIndex = current - rowIndex * columnCount;
                if (rowIndex > 0 && componentOf[current - columnCount] == -1 && heights[current - columnCount] == baseHeight) {
                    componentOf[current - columnCount] = compId;
                    bfsQueue[queueTail] = current - columnCount;
                    queueTail += 1;
                }
                if (rowIndex + 1 < rowCount && componentOf[current + columnCount] == -1 && heights[current + columnCount] == baseHeight) {
                    componentOf[current + columnCount] = compId;
                    bfsQueue[queueTail] = current + columnCount;
                    queueTail += 1;
                }
                if (columnIndex > 0 && componentOf[current - 1] == -1 && heights[current - 1] == baseHeight) {
                    componentOf[current - 1] = compId;
                    bfsQueue[queueTail] = current - 1;
                    queueTail += 1;
                }
                if (columnIndex + 1 < columnCount && componentOf[current + 1] == -1 && heights[current + 1] == baseHeight) {
                    componentOf[current + 1] = compId;
                    bfsQueue[queueTail] = current + 1;
                    queueTail += 1;
                }
            }
        }
        int sourceNode = 0;
        int hubNode = 2 * compCount + 1;
        int sinkNode = 2 * compCount + 2;
        int nodeCount = sinkNode + 1;
        for (int nodeIndex = 0; nodeIndex < nodeCount; nodeIndex += 1) headEdge[nodeIndex] = -1;
        edgeCount = 0;
        memset(edgeAdded, 0, size_t(compCount) * size_t(compCount));
        for (int compId = 0; compId < compCount; compId += 1) {
            int inNode = 1 + compId;
            int outNode = 1 + compCount + compId;
            addFlowEdge(sourceNode, outNode, 1, 0);
            addFlowEdge(inNode, sinkNode, 1, 0);
            addFlowEdge(inNode, outNode, largeCapacity, 0);
            addFlowEdge(outNode, hubNode, largeCapacity, 0);
            addFlowEdge(hubNode, inNode, largeCapacity, walkPenalty);
        }
        for (int rowIndex = 0; rowIndex < rowCount; rowIndex += 1) {
            for (int columnIndex = 0; columnIndex < columnCount; columnIndex += 1) {
                int cellIndex = rowIndex * columnCount + columnIndex;
                int uComp = componentOf[cellIndex];
                int uHeight = componentHeights[uComp];
                if (rowIndex + 1 < rowCount) {
                    int vComp = componentOf[cellIndex + columnCount];
                    if (uComp != vComp) {
                        int vHeight = componentHeights[vComp];
                        if (uHeight > vHeight && !edgeAdded[uComp * compCount + vComp]) {
                            edgeAdded[uComp * compCount + vComp] = true;
                            addFlowEdge(1 + compCount + uComp, 1 + vComp, largeCapacity, int64_t(uHeight - vHeight));
                        } else if (vHeight > uHeight && !edgeAdded[vComp * compCount + uComp]) {
                            edgeAdded[vComp * compCount + uComp] = true;
                            addFlowEdge(1 + compCount + vComp, 1 + uComp, largeCapacity, int64_t(vHeight - uHeight));
                        }
                    }
                }
                if (columnIndex + 1 < columnCount) {
                    int vComp = componentOf[cellIndex + 1];
                    if (uComp != vComp) {
                        int vHeight = componentHeights[vComp];
                        if (uHeight > vHeight && !edgeAdded[uComp * compCount + vComp]) {
                            edgeAdded[uComp * compCount + vComp] = true;
                            addFlowEdge(1 + compCount + uComp, 1 + vComp, largeCapacity, int64_t(uHeight - vHeight));
                        } else if (vHeight > uHeight && !edgeAdded[vComp * compCount + uComp]) {
                            edgeAdded[vComp * compCount + uComp] = true;
                            addFlowEdge(1 + compCount + vComp, 1 + uComp, largeCapacity, int64_t(vHeight - uHeight));
                        }
                    }
                }
            }
        }
        int64_t totalCost = cheapestFlow(sourceNode, sinkNode, nodeCount);
        int64_t pathCount = totalCost / walkPenalty;
        int64_t effort = totalCost % walkPenalty;
        int64_t rideCount = pathCount - 1;
        int64_t visitCost = rideCount * int64_t(ticketCost);
        appendNumber(visitCost);
        outputBuffer[outputLength] = ' ';
        outputLength += 1;
        appendNumber(effort);
        outputBuffer[outputLength] = '\n';
        outputLength += 1;
    }
    flushOutput();
    return 0;
}
