# RESOURCE — Resource Management (SPOJ)

<https://www.spoj.com/problems/RESOURCE/>

## Problem

A height map forms a grid of stations. A walk steps between edge-adjacent stations and each step must not climb: the next height is at most the current height, and the effort of the step is the drop in height. A cable car moves between any two stations for D dollars and no effort. Stations may be visited more than once. Cover every station with the fewest cable rides, then with the least total effort.

Each test case gives N, M, and D, then N rows of M heights. The line `0 0 0` ends the input. Print the dollar cost and the effort, separated by a space.

| item | bound |
|---|---|
| rows N | 1 to 15 |
| columns M | 1 to 15 |
| ride cost D | 1 to 15 |
| station height | 1 to 100 |
| judge limit | 500 ms, 1536 MB |

The route may start at any station, so the first walking chain needs no cable ride.

Sample input:

```
2 2 1
1 2
4 3
3 3 7
1 2 1
4 5 3
1 2 1
0 0 0
```

Sample output:

```
0 3
21 8
```

## Idea

Merge equal-height neighbors into flat plateaus first, then cover the plateaus with downhill walks. Think of crossing names off a list: one walk can cross off a whole downhill chain, and a cable car starts a fresh chain.

Every walkable step goes strictly downhill after contraction, so the plateaus form a directed acyclic graph. The program builds a min-cost flow network with one unit of demand per plateau, plus a shared hub that charges `walkPenalty` for each new walk. A binary-heap Dijkstra with Johnson potentials finds each cheapest path length, then one blocking-flow pass drains every path of that length along tight edges. The penalty makes walk count the first thing minimized and total height drop the second. A naive search over routes grows exponentially, while this network solves each case in polynomial time.

## Why It Works

1. Adjacent cells of equal height can be crossed freely, so contracting each equal-height region into one node keeps the answer exact.
2. After contraction every useful step goes strictly downhill, so no cycle exists among plateau trails.
3. Splitting each plateau into an entry node and an exit node with demand one forces every plateau to be visited at least once.
4. A walk leaves the hub into a plateau and returns from a plateau to the hub, so each hub round trip marks one walk and costs `walkPenalty`.
5. `walkPenalty` exceeds every possible walking effort, so minimum cost counts walks first and effort second.
6. All initial costs are non-negative, so zero starting potentials keep every reduced cost non-negative and Dijkstra stays valid.

| term | meaning |
|---|---|
| `componentOf` | equal-height plateau id for each grid cell |
| `headEdge` | first residual edge leaving a flow node |
| `walkPenalty` | large cost charged once per walk |
| `pathCount` | minimum number of walks covering all plateaus |
| `effort` | least total height drop for that walk count |

Script-generated trace for the first sample case:

```
quantity | value
grid heights | 1 2 / 4 3
plateaus | 4 (all heights distinct)
downhill links | 4->1, 4->3, 3->2, 2->1
chosen walk | 4->3->2->1
walk count | 1
cable rides | 0
effort | 1 + 1 + 1 = 3
```

One walk covers all four stations, so the ride cost is zero.

## Code

**Static storage and constants.** Every array has a fixed size for a 15 by 15 grid, so the test loop allocates nothing.

```cpp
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
```

`edgeAdded` keeps one directed downhill edge per plateau pair, and `nextEdge` links each node's flat edge list.

**Bulk input and block output.** One read fills `inputData`, one digit scanner parses it, and one buffer collects output.

```cpp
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
```

The scanner skips any whitespace, so blank lines and tabs need no special path. The writer flushes once per 128 KiB block.

**Residual edges and the binary heap.** Paired edge slots make the reverse of edge `i` the slot `i ^ 1`.

```cpp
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
```

The heap stores distance and node in parallel arrays, and the pop repairs the root in one downward pass.

**Successive shortest paths with blocking flow.** Each round runs Dijkstra on reduced costs, shifts the potentials, then drains every tight path at once with one blocking-flow pass over a current-arc graph.

```cpp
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
```

The pass keeps a per-node current arc and an on-stack flag, pushes flow only along tight edges where `potential[u] + edgeCost[e] == potential[v]`, and leaves a node marked dead for the phase once it cannot reach the sink. All paths of the same reduced cost drain in one traversal instead of one Dijkstra each.

**Plateau contraction.** A breadth-first walk labels each equal-height region with one component id.

```cpp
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
```

The queue reuses `bfsQueue`, and the base height is read once per component.

**Network build and answer.** Lower-bound edges enforce one visit per plateau, and downhill edges connect each plateau pair once.

```cpp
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
```

The signed drop `uHeight - vHeight` is the effort of that downhill link. The final cost splits into walk count and effort by division and remainder.

## Complexity

Each case has at most 225 cells and 225 plateaus. One Dijkstra round drains all paths of the same reduced cost, so the Dijkstra count follows the number of distinct path costs, not the plateau count.

| phase | time | space |
|---|---|---|
| input read | one pass over the byte stream | one input buffer |
| plateau contraction | one BFS over grid cells | component and queue arrays |
| min-cost flow | one Dijkstra per distinct path cost, plus a blocking-flow pass per phase | flat adjacency, heap and current-arc arrays |
| output | one line per case | 128 KiB block buffer |

| measure | Big O |
|---|---|
| time per case | O(D · (E log K + K · E)) for D phases, K plateaus and E residual edges |
| space per case | O(K + E) in fixed arrays |
| total | O(C · K · E log K) for C cases |

Enumerating all routes grows exponentially with grid size, while this flow network stays polynomial and keeps every array at a fixed size.
