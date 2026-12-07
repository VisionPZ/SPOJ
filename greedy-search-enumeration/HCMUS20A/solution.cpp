#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

static char *inputData = nullptr;
static std::size_t inputLength = 0;
static std::size_t inputPosition = 0;

static inline int nextInteger() {
  while (inputPosition < inputLength) {
    char current = inputData[inputPosition];
    if ((current >= '0' && current <= '9') || current == '-') {
      break;
    }
    ++inputPosition;
  }
  int signValue = 1;
  if (inputPosition < inputLength && inputData[inputPosition] == '-') {
    signValue = -1;
    ++inputPosition;
  }
  int value = 0;
  while (inputPosition < inputLength) {
    char current = inputData[inputPosition];
    if (current < '0' || current > '9') {
      break;
    }
    value = value * 10 + (current - '0');
    ++inputPosition;
  }
  return signValue * value;
}

int main() {
  std::size_t capacity = 1u << 20;
  inputData = static_cast<char *>(std::malloc(capacity));
  inputLength = 0;
  for (;;) {
    if (inputLength == capacity) {
      capacity <<= 1;
      inputData = static_cast<char *>(std::realloc(inputData, capacity));
    }
    std::size_t received = std::fread(inputData + inputLength, 1, capacity - inputLength, stdin);
    if (received == 0) {
      break;
    }
    inputLength += received;
  }

  int schoolCount = nextInteger();
  while (inputPosition < inputLength && inputData[inputPosition] <= ' ') {
    ++inputPosition;
  }

  std::vector<std::int8_t> colorSign(schoolCount + 1);
  for (int schoolIndex = 1; schoolIndex <= schoolCount; ++schoolIndex) {
    colorSign[schoolIndex] = (inputData[inputPosition] == 'B') ? 1 : -1;
    ++inputPosition;
  }

  std::vector<std::int64_t> happiness(schoolCount + 1);
  for (int schoolIndex = 1; schoolIndex <= schoolCount; ++schoolIndex) {
    happiness[schoolIndex] = nextInteger();
  }

  std::vector<int> parentSchool(schoolCount + 1);
  std::vector<int> neighborDegree(schoolCount + 1, 0);
  for (int childSchool = 2; childSchool <= schoolCount; ++childSchool) {
    int parentValue = nextInteger();
    parentSchool[childSchool] = parentValue;
    ++neighborDegree[parentValue];
    ++neighborDegree[childSchool];
  }

  std::vector<int> adjacencyStart(schoolCount + 2, 0);
  int runningIndex = 1;
  for (int schoolIndex = 1; schoolIndex <= schoolCount; ++schoolIndex) {
    adjacencyStart[schoolIndex] = runningIndex;
    runningIndex += neighborDegree[schoolIndex];
  }
  adjacencyStart[schoolCount + 1] = runningIndex;

  std::vector<int> adjacencyTarget(2 * schoolCount + 2, 0);
  std::vector<int> insertionCursor(schoolCount + 2, 0);
  for (int schoolIndex = 1; schoolIndex <= schoolCount; ++schoolIndex) {
    insertionCursor[schoolIndex] = adjacencyStart[schoolIndex];
  }
  for (int childSchool = 2; childSchool <= schoolCount; ++childSchool) {
    int parentValue = parentSchool[childSchool];
    adjacencyTarget[insertionCursor[parentValue]++] = childSchool;
    adjacencyTarget[insertionCursor[childSchool]++] = parentValue;
  }

  std::vector<char> isRemoved(schoolCount + 1, 0);
  std::vector<int> traversalParent(schoolCount + 1, 0);
  std::vector<int> subtreeSize(schoolCount + 1, 0);
  std::vector<int> largestChild(schoolCount + 1, 0);
  std::vector<int> nodeList(schoolCount + 2, 0);
  std::vector<int> nodeStack(schoolCount + 2, 0);
  std::vector<int> balanceStack(schoolCount + 2, 0);
  std::vector<std::int64_t> weightStack(schoolCount + 2, 0);
  std::vector<int> branchList(schoolCount + 2, 0);
  std::vector<int> touchedList(schoolCount + 2, 0);
  std::vector<int> componentStart(schoolCount + 2, 0);
  std::vector<int> componentLength(schoolCount + 2, 0);

  const int balanceOffset = schoolCount + 1;
  const int balanceTableSize = 2 * schoolCount + 3;
  std::vector<std::int64_t> bestWeight(balanceTableSize, 0);
  std::vector<std::int64_t> branchWeight(balanceTableSize, 0);
  std::vector<int> bestStamp(balanceTableSize, -1);
  std::vector<int> branchStamp(balanceTableSize, -1);

  int stampCounter = 0;
  int branchStampCounter = 0;
  std::int64_t bestAnswer = -(static_cast<std::int64_t>(1) << 60);

  int nodeCount = 0;
  int stackTop = 0;
  nodeStack[0] = 1;
  traversalParent[1] = 0;
  while (stackTop >= 0) {
    int currentSchool = nodeStack[stackTop];
    --stackTop;
    nodeList[nodeCount] = currentSchool;
    ++nodeCount;
    subtreeSize[currentSchool] = 1;
    largestChild[currentSchool] = 0;
    int edgePos = adjacencyStart[currentSchool];
    int edgeEnd = adjacencyStart[currentSchool + 1];
    while (edgePos < edgeEnd) {
      int neighborSchool = adjacencyTarget[edgePos];
      if (neighborSchool != traversalParent[currentSchool] && !isRemoved[neighborSchool]) {
        traversalParent[neighborSchool] = currentSchool;
        ++stackTop;
        nodeStack[stackTop] = neighborSchool;
      }
      ++edgePos;
    }
  }

  int decompositionTop = 0;
  componentStart[0] = 0;
  componentLength[0] = nodeCount;

  while (decompositionTop >= 0) {
    int startIndex = componentStart[decompositionTop];
    int componentTotal = componentLength[decompositionTop];
    --decompositionTop;

    int centroidSchool = nodeList[startIndex];
    int bestSplit = componentTotal + 1;
    for (int reverseIndex = startIndex + componentTotal - 1; reverseIndex >= startIndex; --reverseIndex) {
      int currentSchool = nodeList[reverseIndex];
      int largestPart = componentTotal - subtreeSize[currentSchool];
      if (largestChild[currentSchool] > largestPart) {
        largestPart = largestChild[currentSchool];
      }
      if (largestPart < bestSplit) {
        bestSplit = largestPart;
        centroidSchool = currentSchool;
      }
      if (reverseIndex > startIndex) {
        int parentValue = traversalParent[currentSchool];
        subtreeSize[parentValue] += subtreeSize[currentSchool];
        if (subtreeSize[currentSchool] > largestChild[parentValue]) {
          largestChild[parentValue] = subtreeSize[currentSchool];
        }
      }
    }

    isRemoved[centroidSchool] = 1;
    ++stampCounter;
    int centroidSign = colorSign[centroidSchool];
    std::int64_t centroidHappiness = happiness[centroidSchool];
    int centroidBalance = centroidSign + balanceOffset;
    bestWeight[centroidBalance] = centroidHappiness;
    bestStamp[centroidBalance] = stampCounter;
    int touchedCount = 1;
    touchedList[0] = centroidBalance;

    int writeIndex = startIndex;
    int centroidEdge = adjacencyStart[centroidSchool];
    int centroidEdgeEnd = adjacencyStart[centroidSchool + 1];
    while (centroidEdge < centroidEdgeEnd) {
      int branchSchool = adjacencyTarget[centroidEdge];
      ++centroidEdge;
      if (isRemoved[branchSchool]) {
        continue;
      }
      int branchStart = writeIndex;
      ++branchStampCounter;
      int branchCount = 0;
      int branchTop = 0;
      nodeStack[0] = branchSchool;
      balanceStack[0] = centroidSign + colorSign[branchSchool];
      weightStack[0] = centroidHappiness + happiness[branchSchool];
      traversalParent[branchSchool] = centroidSchool;
      while (branchTop >= 0) {
        int currentSchool = nodeStack[branchTop];
        int currentBalance = balanceStack[branchTop];
        std::int64_t currentWeight = weightStack[branchTop];
        --branchTop;
        nodeList[writeIndex] = currentSchool;
        ++writeIndex;
        subtreeSize[currentSchool] = 1;
        largestChild[currentSchool] = 0;
        int targetBalance = centroidSign - currentBalance + balanceOffset;
        if (bestStamp[targetBalance] == stampCounter) {
          std::int64_t candidateAnswer = currentWeight + bestWeight[targetBalance] - centroidHappiness;
          if (candidateAnswer > bestAnswer) {
            bestAnswer = candidateAnswer;
          }
        }
        int storageBalance = currentBalance + balanceOffset;
        if (branchStamp[storageBalance] != branchStampCounter) {
          branchStamp[storageBalance] = branchStampCounter;
          branchWeight[storageBalance] = currentWeight;
          branchList[branchCount] = storageBalance;
          ++branchCount;
        } else if (currentWeight > branchWeight[storageBalance]) {
          branchWeight[storageBalance] = currentWeight;
        }
        int edgePos = adjacencyStart[currentSchool];
        int edgeEnd = adjacencyStart[currentSchool + 1];
        while (edgePos < edgeEnd) {
          int neighborSchool = adjacencyTarget[edgePos];
          if (neighborSchool != traversalParent[currentSchool] && !isRemoved[neighborSchool]) {
            traversalParent[neighborSchool] = currentSchool;
            ++branchTop;
            nodeStack[branchTop] = neighborSchool;
            balanceStack[branchTop] = currentBalance + colorSign[neighborSchool];
            weightStack[branchTop] = currentWeight + happiness[neighborSchool];
          }
          ++edgePos;
        }
      }
      for (int listIndex = 0; listIndex < branchCount; ++listIndex) {
        int storageBalance = branchList[listIndex];
        if (bestStamp[storageBalance] != stampCounter || branchWeight[storageBalance] > bestWeight[storageBalance]) {
          bestStamp[storageBalance] = stampCounter;
          bestWeight[storageBalance] = branchWeight[storageBalance];
          touchedList[touchedCount] = storageBalance;
          ++touchedCount;
        }
      }
      if (writeIndex > branchStart) {
        ++decompositionTop;
        componentStart[decompositionTop] = branchStart;
        componentLength[decompositionTop] = writeIndex - branchStart;
      }
    }

    for (int listIndex = 0; listIndex < touchedCount; ++listIndex) {
      bestStamp[touchedList[listIndex]] = -1;
    }
  }

  char outputBuffer[32];
  int outputLength = 0;
  std::int64_t answer = bestAnswer;
  if (answer < 0) {
    outputBuffer[outputLength++] = '-';
    answer = -answer;
  }
  char reversedDigits[24];
  int digitCount = 0;
  do {
    reversedDigits[digitCount++] = static_cast<char>('0' + answer % 10);
    answer /= 10;
  } while (answer > 0);
  while (digitCount > 0) {
    outputBuffer[outputLength++] = reversedDigits[--digitCount];
  }
  outputBuffer[outputLength++] = '\n';
  std::fwrite(outputBuffer, 1, static_cast<std::size_t>(outputLength), stdout);
  return 0;
}
