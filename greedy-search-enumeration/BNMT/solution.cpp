#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <string>
#include <vector>

static constexpr int maxDimension = 40;
static constexpr int maxGraphNodes = 2 * maxDimension + 2;
static constexpr int infiniteDistance = 1000000000;

struct FlowEdge {
  int targetNode;
  int capacity;
  int cost;
  int reverseIndex;
};

struct TargetCandidate {
  int rowTarget;
  int colTarget;
  int lowerBound;
};

static std::vector<FlowEdge> flowGraph[maxGraphNodes];
static int nodeDistance[maxGraphNodes];
static int nodePotential[maxGraphNodes];
static int currentEdge[maxGraphNodes];
static bool visitedNode[maxGraphNodes];

static inline void addFlowEdge(int fromNode, int toNode, int capacity, int cost) {
  int forwardIdx = static_cast<int>(flowGraph[fromNode].size());
  int reverseIdx = static_cast<int>(flowGraph[toNode].size());
  flowGraph[fromNode].push_back({toNode, capacity, cost, reverseIdx});
  flowGraph[toNode].push_back({fromNode, 0, -cost, forwardIdx});
}

static int augmentZeroCost(int curNode, int sinkNode, int maxPush) {
  if (curNode == sinkNode) {
    return maxPush;
  }
  visitedNode[curNode] = true;
  int totalPushed = 0;
  int edgeCount = static_cast<int>(flowGraph[curNode].size());
  for (int &edgeIdx = currentEdge[curNode]; edgeIdx < edgeCount; ++edgeIdx) {
    FlowEdge &edge = flowGraph[curNode][edgeIdx];
    if (edge.capacity > 0 && !visitedNode[edge.targetNode] &&
        nodePotential[curNode] + edge.cost == nodePotential[edge.targetNode]) {
      int pushed = augmentZeroCost(edge.targetNode, sinkNode, std::min(maxPush - totalPushed, edge.capacity));
      if (pushed > 0) {
        edge.capacity -= pushed;
        flowGraph[edge.targetNode][edge.reverseIndex].capacity += pushed;
        totalPushed += pushed;
        if (totalPushed == maxPush) {
          visitedNode[curNode] = false;
          return totalPushed;
        }
      }
    }
  }
  return totalPushed;
}

static int minFlipsForTarget(int rowCount, int colCount, const uint8_t *cells, const int *rowSums,
                             const int *colSums, int rowTarget, int colTarget, int bestAnswer) {
  int sourceNode = rowCount + colCount;
  int sinkNode = sourceNode + 1;
  int nodeCount = sinkNode + 1;

  for (int nodeIdx = 0; nodeIdx < nodeCount; ++nodeIdx) {
    flowGraph[nodeIdx].clear();
    nodePotential[nodeIdx] = 0;
  }

  int neededFlow = 0;
  for (int rowIdx = 0; rowIdx < rowCount; ++rowIdx) {
    if (rowSums[rowIdx] < rowTarget) {
      int deficit = rowTarget - rowSums[rowIdx];
      addFlowEdge(sourceNode, rowIdx, deficit, 0);
      neededFlow += deficit;
    } else if (rowSums[rowIdx] > rowTarget) {
      addFlowEdge(rowIdx, sinkNode, rowSums[rowIdx] - rowTarget, 0);
    }
  }
  for (int colIdx = 0; colIdx < colCount; ++colIdx) {
    if (colSums[colIdx] > colTarget) {
      int surplus = colSums[colIdx] - colTarget;
      addFlowEdge(sourceNode, rowCount + colIdx, surplus, 0);
      neededFlow += surplus;
    } else if (colSums[colIdx] < colTarget) {
      addFlowEdge(rowCount + colIdx, sinkNode, colTarget - colSums[colIdx], 0);
    }
  }
  if (neededFlow == 0) {
    return 0;
  }

  for (int rowIdx = 0; rowIdx < rowCount; ++rowIdx) {
    const uint8_t *rowCells = cells + rowIdx * colCount;
    for (int colIdx = 0; colIdx < colCount; ++colIdx) {
      if (rowCells[colIdx] == 0) {
        addFlowEdge(rowIdx, rowCount + colIdx, 1, 1);
      } else {
        addFlowEdge(rowCount + colIdx, rowIdx, 1, 1);
      }
    }
  }

  int sentFlow = 0;
  int totalFlips = 0;
  while (sentFlow < neededFlow) {
    for (int nodeIdx = 0; nodeIdx < nodeCount; ++nodeIdx) {
      nodeDistance[nodeIdx] = infiniteDistance;
      visitedNode[nodeIdx] = false;
    }
    nodeDistance[sourceNode] = 0;
    for (int stepIdx = 0; stepIdx < nodeCount; ++stepIdx) {
      int bestNode = -1;
      int bestDist = infiniteDistance;
      for (int nodeIdx = 0; nodeIdx < nodeCount; ++nodeIdx) {
        if (!visitedNode[nodeIdx] && nodeDistance[nodeIdx] < bestDist) {
          bestDist = nodeDistance[nodeIdx];
          bestNode = nodeIdx;
        }
      }
      if (bestNode == -1) {
        break;
      }
      visitedNode[bestNode] = true;
      int basePotential = nodePotential[bestNode];
      for (const FlowEdge &edge : flowGraph[bestNode]) {
        if (edge.capacity > 0) {
          int nextDist = bestDist + edge.cost + basePotential - nodePotential[edge.targetNode];
          if (nextDist < nodeDistance[edge.targetNode]) {
            nodeDistance[edge.targetNode] = nextDist;
          }
        }
      }
    }
    if (nodeDistance[sinkNode] == infiniteDistance) {
      return -1;
    }
    for (int nodeIdx = 0; nodeIdx < nodeCount; ++nodeIdx) {
      if (nodeDistance[nodeIdx] < infiniteDistance) {
        nodePotential[nodeIdx] += nodeDistance[nodeIdx];
      }
    }
    int pathCost = nodePotential[sinkNode];
    if (totalFlips + (neededFlow - sentFlow) * pathCost >= bestAnswer) {
      return bestAnswer;
    }
    for (int nodeIdx = 0; nodeIdx < nodeCount; ++nodeIdx) {
      currentEdge[nodeIdx] = 0;
      visitedNode[nodeIdx] = false;
    }
    int pushed = augmentZeroCost(sourceNode, sinkNode, neededFlow - sentFlow);
    sentFlow += pushed;
    totalFlips += pushed * pathCost;
    if (totalFlips >= bestAnswer) {
      return bestAnswer;
    }
  }
  return totalFlips;
}

static std::string readAllInput() {
  std::string inputData;
  char chunk[1 << 16];
  while (true) {
    size_t gotBytes = std::fread(chunk, 1, sizeof(chunk), stdin);
    if (gotBytes == 0) {
      break;
    }
    inputData.append(chunk, gotBytes);
  }
  return inputData;
}

static inline int nextInt(const std::string &data, size_t &pos) {
  const char *rawPtr = data.data();
  size_t totalLen = data.size();
  while (pos < totalLen && (rawPtr[pos] < '0' || rawPtr[pos] > '9')) {
    pos += 1;
  }
  int value = 0;
  while (pos < totalLen && rawPtr[pos] >= '0' && rawPtr[pos] <= '9') {
    value = value * 10 + (rawPtr[pos] - '0');
    pos += 1;
  }
  return value;
}

static inline uint8_t nextBit(const std::string &data, size_t &pos) {
  const char *rawPtr = data.data();
  size_t totalLen = data.size();
  while (pos < totalLen && rawPtr[pos] != '0' && rawPtr[pos] != '1') {
    pos += 1;
  }
  uint8_t bitVal = static_cast<uint8_t>(rawPtr[pos] - '0');
  pos += 1;
  return bitVal;
}

static void appendCaseLine(std::string &buffer, int caseNumber, int resultValue) {
  char lineBuf[32];
  int lineLen = std::snprintf(lineBuf, sizeof(lineBuf), "Case %d: %d\n", caseNumber, resultValue);
  buffer.append(lineBuf, static_cast<size_t>(lineLen));
}

int main() {
  std::string inputData = readAllInput();
  size_t scanPos = 0;
  int caseCount = nextInt(inputData, scanPos);
  std::string outputBuffer;
  outputBuffer.reserve(static_cast<size_t>(caseCount) * 16);

  uint8_t cells[maxDimension * maxDimension];
  int rowSums[maxDimension];
  int colSums[maxDimension];
  TargetCandidate candidates[maxDimension + 1];

  for (int caseIndex = 1; caseIndex <= caseCount; ++caseIndex) {
    int rowCount = nextInt(inputData, scanPos);
    int colCount = nextInt(inputData, scanPos);
    for (int rowIdx = 0; rowIdx < rowCount; ++rowIdx) {
      rowSums[rowIdx] = 0;
    }
    for (int colIdx = 0; colIdx < colCount; ++colIdx) {
      colSums[colIdx] = 0;
    }
    int oneCount = 0;
    for (int rowIdx = 0; rowIdx < rowCount; ++rowIdx) {
      for (int colIdx = 0; colIdx < colCount; ++colIdx) {
        uint8_t bitVal = nextBit(inputData, scanPos);
        cells[rowIdx * colCount + colIdx] = bitVal;
        rowSums[rowIdx] += bitVal;
        colSums[colIdx] += bitVal;
        oneCount += bitVal;
      }
    }
    int commonDivisor = std::gcd(rowCount, colCount);
    int rowStep = colCount / commonDivisor;
    int colStep = rowCount / commonDivisor;
    int candidateCount = 0;
    for (int rowTarget = 0, colTarget = 0; rowTarget <= colCount; rowTarget += rowStep, colTarget += colStep) {
      int rowBound = 0;
      for (int rowIdx = 0; rowIdx < rowCount; ++rowIdx) {
        rowBound += std::abs(rowSums[rowIdx] - rowTarget);
      }
      int colBound = 0;
      for (int colIdx = 0; colIdx < colCount; ++colIdx) {
        colBound += std::abs(colSums[colIdx] - colTarget);
      }
      candidates[candidateCount++] = {rowTarget, colTarget, std::max(rowBound, colBound)};
    }
    std::sort(candidates, candidates + candidateCount, [](const TargetCandidate &first, const TargetCandidate &second) {
      return first.lowerBound < second.lowerBound;
    });
    int bestAnswer = std::min(oneCount, rowCount * colCount - oneCount);
    for (int candIdx = 0; candIdx < candidateCount; ++candIdx) {
      if (candidates[candIdx].lowerBound >= bestAnswer) {
        break;
      }
      int flips = minFlipsForTarget(rowCount, colCount, cells, rowSums, colSums, candidates[candIdx].rowTarget,
                                    candidates[candIdx].colTarget, bestAnswer);
      if (flips >= 0 && flips < bestAnswer) {
        bestAnswer = flips;
      }
    }
    appendCaseLine(outputBuffer, caseIndex, bestAnswer);
  }

  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
