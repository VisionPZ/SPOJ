#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>

using namespace std;

static constexpr int maxNodes = 2005;
static constexpr int maxWords = (maxNodes + 63) / 64;
static constexpr int maxEdges = 40005;
static constexpr int flushBlockBytes = 1 << 18;
static constexpr int inputChunkBytes = 1 << 18;
static constexpr uint8_t stateUndecided = 0;
static constexpr uint8_t stateIncluded = 1;
static constexpr uint8_t stateExcluded = 2;
static constexpr uint8_t foldDeg2 = 1;
static constexpr uint8_t foldTwin3 = 2;
static constexpr int64_t maxDomWork = 2000000LL;
static constexpr int64_t maxUnconfWork = 1200000LL;
static constexpr int64_t maxBbmcNodes = 250000LL;
static constexpr int64_t totalSearchBudget = 40000000LL;
static constexpr int bmsSampleCount = 16;
static constexpr int plateauStagLimit = 10;
static constexpr int maxKickCount = 12;

struct BitSet {
  uint64_t words[maxWords];

  inline void clear(int wordCount) {
    memset(words, 0, wordCount * sizeof(uint64_t));
  }

  inline bool test(int bitPos) const {
    return (words[bitPos >> 6] >> (bitPos & 63)) & 1ULL;
  }

  inline void set(int bitPos) {
    words[bitPos >> 6] |= 1ULL << (bitPos & 63);
  }

  inline void reset(int bitPos) {
    words[bitPos >> 6] &= ~(1ULL << (bitPos & 63));
  }

  inline int popcount(int wordCount) const {
    int totalBits = 0;
    for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
      totalBits += __builtin_popcountll(words[wordIdx]);
    }
    return totalBits;
  }
};

struct FoldRecord {
  uint8_t kind;
  int firstNode;
  int secondNode;
  int thirdNode;
  int fourthNode;
  int fifthNode;
};

static char inputBuffer[1 << 20];
static size_t inputLen = 0;
static size_t inputPos = 0;
static char outputBuffer[flushBlockBytes + 64];
static size_t outputLen = 0;

static void readAllInput() {
  while (true) {
    if (inputLen + inputChunkBytes > sizeof(inputBuffer)) {
      break;
    }
    size_t got = fread(inputBuffer + inputLen, 1, inputChunkBytes, stdin);
    inputLen += got;
    if (got < inputChunkBytes) {
      break;
    }
  }
}

static inline int nextInt() {
  while (inputPos < inputLen) {
    unsigned char ch = static_cast<unsigned char>(inputBuffer[inputPos]);
    if (ch >= '0' && ch <= '9') {
      break;
    }
    ++inputPos;
  }
  int value = 0;
  while (inputPos < inputLen) {
    unsigned char ch = static_cast<unsigned char>(inputBuffer[inputPos]);
    if (ch < '0' || ch > '9') {
      break;
    }
    value = value * 10 + (ch - '0');
    ++inputPos;
  }
  return value;
}

static inline void flushOutput() {
  if (outputLen > 0) {
    fwrite(outputBuffer, 1, outputLen, stdout);
    outputLen = 0;
  }
}

static inline void appendNumber(int value) {
  char digits[16];
  int digitCount = 0;
  do {
    digits[digitCount++] = static_cast<char>('0' + (value % 10));
    value /= 10;
  } while (value > 0);
  while (digitCount > 0) {
    outputBuffer[outputLen++] = digits[--digitCount];
  }
}

static inline uint64_t nextRand(uint64_t &rngState) {
  uint64_t value = rngState;
  value ^= value << 13;
  value ^= value >> 7;
  value ^= value << 17;
  rngState = value;
  return value;
}

static inline int randIndex(uint64_t &rngState, int limit) {
  uint32_t raw = static_cast<uint32_t>(nextRand(rngState));
  return static_cast<int>((static_cast<uint64_t>(raw) * static_cast<uint32_t>(limit)) >> 32);
}

static int nodeCount = 0;
static int edgeCount = 0;
static int wordCount = 0;
static BitSet adjBits[maxNodes];
static int activeDeg[maxNodes];
static uint8_t vertexState[maxNodes];
static uint8_t selfLoopFlag[maxNodes];
static uint8_t finalInSet[maxNodes];
static int origEdgeU[maxEdges];
static int origEdgeV[maxEdges];
static int origEdgeCount = 0;

static int lowStack[maxNodes];
static uint8_t inLowQueue[maxNodes];
static int lowTop = 0;
static FoldRecord foldStack[maxNodes];
static int foldCount = 0;

static inline void pushLow(int nodeId) {
  if (vertexState[nodeId] == stateUndecided && activeDeg[nodeId] <= 2 && !inLowQueue[nodeId]) {
    inLowQueue[nodeId] = 1;
    lowStack[lowTop++] = nodeId;
  }
}

static void removeVertex(int target) {
  if (vertexState[target] != stateUndecided) {
    return;
  }
  vertexState[target] = stateExcluded;
  activeDeg[target] = 0;
  int targetWord = target >> 6;
  uint64_t targetBit = 1ULL << (target & 63);
  uint64_t targetClear = ~targetBit;
  for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
    uint64_t mask = adjBits[target].words[wordIdx];
    adjBits[target].words[wordIdx] = 0;
    while (mask != 0) {
      int bitIdx = __builtin_ctzll(mask);
      mask &= mask - 1;
      int neighbor = (wordIdx << 6) | bitIdx;
      if (vertexState[neighbor] == stateUndecided && (adjBits[neighbor].words[targetWord] & targetBit)) {
        adjBits[neighbor].words[targetWord] &= targetClear;
        --activeDeg[neighbor];
        if (activeDeg[neighbor] <= 2) {
          pushLow(neighbor);
        }
      }
    }
  }
}

static void includeVertex(int target) {
  if (vertexState[target] != stateUndecided) {
    return;
  }
  static int neighbors[maxNodes];
  int neighborCount = 0;
  for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
    uint64_t mask = adjBits[target].words[wordIdx];
    while (mask != 0) {
      int bitIdx = __builtin_ctzll(mask);
      mask &= mask - 1;
      neighbors[neighborCount++] = (wordIdx << 6) | bitIdx;
    }
  }
  vertexState[target] = stateIncluded;
  activeDeg[target] = 0;
  adjBits[target].clear(wordCount);
  for (int idx = 0; idx < neighborCount; ++idx) {
    int neighbor = neighbors[idx];
    if (vertexState[neighbor] == stateUndecided) {
      adjBits[neighbor].reset(target);
      removeVertex(neighbor);
    }
  }
}

static void mergeNeighborsInto(int targetNode, int sourceNode, int skipA, int skipB) {
  int targetWord = targetNode >> 6;
  uint64_t targetBit = 1ULL << (targetNode & 63);
  int sourceWord = sourceNode >> 6;
  uint64_t sourceClear = ~(1ULL << (sourceNode & 63));
  for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
    uint64_t mask = adjBits[sourceNode].words[wordIdx];
    adjBits[sourceNode].words[wordIdx] = 0;
    while (mask != 0) {
      int bitIdx = __builtin_ctzll(mask);
      mask &= mask - 1;
      int neighbor = (wordIdx << 6) | bitIdx;
      if (neighbor == targetNode || neighbor == skipA || neighbor == skipB) {
        continue;
      }
      adjBits[neighbor].words[sourceWord] &= sourceClear;
      uint64_t bitMask = 1ULL << bitIdx;
      if ((adjBits[targetNode].words[wordIdx] & bitMask) == 0) {
        adjBits[targetNode].words[wordIdx] |= bitMask;
        adjBits[neighbor].words[targetWord] |= targetBit;
      } else {
        --activeDeg[neighbor];
        if (activeDeg[neighbor] <= 2) {
          pushLow(neighbor);
        }
      }
    }
  }
  vertexState[sourceNode] = stateExcluded;
  activeDeg[sourceNode] = 0;
}

static void drainLowQueue() {
  while (lowTop > 0) {
    int pivot = lowStack[--lowTop];
    inLowQueue[pivot] = 0;
    if (vertexState[pivot] != stateUndecided) {
      continue;
    }
    int deg = activeDeg[pivot];
    if (deg == 0) {
      vertexState[pivot] = stateIncluded;
    } else if (deg == 1) {
      int neighbor = -1;
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        if (adjBits[pivot].words[wordIdx] != 0) {
          neighbor = (wordIdx << 6) | __builtin_ctzll(adjBits[pivot].words[wordIdx]);
          break;
        }
      }
      if (neighbor >= 0) {
        removeVertex(neighbor);
        vertexState[pivot] = stateIncluded;
      }
    } else if (deg == 2) {
      int leftNode = -1;
      int rightNode = -1;
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        uint64_t mask = adjBits[pivot].words[wordIdx];
        while (mask != 0) {
          int bitIdx = __builtin_ctzll(mask);
          mask &= mask - 1;
          int neighbor = (wordIdx << 6) | bitIdx;
          if (leftNode < 0) {
            leftNode = neighbor;
          } else {
            rightNode = neighbor;
          }
        }
      }
      if (rightNode < 0) {
        continue;
      }
      if (adjBits[leftNode].test(rightNode)) {
        removeVertex(leftNode);
        removeVertex(rightNode);
        vertexState[pivot] = stateIncluded;
      } else {
        removeVertex(pivot);
        mergeNeighborsInto(leftNode, rightNode, pivot, rightNode);
        activeDeg[leftNode] = adjBits[leftNode].popcount(wordCount);
        if (activeDeg[leftNode] <= 2) {
          pushLow(leftNode);
        }
        foldStack[foldCount++] = {foldDeg2, pivot, leftNode, rightNode, 0, 0};
      }
    }
  }
}

static int reduceDomination() {
  int64_t workUsed = 0;
  int removedCount = 0;
  for (int nodeU = 0; nodeU < nodeCount && workUsed < maxDomWork; ++nodeU) {
    if (vertexState[nodeU] != stateUndecided) {
      continue;
    }
    for (int wordIdx = 0; wordIdx < wordCount && workUsed < maxDomWork; ++wordIdx) {
      uint64_t mask = adjBits[nodeU].words[wordIdx];
      while (mask != 0 && workUsed < maxDomWork) {
        int bitIdx = __builtin_ctzll(mask);
        mask &= mask - 1;
        int nodeV = (wordIdx << 6) | bitIdx;
        if (vertexState[nodeV] != stateUndecided || !adjBits[nodeU].test(nodeV)) {
          continue;
        }
        if (activeDeg[nodeU] > activeDeg[nodeV]) {
          continue;
        }
        int wordV = nodeV >> 6;
        uint64_t bitV = 1ULL << (nodeV & 63);
        bool dominated = true;
        for (int kw = 0; kw < wordCount; ++kw) {
          uint64_t diffBits = adjBits[nodeU].words[kw] & ~adjBits[nodeV].words[kw];
          uint64_t expected = (kw == wordV) ? bitV : 0ULL;
          if (diffBits != expected) {
            dominated = false;
            break;
          }
        }
        workUsed += wordCount;
        if (dominated) {
          removeVertex(nodeV);
          drainLowQueue();
          ++removedCount;
          if (vertexState[nodeU] != stateUndecided) {
            break;
          }
        }
      }
      if (vertexState[nodeU] != stateUndecided) {
        break;
      }
    }
  }
  return removedCount;
}

static int reduceDegreeThreeTwins() {
  static int degThreeNodes[maxNodes];
  static uint64_t degThreeHash[maxNodes];
  int listCount = 0;
  for (int nodeId = 0; nodeId < nodeCount; ++nodeId) {
    if (vertexState[nodeId] == stateUndecided && activeDeg[nodeId] == 3) {
      uint64_t sig = 0;
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        uint64_t val = adjBits[nodeId].words[wordIdx];
        if (val != 0) {
          sig ^= val * (0x9E3779B97F4A7C15ULL + static_cast<uint64_t>(wordIdx) * 1315423911ULL);
        }
      }
      degThreeNodes[listCount] = nodeId;
      degThreeHash[listCount] = sig;
      ++listCount;
    }
  }
  int changed = 0;
  for (int firstIdx = 0; firstIdx < listCount; ++firstIdx) {
    int nodeU = degThreeNodes[firstIdx];
    if (vertexState[nodeU] != stateUndecided || activeDeg[nodeU] != 3) {
      continue;
    }
    for (int secondIdx = firstIdx + 1; secondIdx < listCount; ++secondIdx) {
      if (degThreeHash[firstIdx] != degThreeHash[secondIdx]) {
        continue;
      }
      int nodeV = degThreeNodes[secondIdx];
      if (vertexState[nodeV] != stateUndecided || activeDeg[nodeV] != 3 || adjBits[nodeU].test(nodeV)) {
        continue;
      }
      bool sameNeighbors = true;
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        if (adjBits[nodeU].words[wordIdx] != adjBits[nodeV].words[wordIdx]) {
          sameNeighbors = false;
          break;
        }
      }
      if (!sameNeighbors) {
        continue;
      }
      int nbr[3];
      int nbrCount = 0;
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        uint64_t mask = adjBits[nodeU].words[wordIdx];
        while (mask != 0) {
          int bitIdx = __builtin_ctzll(mask);
          mask &= mask - 1;
          nbr[nbrCount++] = (wordIdx << 6) | bitIdx;
        }
      }
      int nodeA = nbr[0];
      int nodeB = nbr[1];
      int nodeC = nbr[2];
      if (adjBits[nodeA].test(nodeB) || adjBits[nodeA].test(nodeC) || adjBits[nodeB].test(nodeC)) {
        includeVertex(nodeU);
        if (vertexState[nodeV] == stateUndecided) {
          includeVertex(nodeV);
        }
      } else {
        removeVertex(nodeU);
        removeVertex(nodeV);
        mergeNeighborsInto(nodeA, nodeB, nodeC, nodeU);
        mergeNeighborsInto(nodeA, nodeC, nodeB, nodeU);
        activeDeg[nodeA] = adjBits[nodeA].popcount(wordCount);
        if (activeDeg[nodeA] <= 2) {
          pushLow(nodeA);
        }
        foldStack[foldCount++] = {foldTwin3, nodeU, nodeV, nodeA, nodeB, nodeC};
      }
      drainLowQueue();
      ++changed;
      break;
    }
  }
  return changed;
}

static int reduceUnconfined() {
  int64_t workUsed = 0;
  int removedCount = 0;
  BitSet setS;
  BitSet nbrS;
  for (int startNode = 0; startNode < nodeCount && workUsed < maxUnconfWork; ++startNode) {
    if (vertexState[startNode] != stateUndecided) {
      continue;
    }
    setS.clear(wordCount);
    setS.set(startNode);
    for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
      nbrS.words[wordIdx] = adjBits[startNode].words[wordIdx];
    }
    bool unconfined = false;
    for (int step = 0; step < 16 && workUsed < maxUnconfWork; ++step) {
      int bestOutCount = maxNodes;
      int bestExtension = -1;
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        uint64_t mask = nbrS.words[wordIdx];
        while (mask != 0) {
          int bitIdx = __builtin_ctzll(mask);
          mask &= mask - 1;
          int candidate = (wordIdx << 6) | bitIdx;
          int hitsInS = 0;
          for (int kw = 0; kw < wordCount; ++kw) {
            hitsInS += __builtin_popcountll(adjBits[candidate].words[kw] & setS.words[kw]);
            if (hitsInS > 1) {
              break;
            }
          }
          workUsed += wordCount;
          if (hitsInS != 1) {
            continue;
          }
          int outCount = 0;
          int outNode = -1;
          for (int kw = 0; kw < wordCount; ++kw) {
            uint64_t outside = adjBits[candidate].words[kw] & ~(setS.words[kw] | nbrS.words[kw]);
            if (outside != 0) {
              int pc = __builtin_popcountll(outside);
              outCount += pc;
              if (outCount == 1) {
                outNode = (kw << 6) | __builtin_ctzll(outside);
              } else {
                break;
              }
            }
          }
          if (outCount == 0) {
            unconfined = true;
            break;
          }
          if (outCount < bestOutCount) {
            bestOutCount = outCount;
            bestExtension = outNode;
          }
        }
        if (unconfined) {
          break;
        }
      }
      if (unconfined) {
        break;
      }
      if (bestOutCount == 1 && bestExtension >= 0) {
        setS.set(bestExtension);
        for (int kw = 0; kw < wordCount; ++kw) {
          nbrS.words[kw] = (nbrS.words[kw] | adjBits[bestExtension].words[kw]) & ~setS.words[kw];
        }
      } else {
        break;
      }
    }
    if (unconfined) {
      removeVertex(startNode);
      drainLowQueue();
      ++removedCount;
    }
  }
  return removedCount;
}

static int compPos[maxNodes];
static int bfsQueue[maxNodes];

static bool solveBipartiteComponent(const vector<int> &compNodes) {
  int compSize = static_cast<int>(compNodes.size());
  static int color[maxNodes];
  for (int idx = 0; idx < compSize; ++idx) {
    compPos[compNodes[idx]] = idx;
    color[idx] = -1;
  }
  vector<int> leftNodes;
  vector<int> rightNodes;
  for (int idx = 0; idx < compSize; ++idx) {
    if (color[idx] != -1) {
      continue;
    }
    color[idx] = 0;
    int qHead = 0;
    int qTail = 0;
    bfsQueue[qTail++] = idx;
    while (qHead < qTail) {
      int curLocal = bfsQueue[qHead++];
      int curNode = compNodes[curLocal];
      if (color[curLocal] == 0) {
        leftNodes.push_back(curLocal);
      } else {
        rightNodes.push_back(curLocal);
      }
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        uint64_t mask = adjBits[curNode].words[wordIdx];
        while (mask != 0) {
          int bitIdx = __builtin_ctzll(mask);
          mask &= mask - 1;
          int nextNode = (wordIdx << 6) | bitIdx;
          if (vertexState[nextNode] != stateUndecided) {
            continue;
          }
          int nextLocal = compPos[nextNode];
          if (color[nextLocal] == -1) {
            color[nextLocal] = color[curLocal] ^ 1;
            bfsQueue[qTail++] = nextLocal;
          } else if (color[nextLocal] == color[curLocal]) {
            return false;
          }
        }
      }
    }
  }
  int leftSize = static_cast<int>(leftNodes.size());
  int rightSize = static_cast<int>(rightNodes.size());
  static int sideIdx[maxNodes];
  for (int idx = 0; idx < leftSize; ++idx) {
    sideIdx[leftNodes[idx]] = idx;
  }
  for (int idx = 0; idx < rightSize; ++idx) {
    sideIdx[rightNodes[idx]] = idx;
  }
  vector<vector<int>> bipAdj(leftSize);
  for (int idx = 0; idx < leftSize; ++idx) {
    int nodeU = compNodes[leftNodes[idx]];
    for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
      uint64_t mask = adjBits[nodeU].words[wordIdx];
      while (mask != 0) {
        int bitIdx = __builtin_ctzll(mask);
        mask &= mask - 1;
        int nodeV = (wordIdx << 6) | bitIdx;
        if (vertexState[nodeV] == stateUndecided) {
          bipAdj[idx].push_back(sideIdx[compPos[nodeV]]);
        }
      }
    }
  }
  vector<int> matchLeft(leftSize, -1);
  vector<int> matchRight(rightSize, -1);
  vector<int> dist(leftSize, -1);
  vector<int> iterPos(leftSize, 0);
  for (int uIdx = 0; uIdx < leftSize; ++uIdx) {
    for (int vIdx : bipAdj[uIdx]) {
      if (matchRight[vIdx] == -1) {
        matchLeft[uIdx] = vIdx;
        matchRight[vIdx] = uIdx;
        break;
      }
    }
  }
  while (true) {
    int qHead = 0;
    int qTail = 0;
    bool hasAugPath = false;
    for (int uIdx = 0; uIdx < leftSize; ++uIdx) {
      if (matchLeft[uIdx] == -1) {
        dist[uIdx] = 0;
        bfsQueue[qTail++] = uIdx;
      } else {
        dist[uIdx] = -1;
      }
    }
    while (qHead < qTail) {
      int uIdx = bfsQueue[qHead++];
      for (int vIdx : bipAdj[uIdx]) {
        int pairedU = matchRight[vIdx];
        if (pairedU == -1) {
          hasAugPath = true;
        } else if (dist[pairedU] == -1) {
          dist[pairedU] = dist[uIdx] + 1;
          bfsQueue[qTail++] = pairedU;
        }
      }
    }
    if (!hasAugPath) {
      break;
    }
    fill(iterPos.begin(), iterPos.end(), 0);
    auto dfsAugment = [&](auto &&self, int uIdx) -> bool {
      for (int &edgeIdx = iterPos[uIdx]; edgeIdx < static_cast<int>(bipAdj[uIdx].size()); ++edgeIdx) {
        int vIdx = bipAdj[uIdx][edgeIdx];
        int pairedU = matchRight[vIdx];
        if (pairedU == -1 || (dist[pairedU] == dist[uIdx] + 1 && self(self, pairedU))) {
          matchLeft[uIdx] = vIdx;
          matchRight[vIdx] = uIdx;
          return true;
        }
      }
      dist[uIdx] = -1;
      return false;
    };
    for (int uIdx = 0; uIdx < leftSize; ++uIdx) {
      if (matchLeft[uIdx] == -1) {
        dfsAugment(dfsAugment, uIdx);
      }
    }
  }
  vector<uint8_t> visLeft(leftSize, 0);
  vector<uint8_t> visRight(rightSize, 0);
  int qHead = 0;
  int qTail = 0;
  for (int uIdx = 0; uIdx < leftSize; ++uIdx) {
    if (matchLeft[uIdx] == -1) {
      visLeft[uIdx] = 1;
      bfsQueue[qTail++] = uIdx;
    }
  }
  while (qHead < qTail) {
    int uIdx = bfsQueue[qHead++];
    for (int vIdx : bipAdj[uIdx]) {
      if (!visRight[vIdx] && vIdx != matchLeft[uIdx]) {
        visRight[vIdx] = 1;
        int pairedU = matchRight[vIdx];
        if (pairedU != -1 && !visLeft[pairedU]) {
          visLeft[pairedU] = 1;
          bfsQueue[qTail++] = pairedU;
        }
      }
    }
  }
  for (int idx = 0; idx < leftSize; ++idx) {
    if (visLeft[idx]) {
      finalInSet[compNodes[leftNodes[idx]]] = 1;
    }
  }
  for (int idx = 0; idx < rightSize; ++idx) {
    if (!visRight[idx]) {
      finalInSet[compNodes[rightNodes[idx]]] = 1;
    }
  }
  return true;
}

static int bbmcWords = 0;
static BitSet compAdj[512];
static int bbmcCur[512];
static int bbmcBest[512];
static int bbmcCurLen = 0;
static int bbmcBestLen = 0;
static int64_t bbmcNodes = 0;
static bool bbmcAborted = false;

static void bbmcExpand(BitSet candSet, int depth) {
  if (bbmcAborted) {
    return;
  }
  if (++bbmcNodes > maxBbmcNodes) {
    bbmcAborted = true;
    return;
  }
  int order[512];
  int colorBound[512];
  int candCount = 0;
  BitSet remaining = candSet;
  int colorVal = 0;
  while (true) {
    BitSet uncolored;
    bool hasAny = false;
    for (int wordIdx = 0; wordIdx < bbmcWords; ++wordIdx) {
      uncolored.words[wordIdx] = remaining.words[wordIdx];
      if (remaining.words[wordIdx] != 0) {
        hasAny = true;
      }
    }
    if (!hasAny) {
      break;
    }
    ++colorVal;
    while (true) {
      int chosen = -1;
      for (int wordIdx = 0; wordIdx < bbmcWords; ++wordIdx) {
        if (uncolored.words[wordIdx] != 0) {
          chosen = (wordIdx << 6) | __builtin_ctzll(uncolored.words[wordIdx]);
          break;
        }
      }
      if (chosen < 0) {
        break;
      }
      remaining.reset(chosen);
      uncolored.reset(chosen);
      for (int wordIdx = 0; wordIdx < bbmcWords; ++wordIdx) {
        uncolored.words[wordIdx] &= ~compAdj[chosen].words[wordIdx];
      }
      order[candCount] = chosen;
      colorBound[candCount] = colorVal;
      ++candCount;
    }
  }
  for (int idx = candCount - 1; idx >= 0; --idx) {
    if (depth + colorBound[idx] <= bbmcBestLen) {
      return;
    }
    int chosen = order[idx];
    bbmcCur[bbmcCurLen++] = chosen;
    BitSet nextCand;
    bool hasNext = false;
    for (int wordIdx = 0; wordIdx < bbmcWords; ++wordIdx) {
      nextCand.words[wordIdx] = candSet.words[wordIdx] & compAdj[chosen].words[wordIdx];
      if (nextCand.words[wordIdx] != 0) {
        hasNext = true;
      }
    }
    if (!hasNext) {
      if (bbmcCurLen > bbmcBestLen) {
        bbmcBestLen = bbmcCurLen;
        memcpy(bbmcBest, bbmcCur, bbmcCurLen * sizeof(int));
      }
    } else {
      bbmcExpand(nextCand, depth + 1);
    }
    --bbmcCurLen;
    candSet.reset(chosen);
    if (bbmcAborted) {
      return;
    }
  }
}

static bool tryExactComplementClique(const vector<int> &compNodes, vector<int> &bestOut) {
  int compSize = static_cast<int>(compNodes.size());
  if (compSize > 500) {
    return false;
  }
  vector<pair<int, int>> ranked(compSize);
  for (int idx = 0; idx < compSize; ++idx) {
    int nodeId = compNodes[idx];
    ranked[idx] = {activeDeg[nodeId], nodeId};
  }
  sort(ranked.begin(), ranked.end());
  for (int idx = 0; idx < compSize; ++idx) {
    compPos[ranked[idx].second] = idx;
  }
  bbmcWords = (compSize + 63) >> 6;
  uint64_t tailMask = (compSize & 63) ? ((1ULL << (compSize & 63)) - 1ULL) : ~0ULL;
  for (int idx = 0; idx < compSize; ++idx) {
    for (int wordIdx = 0; wordIdx < bbmcWords; ++wordIdx) {
      compAdj[idx].words[wordIdx] = ~0ULL;
    }
    compAdj[idx].words[bbmcWords - 1] = tailMask;
    compAdj[idx].reset(idx);
    int nodeU = ranked[idx].second;
    for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
      uint64_t mask = adjBits[nodeU].words[wordIdx];
      while (mask != 0) {
        int bitIdx = __builtin_ctzll(mask);
        mask &= mask - 1;
        int nodeV = (wordIdx << 6) | bitIdx;
        if (vertexState[nodeV] == stateUndecided) {
          compAdj[idx].reset(compPos[nodeV]);
        }
      }
    }
  }
  BitSet initialCand;
  for (int wordIdx = 0; wordIdx < bbmcWords; ++wordIdx) {
    initialCand.words[wordIdx] = ~0ULL;
  }
  initialCand.words[bbmcWords - 1] = tailMask;
  bbmcCurLen = 0;
  bbmcBestLen = 0;
  bbmcNodes = 0;
  bbmcAborted = false;
  bbmcExpand(initialCand, 0);
  bestOut.clear();
  for (int idx = 0; idx < bbmcBestLen; ++idx) {
    bestOut.push_back(ranked[bbmcBest[idx]].second);
  }
  return !bbmcAborted;
}

static BitSet localAdj[maxNodes];
static int localHead[maxNodes + 1];
static int localDeg[maxNodes];
static int localNbr[maxEdges * 2 + 5];
static uint8_t inSet[maxNodes];
static uint8_t bestSet[maxNodes];
static uint8_t confFlag[maxNodes];
static uint8_t inFree[maxNodes];
static uint8_t inDirty[maxNodes];
static int tightness[maxNodes];
static int tightXor[maxNodes];
static int onePos[maxNodes];
static int confOnePos[maxNodes];
static int lastMoveAge[maxNodes];
static int freeStack[maxNodes];
static int dirtyStack[maxNodes];
static int oneList[maxNodes];
static int confOneList[maxNodes];
static int removeBuf[maxNodes];
static int candList[maxNodes];

static void solveComponentLocalSearch(const vector<int> &compNodes, const vector<int> &seedNodes, int64_t workCap, uint64_t &rngState) {
  int localCount = static_cast<int>(compNodes.size());
  if (localCount <= 0 || localCount > maxNodes) {
    return;
  }
  int localWords = (localCount + 63) >> 6;
  for (int idx = 0; idx < localCount; ++idx) {
    compPos[compNodes[idx]] = idx;
  }
  int totalAdj = 0;
  for (int idx = 0; idx < localCount; ++idx) {
    localAdj[idx].clear(localWords);
    localHead[idx] = totalAdj;
    int nodeU = compNodes[idx];
    int deg = 0;
    for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
      uint64_t mask = adjBits[nodeU].words[wordIdx];
      while (mask != 0) {
        int bitIdx = __builtin_ctzll(mask);
        mask &= mask - 1;
        int nodeV = (wordIdx << 6) | bitIdx;
        if (vertexState[nodeV] == stateUndecided) {
          int localV = compPos[nodeV];
          localAdj[idx].set(localV);
          localNbr[totalAdj++] = localV;
          ++deg;
        }
      }
    }
    localDeg[idx] = deg;
  }
  localHead[localCount] = totalAdj;

  memset(inSet, 0, localCount);
  memset(bestSet, 0, localCount);
  memset(confFlag, 1, localCount);
  memset(inFree, 0, localCount);
  memset(inDirty, 0, localCount);
  memset(tightness, 0, localCount * sizeof(int));
  memset(tightXor, 0, localCount * sizeof(int));
  memset(lastMoveAge, 0, localCount * sizeof(int));
  for (int idx = 0; idx < localCount; ++idx) {
    onePos[idx] = -1;
    confOnePos[idx] = -1;
  }

  int freeTop = 0;
  int dirtyTop = 0;
  int oneCount = 0;
  int confOneCount = 0;
  int currentSize = 0;
  int bestSize = 0;
  int iterCount = 0;
  int64_t workUsed = 0;

  auto pushOneTight = [&](int nodeId) {
    if (onePos[nodeId] == -1) {
      onePos[nodeId] = oneCount;
      oneList[oneCount++] = nodeId;
    }
    if (confFlag[nodeId] && confOnePos[nodeId] == -1) {
      confOnePos[nodeId] = confOneCount;
      confOneList[confOneCount++] = nodeId;
    }
  };

  auto popOneTight = [&](int nodeId) {
    int pos = onePos[nodeId];
    if (pos != -1) {
      int back = oneList[--oneCount];
      oneList[pos] = back;
      onePos[back] = pos;
      onePos[nodeId] = -1;
    }
    int cpos = confOnePos[nodeId];
    if (cpos != -1) {
      int back = confOneList[--confOneCount];
      confOneList[cpos] = back;
      confOnePos[back] = cpos;
      confOnePos[nodeId] = -1;
    }
  };

  auto addToSet = [&](int nodeId) {
    inSet[nodeId] = 1;
    ++currentSize;
    popOneTight(nodeId);
    int startPos = localHead[nodeId];
    int endPos = localHead[nodeId + 1];
    workUsed += 20 + (endPos - startPos);
    for (int pos = startPos; pos < endPos; ++pos) {
      int neighbor = localNbr[pos];
      int nextTight = ++tightness[neighbor];
      tightXor[neighbor] ^= nodeId;
      if (nextTight == 1) {
        if (!inSet[neighbor]) {
          if (!inDirty[nodeId]) {
            inDirty[nodeId] = 1;
            dirtyStack[dirtyTop++] = nodeId;
          }
          pushOneTight(neighbor);
        }
      } else if (nextTight == 2) {
        popOneTight(neighbor);
      }
    }
  };

  auto removeFromSet = [&](int nodeId) {
    inSet[nodeId] = 0;
    --currentSize;
    confFlag[nodeId] = 0;
    int startPos = localHead[nodeId];
    int endPos = localHead[nodeId + 1];
    workUsed += 20 + (endPos - startPos);
    for (int pos = startPos; pos < endPos; ++pos) {
      int neighbor = localNbr[pos];
      confFlag[neighbor] = 1;
      int nextTight = --tightness[neighbor];
      tightXor[neighbor] ^= nodeId;
      if (nextTight == 0) {
        popOneTight(neighbor);
        if (!inSet[neighbor] && !inFree[neighbor]) {
          inFree[neighbor] = 1;
          freeStack[freeTop++] = neighbor;
        }
      } else if (nextTight == 1) {
        int owner = tightXor[neighbor];
        if (inSet[owner] && !inDirty[owner]) {
          inDirty[owner] = 1;
          dirtyStack[dirtyTop++] = owner;
        }
        if (!inSet[neighbor]) {
          pushOneTight(neighbor);
        }
      }
    }
  };

  auto fillFree = [&]() {
    while (freeTop > 0) {
      int nodeId = freeStack[--freeTop];
      inFree[nodeId] = 0;
      if (!inSet[nodeId] && tightness[nodeId] == 0) {
        addToSet(nodeId);
      }
    }
  };

  BitSet candBits;
  auto localSearch12 = [&]() {
    while (dirtyTop > 0 && workUsed < workCap) {
      fillFree();
      int owner = dirtyStack[--dirtyTop];
      inDirty[owner] = 0;
      if (!inSet[owner]) {
        continue;
      }
      int candCount = 0;
      int startPos = localHead[owner];
      int endPos = localHead[owner + 1];
      workUsed += 6 + (endPos - startPos);
      for (int pos = startPos; pos < endPos; ++pos) {
        int neighbor = localNbr[pos];
        if (!inSet[neighbor] && tightness[neighbor] == 1) {
          candList[candCount++] = neighbor;
        }
      }
      if (candCount < 2) {
        continue;
      }
      candBits.clear(localWords);
      for (int idx = 0; idx < candCount; ++idx) {
        candBits.set(candList[idx]);
      }
      bool swapped = false;
      for (int firstIdx = 0; firstIdx < candCount && !swapped; ++firstIdx) {
        int nodeA = candList[firstIdx];
        int wordA = nodeA >> 6;
        uint64_t bitA = 1ULL << (nodeA & 63);
        for (int wordIdx = 0; wordIdx < localWords; ++wordIdx) {
          uint64_t available = candBits.words[wordIdx] & ~localAdj[nodeA].words[wordIdx];
          if (wordIdx == wordA) {
            available &= ~bitA;
          }
          ++workUsed;
          if (available != 0) {
            int nodeB = (wordIdx << 6) | __builtin_ctzll(available);
            removeFromSet(owner);
            addToSet(nodeA);
            addToSet(nodeB);
            fillFree();
            swapped = true;
            break;
          }
        }
      }
    }
    while (dirtyTop > 0) {
      inDirty[dirtyStack[--dirtyTop]] = 0;
    }
    fillFree();
  };

  static int dynDeg[maxNodes];
  static uint8_t alive[maxNodes];
  for (int idx = 0; idx < localCount; ++idx) {
    dynDeg[idx] = localDeg[idx];
    alive[idx] = 1;
  }
  int aliveCount = localCount;
  while (aliveCount > 0) {
    int pick = -1;
    int pickDeg = localCount + 1;
    for (int idx = 0; idx < localCount; ++idx) {
      if (alive[idx] && dynDeg[idx] < pickDeg) {
        pick = idx;
        pickDeg = dynDeg[idx];
      }
    }
    if (pick < 0) {
      break;
    }
    addToSet(pick);
    alive[pick] = 0;
    --aliveCount;
    for (int pos = localHead[pick]; pos < localHead[pick + 1]; ++pos) {
      int neighbor = localNbr[pos];
      if (alive[neighbor]) {
        alive[neighbor] = 0;
        --aliveCount;
        for (int npos = localHead[neighbor]; npos < localHead[neighbor + 1]; ++npos) {
          int nextNb = localNbr[npos];
          if (alive[nextNb]) {
            --dynDeg[nextNb];
          }
        }
      }
    }
  }
  fillFree();
  localSearch12();
  bestSize = currentSize;
  memcpy(bestSet, inSet, localCount);

  if (static_cast<int>(seedNodes.size()) > bestSize) {
    bestSize = static_cast<int>(seedNodes.size());
    memset(bestSet, 0, localCount);
    for (int origNode : seedNodes) {
      bestSet[compPos[origNode]] = 1;
    }
  }

  int stagnant = 0;
  while (workUsed < workCap) {
    ++iterCount;
    int pick = -1;
    int *pool = (confOneCount > 0) ? confOneList : oneList;
    int poolSize = (confOneCount > 0) ? confOneCount : oneCount;
    if (poolSize > 0) {
      int tries = (poolSize < bmsSampleCount) ? poolSize : bmsSampleCount;
      int bestAge = iterCount + 1;
      for (int t = 0; t < tries; ++t) {
        int candidate = pool[randIndex(rngState, poolSize)];
        workUsed += 4;
        if (lastMoveAge[candidate] < bestAge) {
          bestAge = lastMoveAge[candidate];
          pick = candidate;
        }
      }
    }
    if (pick >= 0) {
      int owner = tightXor[pick];
      lastMoveAge[owner] = iterCount;
      lastMoveAge[pick] = iterCount;
      removeFromSet(owner);
      addToSet(pick);
      fillFree();
      localSearch12();
      if (currentSize > bestSize) {
        bestSize = currentSize;
        memcpy(bestSet, inSet, localCount);
        stagnant = 0;
        continue;
      }
    }
    ++stagnant;
    if (stagnant >= plateauStagLimit) {
      int kickSteps = 1 + randIndex(rngState, maxKickCount);
      for (int step = 0; step < kickSteps && workUsed < workCap; ++step) {
        int bestCand = -1;
        int bestTight = localCount + 1;
        for (int t = 0; t < bmsSampleCount; ++t) {
          int candidate = randIndex(rngState, localCount);
          workUsed += 4;
          if (!inSet[candidate] && tightness[candidate] < bestTight) {
            bestTight = tightness[candidate];
            bestCand = candidate;
            if (bestTight <= 1) {
              break;
            }
          }
        }
        if (bestCand < 0) {
          break;
        }
        int remCount = 0;
        for (int pos = localHead[bestCand]; pos < localHead[bestCand + 1]; ++pos) {
          int neighbor = localNbr[pos];
          if (inSet[neighbor]) {
            removeBuf[remCount++] = neighbor;
          }
        }
        for (int idx = 0; idx < remCount; ++idx) {
          removeFromSet(removeBuf[idx]);
        }
        addToSet(bestCand);
        lastMoveAge[bestCand] = iterCount;
      }
      fillFree();
      localSearch12();
      if (currentSize > bestSize) {
        bestSize = currentSize;
        memcpy(bestSet, inSet, localCount);
      }
      stagnant = 0;
    }
  }

  for (int idx = 0; idx < localCount; ++idx) {
    if (bestSet[idx]) {
      finalInSet[compNodes[idx]] = 1;
    }
  }
}

int main() {
  readAllInput();
  if (inputLen == 0) {
    return 0;
  }
  nodeCount = nextInt();
  edgeCount = nextInt();
  if (nodeCount <= 0) {
    return 0;
  }
  wordCount = (nodeCount + 63) >> 6;
  for (int nodeId = 0; nodeId < nodeCount; ++nodeId) {
    adjBits[nodeId].clear(wordCount);
    activeDeg[nodeId] = 0;
    vertexState[nodeId] = stateUndecided;
    selfLoopFlag[nodeId] = 0;
    finalInSet[nodeId] = 0;
    inLowQueue[nodeId] = 0;
  }
  for (int idx = 0; idx < edgeCount; ++idx) {
    int nodeU = nextInt() - 1;
    int nodeV = nextInt() - 1;
    if (nodeU < 0 || nodeU >= nodeCount || nodeV < 0 || nodeV >= nodeCount) {
      continue;
    }
    if (nodeU == nodeV) {
      selfLoopFlag[nodeU] = 1;
      continue;
    }
    if (!adjBits[nodeU].test(nodeV)) {
      adjBits[nodeU].set(nodeV);
      adjBits[nodeV].set(nodeU);
      ++activeDeg[nodeU];
      ++activeDeg[nodeV];
      origEdgeU[origEdgeCount] = nodeU;
      origEdgeV[origEdgeCount] = nodeV;
      ++origEdgeCount;
    }
  }

  for (int nodeId = 0; nodeId < nodeCount; ++nodeId) {
    if (selfLoopFlag[nodeId]) {
      removeVertex(nodeId);
    }
  }
  for (int nodeId = 0; nodeId < nodeCount; ++nodeId) {
    if (vertexState[nodeId] == stateUndecided && activeDeg[nodeId] <= 2) {
      pushLow(nodeId);
    }
  }
  drainLowQueue();

  for (int round = 0; round < 16; ++round) {
    int changed = reduceDomination();
    if (changed == 0) {
      changed = reduceDegreeThreeTwins();
    }
    if (changed == 0) {
      changed = reduceUnconfined();
    }
    if (changed == 0) {
      break;
    }
  }

  for (int nodeId = 0; nodeId < nodeCount; ++nodeId) {
    if (vertexState[nodeId] == stateIncluded) {
      finalInSet[nodeId] = 1;
    }
  }

  static uint8_t visited[maxNodes];
  memset(visited, 0, nodeCount);
  vector<vector<int>> hardComps;
  vector<vector<int>> hardSeeds;
  int remainingNodes = 0;

  for (int startNode = 0; startNode < nodeCount; ++startNode) {
    if (vertexState[startNode] != stateUndecided || visited[startNode]) {
      continue;
    }
    vector<int> compNodes;
    int qHead = 0;
    int qTail = 0;
    visited[startNode] = 1;
    bfsQueue[qTail++] = startNode;
    while (qHead < qTail) {
      int nodeU = bfsQueue[qHead++];
      compNodes.push_back(nodeU);
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        uint64_t mask = adjBits[nodeU].words[wordIdx];
        while (mask != 0) {
          int bitIdx = __builtin_ctzll(mask);
          mask &= mask - 1;
          int nodeV = (wordIdx << 6) | bitIdx;
          if (vertexState[nodeV] == stateUndecided && !visited[nodeV]) {
            visited[nodeV] = 1;
            bfsQueue[qTail++] = nodeV;
          }
        }
      }
    }
    int compSize = static_cast<int>(compNodes.size());
    if (compSize == 1) {
      finalInSet[compNodes[0]] = 1;
      continue;
    }
    if (solveBipartiteComponent(compNodes)) {
      continue;
    }
    long long degSum = 0;
    for (int nodeId : compNodes) {
      degSum += activeDeg[nodeId];
    }
    double density = static_cast<double>(degSum) / (static_cast<double>(compSize) * (compSize - 1));
    vector<int> seedNodes;
    if (compSize <= 75 || (compSize <= 450 && density >= 0.65)) {
      if (tryExactComplementClique(compNodes, seedNodes)) {
        for (int nodeId : seedNodes) {
          finalInSet[nodeId] = 1;
        }
        continue;
      }
    }
    remainingNodes += compSize;
    hardComps.push_back(move(compNodes));
    hardSeeds.push_back(move(seedNodes));
  }

  uint64_t rngState = 0x9E3779B97F4A7C15ULL ^ (static_cast<uint64_t>(nodeCount) * 1315423911ULL) ^ static_cast<uint64_t>(edgeCount);
  if (rngState == 0) {
    rngState = 1;
  }
  int64_t budgetLeft = totalSearchBudget;
  for (size_t idx = 0; idx < hardComps.size(); ++idx) {
    int compSize = static_cast<int>(hardComps[idx].size());
    int64_t compBudget = (remainingNodes > 0) ? (budgetLeft * compSize / remainingNodes) : budgetLeft;
    if (compBudget < 200000LL) {
      compBudget = 200000LL;
    }
    solveComponentLocalSearch(hardComps[idx], hardSeeds[idx], compBudget, rngState);
    budgetLeft -= compBudget;
    if (budgetLeft < 0) {
      budgetLeft = 0;
    }
    remainingNodes -= compSize;
  }

  for (int idx = foldCount - 1; idx >= 0; --idx) {
    const FoldRecord &op = foldStack[idx];
    if (op.kind == foldDeg2) {
      if (finalInSet[op.secondNode]) {
        finalInSet[op.thirdNode] = 1;
        finalInSet[op.firstNode] = 0;
      } else {
        finalInSet[op.thirdNode] = 0;
        finalInSet[op.firstNode] = 1;
      }
    } else {
      if (finalInSet[op.thirdNode]) {
        finalInSet[op.fourthNode] = 1;
        finalInSet[op.fifthNode] = 1;
        finalInSet[op.firstNode] = 0;
        finalInSet[op.secondNode] = 0;
      } else {
        finalInSet[op.fourthNode] = 0;
        finalInSet[op.fifthNode] = 0;
        finalInSet[op.firstNode] = 1;
        finalInSet[op.secondNode] = 1;
      }
    }
  }

  static uint8_t blocked[maxNodes];
  memset(blocked, 0, nodeCount);
  for (int idx = 0; idx < origEdgeCount; ++idx) {
    int nodeU = origEdgeU[idx];
    int nodeV = origEdgeV[idx];
    if (finalInSet[nodeU]) {
      blocked[nodeV] = 1;
    }
    if (finalInSet[nodeV]) {
      blocked[nodeU] = 1;
    }
  }
  for (int nodeId = 0; nodeId < nodeCount; ++nodeId) {
    if (!selfLoopFlag[nodeId] && !finalInSet[nodeId] && !blocked[nodeId]) {
      finalInSet[nodeId] = 1;
      for (int idx = 0; idx < origEdgeCount; ++idx) {
        if (origEdgeU[idx] == nodeId) {
          blocked[origEdgeV[idx]] = 1;
        } else if (origEdgeV[idx] == nodeId) {
          blocked[origEdgeU[idx]] = 1;
        }
      }
    }
  }

  bool firstOut = true;
  for (int nodeId = 0; nodeId < nodeCount; ++nodeId) {
    if (finalInSet[nodeId]) {
      if (!firstOut) {
        outputBuffer[outputLen++] = ' ';
      }
      firstOut = false;
      appendNumber(nodeId + 1);
      if (outputLen >= flushBlockBytes) {
        flushOutput();
      }
    }
  }
  outputBuffer[outputLen++] = '\n';
  flushOutput();
  return 0;
}
