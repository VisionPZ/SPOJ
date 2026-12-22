#include <cstdio>

static const int maxNodes = 50005;
static const int maxEdges = 100010;
static const size_t ioBlockBytes = 1u << 18;

static char inputBuffer[ioBlockBytes];
static size_t inputPos = 0;
static size_t inputSize = 0;

static char outputBuffer[ioBlockBytes];
static size_t outputPos = 0;

static int edgeHead[maxNodes];
static int edgeTo[maxEdges];
static int edgeNext[maxEdges];
static int edgeCount = 0;

static int parentNode[maxNodes];
static int nodeDepth[maxNodes];
static int subtreeSize[maxNodes];
static int heavyChild[maxNodes];
static int chainHead[maxNodes];
static int entryPos[maxNodes];
static int orderList[maxNodes];
static int nodeStack[maxNodes];
static int fenwickTree[maxNodes];

static int readByte() {
    if (inputPos >= inputSize) {
        inputSize = std::fread(inputBuffer, 1, ioBlockBytes, stdin);
        inputPos = 0;
        if (inputSize == 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(inputBuffer[inputPos++]);
}

static bool readInt(int &outValue) {
    int ch = readByte();
    while (ch != -1 && (ch < '0' || ch > '9') && ch != '-') {
        ch = readByte();
    }
    if (ch == -1) {
        return false;
    }
    int sign = 1;
    if (ch == '-') {
        sign = -1;
        ch = readByte();
        while (ch != -1 && (ch < '0' || ch > '9')) {
            ch = readByte();
        }
        if (ch == -1) {
            return false;
        }
    }
    int value = 0;
    while (ch >= '0' && ch <= '9') {
        value = value * 10 + (ch - '0');
        ch = readByte();
    }
    outValue = sign * value;
    return true;
}

static void flushOutput() {
    if (outputPos > 0) {
        size_t written = std::fwrite(outputBuffer, 1, outputPos, stdout);
        (void)written;
        outputPos = 0;
    }
}

static void appendNonNegativeInt(int value) {
    if (value == 0) {
        outputBuffer[outputPos++] = '0';
        return;
    }
    char digits[16];
    int digitCount = 0;
    int remaining = value;
    while (remaining > 0) {
        digits[digitCount++] = static_cast<char>('0' + (remaining % 10));
        remaining /= 10;
    }
    while (digitCount > 0) {
        outputBuffer[outputPos++] = digits[--digitCount];
    }
}

static void appendPair(int firstValue, int secondValue) {
    if (outputPos + 32 >= ioBlockBytes) {
        flushOutput();
    }
    appendNonNegativeInt(firstValue);
    outputBuffer[outputPos++] = ' ';
    appendNonNegativeInt(secondValue);
    outputBuffer[outputPos++] = '\n';
}

static void addUndirectedEdge(int firstNode, int secondNode) {
    edgeTo[edgeCount] = secondNode;
    edgeNext[edgeCount] = edgeHead[firstNode];
    edgeHead[firstNode] = edgeCount++;
    edgeTo[edgeCount] = firstNode;
    edgeNext[edgeCount] = edgeHead[secondNode];
    edgeHead[secondNode] = edgeCount++;
}

static void fenwickAdd(int treePos, int deltaValue, int nodeCount) {
    while (treePos <= nodeCount) {
        fenwickTree[treePos] += deltaValue;
        treePos += treePos & -treePos;
    }
}

static int fenwickSum(int treePos) {
    int totalSum = 0;
    while (treePos > 0) {
        totalSum += fenwickTree[treePos];
        treePos -= treePos & -treePos;
    }
    return totalSum;
}

static void buildDecomposition(int nodeCount) {
    parentNode[0] = -1;
    nodeDepth[0] = 0;
    orderList[0] = 0;
    int orderLength = 1;
    for (int queueIdx = 0; queueIdx < orderLength; ++queueIdx) {
        int currentNode = orderList[queueIdx];
        int nextDepth = nodeDepth[currentNode] + 1;
        for (int edgeIdx = edgeHead[currentNode]; edgeIdx != -1; edgeIdx = edgeNext[edgeIdx]) {
            int neighborNode = edgeTo[edgeIdx];
            if (neighborNode == parentNode[currentNode]) {
                continue;
            }
            parentNode[neighborNode] = currentNode;
            nodeDepth[neighborNode] = nextDepth;
            orderList[orderLength++] = neighborNode;
        }
    }
    for (int idx = orderLength - 1; idx >= 0; --idx) {
        int currentNode = orderList[idx];
        int totalSize = 1;
        int bestChild = -1;
        int bestSize = 0;
        for (int edgeIdx = edgeHead[currentNode]; edgeIdx != -1; edgeIdx = edgeNext[edgeIdx]) {
            int neighborNode = edgeTo[edgeIdx];
            if (neighborNode == parentNode[currentNode]) {
                continue;
            }
            int childSize = subtreeSize[neighborNode];
            totalSize += childSize;
            if (childSize > bestSize) {
                bestSize = childSize;
                bestChild = neighborNode;
            }
        }
        subtreeSize[currentNode] = totalSize;
        heavyChild[currentNode] = bestChild;
    }
    chainHead[0] = 0;
    nodeStack[0] = 0;
    int stackSize = 1;
    int visitTimer = 0;
    while (stackSize > 0) {
        int currentNode = nodeStack[--stackSize];
        entryPos[currentNode] = ++visitTimer;
        int bestChild = heavyChild[currentNode];
        for (int edgeIdx = edgeHead[currentNode]; edgeIdx != -1; edgeIdx = edgeNext[edgeIdx]) {
            int neighborNode = edgeTo[edgeIdx];
            if (neighborNode == parentNode[currentNode] || neighborNode == bestChild) {
                continue;
            }
            chainHead[neighborNode] = neighborNode;
            nodeStack[stackSize++] = neighborNode;
        }
        if (bestChild != -1) {
            chainHead[bestChild] = chainHead[currentNode];
            nodeStack[stackSize++] = bestChild;
        }
    }
    (void)nodeCount;
}

static int computeLca(int firstNode, int secondNode) {
    while (chainHead[firstNode] != chainHead[secondNode]) {
        if (nodeDepth[chainHead[firstNode]] > nodeDepth[chainHead[secondNode]]) {
            firstNode = parentNode[chainHead[firstNode]];
        } else {
            secondNode = parentNode[chainHead[secondNode]];
        }
    }
    return nodeDepth[firstNode] < nodeDepth[secondNode] ? firstNode : secondNode;
}

static int queryNodeValue(int targetNode) {
    int leftPos = entryPos[targetNode];
    int rightPos = leftPos + subtreeSize[targetNode] - 1;
    return fenwickSum(rightPos) - fenwickSum(leftPos - 1);
}

int main() {
    int caseCount = 0;
    if (!readInt(caseCount)) {
        return 0;
    }
    for (int caseIdx = 0; caseIdx < caseCount; ++caseIdx) {
        int nodeCount = 0;
        if (!readInt(nodeCount)) {
            break;
        }
        edgeCount = 0;
        for (int idx = 0; idx < nodeCount; ++idx) {
            edgeHead[idx] = -1;
            fenwickTree[idx + 1] = 0;
        }
        for (int idx = 1; idx < nodeCount; ++idx) {
            int firstNode = 0;
            int secondNode = 0;
            readInt(firstNode);
            readInt(secondNode);
            addUndirectedEdge(firstNode, secondNode);
        }
        buildDecomposition(nodeCount);
        int queryCount = 0;
        readInt(queryCount);
        for (int queryIdx = 0; queryIdx < queryCount; ++queryIdx) {
            int firstNode = 0;
            int secondNode = 0;
            int deltaValue = 0;
            readInt(firstNode);
            readInt(secondNode);
            readInt(deltaValue);
            if (deltaValue == -1) {
                appendPair(queryNodeValue(firstNode), queryNodeValue(secondNode));
            } else if (deltaValue > 0) {
                int lcaNode = computeLca(firstNode, secondNode);
                fenwickAdd(entryPos[firstNode], deltaValue, nodeCount);
                fenwickAdd(entryPos[secondNode], deltaValue, nodeCount);
                fenwickAdd(entryPos[lcaNode], -deltaValue, nodeCount);
                int aboveLca = parentNode[lcaNode];
                if (aboveLca != -1) {
                    fenwickAdd(entryPos[aboveLca], -deltaValue, nodeCount);
                }
            }
        }
    }
    flushOutput();
    return 0;
}
