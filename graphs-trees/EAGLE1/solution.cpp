#pragma GCC optimize("O3")

#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

namespace {

constexpr int kMaxNodes = 100000;
constexpr int kMaxEdges = kMaxNodes - 1;
constexpr size_t kOutputCapacity = 1u << 17;
constexpr size_t kInputBlock = 1u << 20;

char* inputData = nullptr;
size_t inputByteCount = 0;
size_t inputPosition = 0;

int edgeStart[kMaxNodes + 2];
int edgeTarget[2 * kMaxEdges];
long long edgeWeight[2 * kMaxEdges];
int firstNodeOfEdge[kMaxEdges];
int secondNodeOfEdge[kMaxEdges];
long long dogCountOfEdge[kMaxEdges];
int degreeCount[kMaxNodes + 2];
int fillPosition[kMaxNodes + 2];
long long distanceFromFirst[kMaxNodes + 1];
long long distanceFromSecond[kMaxNodes + 1];
int walkQueue[kMaxNodes + 1];

char outputData[kOutputCapacity];
size_t outputPosition = 0;

void readAllInput() {
  size_t capacity = kInputBlock;
  inputData = static_cast<char*>(std::malloc(capacity));
  for (;;) {
    if (inputByteCount + kInputBlock > capacity) {
      capacity *= 2;
      inputData = static_cast<char*>(std::realloc(inputData, capacity));
    }
    size_t bytesRead = std::fread(inputData + inputByteCount, 1,
                                  capacity - inputByteCount, stdin);
    inputByteCount += bytesRead;
    if (bytesRead == 0) {
      break;
    }
  }
}

long long nextInteger() {
  while (inputPosition < inputByteCount) {
    char symbol = inputData[inputPosition];
    if (symbol >= '0' && symbol <= '9') {
      break;
    }
    ++inputPosition;
  }
  long long value = 0;
  while (inputPosition < inputByteCount) {
    char symbol = inputData[inputPosition];
    if (symbol < '0' || symbol > '9') {
      break;
    }
    value = value * 10 + (symbol - '0');
    ++inputPosition;
  }
  return value;
}

void flushOutput() {
  if (outputPosition > 0) {
    std::fwrite(outputData, 1, outputPosition, stdout);
    outputPosition = 0;
  }
}

void appendCharacter(char symbol) {
  if (outputPosition == kOutputCapacity) {
    flushOutput();
  }
  outputData[outputPosition] = symbol;
  ++outputPosition;
}

void appendInteger(long long value) {
  if (outputPosition + 24 > kOutputCapacity) {
    flushOutput();
  }
  char digitBuffer[24];
  int digitCount = 0;
  if (value == 0) {
    digitBuffer[digitCount] = '0';
    ++digitCount;
  }
  while (value > 0) {
    digitBuffer[digitCount] = static_cast<char>('0' + value % 10);
    ++digitCount;
    value /= 10;
  }
  while (digitCount > 0) {
    --digitCount;
    outputData[outputPosition] = digitBuffer[digitCount];
    ++outputPosition;
  }
}

int farthestNodeFrom(int startNode, int nodeCount, long long* distances) {
  std::memset(distances, 0xFF, sizeof(long long) * (nodeCount + 1));
  int queueHead = 0;
  int queueTail = 0;
  walkQueue[queueTail] = startNode;
  ++queueTail;
  distances[startNode] = 0;
  int farthestNode = startNode;
  long long farthestDistance = 0;
  while (queueHead < queueTail) {
    int currentNode = walkQueue[queueHead];
    ++queueHead;
    long long currentNodeDistance = distances[currentNode];
    if (currentNodeDistance > farthestDistance) {
      farthestDistance = currentNodeDistance;
      farthestNode = currentNode;
    }
    for (int edgeIndex = edgeStart[currentNode];
         edgeIndex < edgeStart[currentNode + 1]; ++edgeIndex) {
      int neighborNode = edgeTarget[edgeIndex];
      if (distances[neighborNode] < 0) {
        distances[neighborNode] = currentNodeDistance + edgeWeight[edgeIndex];
        walkQueue[queueTail] = neighborNode;
        ++queueTail;
      }
    }
  }
  return farthestNode;
}

void solve() {
  readAllInput();
  long long caseCount = nextInteger();
  for (long long caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    int nodeCount = static_cast<int>(nextInteger());
    int edgeCount = nodeCount - 1;
    for (int nodeIndex = 1; nodeIndex <= nodeCount; ++nodeIndex) {
      degreeCount[nodeIndex] = 0;
    }
    for (int edgeNumber = 0; edgeNumber < edgeCount; ++edgeNumber) {
      int firstNode = static_cast<int>(nextInteger());
      int secondNode = static_cast<int>(nextInteger());
      long long dogCount = nextInteger();
      firstNodeOfEdge[edgeNumber] = firstNode;
      secondNodeOfEdge[edgeNumber] = secondNode;
      dogCountOfEdge[edgeNumber] = dogCount;
      ++degreeCount[firstNode];
      ++degreeCount[secondNode];
    }
    edgeStart[1] = 0;
    for (int nodeIndex = 1; nodeIndex <= nodeCount; ++nodeIndex) {
      edgeStart[nodeIndex + 1] = edgeStart[nodeIndex] + degreeCount[nodeIndex];
    }
    for (int nodeIndex = 1; nodeIndex <= nodeCount; ++nodeIndex) {
      fillPosition[nodeIndex] = edgeStart[nodeIndex];
    }
    for (int edgeNumber = 0; edgeNumber < edgeCount; ++edgeNumber) {
      int firstNode = firstNodeOfEdge[edgeNumber];
      int secondNode = secondNodeOfEdge[edgeNumber];
      long long dogCount = dogCountOfEdge[edgeNumber];
      int firstSlot = fillPosition[firstNode];
      int secondSlot = fillPosition[secondNode];
      edgeTarget[firstSlot] = secondNode;
      edgeWeight[firstSlot] = dogCount;
      edgeTarget[secondSlot] = firstNode;
      edgeWeight[secondSlot] = dogCount;
      ++fillPosition[firstNode];
      ++fillPosition[secondNode];
    }
    int firstEndpoint = farthestNodeFrom(1, nodeCount, distanceFromFirst);
    int secondEndpoint = farthestNodeFrom(firstEndpoint, nodeCount,
                                          distanceFromFirst);
    farthestNodeFrom(secondEndpoint, nodeCount, distanceFromSecond);
    for (int nodeIndex = 1; nodeIndex <= nodeCount; ++nodeIndex) {
      if (nodeIndex > 1) {
        appendCharacter(' ');
      }
      long long bestDistance = distanceFromFirst[nodeIndex];
      if (distanceFromSecond[nodeIndex] > bestDistance) {
        bestDistance = distanceFromSecond[nodeIndex];
      }
      appendInteger(bestDistance);
    }
    appendCharacter('\n');
  }
  flushOutput();
}

}

int main() {
  solve();
  return 0;
}
