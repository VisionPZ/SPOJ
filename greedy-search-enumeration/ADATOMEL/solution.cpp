#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

static constexpr int maxFlavorWords = 16;
static constexpr int blockSize = 16;
static constexpr int shallowDepthLimit = 128;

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

static inline void appendInt(std::string &buffer, int value) {
  char digits[16];
  int digitCount = 0;
  if (value == 0) {
    digits[digitCount++] = '0';
  } else {
    while (value > 0) {
      digits[digitCount++] = static_cast<char>('0' + (value % 10));
      value /= 10;
    }
  }
  for (int idx = digitCount - 1; idx >= 0; --idx) {
    buffer.push_back(digits[idx]);
  }
  buffer.push_back('\n');
}

int main() {
  std::string inputData = readAllInput();
  size_t scanPos = 0;
  int nodeCount = nextInt(inputData, scanPos);
  int flavorCount = nextInt(inputData, scanPos);
  int queryCount = nextInt(inputData, scanPos);

  std::vector<int> parentNode(nodeCount, 0);
  std::vector<int> nodeDepth(nodeCount, 0);
  int maxDepth = 0;
  for (int nodeIdx = 1; nodeIdx < nodeCount; ++nodeIdx) {
    int parentVal = nextInt(inputData, scanPos);
    parentNode[nodeIdx] = parentVal;
    int depthVal = nodeDepth[parentVal] + 1;
    nodeDepth[nodeIdx] = depthVal;
    if (depthVal > maxDepth) {
      maxDepth = depthVal;
    }
  }
  std::vector<uint16_t> nodeFlavor(nodeCount, 0);
  for (int nodeIdx = 0; nodeIdx < nodeCount; ++nodeIdx) {
    nodeFlavor[nodeIdx] = static_cast<uint16_t>(nextInt(inputData, scanPos) - 1);
  }

  std::string outputBuffer;
  outputBuffer.reserve(static_cast<size_t>(queryCount) * 5);

  if (maxDepth <= shallowDepthLimit) {
    std::vector<int> seenStamp(flavorCount, 0);
    for (int queryId = 1; queryId <= queryCount; ++queryId) {
      int firstBegin = nextInt(inputData, scanPos);
      int firstEnd = nextInt(inputData, scanPos);
      int secondBegin = nextInt(inputData, scanPos);
      int secondEnd = nextInt(inputData, scanPos);
      int thirdBegin = nextInt(inputData, scanPos);
      int thirdEnd = nextInt(inputData, scanPos);
      int distinctFlavors = 0;
      auto walkPath = [&](int leftNode, int rightNode) {
        while (nodeDepth[leftNode] > nodeDepth[rightNode]) {
          int flavorIdx = nodeFlavor[leftNode];
          if (seenStamp[flavorIdx] != queryId) {
            seenStamp[flavorIdx] = queryId;
            distinctFlavors += 1;
            if (distinctFlavors == flavorCount) {
              return;
            }
          }
          leftNode = parentNode[leftNode];
        }
        while (nodeDepth[rightNode] > nodeDepth[leftNode]) {
          int flavorIdx = nodeFlavor[rightNode];
          if (seenStamp[flavorIdx] != queryId) {
            seenStamp[flavorIdx] = queryId;
            distinctFlavors += 1;
            if (distinctFlavors == flavorCount) {
              return;
            }
          }
          rightNode = parentNode[rightNode];
        }
        while (leftNode != rightNode) {
          int leftFlavor = nodeFlavor[leftNode];
          if (seenStamp[leftFlavor] != queryId) {
            seenStamp[leftFlavor] = queryId;
            distinctFlavors += 1;
            if (distinctFlavors == flavorCount) {
              return;
            }
          }
          int rightFlavor = nodeFlavor[rightNode];
          if (seenStamp[rightFlavor] != queryId) {
            seenStamp[rightFlavor] = queryId;
            distinctFlavors += 1;
            if (distinctFlavors == flavorCount) {
              return;
            }
          }
          leftNode = parentNode[leftNode];
          rightNode = parentNode[rightNode];
        }
        int meetFlavor = nodeFlavor[leftNode];
        if (seenStamp[meetFlavor] != queryId) {
          seenStamp[meetFlavor] = queryId;
          distinctFlavors += 1;
        }
      };
      walkPath(firstBegin, firstEnd);
      if (distinctFlavors < flavorCount) {
        walkPath(secondBegin, secondEnd);
      }
      if (distinctFlavors < flavorCount) {
        walkPath(thirdBegin, thirdEnd);
      }
      appendInt(outputBuffer, distinctFlavors);
    }
  } else {
    std::vector<int> subtreeSize(nodeCount, 1);
    std::vector<int> heavyChild(nodeCount, -1);
    std::vector<int> heavySize(nodeCount, 0);
    for (int nodeIdx = nodeCount - 1; nodeIdx >= 1; --nodeIdx) {
      int parentVal = parentNode[nodeIdx];
      int curSize = subtreeSize[nodeIdx];
      subtreeSize[parentVal] += curSize;
      if (curSize > heavySize[parentVal]) {
        heavySize[parentVal] = curSize;
        heavyChild[parentVal] = nodeIdx;
      }
    }
    std::vector<int> firstChild(nodeCount, -1);
    std::vector<int> nextSibling(nodeCount, -1);
    for (int nodeIdx = nodeCount - 1; nodeIdx >= 1; --nodeIdx) {
      int parentVal = parentNode[nodeIdx];
      nextSibling[nodeIdx] = firstChild[parentVal];
      firstChild[parentVal] = nodeIdx;
    }
    std::vector<int> chainHead(nodeCount, 0);
    std::vector<int> flatIndex(nodeCount, 0);
    std::vector<uint16_t> flatFlavor(nodeCount, 0);
    std::vector<int> pendingRoots;
    pendingRoots.reserve(nodeCount);
    pendingRoots.push_back(0);
    chainHead[0] = 0;
    int nextPos = 0;
    while (!pendingRoots.empty()) {
      int curNode = pendingRoots.back();
      pendingRoots.pop_back();
      int headNode = chainHead[curNode];
      while (curNode != -1) {
        flatIndex[curNode] = nextPos;
        flatFlavor[nextPos] = nodeFlavor[curNode];
        nextPos += 1;
        chainHead[curNode] = headNode;
        int heavyNode = heavyChild[curNode];
        for (int childNode = firstChild[curNode]; childNode != -1; childNode = nextSibling[childNode]) {
          if (childNode != heavyNode) {
            chainHead[childNode] = childNode;
            pendingRoots.push_back(childNode);
          }
        }
        curNode = heavyNode;
      }
    }

    int wordCount = (flavorCount + 63) / 64;
    int blockCount = (nodeCount + blockSize - 1) / blockSize;
    int segSize = 1;
    while (segSize < blockCount) {
      segSize <<= 1;
    }
    std::vector<uint64_t> segTree(static_cast<size_t>(segSize) * 2 * wordCount, 0ULL);
    for (int blockIdx = 0; blockIdx < blockCount; ++blockIdx) {
      int startPos = blockIdx * blockSize;
      int endPos = std::min(nodeCount, startPos + blockSize);
      uint64_t *leafWords = &segTree[static_cast<size_t>(segSize + blockIdx) * wordCount];
      for (int posIdx = startPos; posIdx < endPos; ++posIdx) {
        uint16_t flavorIdx = flatFlavor[posIdx];
        leafWords[flavorIdx >> 6] |= 1ULL << (flavorIdx & 63);
      }
    }
    for (int treeIdx = segSize - 1; treeIdx >= 1; --treeIdx) {
      uint64_t *dstWords = &segTree[static_cast<size_t>(treeIdx) * wordCount];
      const uint64_t *leftWords = &segTree[static_cast<size_t>(treeIdx << 1) * wordCount];
      const uint64_t *rightWords = &segTree[static_cast<size_t>((treeIdx << 1) | 1) * wordCount];
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        dstWords[wordIdx] = leftWords[wordIdx] | rightWords[wordIdx];
      }
    }

    uint64_t fullWords[maxFlavorWords];
    for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
      fullWords[wordIdx] = ~0ULL;
    }
    int tailBits = flavorCount - (wordCount - 1) * 64;
    if (tailBits < 64) {
      fullWords[wordCount - 1] = (1ULL << tailBits) - 1ULL;
    }

    uint64_t queryWords[maxFlavorWords];
    auto allFound = [&]() -> bool {
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        if (queryWords[wordIdx] != fullWords[wordIdx]) {
          return false;
        }
      }
      return true;
    };
    auto mergeRange = [&](int leftPos, int rightPos) {
      int leftBlock = leftPos / blockSize;
      int rightBlock = rightPos / blockSize;
      if (leftBlock == rightBlock) {
        for (int posIdx = leftPos; posIdx <= rightPos; ++posIdx) {
          uint16_t flavorIdx = flatFlavor[posIdx];
          queryWords[flavorIdx >> 6] |= 1ULL << (flavorIdx & 63);
        }
        return;
      }
      int leftEnd = (leftBlock + 1) * blockSize;
      for (int posIdx = leftPos; posIdx < leftEnd; ++posIdx) {
        uint16_t flavorIdx = flatFlavor[posIdx];
        queryWords[flavorIdx >> 6] |= 1ULL << (flavorIdx & 63);
      }
      int rightStart = rightBlock * blockSize;
      for (int posIdx = rightStart; posIdx <= rightPos; ++posIdx) {
        uint16_t flavorIdx = flatFlavor[posIdx];
        queryWords[flavorIdx >> 6] |= 1ULL << (flavorIdx & 63);
      }
      int segLeft = leftBlock + 1 + segSize;
      int segRight = rightBlock - 1 + segSize;
      while (segLeft <= segRight) {
        if ((segLeft & 1) != 0) {
          const uint64_t *srcWords = &segTree[static_cast<size_t>(segLeft) * wordCount];
          for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
            queryWords[wordIdx] |= srcWords[wordIdx];
          }
          segLeft += 1;
        }
        if ((segRight & 1) == 0) {
          const uint64_t *srcWords = &segTree[static_cast<size_t>(segRight) * wordCount];
          for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
            queryWords[wordIdx] |= srcWords[wordIdx];
          }
          segRight -= 1;
        }
        segLeft >>= 1;
        segRight >>= 1;
      }
    };
    auto addHeavyPath = [&](int leftNode, int rightNode) {
      while (chainHead[leftNode] != chainHead[rightNode]) {
        if (nodeDepth[chainHead[leftNode]] < nodeDepth[chainHead[rightNode]]) {
          std::swap(leftNode, rightNode);
        }
        mergeRange(flatIndex[chainHead[leftNode]], flatIndex[leftNode]);
        if (allFound()) {
          return;
        }
        leftNode = parentNode[chainHead[leftNode]];
      }
      if (flatIndex[leftNode] > flatIndex[rightNode]) {
        std::swap(leftNode, rightNode);
      }
      mergeRange(flatIndex[leftNode], flatIndex[rightNode]);
    };

    for (int queryIdx = 0; queryIdx < queryCount; ++queryIdx) {
      int firstBegin = nextInt(inputData, scanPos);
      int firstEnd = nextInt(inputData, scanPos);
      int secondBegin = nextInt(inputData, scanPos);
      int secondEnd = nextInt(inputData, scanPos);
      int thirdBegin = nextInt(inputData, scanPos);
      int thirdEnd = nextInt(inputData, scanPos);
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        queryWords[wordIdx] = 0ULL;
      }
      addHeavyPath(firstBegin, firstEnd);
      if (!allFound()) {
        addHeavyPath(secondBegin, secondEnd);
      }
      if (!allFound()) {
        addHeavyPath(thirdBegin, thirdEnd);
      }
      int distinctFlavors = 0;
      for (int wordIdx = 0; wordIdx < wordCount; ++wordIdx) {
        distinctFlavors += __builtin_popcountll(queryWords[wordIdx]);
      }
      appendInt(outputBuffer, distinctFlavors);
    }
  }

  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
