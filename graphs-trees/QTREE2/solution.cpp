#include <cstdio>
#include <cstdlib>
#include <cstring>

const int firstDigitValue = 48;
const int flushBlockBytes = 1 << 17;
const int maxNodeCount = 10000;
const int maxLogLevel = 15;
const int maxEdgeCount = 10000;
const int maxAdjacencyEntries = 2 * maxEdgeCount;

int parentNode[maxNodeCount + 1][maxLogLevel + 1];
int depthDistance[maxNodeCount + 1];
int nodeDepth[maxNodeCount + 1];
int adjacencyHead[maxNodeCount + 1];
int adjacencyTo[maxAdjacencyEntries + 2];
int adjacencyCost[maxAdjacencyEntries + 2];
int adjacencyNext[maxAdjacencyEntries + 2];
int adjacencyCount = 0;

char* inputData = NULL;
int inputLength = 0;
int scanPos = 0;
char outputBuffer[flushBlockBytes + 16];
int outputLength = 0;

int nextInt() {
  while (scanPos < inputLength && inputData[scanPos] <= ' ') scanPos++;
  int value = 0;
  while (scanPos < inputLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + (int)inputData[scanPos] - firstDigitValue;
    scanPos++;
  }
  return value;
}

int nextWordStart() {
  while (scanPos < inputLength && inputData[scanPos] <= ' ') scanPos++;
  int wordStart = scanPos;
  while (scanPos < inputLength && inputData[scanPos] > ' ') scanPos++;
  return wordStart;
}

void appendAdjacency(int fromNode, int toNode, int costValue) {
  adjacencyCount++;
  adjacencyTo[adjacencyCount] = toNode;
  adjacencyCost[adjacencyCount] = costValue;
  adjacencyNext[adjacencyCount] = adjacencyHead[fromNode];
  adjacencyHead[fromNode] = adjacencyCount;
}

void dfsBuild(int nodeIndex, int parentIndex, int edgeCost) {
  parentNode[nodeIndex][0] = parentIndex;
  depthDistance[nodeIndex] = depthDistance[parentIndex] + edgeCost;
  nodeDepth[nodeIndex] = nodeDepth[parentIndex] + 1;
  for (int level = 1; level <= maxLogLevel; level++)
    parentNode[nodeIndex][level] = parentNode[parentNode[nodeIndex][level - 1]][level - 1];
  int edgeCursor = adjacencyHead[nodeIndex];
  while (edgeCursor != 0) {
    int neighborNode = adjacencyTo[edgeCursor];
    if (neighborNode != parentIndex)
      dfsBuild(neighborNode, nodeIndex, adjacencyCost[edgeCursor]);
    edgeCursor = adjacencyNext[edgeCursor];
  }
}

int findLCA(int firstNode, int secondNode) {
  if (nodeDepth[firstNode] < nodeDepth[secondNode]) {
    int swapNode = firstNode;
    firstNode = secondNode;
    secondNode = swapNode;
  }
  int depthDiff = nodeDepth[firstNode] - nodeDepth[secondNode];
  for (int level = 0; level <= maxLogLevel; level++)
    if ((depthDiff >> level) & 1)
      firstNode = parentNode[firstNode][level];
  if (firstNode == secondNode) return firstNode;
  for (int level = maxLogLevel; level >= 0; level--)
    if (parentNode[firstNode][level] != parentNode[secondNode][level]) {
      firstNode = parentNode[firstNode][level];
      secondNode = parentNode[secondNode][level];
    }
  return parentNode[firstNode][0];
}

int queryDistance(int firstNode, int secondNode) {
  int lcaNode = findLCA(firstNode, secondNode);
  return depthDistance[firstNode] + depthDistance[secondNode] - 2 * depthDistance[lcaNode];
}

int climbUp(int nodeIndex, int stepsUp) {
  for (int level = 0; level <= maxLogLevel; level++)
    if ((stepsUp >> level) & 1)
      nodeIndex = parentNode[nodeIndex][level];
  return nodeIndex;
}

int queryKthNode(int firstNode, int secondNode, int kthValue) {
  int lcaNode = findLCA(firstNode, secondNode);
  int firstToLca = nodeDepth[firstNode] - nodeDepth[lcaNode] + 1;
  if (kthValue <= firstToLca)
    return climbUp(firstNode, kthValue - 1);
  int secondToLca = nodeDepth[secondNode] - nodeDepth[lcaNode];
  int stepsFromSecond = secondToLca - (kthValue - firstToLca);
  return climbUp(secondNode, stepsFromSecond);
}

void readAllInput() {
  int capacity = 1 << 22;
  inputData = (char*)malloc((size_t)capacity);
  int length = 0;
  while (true) {
    int got = (int)fread(inputData + length, 1, (size_t)(capacity - length), stdin);
    if (got == 0) break;
    length += got;
    if (length == capacity) {
      capacity *= 2;
      inputData = (char*)realloc(inputData, (size_t)capacity);
    }
  }
  inputLength = length;
}

void flushOutput() {
  if (outputLength > 0) {
    fwrite(outputBuffer, 1, (size_t)outputLength, stdout);
    outputLength = 0;
  }
}

void appendAnswer(int value) {
  char digits[16];
  int digitCount = 0;
  if (value == 0) {
    digits[digitCount++] = '0';
  } else {
    while (value > 0) {
      digits[digitCount++] = (char)(firstDigitValue + value % 10);
      value /= 10;
    }
  }
  while (digitCount > 0) outputBuffer[outputLength++] = digits[--digitCount];
  outputBuffer[outputLength++] = '\n';
  if (outputLength >= flushBlockBytes) flushOutput();
}

int main() {
  readAllInput();
  int caseCount = nextInt();
  for (int caseIndex = 0; caseIndex < caseCount; caseIndex++) {
    int nodeCount = nextInt();
    adjacencyCount = 0;
    for (int nodeIndex = 1; nodeIndex <= nodeCount; nodeIndex++)
      adjacencyHead[nodeIndex] = 0;
    for (int weightId = 1; weightId <= nodeCount - 1; weightId++) {
      int fromNode = nextInt();
      int toNode = nextInt();
      int costValue = nextInt();
      appendAdjacency(fromNode, toNode, costValue);
      appendAdjacency(toNode, fromNode, costValue);
    }
    depthDistance[0] = 0;
    nodeDepth[0] = -1;
    for (int level = 0; level <= maxLogLevel; level++)
      parentNode[0][level] = 0;
    dfsBuild(1, 0, 0);
    while (scanPos < inputLength) {
      int wordStart = nextWordStart();
      int wordLength = scanPos - wordStart;
      if (wordLength == 0) break;
      if (wordLength == 4 && memcmp(inputData + wordStart, "DONE", 4) == 0) break;
      int firstNode = nextInt();
      int secondNode = nextInt();
      if (wordLength == 4 && memcmp(inputData + wordStart, "DIST", 4) == 0) {
        appendAnswer(queryDistance(firstNode, secondNode));
      } else if (wordLength == 3 && memcmp(inputData + wordStart, "KTH", 3) == 0) {
        int kthValue = nextInt();
        appendAnswer(queryKthNode(firstNode, secondNode, kthValue));
      }
    }
    if (caseIndex + 1 < caseCount)
      outputBuffer[outputLength++] = '\n';
  }
  flushOutput();
  return 0;
}