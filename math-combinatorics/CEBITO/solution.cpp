#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <numeric>
#include <string>
#include <utility>
#include <vector>

using namespace std;

static constexpr int32_t maxNameCodes = 11881376;
static constexpr int32_t nameLength = 5;
static constexpr int32_t alphaCount = 26;
static constexpr size_t readChunkBytes = 1u << 20;
static constexpr size_t flushBlockBytes = 1u << 18;
static constexpr int32_t noNode = -1;
static constexpr int32_t neverSlot = -1;
static constexpr int32_t noSlot = -99;
static constexpr int64_t hugeCost = 1000000000000000000LL;
static constexpr double hugeScore = 1e300;
static constexpr double invLn2 = 1.4426950408889634;
static constexpr int32_t smallDpLimit = 10;
static constexpr int32_t smallMaskLimit = 1 << smallDpLimit;
static constexpr int32_t pathDpLimit = 96;
static constexpr int32_t wholePathExactLimit = 600;
static constexpr int32_t maxRotateDegree = 256;
static constexpr int32_t maxPromoteDegree = 128;
static constexpr int32_t maxPromoteDepth = 127;

static int32_t nameToNode[maxNameCodes];
static string inputData;
static size_t scanPos;
static int32_t witchCount;
static vector<char> witchNames;
static vector<int32_t> weights, treeParent;

static vector<int32_t> adjStart, adjEnd, adjTo;
static vector<int32_t> enterTime, exitTime, childStart, childEnd, childEnter, childNode;
static vector<int32_t> parentElimChild, childElimChild;

static vector<int32_t> elimParent, elimHead, elimNext, elimPrev, elimSlot, elimDegree;
static vector<int64_t> elimCost, candCost;
static vector<uint32_t> markStamp;
static uint32_t currentStamp = 1;
static int32_t elimRoot;

static vector<uint8_t> removed;
static vector<int32_t> compParent, compNodes, subSize;
static vector<int64_t> subWeight;
static vector<int32_t> workStart, workParent, elimOrder;
static vector<int32_t> candHead, candNext;
static int32_t candRoot;
static vector<double> log2Table;

static int32_t smallAdj[smallDpLimit];
static int64_t smallWeight[smallDpLimit];
static int64_t smallDpCost[smallMaskLimit];
static int8_t smallDpRoot[smallMaskLimit];
static vector<int8_t> smallLocalIndex;

static int64_t pathDpCost[pathDpLimit][pathDpLimit];
static int16_t pathDpMid[pathDpLimit][pathDpLimit];

static uint64_t rngState = 0x9e3779b97f4a7c15ULL;
static char outputBuffer[flushBlockBytes + 64];
static size_t outputPos;

struct StrategySpec {
  int32_t kind;
  double powerValue;
  double balanceCap;
  double mixBeta;
};

struct SavedElimTree {
  int64_t totalCost = hugeCost;
  int32_t rootNode = noNode;
  vector<int32_t> headLinks, nextLinks;
};

static inline double nextRandomUnit() {
  uint64_t state = rngState;
  state ^= state << 13;
  state ^= state >> 7;
  state ^= state << 17;
  rngState = state;
  return static_cast<double>(state >> 11) * (1.0 / 9007199254740992.0);
}

static void readAllInput() {
  inputData.reserve(readChunkBytes);
  char chunk[readChunkBytes];
  while (true) {
    size_t bytesRead = fread(chunk, 1, readChunkBytes, stdin);
    if (bytesRead == 0) break;
    inputData.append(chunk, bytesRead);
  }
}

static inline bool isAsciiLetter(char ch) {
  return (ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z');
}

static inline int32_t nextInt() {
  size_t totalLen = inputData.size();
  while (scanPos < totalLen && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) ++scanPos;
  int32_t value = 0;
  while (scanPos < totalLen) {
    char ch = inputData[scanPos];
    if (ch < '0' || ch > '9') break;
    value = value * 10 + (ch - '0');
    ++scanPos;
  }
  return value;
}

static inline void skipWord() {
  size_t totalLen = inputData.size();
  while (scanPos < totalLen && !isAsciiLetter(inputData[scanPos])) ++scanPos;
  while (scanPos < totalLen && isAsciiLetter(inputData[scanPos])) ++scanPos;
}

static inline int32_t readNameCode(int32_t storeNode) {
  size_t totalLen = inputData.size();
  while (scanPos < totalLen && !isAsciiLetter(inputData[scanPos])) ++scanPos;
  int32_t code = 0;
  int32_t nameOffset = storeNode * nameLength;
  for (int i = 0; i < nameLength; ++i) {
    char ch = inputData[scanPos++];
    if (storeNode >= 0) witchNames[nameOffset + i] = ch;
    code = code * alphaCount + (i == 0 ? ch - 'A' : ch - 'a');
  }
  while (scanPos < totalLen && isAsciiLetter(inputData[scanPos])) ++scanPos;
  return code;
}

static inline void flushOutput(bool forceFlush) {
  if ((forceFlush || outputPos >= flushBlockBytes) && outputPos > 0) {
    fwrite(outputBuffer, 1, outputPos, stdout);
    outputPos = 0;
  }
}

static inline void appendName(int32_t nodeIdx) {
  const char* namePtr = &witchNames[nodeIdx * nameLength];
  memcpy(outputBuffer + outputPos, namePtr, nameLength);
  outputPos += nameLength;
}

static inline void appendNever() {
  memcpy(outputBuffer + outputPos, "NEVER", nameLength);
  outputPos += nameLength;
}

static void buildTreeIndexes() {
  vector<int32_t> degree(witchCount, 0), childDegree(witchCount, 0);
  for (int i = 1; i < witchCount; ++i) {
    ++degree[i];
    ++degree[treeParent[i]];
    ++childDegree[treeParent[i]];
  }
  adjStart.assign(witchCount + 1, 0);
  childStart.assign(witchCount + 1, 0);
  for (int i = 0; i < witchCount; ++i) {
    adjStart[i + 1] = adjStart[i] + degree[i];
    childStart[i + 1] = childStart[i] + childDegree[i];
  }
  adjEnd = adjStart;
  childEnd = childStart;
  int32_t childSlotCount = (witchCount > 1) ? (witchCount - 1) : 1;
  adjTo.resize(childSlotCount * 2);
  childNode.resize(childSlotCount);
  for (int i = 1; i < witchCount; ++i) {
    int32_t parentNode = treeParent[i];
    adjTo[adjEnd[parentNode]++] = i;
    adjTo[adjEnd[i]++] = parentNode;
    childNode[childEnd[parentNode]++] = i;
  }

  enterTime.resize(witchCount);
  exitTime.resize(witchCount);
  vector<int32_t> stackNode, stackCursor;
  stackNode.reserve(witchCount);
  stackCursor.reserve(witchCount);
  int32_t timer = 0;
  stackNode.push_back(0);
  stackCursor.push_back(childStart[0]);
  enterTime[0] = timer++;
  while (!stackNode.empty()) {
    int32_t current = stackNode.back();
    int32_t cursor = stackCursor.back();
    if (cursor < childEnd[current]) {
      stackCursor.back() = cursor + 1;
      int32_t child = childNode[cursor];
      enterTime[child] = timer++;
      stackNode.push_back(child);
      stackCursor.push_back(childStart[child]);
    } else {
      exitTime[current] = timer;
      stackNode.pop_back();
      stackCursor.pop_back();
    }
  }
  childEnter.resize(childSlotCount);
  for (int i = 0; i < witchCount; ++i) {
    for (int idx = childStart[i]; idx < childEnd[i]; ++idx) {
      childEnter[idx] = enterTime[childNode[idx]];
    }
  }
}

static inline int32_t directionSlot(int32_t sourceNode, int32_t targetNode) {
  int32_t srcEnter = enterTime[sourceNode];
  int32_t tgtEnter = enterTime[targetNode];
  if (tgtEnter < srcEnter || tgtEnter >= exitTime[sourceNode]) return neverSlot;
  int32_t leftIdx = childStart[sourceNode];
  int32_t rightIdx = childEnd[sourceNode];
  if (rightIdx - leftIdx == 1) return leftIdx;
  if (rightIdx - leftIdx <= 8) {
    for (int i = leftIdx; i < rightIdx; ++i) {
      if (tgtEnter < exitTime[childNode[i]]) return i;
    }
    return rightIdx - 1;
  }
  int32_t lo = leftIdx, hi = rightIdx - 1, answer = leftIdx;
  while (lo <= hi) {
    int32_t mid = (lo + hi) >> 1;
    if (childEnter[mid] <= tgtEnter) {
      answer = mid;
      lo = mid + 1;
    } else {
      hi = mid - 1;
    }
  }
  return answer;
}

static inline double fastLog2Ratio(double totalWeight, double maxPartWeight) {
  double fraction = (totalWeight - maxPartWeight) / totalWeight;
  if (fraction <= 0.25) {
    return invLn2 * fraction * (1.0 + fraction * (0.5 + fraction * 0.3333333333333333));
  }
  return log2(totalWeight / maxPartWeight);
}

static inline double fastPower(double baseValue, double powerValue) {
  if (powerValue == 1.0) return baseValue;
  if (powerValue == 2.0) return baseValue * baseValue;
  if (powerValue == 1.5) return baseValue * sqrt(baseValue);
  if (powerValue == 3.0) return baseValue * baseValue * baseValue;
  if (powerValue == 4.0) {
    double squared = baseValue * baseValue;
    return squared * squared;
  }
  return pow(baseValue, powerValue);
}

static int64_t buildSchafferRanking() {
  vector<int32_t> bfsOrder;
  bfsOrder.reserve(witchCount);
  bfsOrder.push_back(0);
  for (int i = 0; i < witchCount; ++i) {
    int32_t current = bfsOrder[i];
    for (int idx = childStart[current]; idx < childEnd[current]; ++idx) {
      bfsOrder.push_back(childNode[idx]);
    }
  }
  vector<uint64_t> visibleMask(witchCount, 0);
  vector<int32_t> nodeRank(witchCount, 0);
  for (int i = witchCount - 1; i >= 0; --i) {
    int32_t current = bfsOrder[i];
    uint64_t unionMask = 0, duplicateMask = 0;
    for (int idx = childStart[current]; idx < childEnd[current]; ++idx) {
      uint64_t childMask = visibleMask[childNode[idx]];
      duplicateMask |= (unionMask & childMask);
      unionMask |= childMask;
    }
    int32_t chosenRank = (duplicateMask == 0)
      ? __builtin_ctzll(~unionMask)
      : (63 - __builtin_clzll(duplicateMask) + 1 +
       __builtin_ctzll((~unionMask) >> (64 - __builtin_clzll(duplicateMask))));
    nodeRank[current] = chosenRank;
    uint64_t keptAbove = (chosenRank >= 63) ? 0ULL : ((unionMask >> (chosenRank + 1)) << (chosenRank + 1));
    visibleMask[current] = keptAbove | (1ULL << chosenRank);
  }

  int32_t maxRank = *max_element(nodeRank.begin(), nodeRank.end());
  vector<int32_t> bucketHead(maxRank + 1, noNode), bucketNext(witchCount, noNode);
  for (int i = 0; i < witchCount; ++i) {
    bucketNext[i] = bucketHead[nodeRank[i]];
    bucketHead[nodeRank[i]] = i;
  }

  vector<int32_t> dsuParent(witchCount);
  iota(dsuParent.begin(), dsuParent.end(), 0);
  vector<uint8_t> activated(witchCount, 0);
  auto findRoot = [&](int32_t nodeIdx) {
    int32_t rootIdx = nodeIdx;
    while (dsuParent[rootIdx] != rootIdx) rootIdx = dsuParent[rootIdx];
    while (dsuParent[nodeIdx] != rootIdx) {
      int32_t nextIdx = dsuParent[nodeIdx];
      dsuParent[nodeIdx] = rootIdx;
      nodeIdx = nextIdx;
    }
    return rootIdx;
  };

  fill(candHead.begin(), candHead.end(), noNode);
  fill(candNext.begin(), candNext.end(), noNode);
  int32_t lastRoot = 0;
  for (int rankVal = 0; rankVal <= maxRank; ++rankVal) {
    for (int32_t node = bucketHead[rankVal]; node != noNode; node = bucketNext[node]) {
      activated[node] = 1;
      lastRoot = node;
      for (int edgeIdx = adjStart[node]; edgeIdx < adjEnd[node]; ++edgeIdx) {
        int32_t neighbor = adjTo[edgeIdx];
        if (!activated[neighbor]) continue;
        int32_t compRoot = findRoot(neighbor);
        if (compRoot != node) {
          candNext[compRoot] = candHead[node];
          candHead[node] = compRoot;
          dsuParent[compRoot] = node;
        }
      }
    }
  }

  candRoot = lastRoot;
  vector<int32_t> stack = {candRoot}, order;
  order.reserve(witchCount);
  while (!stack.empty()) {
    int32_t node = stack.back();
    stack.pop_back();
    order.push_back(node);
    for (int32_t child = candHead[node]; child != noNode; child = candNext[child]) {
      stack.push_back(child);
    }
  }
  for (int i = witchCount - 1; i >= 0; --i) {
    int32_t node = order[i];
    int64_t maxChild = 0;
    for (int32_t child = candHead[node]; child != noNode; child = candNext[child]) {
      if (candCost[child] > maxChild) maxChild = candCost[child];
    }
    candCost[node] = weights[node] + maxChild;
  }
  return candCost[candRoot];
}

static inline int32_t extractMaskComponent(int32_t& remain) {
  int32_t seedBit = remain & -remain;
  int32_t compMask = seedBit;
  remain ^= seedBit;
  int32_t queue[smallDpLimit];
  int32_t queueHead = 0, queueTail = 1;
  queue[0] = __builtin_ctz(seedBit);
  while (queueHead < queueTail) {
    int32_t nextBits = smallAdj[queue[queueHead++]] & remain;
    while (nextBits != 0) {
      int32_t neighborBit = nextBits & -nextBits;
      nextBits ^= neighborBit;
      remain ^= neighborBit;
      compMask |= neighborBit;
      queue[queueTail++] = __builtin_ctz(neighborBit);
    }
  }
  return compMask;
}

static int64_t solveSmallMask(int32_t mask) {
  if (smallDpCost[mask] >= 0) return smallDpCost[mask];
  if ((mask & (mask - 1)) == 0) {
    int32_t bitIdx = __builtin_ctz(mask);
    smallDpRoot[mask] = static_cast<int8_t>(bitIdx);
    return smallDpCost[mask] = smallWeight[bitIdx];
  }
  int64_t bestLocal = hugeCost;
  int8_t bestChoice = 0;
  for (int32_t pickBits = mask; pickBits != 0; pickBits &= pickBits - 1) {
    int32_t rootBit = __builtin_ctz(pickBits);
    int32_t remain = mask ^ (1 << rootBit);
    int64_t maxChildCost = 0;
    while (remain != 0) {
      int64_t childCost = solveSmallMask(extractMaskComponent(remain));
      if (childCost > maxChildCost) {
        maxChildCost = childCost;
        if (smallWeight[rootBit] + maxChildCost >= bestLocal) break;
      }
    }
    int64_t candidate = smallWeight[rootBit] + maxChildCost;
    if (candidate < bestLocal) {
      bestLocal = candidate;
      bestChoice = static_cast<int8_t>(rootBit);
    }
  }
  smallDpRoot[mask] = bestChoice;
  return smallDpCost[mask] = bestLocal;
}

static void emitSmallMask(int32_t mask, int32_t parentElim, int32_t& orderLen, const int32_t* localNodes) {
  int32_t rootBit = smallDpRoot[mask];
  int32_t node = localNodes[rootBit];
  removed[node] = 1;
  elimOrder[orderLen++] = node;
  if (parentElim == noNode) {
    candRoot = node;
  } else {
    candNext[node] = candHead[parentElim];
    candHead[parentElim] = node;
  }
  int32_t remain = mask ^ (1 << rootBit);
  while (remain != 0) {
    emitSmallMask(extractMaskComponent(remain), node, orderLen, localNodes);
  }
}

static int64_t emitExactPath(
  const int32_t* pathSeq,
  int32_t pathLen,
  int32_t parentElim,
  int32_t& orderLen,
  int64_t* dpCost,
  int16_t* dpMid,
  int32_t stride
) {
  for (int i = 0; i < pathLen; ++i) {
    dpCost[static_cast<size_t>(i) * stride + i] = weights[pathSeq[i]];
    dpMid[static_cast<size_t>(i) * stride + i] = static_cast<int16_t>(i);
  }
  for (int segLen = 2; segLen <= pathLen; ++segLen) {
    for (int leftIdx = 0; leftIdx + segLen <= pathLen; ++leftIdx) {
      int32_t rightIdx = leftIdx + segLen - 1;
      int64_t bestVal = hugeCost;
      int32_t bestMid = leftIdx;
      size_t rowOffset = static_cast<size_t>(leftIdx) * stride;
      for (int midIdx = leftIdx; midIdx <= rightIdx; ++midIdx) {
        int64_t leftCost = (midIdx > leftIdx) ? dpCost[rowOffset + midIdx - 1] : 0;
        int64_t rightCost = (midIdx < rightIdx) ? dpCost[static_cast<size_t>(midIdx + 1) * stride + rightIdx] : 0;
        int64_t candidate = weights[pathSeq[midIdx]] + (leftCost > rightCost ? leftCost : rightCost);
        if (candidate < bestVal) {
          bestVal = candidate;
          bestMid = midIdx;
        }
      }
      dpCost[rowOffset + rightIdx] = bestVal;
      dpMid[rowOffset + rightIdx] = static_cast<int16_t>(bestMid);
    }
  }
  struct PathFrame { int32_t leftIdx, rightIdx, parentNode; };
  vector<PathFrame> stack;
  stack.reserve(pathLen);
  stack.push_back({0, pathLen - 1, parentElim});
  while (!stack.empty()) {
    PathFrame frame = stack.back();
    stack.pop_back();
    int32_t midIdx = dpMid[static_cast<size_t>(frame.leftIdx) * stride + frame.rightIdx];
    int32_t node = pathSeq[midIdx];
    removed[node] = 1;
    elimOrder[orderLen++] = node;
    if (frame.parentNode == noNode) {
      candRoot = node;
    } else {
      candNext[node] = candHead[frame.parentNode];
      candHead[frame.parentNode] = node;
    }
    if (frame.leftIdx < midIdx) stack.push_back({frame.leftIdx, midIdx - 1, node});
    if (midIdx < frame.rightIdx) stack.push_back({midIdx + 1, frame.rightIdx, node});
  }
  return dpCost[pathLen - 1];
}

static bool tryExactPathComponent(int32_t compLen, int32_t parentElim, int32_t& orderLen) {
  if (compLen > pathDpLimit || compLen <= 2) return false;
  int32_t endpoint = noNode;
  for (int i = 0; i < compLen; ++i) {
    int32_t node = compNodes[i];
    int32_t degree = 0;
    for (int edgeIdx = adjStart[node]; edgeIdx < adjEnd[node]; ++edgeIdx) {
      if (!removed[adjTo[edgeIdx]]) ++degree;
    }
    if (degree > 2) return false;
    if (degree == 1) endpoint = node;
  }
  if (endpoint == noNode) return false;
  int32_t pathSeq[pathDpLimit];
  int32_t prevNode = noNode, curNode = endpoint;
  for (int i = 0; i < compLen; ++i) {
    pathSeq[i] = curNode;
    int32_t nextNode = noNode;
    for (int edgeIdx = adjStart[curNode]; edgeIdx < adjEnd[curNode]; ++edgeIdx) {
      int32_t neighbor = adjTo[edgeIdx];
      if (!removed[neighbor] && neighbor != prevNode) {
        nextNode = neighbor;
        break;
      }
    }
    prevNode = curNode;
    curNode = nextNode;
  }
  emitExactPath(pathSeq, compLen, parentElim, orderLen, &pathDpCost[0][0], &pathDpMid[0][0], pathDpLimit);
  return true;
}

static bool tryWholePathExact() {
  if (witchCount > wholePathExactLimit || witchCount <= 2) return false;
  int32_t endpoint = noNode;
  for (int i = 0; i < witchCount; ++i) {
    int32_t degree = adjEnd[i] - adjStart[i];
    if (degree > 2) return false;
    if (degree == 1) endpoint = i;
  }
  if (endpoint == noNode) return false;
  vector<int32_t> pathSeq(witchCount);
  int32_t prevNode = noNode, curNode = endpoint;
  for (int i = 0; i < witchCount; ++i) {
    pathSeq[i] = curNode;
    int32_t nextNode = noNode;
    for (int edgeIdx = adjStart[curNode]; edgeIdx < adjEnd[curNode]; ++edgeIdx) {
      int32_t neighbor = adjTo[edgeIdx];
      if (neighbor != prevNode) {
        nextNode = neighbor;
        break;
      }
    }
    prevNode = curNode;
    curNode = nextNode;
  }
  size_t cellCount = static_cast<size_t>(witchCount) * witchCount;
  vector<int64_t> dpCost(cellCount, 0);
  vector<int16_t> dpMid(cellCount, 0);
  fill(removed.begin(), removed.end(), 0);
  fill(candHead.begin(), candHead.end(), noNode);
  fill(candNext.begin(), candNext.end(), noNode);
  int32_t orderLen = 0;
  candCost[candRoot] = emitExactPath(pathSeq.data(), witchCount, noNode, orderLen, dpCost.data(), dpMid.data(), witchCount);
  return true;
}

static int64_t buildComponent(int32_t startNode, const StrategySpec& spec, bool useExactPath, int32_t smallLimit, double noiseEps) {
  int32_t stackTop = 0;
  workStart[stackTop] = startNode;
  workParent[stackTop] = noNode;
  ++stackTop;
  int32_t orderLen = 0;
  candRoot = noNode;

  while (stackTop > 0) {
    --stackTop;
    int32_t compStart = workStart[stackTop];
    int32_t parentElim = workParent[stackTop];
    int32_t compLen = 0;
    compNodes[compLen++] = compStart;
    compParent[compStart] = noNode;
    for (int readIdx = 0; readIdx < compLen; ++readIdx) {
      int32_t node = compNodes[readIdx];
      for (int edgeIdx = adjStart[node]; edgeIdx < adjEnd[node]; ++edgeIdx) {
        int32_t neighbor = adjTo[edgeIdx];
        if (!removed[neighbor] && neighbor != compParent[node]) {
          compParent[neighbor] = node;
          compNodes[compLen++] = neighbor;
        }
      }
    }
    if (compLen == 1) {
      int32_t onlyNode = compNodes[0];
      removed[onlyNode] = 1;
      elimOrder[orderLen++] = onlyNode;
      if (parentElim == noNode) candRoot = onlyNode;
      else { candNext[onlyNode] = candHead[parentElim]; candHead[parentElim] = onlyNode; }
      continue;
    }
    if (compLen == 2) {
      int32_t firstNode = compNodes[0], secondNode = compNodes[1];
      removed[firstNode] = removed[secondNode] = 1;
      elimOrder[orderLen++] = firstNode;
      elimOrder[orderLen++] = secondNode;
      if (parentElim == noNode) candRoot = firstNode;
      else { candNext[firstNode] = candHead[parentElim]; candHead[parentElim] = firstNode; }
      candNext[secondNode] = candHead[firstNode];
      candHead[firstNode] = secondNode;
      continue;
    }
    if (compLen <= smallLimit) {
      int32_t localNodes[smallDpLimit];
      for (int i = 0; i < compLen; ++i) {
        int32_t node = compNodes[i];
        localNodes[i] = node;
        smallLocalIndex[node] = static_cast<int8_t>(i);
        smallWeight[i] = weights[node];
        smallAdj[i] = 0;
      }
      for (int i = 0; i < compLen; ++i) {
        int32_t node = compNodes[i];
        for (int edgeIdx = adjStart[node]; edgeIdx < adjEnd[node]; ++edgeIdx) {
          int32_t neighbor = adjTo[edgeIdx];
          if (!removed[neighbor]) smallAdj[i] |= (1 << smallLocalIndex[neighbor]);
        }
      }
      int32_t fullMask = (1 << compLen) - 1;
      fill(smallDpCost + 1, smallDpCost + fullMask + 1, -1);
      solveSmallMask(fullMask);
      emitSmallMask(fullMask, parentElim, orderLen, localNodes);
      continue;
    }
    if (useExactPath && compLen <= pathDpLimit && tryExactPathComponent(compLen, parentElim, orderLen)) continue;

    for (int i = compLen - 1; i >= 0; --i) {
      int32_t node = compNodes[i];
      int64_t sumWeight = weights[node];
      int32_t sumSize = 1;
      for (int edgeIdx = adjStart[node]; edgeIdx < adjEnd[node]; ++edgeIdx) {
        int32_t neighbor = adjTo[edgeIdx];
        if (!removed[neighbor] && neighbor != compParent[node]) {
          sumWeight += subWeight[neighbor];
          sumSize += subSize[neighbor];
        }
      }
      subWeight[node] = sumWeight;
      subSize[node] = sumSize;
    }

    int64_t totalWeight = subWeight[compStart];
    double totalWeightReal = static_cast<double>(totalWeight);
    double averageWeight = totalWeightReal / static_cast<double>(compLen);
    double logCompLen = log2Table[compLen];
    int32_t maxSizeCap = static_cast<int32_t>(compLen * spec.balanceCap);
    int64_t maxWeightCap = static_cast<int64_t>(totalWeightReal * spec.balanceCap);
    bool useNoise = (noiseEps > 0.0);

    double bestValue = hugeScore;
    bool found = false;
    int32_t chosen = compNodes[0], fallback = compNodes[0];
    int64_t fallbackMaxWeight = totalWeight + 1;
    int32_t fallbackMaxSize = compLen + 1;
    int32_t fallbackSelfWeight = 2147483647;

    for (int i = 0; i < compLen; ++i) {
      int32_t node = compNodes[i];
      int64_t maxPartWeight = totalWeight - subWeight[node];
      int32_t maxPartSize = compLen - subSize[node];
      int32_t degree = 0;
      for (int edgeIdx = adjStart[node]; edgeIdx < adjEnd[node]; ++edgeIdx) {
        int32_t neighbor = adjTo[edgeIdx];
        if (!removed[neighbor]) {
          ++degree;
          if (neighbor != compParent[node]) {
            if (subWeight[neighbor] > maxPartWeight) maxPartWeight = subWeight[neighbor];
            if (subSize[neighbor] > maxPartSize) maxPartSize = subSize[neighbor];
          }
        }
      }
      if (spec.kind == 4) {
        if (maxPartWeight < fallbackMaxWeight ||
          (maxPartWeight == fallbackMaxWeight && weights[node] < fallbackSelfWeight)) {
          fallbackMaxWeight = maxPartWeight;
          fallbackSelfWeight = weights[node];
          fallback = node;
        }
        continue;
      }
      if (maxPartSize < fallbackMaxSize ||
        (maxPartSize == fallbackMaxSize && weights[node] < fallbackSelfWeight)) {
        fallbackMaxSize = maxPartSize;
        fallbackSelfWeight = weights[node];
        fallback = node;
      }
      if (spec.kind == 5 || degree == 1) continue;

      double candidateScore = hugeScore;
      if (spec.kind <= 1) {
        if (compLen > 32 && maxPartSize > maxSizeCap) continue;
        double denom = 0.0;
        if (spec.kind == 0) {
          if (maxPartWeight >= totalWeight) continue;
          denom = fastLog2Ratio(totalWeightReal, static_cast<double>(maxPartWeight));
        } else {
          if (maxPartSize >= compLen) continue;
          denom = logCompLen - log2Table[maxPartSize];
        }
        if (denom <= 1e-12) continue;
        double numerator = static_cast<double>(weights[node]) + spec.mixBeta * averageWeight;
        if (useNoise) numerator *= (1.0 + noiseEps * (nextRandomUnit() - 0.5));
        candidateScore = numerator / fastPower(denom, spec.powerValue);
      } else if (spec.kind == 6) {
        if (compLen > 32 && maxPartSize > maxSizeCap) continue;
        candidateScore = static_cast<double>(weights[node]) + spec.powerValue * averageWeight * log2Table[maxPartSize + 1];
      } else if (spec.kind == 7) {
        if (compLen > 32 && maxPartSize > maxSizeCap) continue;
        candidateScore = static_cast<double>(weights[node]) * 1e6 + maxPartSize;
      } else {
        if (compLen > 32 && maxPartWeight > maxWeightCap) continue;
        candidateScore = static_cast<double>(weights[node]) * 1e6 + static_cast<double>(maxPartWeight);
      }
      if (candidateScore < bestValue) {
        bestValue = candidateScore;
        chosen = node;
        found = true;
      }
    }
    if (!found || spec.kind == 4 || spec.kind == 5) chosen = fallback;
    removed[chosen] = 1;
    elimOrder[orderLen++] = chosen;
    if (parentElim == noNode) candRoot = chosen;
    else { candNext[chosen] = candHead[parentElim]; candHead[parentElim] = chosen; }
    for (int edgeIdx = adjStart[chosen]; edgeIdx < adjEnd[chosen]; ++edgeIdx) {
      int32_t neighbor = adjTo[edgeIdx];
      if (!removed[neighbor]) {
        workStart[stackTop] = neighbor;
        workParent[stackTop] = chosen;
        ++stackTop;
      }
    }
  }

  for (int i = orderLen - 1; i >= 0; --i) {
    int32_t node = elimOrder[i];
    int64_t maxChild = 0;
    for (int32_t child = candHead[node]; child != noNode; child = candNext[child]) {
      if (candCost[child] > maxChild) maxChild = candCost[child];
    }
    candCost[node] = weights[node] + maxChild;
  }
  return candCost[candRoot];
}

static inline void detachChild(int32_t parentNode, int32_t child, int32_t slotIdx) {
  if (slotIdx == neverSlot) parentElimChild[parentNode] = noNode;
  else childElimChild[slotIdx] = noNode;
  int32_t prevNode = elimPrev[child], nextNode = elimNext[child];
  if (prevNode != noNode) elimNext[prevNode] = nextNode;
  else elimHead[parentNode] = nextNode;
  if (nextNode != noNode) elimPrev[nextNode] = prevNode;
  elimNext[child] = elimPrev[child] = elimParent[child] = noNode;
  --elimDegree[parentNode];
}

static inline void attachChild(int32_t parentNode, int32_t child, int32_t slotIdx) {
  elimParent[child] = parentNode;
  elimSlot[child] = slotIdx;
  if (slotIdx == neverSlot) parentElimChild[parentNode] = child;
  else childElimChild[slotIdx] = child;
  int32_t headNode = elimHead[parentNode];
  elimNext[child] = headNode;
  elimPrev[child] = noNode;
  if (headNode != noNode) elimPrev[headNode] = child;
  elimHead[parentNode] = child;
  ++elimDegree[parentNode];
}

static inline int64_t maxChildCost(int32_t node) {
  int64_t maxVal = 0;
  for (int32_t child = elimHead[node]; child != noNode; child = elimNext[child]) {
    if (elimCost[child] > maxVal) maxVal = elimCost[child];
  }
  return maxVal;
}

static inline int64_t maxChildCostExcluding(int32_t node, int32_t excludedChild) {
  int64_t maxVal = 0;
  for (int32_t child = elimHead[node]; child != noNode; child = elimNext[child]) {
    if (child != excludedChild && elimCost[child] > maxVal) maxVal = elimCost[child];
  }
  return maxVal;
}

static void propagateCostUp(int32_t startAncestor) {
  for (int32_t ancestor = startAncestor; ancestor != noNode; ancestor = elimParent[ancestor]) {
    int64_t updated = weights[ancestor] + maxChildCost(ancestor);
    if (updated == elimCost[ancestor]) break;
    elimCost[ancestor] = updated;
  }
}

static void rebuildElimLinks(int32_t rootNode, const vector<int32_t>& headLinks, const vector<int32_t>& nextLinks) {
  elimRoot = rootNode;
  elimParent.assign(witchCount, noNode);
  elimHead.assign(witchCount, noNode);
  elimNext.assign(witchCount, noNode);
  elimPrev.assign(witchCount, noNode);
  elimSlot.assign(witchCount, noSlot);
  elimDegree.assign(witchCount, 0);
  parentElimChild.assign(witchCount, noNode);
  childElimChild.assign((witchCount > 1) ? (witchCount - 1) : 1, noNode);

  vector<int32_t> stack = {rootNode}, order;
  order.reserve(witchCount);
  while (!stack.empty()) {
    int32_t node = stack.back();
    stack.pop_back();
    order.push_back(node);
    for (int32_t child = headLinks[node]; child != noNode; child = nextLinks[child]) {
      attachChild(node, child, directionSlot(node, child));
      stack.push_back(child);
    }
  }
  for (int i = witchCount - 1; i >= 0; --i) {
    int32_t node = order[i];
    elimCost[node] = weights[node] + maxChildCost(node);
  }
}

static inline void rotateUpRaw(int32_t node) {
  int32_t parentNode = elimParent[node];
  int32_t grandParent = elimParent[parentNode];
  int32_t oldNodeSlot = elimSlot[node];
  int32_t oldParentSlot = elimSlot[parentNode];
  int32_t towardParentSlot = directionSlot(node, parentNode);
  int32_t movingChild = (towardParentSlot == neverSlot) ? parentElimChild[node] : childElimChild[towardParentSlot];
  detachChild(parentNode, node, oldNodeSlot);
  if (movingChild != noNode) {
    detachChild(node, movingChild, towardParentSlot);
    attachChild(parentNode, movingChild, oldNodeSlot);
  }
  if (grandParent != noNode) {
    detachChild(grandParent, parentNode, oldParentSlot);
    attachChild(grandParent, node, oldParentSlot);
  } else {
    elimRoot = node;
    elimParent[node] = noNode;
    elimSlot[node] = noSlot;
  }
  attachChild(node, parentNode, towardParentSlot);
}

static inline bool tryRotateUp(int32_t node) {
  int32_t parentNode = elimParent[node];
  if (parentNode == noNode || elimDegree[parentNode] > maxRotateDegree || elimDegree[node] > maxRotateDegree) {
    return false;
  }
  int32_t towardParentSlot = directionSlot(node, parentNode);
  int32_t movingChild = (towardParentSlot == neverSlot) ? parentElimChild[node] : childElimChild[towardParentSlot];
  int64_t parentOther = maxChildCostExcluding(parentNode, node);
  int64_t nodeOther = maxChildCostExcluding(node, movingChild);
  int64_t movingCost = (movingChild != noNode) ? elimCost[movingChild] : 0;
  int64_t newParentCost = weights[parentNode] + max(parentOther, movingCost);
  int64_t newNodeCost = weights[node] + max(nodeOther, newParentCost);
  if (newNodeCost >= elimCost[parentNode]) return false;
  rotateUpRaw(node);
  elimCost[parentNode] = newParentCost;
  elimCost[node] = newNodeCost;
  propagateCostUp(elimParent[node]);
  return true;
}

static void recomputeAffectedCosts(int32_t topNode, const int32_t* affectedNodes, int32_t affectedCount) {
  uint32_t stamp = ++currentStamp;
  if (stamp == 0) {
    fill(markStamp.begin(), markStamp.end(), 0);
    stamp = currentStamp = 1;
  }
  for (int i = 0; i < affectedCount; ++i) markStamp[affectedNodes[i]] = stamp;
  int32_t stack[256], order[256];
  int32_t stackTop = 0, orderLen = 0;
  stack[stackTop++] = topNode;
  while (stackTop > 0) {
    int32_t node = stack[--stackTop];
    order[orderLen++] = node;
    for (int32_t child = elimHead[node]; child != noNode; child = elimNext[child]) {
      if (markStamp[child] == stamp) stack[stackTop++] = child;
    }
  }
  for (int i = orderLen - 1; i >= 0; --i) {
    int32_t node = order[i];
    elimCost[node] = weights[node] + maxChildCost(node);
  }
}

static void collectCriticalNodes(vector<int32_t>& outNodes, int32_t maxCount) {
  outNodes.clear();
  int64_t globalWorst = elimCost[elimRoot];
  vector<pair<int32_t, int64_t>> stack;
  stack.reserve(256);
  stack.push_back({elimRoot, 0});
  while (!stack.empty() && static_cast<int32_t>(outNodes.size()) < maxCount) {
    pair<int32_t, int64_t> entry = stack.back();
    stack.pop_back();
    int32_t node = entry.first;
    int64_t ancestorCost = entry.second;
    if (ancestorCost + elimCost[node] < globalWorst) continue;
    outNodes.push_back(node);
    int64_t nextAncCost = ancestorCost + weights[node];
    for (int32_t child = elimHead[node]; child != noNode; child = elimNext[child]) {
      if (nextAncCost + elimCost[child] >= globalWorst) stack.push_back({child, nextAncCost});
    }
  }
}

static void runFullRotationSweep(int32_t maxPasses) {
  vector<int32_t> order;
  order.reserve(witchCount);
  for (int pass = 0; pass < maxPasses; ++pass) {
    order.clear();
    order.push_back(elimRoot);
    for (int i = 0; i < static_cast<int>(order.size()); ++i) {
      int32_t node = order[i];
      for (int32_t child = elimHead[node]; child != noNode; child = elimNext[child]) order.push_back(child);
    }
    int32_t moves = 0;
    for (int i = static_cast<int>(order.size()) - 1; i >= 1; --i) {
      if (tryRotateUp(order[i])) ++moves;
    }
    if (moves == 0) break;
  }
}

static void runCriticalRotations(int32_t maxPasses) {
  vector<int32_t> criticalNodes;
  for (int pass = 0; pass < maxPasses; ++pass) {
    collectCriticalNodes(criticalNodes, 4000);
    int32_t moves = 0;
    for (int i = static_cast<int>(criticalNodes.size()) - 1; i >= 0; --i) {
      if (tryRotateUp(criticalNodes[i])) ++moves;
    }
    if (moves == 0) break;
  }
}

static bool tryPromoteToAncestor(int32_t node, int32_t targetAncestor) {
  if (node == targetAncestor || elimParent[node] == noNode) return false;
  int32_t affectedNodes[maxPromoteDepth + 4], oldParents[maxPromoteDepth];
  int32_t pathLen = 0, current = node;
  while (current != targetAncestor && current != noNode) {
    if (pathLen >= maxPromoteDepth || elimDegree[current] > maxPromoteDegree) return false;
    int32_t parentNode = elimParent[current];
    if (parentNode == noNode || elimDegree[parentNode] > maxPromoteDegree) return false;
    oldParents[pathLen] = parentNode;
    affectedNodes[pathLen] = parentNode;
    current = parentNode;
    ++pathLen;
  }
  if (current != targetAncestor || pathLen < 1) return false;
  affectedNodes[pathLen] = node;
  int64_t oldCost = elimCost[targetAncestor];

  for (int i = 0; i < pathLen; ++i) rotateUpRaw(node);
  recomputeAffectedCosts(node, affectedNodes, pathLen + 1);
  if (elimCost[node] < oldCost) {
    propagateCostUp(elimParent[node]);
    return true;
  }
  for (int i = pathLen - 1; i >= 0; --i) rotateUpRaw(oldParents[i]);
  recomputeAffectedCosts(targetAncestor, affectedNodes, pathLen + 1);
  return false;
}

static void runPromoteSearch(int32_t maxRounds, int32_t maxScan, int32_t maxAncestors) {
  vector<int32_t> criticalNodes, descendants;
  for (int roundIdx = 0; roundIdx < maxRounds; ++roundIdx) {
    int64_t beforeWorst = elimCost[elimRoot];
    collectCriticalNodes(criticalNodes, maxAncestors);
    int32_t moves = 0;
    for (int i = static_cast<int>(criticalNodes.size()) - 1; i >= 0; --i) {
      int32_t ancestor = criticalNodes[i];
      if (elimCost[ancestor] == weights[ancestor] || elimDegree[ancestor] > maxPromoteDegree) continue;
      descendants.clear();
      for (int32_t child = elimHead[ancestor]; child != noNode; child = elimNext[child]) {
        descendants.push_back(child);
      }
      if (descendants.size() > 1) {
        sort(descendants.begin(), descendants.end(), [&](int32_t lhs, int32_t rhs) {
          return elimCost[lhs] > elimCost[rhs];
        });
      }
      int32_t headIdx = 0;
      while (headIdx < static_cast<int32_t>(descendants.size()) &&
         static_cast<int32_t>(descendants.size()) < maxScan) {
        int32_t cur = descendants[headIdx++];
        for (int32_t child = elimHead[cur]; child != noNode; child = elimNext[child]) {
          if (static_cast<int32_t>(descendants.size()) >= maxScan) break;
          descendants.push_back(child);
        }
      }
      for (int32_t candidate : descendants) {
        if (tryPromoteToAncestor(candidate, ancestor)) {
          ++moves;
          break;
        }
      }
    }
    runCriticalRotations(10);
    if (moves == 0 && elimCost[elimRoot] == beforeWorst) break;
  }
}

static bool tryRebuildSubtree(
  int32_t subRoot,
  const vector<StrategySpec>& strategies,
  int32_t maxSubSize,
  int32_t smallLimit,
  int32_t extraNoisyCount
) {
  vector<int32_t> nodes, stack = {subRoot};
  while (!stack.empty()) {
    int32_t node = stack.back();
    stack.pop_back();
    nodes.push_back(node);
    if (static_cast<int32_t>(nodes.size()) > maxSubSize) return false;
    for (int32_t child = elimHead[node]; child != noNode; child = elimNext[child]) stack.push_back(child);
  }
  int32_t subCount = static_cast<int32_t>(nodes.size());
  if (subCount <= 2 || elimCost[subRoot] <= weights[subRoot] + 1) return false;

  int64_t bestSubCost = elimCost[subRoot];
  int32_t bestSubRoot = noNode;
  vector<int32_t> bestHeads, bestNexts;
  fill(removed.begin(), removed.end(), 1);

  auto saveIfBetter = [&](int64_t candidateCost) {
    if (candidateCost < bestSubCost) {
      bestSubCost = candidateCost;
      bestSubRoot = candRoot;
      bestHeads.resize(subCount);
      bestNexts.resize(subCount);
      for (int i = 0; i < subCount; ++i) {
        bestHeads[i] = candHead[nodes[i]];
        bestNexts[i] = candNext[nodes[i]];
      }
    }
  };
  auto resetSubtree = [&]() {
    for (int32_t node : nodes) {
      removed[node] = 0;
      candHead[node] = candNext[node] = noNode;
    }
  };

  if (subCount <= pathDpLimit) {
    resetSubtree();
    for (int i = 0; i < subCount; ++i) compNodes[i] = nodes[i];
    int32_t orderLen = 0;
    if (tryExactPathComponent(subCount, noNode, orderLen)) {
      for (int i = orderLen - 1; i >= 0; --i) {
        int32_t node = elimOrder[i];
        int64_t maxChild = 0;
        for (int32_t child = candHead[node]; child != noNode; child = candNext[child]) {
          if (candCost[child] > maxChild) maxChild = candCost[child];
        }
        candCost[node] = weights[node] + maxChild;
      }
      saveIfBetter(candCost[candRoot]);
    }
  }

  if (bestSubRoot == noNode || subCount > pathDpLimit) {
    for (const StrategySpec& spec : strategies) {
      resetSubtree();
      saveIfBetter(buildComponent(subRoot, spec, true, smallLimit, 0.0));
    }
    for (int attempt = 0; attempt < extraNoisyCount; ++attempt) {
      resetSubtree();
      StrategySpec noisySpec = {attempt & 1, 1.0 + 0.4 * (attempt % 5), 0.95, 0.0};
      saveIfBetter(buildComponent(subRoot, noisySpec, true, smallLimit, 0.35 + 0.25 * (attempt % 3)));
    }
  }

  if (bestSubRoot == noNode) return false;
  int32_t parentOfSub = elimParent[subRoot];
  int32_t slotOfSub = elimSlot[subRoot];
  if (parentOfSub != noNode) detachChild(parentOfSub, subRoot, slotOfSub);
  for (int i = 0; i < subCount; ++i) {
    int32_t node = nodes[i];
    elimParent[node] = elimHead[node] = elimNext[node] = elimPrev[node] = parentElimChild[node] = noNode;
    elimSlot[node] = noSlot;
    elimDegree[node] = 0;
    for (int idx = childStart[node]; idx < childEnd[node]; ++idx) childElimChild[idx] = noNode;
    candHead[node] = bestHeads[i];
    candNext[node] = bestNexts[i];
  }
  vector<int32_t> order;
  order.reserve(subCount);
  stack.push_back(bestSubRoot);
  while (!stack.empty()) {
    int32_t node = stack.back();
    stack.pop_back();
    order.push_back(node);
    for (int32_t child = candHead[node]; child != noNode; child = candNext[child]) {
      attachChild(node, child, directionSlot(node, child));
      stack.push_back(child);
    }
  }
  for (int i = subCount - 1; i >= 0; --i) {
    int32_t node = order[i];
    elimCost[node] = weights[node] + maxChildCost(node);
  }
  if (parentOfSub != noNode) {
    attachChild(parentOfSub, bestSubRoot, slotOfSub);
    propagateCostUp(parentOfSub);
  } else {
    elimRoot = bestSubRoot;
  }
  return true;
}

static void runCriticalRebuild(
  const vector<StrategySpec>& strategies,
  int32_t maxSubSize,
  int32_t smallLimit,
  int32_t maxRounds,
  int32_t extraNoisyCount,
  int32_t maxAncestors
) {
  vector<int32_t> criticalNodes;
  for (int roundIdx = 0; roundIdx < maxRounds; ++roundIdx) {
    collectCriticalNodes(criticalNodes, maxAncestors);
    bool improved = false;
    for (int i = static_cast<int>(criticalNodes.size()) - 1; i >= 0; --i) {
      int32_t node = criticalNodes[i];
      if (elimCost[node] == weights[node]) continue;
      if (tryRebuildSubtree(node, strategies, maxSubSize, smallLimit, extraNoisyCount)) {
        improved = true;
        break;
      }
    }
    if (!improved) break;
    runFullRotationSweep(4);
    runPromoteSearch(4, 96, maxAncestors);
  }
}

static void snapshotElimTree(SavedElimTree& saved) {
  saved.totalCost = elimCost[elimRoot];
  saved.rootNode = elimRoot;
  saved.headLinks = elimHead;
  saved.nextLinks = elimNext;
}

static void emitFinalStrategy(const SavedElimTree& bestTree) {
  vector<int32_t> stackNode, stackAnswer;
  stackNode.reserve(witchCount + 4);
  stackAnswer.reserve(witchCount + 4);
  stackNode.push_back(bestTree.rootNode);
  stackAnswer.push_back(-3);
  bool firstToken = true;
  outputPos = 0;

  while (!stackNode.empty()) {
    int32_t node = stackNode.back();
    int32_t answerCode = stackAnswer.back();
    stackNode.pop_back();
    stackAnswer.pop_back();
    if (answerCode == -2) {
      outputBuffer[outputPos++] = ' ';
      appendNever();
    } else if (answerCode >= 0) {
      outputBuffer[outputPos++] = ' ';
      appendName(answerCode);
    }
    if (!firstToken) outputBuffer[outputPos++] = ' ';
    firstToken = false;
    appendName(node);
    flushOutput(false);

    int32_t motherNode = treeParent[node];
    for (int32_t child = bestTree.headLinks[node]; child != noNode; child = bestTree.nextLinks[child]) {
      int32_t slotIdx = directionSlot(node, child);
      int32_t bridgeNode = (slotIdx == neverSlot) ? motherNode : childNode[slotIdx];
      stackNode.push_back(child);
      stackAnswer.push_back((bridgeNode == motherNode) ? -2 : bridgeNode);
    }
  }
  outputBuffer[outputPos++] = '\n';
  flushOutput(true);
}

int main() {
  readAllInput();
  witchCount = nextInt();
  if (witchCount <= 0) return 0;
  witchNames.resize(static_cast<size_t>(witchCount) * nameLength);
  weights.resize(witchCount);
  treeParent.assign(witchCount, noNode);

  nameToNode[readNameCode(0)] = 1;
  skipWord();
  weights[0] = nextInt();
  skipWord();
  int32_t minWeight = weights[0], maxWeight = weights[0];

  for (int i = 1; i < witchCount; ++i) {
    nameToNode[readNameCode(i)] = i + 1;
    skipWord(); skipWord(); skipWord(); skipWord();
    treeParent[i] = nameToNode[readNameCode(noNode)] - 1;
    skipWord(); skipWord();
    int32_t chatMinutes = nextInt();
    weights[i] = chatMinutes;
    if (chatMinutes < minWeight) minWeight = chatMinutes;
    if (chatMinutes > maxWeight) maxWeight = chatMinutes;
    skipWord();
  }

  if (witchCount == 1) {
    outputPos = 0;
    appendName(0);
    outputBuffer[outputPos++] = '\n';
    flushOutput(true);
    return 0;
  }

  buildTreeIndexes();
  removed.resize(witchCount);
  compParent.resize(witchCount);
  compNodes.resize(witchCount);
  subSize.resize(witchCount);
  subWeight.resize(witchCount);
  elimCost.resize(witchCount);
  candCost.resize(witchCount);
  workStart.resize(witchCount + 4);
  workParent.resize(witchCount + 4);
  elimOrder.resize(witchCount);
  candHead.resize(witchCount);
  candNext.resize(witchCount);
  smallLocalIndex.resize(witchCount);
  markStamp.assign(witchCount, 0);
  log2Table.resize(witchCount + 5);
  for (int i = 1; i <= witchCount + 4; ++i) log2Table[i] = log2(static_cast<double>(i));

  SavedElimTree globalBest;
  if (minWeight == maxWeight) {
    globalBest = {buildSchafferRanking(), candRoot, candHead, candNext};
    emitFinalStrategy(globalBest);
    return 0;
  }
  if (tryWholePathExact()) {
    globalBest = {candCost[candRoot], candRoot, candHead, candNext};
    emitFinalStrategy(globalBest);
    return 0;
  }

  vector<StrategySpec> strategies = {
    {4, 0.0, 0.0, 0.0}, {5, 0.0, 0.0, 0.0},
    {0, 0.8, 0.94, 0.0}, {0, 1.0, 0.94, 0.0}, {0, 1.3, 0.95, 0.0}, {0, 1.5, 0.95, 0.0},
    {0, 2.0, 0.95, 0.0}, {0, 2.5, 0.95, 0.0}, {0, 3.0, 0.95, 0.0}, {0, 4.0, 0.95, 0.0},
    {1, 1.0, 0.95, 0.0}, {1, 1.5, 0.95, 0.0}, {1, 2.0, 0.95, 0.0}, {1, 2.5, 0.95, 0.0},
    {1, 3.0, 0.95, 0.0}, {1, 4.0, 0.95, 0.0},
    {0, 1.5, 0.95, 0.05}, {1, 1.8, 0.95, 0.05},
    {6, 0.4, 0.95, 0.0}, {7, 0.0, 0.80, 0.0}, {8, 0.0, 0.85, 0.0},
  };

  int32_t initCount = static_cast<int32_t>(strategies.size());
  int32_t topKeep = 5, initSmallLimit = 7, maxSubSize = 4000, rebuildSmallLimit = 8;
  int32_t rebuildRounds = 12, extraNoisySub = 4, promoteRounds = 12, promoteScan = 128;
  int32_t maxAncestors = 256, fullSweepPasses = 12, noisyRestarts = 4;

  if (witchCount <= 5000) {
    topKeep = 8; initSmallLimit = 10; maxSubSize = 600; rebuildSmallLimit = 10;
    rebuildRounds = 24; extraNoisySub = 10; promoteRounds = 20; promoteScan = 128;
    maxAncestors = 128; fullSweepPasses = 24; noisyRestarts = 16;
  } else if (witchCount > 150000) {
    initCount = 8; topKeep = 1; initSmallLimit = 6; maxSubSize = 1000; rebuildSmallLimit = 7;
    rebuildRounds = 4; extraNoisySub = 0; promoteRounds = 4; promoteScan = 48;
    maxAncestors = 128; fullSweepPasses = 4; noisyRestarts = 0;
  }

  vector<SavedElimTree> topStarts;
  topStarts.push_back({buildSchafferRanking(), candRoot, candHead, candNext});
  for (int i = 0; i < initCount; ++i) {
    fill(removed.begin(), removed.end(), 0);
    fill(candHead.begin(), candHead.end(), noNode);
    fill(candNext.begin(), candNext.end(), noNode);
    int64_t candidateCost = buildComponent(0, strategies[i], false, initSmallLimit, 0.0);
    bool duplicate = false;
    for (const SavedElimTree& existing : topStarts) {
      if (existing.totalCost == candidateCost && existing.rootNode == candRoot) {
        duplicate = true;
        break;
      }
    }
    if (duplicate) continue;
    if (static_cast<int32_t>(topStarts.size()) < topKeep || candidateCost < topStarts.back().totalCost) {
      topStarts.push_back({candidateCost, candRoot, candHead, candNext});
      sort(topStarts.begin(), topStarts.end(), [](const SavedElimTree& lhs, const SavedElimTree& rhs) {
        return lhs.totalCost < rhs.totalCost;
      });
      if (static_cast<int32_t>(topStarts.size()) > topKeep) topStarts.pop_back();
    }
  }

  vector<StrategySpec> rebuildStrats(strategies.begin(), strategies.begin() + initCount);
  for (const SavedElimTree& startTree : topStarts) {
    rebuildElimLinks(startTree.rootNode, startTree.headLinks, startTree.nextLinks);
    runFullRotationSweep(fullSweepPasses);
    runPromoteSearch(promoteRounds, promoteScan, maxAncestors);
    runCriticalRebuild(rebuildStrats, maxSubSize, rebuildSmallLimit, rebuildRounds, extraNoisySub, maxAncestors);
    if (elimCost[elimRoot] < globalBest.totalCost) snapshotElimTree(globalBest);
    if (globalBest.totalCost <= maxWeight + 1) break;
  }

  for (int attempt = 0; attempt < noisyRestarts && globalBest.totalCost > maxWeight + 1; ++attempt) {
    StrategySpec noisySpec = {attempt & 1, 1.0 + 0.5 * (attempt % 5), 0.95, 0.0};
    fill(removed.begin(), removed.end(), 0);
    fill(candHead.begin(), candHead.end(), noNode);
    fill(candNext.begin(), candNext.end(), noNode);
    buildComponent(0, noisySpec, false, initSmallLimit, 0.25 + 0.20 * (attempt % 3));
    rebuildElimLinks(candRoot, candHead, candNext);
    runFullRotationSweep(fullSweepPasses);
    runPromoteSearch(promoteRounds / 2 + 2, promoteScan, maxAncestors);
    runCriticalRebuild(rebuildStrats, maxSubSize / 2, rebuildSmallLimit, rebuildRounds / 2 + 2, extraNoisySub / 2, maxAncestors);
    if (elimCost[elimRoot] < globalBest.totalCost) snapshotElimTree(globalBest);
  }

  emitFinalStrategy(globalBest);
  return 0;
}
