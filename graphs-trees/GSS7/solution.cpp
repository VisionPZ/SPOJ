#include <cstdio>
#include <cstdlib>

const int maxNodeCount = 100000;
const int maxAdjacencyEntries = 2 * maxNodeCount;
const int maxSegmentBase = 131072;
const int maxSegmentCells = 2 * maxSegmentBase;

int adjacencyHead[maxNodeCount + 1];
int adjacencyTo[maxAdjacencyEntries];
int adjacencyNext[maxAdjacencyEntries];
int adjacencyCount = 0;

int parentNode[maxNodeCount + 1];
int nodeDepth[maxNodeCount + 1];
int subtreeSize[maxNodeCount + 1];
int heavyChild[maxNodeCount + 1];
int chainHead[maxNodeCount + 1];
int chainPosition[maxNodeCount + 1];
int nodeValue[maxNodeCount + 1];
int traversalOrder[maxNodeCount + 1];
int chainStack[maxNodeCount + 1];

struct SegmentValue {
  long long total;
  long long prefix;
  long long suffix;
  long long best;
};

SegmentValue segmentTree[maxSegmentCells];
long long pendingValue[maxSegmentCells];
bool hasPending[maxSegmentCells];
int segmentBase = 1;
int nodeCount = 0;

int readInt() {
  int value;
  if (scanf("%d", &value) != 1) {
    exit(1);
  }
  return value;
}

SegmentValue identityValue() {
  SegmentValue identity;
  identity.total = 0;
  identity.prefix = 0;
  identity.suffix = 0;
  identity.best = 0;
  return identity;
}

SegmentValue mergeValues(const SegmentValue& left, const SegmentValue& right) {
  SegmentValue merged;
  merged.total = left.total + right.total;
  long long throughLeft = left.total + right.prefix;
  merged.prefix = left.prefix > throughLeft ? left.prefix : throughLeft;
  long long throughRight = right.total + left.suffix;
  merged.suffix = right.suffix > throughRight ? right.suffix : throughRight;
  long long crossing = left.suffix + right.prefix;
  long long best = left.best > right.best ? left.best : right.best;
  merged.best = best > crossing ? best : crossing;
  return merged;
}

SegmentValue reversedValue(const SegmentValue& value) {
  SegmentValue reversed;
  reversed.total = value.total;
  reversed.prefix = value.suffix;
  reversed.suffix = value.prefix;
  reversed.best = value.best;
  return reversed;
}

void applyAssignment(int cell, int length, long long value) {
  segmentTree[cell].total = value * length;
  long long positive = segmentTree[cell].total > 0 ? segmentTree[cell].total : 0;
  segmentTree[cell].prefix = positive;
  segmentTree[cell].suffix = positive;
  segmentTree[cell].best = positive;
  pendingValue[cell] = value;
  hasPending[cell] = true;
}

void pushAssignment(int cell, int leftLength, int rightLength) {
  if (!hasPending[cell]) {
    return;
  }
  applyAssignment(2 * cell, leftLength, pendingValue[cell]);
  applyAssignment(2 * cell + 1, rightLength, pendingValue[cell]);
  hasPending[cell] = false;
}

void assignRange(int cell, int cellLeft, int cellRight, int queryLeft, int queryRight, long long value) {
  if (queryLeft <= cellLeft && cellRight <= queryRight) {
    applyAssignment(cell, cellRight - cellLeft + 1, value);
    return;
  }
  int middle = (cellLeft + cellRight) / 2;
  pushAssignment(cell, middle - cellLeft + 1, cellRight - middle);
  if (queryLeft <= middle) {
    assignRange(2 * cell, cellLeft, middle, queryLeft, queryRight, value);
  }
  if (queryRight > middle) {
    assignRange(2 * cell + 1, middle + 1, cellRight, queryLeft, queryRight, value);
  }
  segmentTree[cell] = mergeValues(segmentTree[2 * cell], segmentTree[2 * cell + 1]);
}

SegmentValue queryRange(int cell, int cellLeft, int cellRight, int queryLeft, int queryRight) {
  if (queryLeft <= cellLeft && cellRight <= queryRight) {
    return segmentTree[cell];
  }
  int middle = (cellLeft + cellRight) / 2;
  pushAssignment(cell, middle - cellLeft + 1, cellRight - middle);
  if (queryRight <= middle) {
    return queryRange(2 * cell, cellLeft, middle, queryLeft, queryRight);
  }
  if (queryLeft > middle) {
    return queryRange(2 * cell + 1, middle + 1, cellRight, queryLeft, queryRight);
  }
  return mergeValues(queryRange(2 * cell, cellLeft, middle, queryLeft, queryRight),
                     queryRange(2 * cell + 1, middle + 1, cellRight, queryLeft, queryRight));
}

SegmentValue queryPath(int firstNode, int secondNode) {
  SegmentValue leftPart = identityValue();
  SegmentValue rightPart = identityValue();
  int nodeA = firstNode;
  int nodeB = secondNode;
  while (chainHead[nodeA] != chainHead[nodeB]) {
    if (nodeDepth[chainHead[nodeA]] >= nodeDepth[chainHead[nodeB]]) {
      SegmentValue piece = queryRange(1, 0, segmentBase - 1, chainPosition[chainHead[nodeA]], chainPosition[nodeA]);
      leftPart = mergeValues(leftPart, reversedValue(piece));
      nodeA = parentNode[chainHead[nodeA]];
    } else {
      SegmentValue piece = queryRange(1, 0, segmentBase - 1, chainPosition[chainHead[nodeB]], chainPosition[nodeB]);
      rightPart = mergeValues(rightPart, reversedValue(piece));
      nodeB = parentNode[chainHead[nodeB]];
    }
  }
  if (nodeDepth[nodeA] >= nodeDepth[nodeB]) {
    SegmentValue piece = queryRange(1, 0, segmentBase - 1, chainPosition[nodeB], chainPosition[nodeA]);
    leftPart = mergeValues(leftPart, reversedValue(piece));
  } else {
    SegmentValue piece = queryRange(1, 0, segmentBase - 1, chainPosition[nodeA], chainPosition[nodeB]);
    leftPart = mergeValues(leftPart, piece);
  }
  return mergeValues(leftPart, reversedValue(rightPart));
}

void assignPath(int firstNode, int secondNode, long long value) {
  int nodeA = firstNode;
  int nodeB = secondNode;
  while (chainHead[nodeA] != chainHead[nodeB]) {
    if (nodeDepth[chainHead[nodeA]] >= nodeDepth[chainHead[nodeB]]) {
      assignRange(1, 0, segmentBase - 1, chainPosition[chainHead[nodeA]], chainPosition[nodeA], value);
      nodeA = parentNode[chainHead[nodeA]];
    } else {
      assignRange(1, 0, segmentBase - 1, chainPosition[chainHead[nodeB]], chainPosition[nodeB], value);
      nodeB = parentNode[chainHead[nodeB]];
    }
  }
  if (nodeDepth[nodeA] >= nodeDepth[nodeB]) {
    assignRange(1, 0, segmentBase - 1, chainPosition[nodeB], chainPosition[nodeA], value);
  } else {
    assignRange(1, 0, segmentBase - 1, chainPosition[nodeA], chainPosition[nodeB], value);
  }
}

void appendAdjacency(int fromNode, int toNode) {
  adjacencyCount++;
  adjacencyTo[adjacencyCount] = toNode;
  adjacencyNext[adjacencyCount] = adjacencyHead[fromNode];
  adjacencyHead[fromNode] = adjacencyCount;
}

void buildChains() {
  int orderCount = 0;
  traversalOrder[orderCount++] = 1;
  parentNode[1] = 0;
  nodeDepth[1] = 0;
  subtreeSize[1] = 1;
  heavyChild[1] = 0;
  for (int index = 0; index < orderCount; index++) {
    int node = traversalOrder[index];
    for (int cursor = adjacencyHead[node]; cursor != 0; cursor = adjacencyNext[cursor]) {
      int neighbor = adjacencyTo[cursor];
      if (neighbor == parentNode[node]) {
        continue;
      }
      parentNode[neighbor] = node;
      nodeDepth[neighbor] = nodeDepth[node] + 1;
      subtreeSize[neighbor] = 1;
      heavyChild[neighbor] = 0;
      traversalOrder[orderCount++] = neighbor;
    }
  }
  for (int index = orderCount - 1; index > 0; index--) {
    int node = traversalOrder[index];
    int parent = parentNode[node];
    subtreeSize[parent] += subtreeSize[node];
    if (heavyChild[parent] == 0 || subtreeSize[node] > subtreeSize[heavyChild[parent]]) {
      heavyChild[parent] = node;
    }
  }
  int stackCount = 0;
  chainHead[1] = 1;
  chainStack[stackCount++] = 1;
  int nextPosition = 0;
  while (stackCount > 0) {
    int node = chainStack[--stackCount];
    int head = chainHead[node];
    while (node != 0) {
      chainHead[node] = head;
      chainPosition[node] = nextPosition++;
      for (int cursor = adjacencyHead[node]; cursor != 0; cursor = adjacencyNext[cursor]) {
        int neighbor = adjacencyTo[cursor];
        if (neighbor != parentNode[node] && neighbor != heavyChild[node]) {
          chainHead[neighbor] = neighbor;
          chainStack[stackCount++] = neighbor;
        }
      }
      node = heavyChild[node];
    }
  }
}

void buildSegmentTree() {
  segmentBase = 1;
  while (segmentBase < nodeCount) {
    segmentBase *= 2;
  }
  for (int cell = 0; cell < 2 * segmentBase; cell++) {
    hasPending[cell] = false;
    segmentTree[cell] = identityValue();
  }
  for (int node = 1; node <= nodeCount; node++) {
    long long value = nodeValue[node];
    SegmentValue leaf;
    leaf.total = value;
    leaf.prefix = value > 0 ? value : 0;
    leaf.suffix = leaf.prefix;
    leaf.best = leaf.prefix;
    segmentTree[segmentBase + chainPosition[node]] = leaf;
  }
  for (int cell = segmentBase - 1; cell >= 1; cell--) {
    segmentTree[cell] = mergeValues(segmentTree[2 * cell], segmentTree[2 * cell + 1]);
  }
}

int main() {
  nodeCount = readInt();
  for (int node = 1; node <= nodeCount; node++) {
    nodeValue[node] = readInt();
  }
  for (int node = 0; node <= nodeCount; node++) {
    adjacencyHead[node] = 0;
  }
  for (int edge = 1; edge < nodeCount; edge++) {
    int first = readInt();
    int second = readInt();
    appendAdjacency(first, second);
    appendAdjacency(second, first);
  }
  buildChains();
  buildSegmentTree();
  int operationCount = readInt();
  for (int operation = 0; operation < operationCount; operation++) {
    int kind = readInt();
    int first = readInt();
    int second = readInt();
    if (kind == 1) {
      printf("%lld\n", queryPath(first, second).best);
    } else {
      long long value = readInt();
      assignPath(first, second, value);
    }
  }
  return 0;
}
