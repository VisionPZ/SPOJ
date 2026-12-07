#pragma GCC optimize("O3")
#pragma GCC optimize("unroll-loops")
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <utility>
#include <vector>
#include <sys/mman.h>
#pragma GCC target("popcnt")

static const int maximumColumns = 8;
static const int maximumColors = 7;
static const int subsetSpace = 128;
static const int bucketDimension = 72;
static const int initialTableLog = 21;
static const int peakTableLog = 21;
static const int generationLimit = 60000;
static const int beamLimitMain = 1024;
static const int beamLimitRandom = 256;
static const int restartedPassCount = 2;
static const int seenTableLog = 18;
static const int pendingCapacity = 64;
static const uint32_t lowLaneMask = 0xFFFu;
static const uint32_t packedColumnMask = 0xFFFFFFu;

struct BoardState {
  uint32_t columnWords[8];
};

struct HashSlot {
  uint64_t sigLow;
  uint32_t sigHigh;
  uint16_t generation;
  uint8_t bestCost;
  uint8_t info;
};

struct FrontierNode {
  uint64_t packed[3];
  uint32_t slotIndex;
  uint32_t pad;
};

struct PendingChild {
  uint64_t packed[3];
  uint64_t sigLow;
  uint32_t sigHigh;
  uint32_t width;
};

static inline int slotHeuristic(const HashSlot &slot) { return slot.info >> 1; }
static inline int slotClosed(const HashSlot &slot) { return slot.info & 1; }

static int colorLimit = maximumColors;
static uint16_t compressTable[4096];
static uint8_t columnColorTable[4096];
static uint64_t halfRowMask[4096];
static uint32_t expandRowMask[256];
static uint16_t submaskStart[subsetSpace + 1];
static uint8_t submaskList[2400];
static uint8_t submaskCount[subsetSpace];

static void buildLookupTables() {
  for (int tableIndex = 0; tableIndex < 4096; ++tableIndex) {
    uint32_t packedWord = 0;
    uint32_t colorBits = 0;
    uint64_t rowBytes = 0;
    int keptCount = 0;
    for (int laneIndex = 0; laneIndex < 4; ++laneIndex) {
      uint32_t laneValue = (uint32_t(tableIndex) >> (3 * laneIndex)) & 7u;
      if (laneValue != 0) {
        packedWord |= laneValue << (3 * keptCount);
        keptCount += 1;
        colorBits |= 1u << laneValue;
        rowBytes |= uint64_t(1u << laneIndex) << (8 * (laneValue - 1));
      }
    }
    compressTable[tableIndex] = uint16_t(packedWord | (uint32_t(keptCount) << 12));
    columnColorTable[tableIndex] = uint8_t(colorBits);
    halfRowMask[tableIndex] = rowBytes;
  }
  for (int maskIndex = 0; maskIndex < 256; ++maskIndex) {
    uint32_t packedMask = 0;
    for (int rowIndex = 0; rowIndex < 8; ++rowIndex) {
      if (((maskIndex >> rowIndex) & 1) != 0) packedMask |= 7u << (3 * rowIndex);
    }
    expandRowMask[maskIndex] = packedMask;
  }
  int cursor = 0;
  for (int mask = 0; mask < subsetSpace; ++mask) {
    submaskStart[mask] = uint16_t(cursor);
    int produced = 0;
    for (int size = __builtin_popcount(mask); size >= 1; --size) {
      for (int subset = mask; subset != 0; subset = (subset - 1) & mask) {
        if (__builtin_popcount(subset) != size) continue;
        submaskList[cursor++] = uint8_t(subset);
        produced += 1;
      }
    }
    submaskCount[mask] = uint8_t(produced);
  }
  submaskStart[subsetSpace] = uint16_t(cursor);
}

static inline uint32_t compressColumn(uint32_t columnWord) {
  uint32_t lowPart = compressTable[columnWord & lowLaneMask];
  uint32_t highPart = compressTable[(columnWord >> 12) & lowLaneMask];
  return (lowPart & lowLaneMask) | ((highPart & lowLaneMask) << (3 * int(lowPart >> 12)));
}

static inline uint64_t hashPacked(uint64_t packedLow, uint64_t packedMiddle, uint64_t packedHigh) {
  uint64_t mixed = (packedLow * 0x9E3779B97F4A7C15ull)
                 ^ (packedMiddle * 0xC2B2AE3D27D4EB4Full)
                 ^ (packedHigh * 0x165667B19E3779F9ull);
  mixed ^= mixed >> 33;
  mixed *= 0xFF51AFD7ED558CCDull;
  mixed ^= mixed >> 29;
  return mixed;
}

static inline void hashPacked96(uint64_t w0, uint64_t w1, uint64_t w2, uint64_t &sigLow, uint32_t &sigHigh) {
  uint64_t a = (w0 * 0x9E3779B97F4A7C15ull) ^ (w1 * 0xC2B2AE3D27D4EB4Full) ^ (w2 * 0x165667B19E3779F9ull);
  a ^= a >> 33;
  a *= 0xFF51AFD7ED558CCDull;
  a ^= a >> 29;
  uint64_t b = (w0 + 0xD6E8FEB86659FD93ull) * 0xA5A35625AA37A7B5ull
             ^ (w1 + 0x9E3779B97F4A7C15ull) * 0xBF58476D1CE4E5B9ull
             ^ (w2 * 0x94D049BB133111EBull);
  b ^= b >> 31;
  sigLow = a;
  sigHigh = uint32_t(b ^ (b >> 32));
}

static inline uint64_t packBoardWord0(const uint32_t columnWords[8]) {
  return uint64_t(columnWords[0] & packedColumnMask)
       | (uint64_t(columnWords[1] & packedColumnMask) << 24)
       | (uint64_t(columnWords[2] & 0xFFFFu) << 48);
}

static inline uint64_t packBoardWord1(const uint32_t columnWords[8]) {
  return uint64_t((columnWords[2] >> 16) & 0xFFu)
       | (uint64_t(columnWords[3] & packedColumnMask) << 8)
       | (uint64_t(columnWords[4] & packedColumnMask) << 32)
       | (uint64_t(columnWords[5] & 0xFFu) << 56);
}

static inline uint64_t packBoardWord2(const uint32_t columnWords[8]) {
  return uint64_t((columnWords[5] >> 8) & 0xFFFFu)
       | (uint64_t(columnWords[6] & packedColumnMask) << 16)
       | (uint64_t(columnWords[7] & packedColumnMask) << 40);
}

static inline void unpackPackedWords(const uint64_t packed[3], uint32_t columnWords[8]) {
  columnWords[0] = uint32_t(packed[0] & packedColumnMask);
  columnWords[1] = uint32_t((packed[0] >> 24) & packedColumnMask);
  columnWords[2] = uint32_t((packed[0] >> 48) & 0xFFFFu) | uint32_t((packed[1] & 0xFFu) << 16);
  columnWords[3] = uint32_t((packed[1] >> 8) & packedColumnMask);
  columnWords[4] = uint32_t((packed[1] >> 32) & packedColumnMask);
  columnWords[5] = uint32_t((packed[1] >> 56) & 0xFFu) | uint32_t((packed[2] & 0xFFFFu) << 8);
  columnWords[6] = uint32_t((packed[2] >> 16) & packedColumnMask);
  columnWords[7] = uint32_t((packed[2] >> 40) & packedColumnMask);
}

static inline uint64_t hashBoard(const BoardState &board) {
  return hashPacked(packBoardWord0(board.columnWords), packBoardWord1(board.columnWords),
                    packBoardWord2(board.columnWords));
}

static inline uint64_t floodComponent(uint64_t remaining) {
  uint64_t component = remaining & (~remaining + 1ull);
  while (true) {
    uint64_t expanded = component
        | ((component << 1) & 0xFEFEFEFEFEFEFEFEull & remaining)
        | ((component >> 1) & 0x7F7F7F7F7F7F7F7Full & remaining)
        | ((component << 8) & remaining)
        | ((component >> 8) & remaining);
    if (expanded == component) break;
    component = expanded;
  }
  return component;
}

static inline int unpackBoard(const uint32_t srcColumns[8], int width, uint32_t colorsInColumn[8],
                              uint64_t colorBitboards[8], int colorCounts[8]) {
  for (int colorIndex = 0; colorIndex <= maximumColors; ++colorIndex) colorBitboards[colorIndex] = 0;
  for (int columnIndex = 0; columnIndex < width; ++columnIndex) {
    uint32_t columnWord = srcColumns[columnIndex];
    uint32_t lowHalf = columnWord & lowLaneMask;
    uint32_t highHalf = (columnWord >> 12) & lowLaneMask;
    uint64_t merged = halfRowMask[lowHalf] | (halfRowMask[highHalf] << 4);
    uint64_t laneBase = uint64_t(columnIndex * 8);
    for (int colorIndex = 1; colorIndex <= colorLimit; ++colorIndex) {
      uint32_t byteMask = uint32_t(merged >> (8 * (colorIndex - 1))) & 0xFFu;
      colorBitboards[colorIndex] |= uint64_t(byteMask) << laneBase;
    }
    colorsInColumn[columnIndex] = uint32_t(columnColorTable[lowHalf]) | uint32_t(columnColorTable[highHalf]);
  }
  int distinctCount = 0;
  for (int colorIndex = 1; colorIndex <= colorLimit; ++colorIndex) {
    int cellCount = __builtin_popcountll(colorBitboards[colorIndex]);
    colorCounts[colorIndex] = cellCount;
    if (cellCount != 0) distinctCount += 1;
  }
  return distinctCount;
}

static inline uint32_t cyclicCore(const uint8_t dependencyMask[8], uint32_t presentMask) {
  uint32_t remaining = presentMask;
  while (remaining != 0) {
    uint32_t removable = 0;
    uint32_t candidates = remaining;
    while (candidates != 0) {
      int colorIndex = __builtin_ctz(candidates);
      candidates &= candidates - 1;
      if ((dependencyMask[colorIndex] & remaining) == 0) removable |= 1u << colorIndex;
    }
    if (removable == 0) break;
    remaining &= ~removable;
  }
  return remaining;
}

static inline int largestAcyclicBound(const uint8_t dependencyMask[8], uint32_t presentMask, uint32_t forcedMask) {
  uint32_t freeMask = presentMask & ~forcedMask;
  uint32_t filteredFree = 0;
  uint32_t freeIter = freeMask;
  if (forcedMask != 0) {
    while (freeIter != 0) {
      int colorIndex = __builtin_ctz(freeIter);
      freeIter &= freeIter - 1;
      if (cyclicCore(dependencyMask, forcedMask | (1u << colorIndex)) == 0) filteredFree |= 1u << colorIndex;
    }
    freeMask = filteredFree;
  }
  uint32_t active = forcedMask | freeMask;
  int guaranteed = 0;
  while (active != 0) {
    uint32_t hasIncoming = 0;
    uint32_t outZero = 0;
    uint32_t iter = active;
    while (iter != 0) {
      int colorIndex = __builtin_ctz(iter);
      iter &= iter - 1;
      uint32_t deps = dependencyMask[colorIndex] & active;
      if (deps == 0) outZero |= 1u << colorIndex;
      else hasIncoming |= deps;
    }
    uint32_t peel = outZero | (active & ~hasIncoming);
    if (peel == 0) break;
    guaranteed += __builtin_popcount(peel);
    active &= ~peel;
  }
  if (active == 0) return guaranteed;
  uint32_t forcedCore = forcedMask & active;
  uint32_t freeCore = freeMask & active;
  const uint8_t *ordered = submaskList + submaskStart[freeCore & (subsetSpace - 1)];
  int total = submaskCount[freeCore & (subsetSpace - 1)];
  for (int orderIndex = 0; orderIndex < total; ++orderIndex) {
    uint32_t subset = forcedCore | ordered[orderIndex];
    if (cyclicCore(dependencyMask, subset) == 0) return guaranteed + __builtin_popcount(subset);
  }
  return guaranteed + __builtin_popcount(forcedCore);
}

static const int memoLog = 18;
static const int memoSize = 1 << memoLog;
static uint64_t memoKeys[memoSize];
static int8_t memoValues[memoSize];

static inline int dependencyBound(const uint32_t colorsInColumn[8], int width, int distinctCount,
                                  uint32_t presentMask, const uint32_t colPresence[8], uint32_t forcedMask) {
  uint8_t dependencyMask[8] = {0, 0, 0, 0, 0, 0, 0, 0};
  bool hasDependency = false;
  uint32_t colorIter = presentMask;
  while (colorIter != 0) {
    int colorIndex = __builtin_ctz(colorIter);
    colorIter &= colorIter - 1;
    uint32_t pres = colPresence[colorIndex];
    uint32_t spanMask = ((1u << (32 - __builtin_clz(pres))) - 1u) & ~(pres - 1u);
    uint32_t gapCols = spanMask & ~pres;
    uint32_t accumulated = 0;
    while (gapCols != 0) {
      int gapColumn = __builtin_ctz(gapCols);
      gapCols &= gapCols - 1;
      accumulated |= colorsInColumn[gapColumn];
    }
    accumulated &= presentMask & ~(1u << colorIndex);
    dependencyMask[colorIndex] = uint8_t(accumulated);
    if (accumulated != 0) hasDependency = true;
  }
  if (!hasDependency) return distinctCount;
  uint64_t key = (1ull << 63)
               | uint64_t(presentMask >> 1) | (uint64_t(forcedMask >> 1) << 7)
               | (uint64_t(dependencyMask[1] >> 1) << 14) | (uint64_t(dependencyMask[2] >> 1) << 21)
               | (uint64_t(dependencyMask[3] >> 1) << 28) | (uint64_t(dependencyMask[4] >> 1) << 35)
               | (uint64_t(dependencyMask[5] >> 1) << 42) | (uint64_t(dependencyMask[6] >> 1) << 49)
               | (uint64_t(dependencyMask[7] >> 1) << 56);
  uint32_t memoSlot = uint32_t((key * 0x9E3779B97F4A7C15ull) >> (64 - memoLog));
  if (memoKeys[memoSlot] == key) return memoValues[memoSlot];
  int result;
  if (cyclicCore(dependencyMask, forcedMask) != 0) {
    result = -1;
  } else {
    result = distinctCount + (distinctCount - largestAcyclicBound(dependencyMask, presentMask, forcedMask));
  }
  memoKeys[memoSlot] = key;
  memoValues[memoSlot] = int8_t(result);
  return result;
}

static inline int colorSetLowerBound(const uint32_t colorsInColumn[8], int width, int distinctCount,
                                     uint32_t forcedMask) {
  if (distinctCount <= 1) return distinctCount;
  uint32_t colPresence[8] = {0, 0, 0, 0, 0, 0, 0, 0};
  uint32_t presentMask = 0;
  for (int columnIndex = 0; columnIndex < width; ++columnIndex) {
    uint32_t colorBits = colorsInColumn[columnIndex];
    presentMask |= colorBits;
    uint32_t bitIter = colorBits;
    while (bitIter != 0) {
      int colorIndex = __builtin_ctz(bitIter);
      bitIter &= bitIter - 1;
      colPresence[colorIndex] |= 1u << columnIndex;
    }
  }
  return dependencyBound(colorsInColumn, width, distinctCount, presentMask, colPresence, forcedMask);
}

static inline uint32_t columnColorBits(uint32_t columnWord) {
  return columnColorTable[columnWord & lowLaneMask] | columnColorTable[(columnWord >> 12) & lowLaneMask];
}

static inline bool everyColorFragmented(const uint32_t columns[8], int width, uint32_t presentMask) {
  uint64_t colorBitboards[8] = {0, 0, 0, 0, 0, 0, 0, 0};
  for (int columnIndex = 0; columnIndex < width; ++columnIndex) {
    uint32_t columnWord = columns[columnIndex];
    uint64_t merged = halfRowMask[columnWord & lowLaneMask] | (halfRowMask[(columnWord >> 12) & lowLaneMask] << 4);
    uint64_t laneBase = uint64_t(columnIndex * 8);
    uint32_t bitIter = presentMask;
    while (bitIter != 0) {
      int colorIndex = __builtin_ctz(bitIter);
      bitIter &= bitIter - 1;
      uint32_t byteMask = uint32_t(merged >> (8 * (colorIndex - 1))) & 0xFFu;
      colorBitboards[colorIndex] |= uint64_t(byteMask) << laneBase;
    }
  }
  uint32_t checkIter = presentMask;
  while (checkIter != 0) {
    int colorIndex = __builtin_ctz(checkIter);
    checkIter &= checkIter - 1;
    uint64_t cells = colorBitboards[colorIndex];
    if (floodComponent(cells) == cells) return false;
  }
  return true;
}

static inline int heuristicCanonical(const uint32_t columns[8], int width, int nextCost, int bestCost) {
  uint32_t colorsInColumn[8];
  uint32_t presentMask = 0;
  for (int columnIndex = 0; columnIndex < width; ++columnIndex) {
    uint32_t colorBits = columnColorBits(columns[columnIndex]);
    colorsInColumn[columnIndex] = colorBits;
    presentMask |= colorBits;
  }
  int distinctCount = __builtin_popcount(presentMask);
  if (distinctCount <= 1) {
    if (distinctCount == 0) return 0;
    return everyColorFragmented(columns, width, presentMask) ? 2 : 1;
  }
  uint32_t colPresence[8] = {0, 0, 0, 0, 0, 0, 0, 0};
  int colorCounts[8] = {0, 0, 0, 0, 0, 0, 0, 0};
  for (int columnIndex = 0; columnIndex < width; ++columnIndex) {
    uint32_t columnWord = columns[columnIndex];
    uint64_t merged = halfRowMask[columnWord & lowLaneMask] | (halfRowMask[(columnWord >> 12) & lowLaneMask] << 4);
    uint32_t bitIter = colorsInColumn[columnIndex];
    while (bitIter != 0) {
      int colorIndex = __builtin_ctz(bitIter);
      bitIter &= bitIter - 1;
      int shift = 8 * (colorIndex - 1);
      colorCounts[colorIndex] += __builtin_popcount(uint32_t(merged >> shift) & 0xFFu);
      colPresence[colorIndex] |= 1u << columnIndex;
    }
  }
  uint32_t forcedMask = 0;
  uint32_t forcedIter = presentMask;
  while (forcedIter != 0) {
    int colorIndex = __builtin_ctz(forcedIter);
    forcedIter &= forcedIter - 1;
    int cellCount = colorCounts[colorIndex];
    if (cellCount >= 2 && cellCount <= 3) forcedMask |= 1u << colorIndex;
  }
  int value = dependencyBound(colorsInColumn, width, distinctCount, presentMask, colPresence, forcedMask);
  if (value < 0 || value > distinctCount) return value;
  if (nextCost + value + 1 >= bestCost && everyColorFragmented(columns, width, presentMask)) return value + 1;
  return value;
}

static inline int applyRemoval(const uint32_t currentColumns[8], int width, uint64_t component,
                               uint32_t reducedColumns[8]) {
  int nextWidth = 0;
  for (int columnIndex = 0; columnIndex < width; ++columnIndex) {
    uint32_t columnByte = uint32_t((component >> (columnIndex * 8)) & 0xFFu);
    uint32_t reduced = currentColumns[columnIndex];
    if (columnByte != 0) reduced = compressColumn(reduced & ~expandRowMask[columnByte]);
    if (reduced == 0) continue;
    reducedColumns[nextWidth] = reduced;
    nextWidth += 1;
  }
  for (int columnIndex = nextWidth; columnIndex < 8; ++columnIndex) reducedColumns[columnIndex] = 0;
  return nextWidth;
}

static inline uint32_t applyFixedRemap(uint32_t columnWord, const uint8_t remap[8]) {
  return uint32_t(remap[columnWord & 7u])
       | (uint32_t(remap[(columnWord >> 3) & 7u]) << 3)
       | (uint32_t(remap[(columnWord >> 6) & 7u]) << 6)
       | (uint32_t(remap[(columnWord >> 9) & 7u]) << 9)
       | (uint32_t(remap[(columnWord >> 12) & 7u]) << 12)
       | (uint32_t(remap[(columnWord >> 15) & 7u]) << 15)
       | (uint32_t(remap[(columnWord >> 18) & 7u]) << 18)
       | (uint32_t(remap[(columnWord >> 21) & 7u]) << 21);
}

static inline uint32_t canonicalizeColumn(uint32_t columnWord, uint8_t remap[8], uint8_t &nextColor,
                                          uint8_t colorCount) {
  if (nextColor > colorCount) return applyFixedRemap(columnWord, remap);
  uint32_t result = 0;
  int rowIndex = 0;
  while (columnWord != 0) {
    uint32_t value = columnWord & 7u;
    if (value != 0) {
      if (remap[value] == 0) {
        remap[value] = nextColor;
        nextColor += 1;
      }
      result |= uint32_t(remap[value]) << (3 * rowIndex);
    }
    columnWord >>= 3;
    rowIndex += 1;
  }
  return result;
}

static void canonicalizeBoard(const uint32_t srcColumns[8], int width, BoardState &outBoard, int colorCount) {
  uint8_t remap[8] = {0, 0, 0, 0, 0, 0, 0, 0};
  uint8_t nextColor = 1;
  for (int columnIndex = width; columnIndex < 8; ++columnIndex) outBoard.columnWords[columnIndex] = 0;
  uint8_t mirrorRemap[8] = {0, 0, 0, 0, 0, 0, 0, 0};
  uint8_t mirrorNextColor = 1;
  for (int columnIndex = 0; columnIndex < width; ++columnIndex) {
    uint32_t directWord = canonicalizeColumn(srcColumns[columnIndex], remap, nextColor, colorCount);
    outBoard.columnWords[columnIndex] = directWord;
    uint32_t mirrorWord = canonicalizeColumn(srcColumns[width - 1 - columnIndex], mirrorRemap, mirrorNextColor, colorCount);
    if (mirrorWord == directWord) continue;
    if (mirrorWord > directWord) {
      for (int restIndex = columnIndex + 1; restIndex < width; ++restIndex) {
        outBoard.columnWords[restIndex] = canonicalizeColumn(srcColumns[restIndex], remap, nextColor, colorCount);
      }
      return;
    }
    outBoard.columnWords[columnIndex] = mirrorWord;
    for (int restIndex = columnIndex + 1; restIndex < width; ++restIndex) {
      outBoard.columnWords[restIndex] = canonicalizeColumn(srcColumns[width - 1 - restIndex], mirrorRemap, mirrorNextColor, colorCount);
    }
    return;
  }
}

static inline int boardWidth(const uint32_t columnWords[8]) {
  int width = 0;
  for (int columnIndex = 0; columnIndex < maximumColumns; ++columnIndex) {
    if (columnWords[columnIndex] != 0) width = columnIndex + 1;
  }
  return width;
}

static HashSlot *hashSlots = nullptr;
static size_t hashCapacity = 0;
static uint64_t slotMask = 0;
static uint32_t usedSlotCount = 0;
static uint16_t generationStamp = 1;

static std::vector<FrontierNode> frontierBuckets[bucketDimension][bucketDimension];
static uint64_t liveLow[bucketDimension];
static uint64_t liveHigh[bucketDimension];
static int lowestBucketCost = bucketDimension;
static int bestCompletedCost = bucketDimension;

static inline void pushFrontier(int estimatedCost, int moveCount, const FrontierNode &node) {
  frontierBuckets[estimatedCost][moveCount].push_back(node);
  if (moveCount < 64) {
    liveLow[estimatedCost] |= 1ull << moveCount;
  } else {
    liveHigh[estimatedCost] |= 1ull << (moveCount - 64);
  }
}

static void clearFrontier() {
  for (int estimatedCost = 0; estimatedCost < bucketDimension; ++estimatedCost) {
    liveLow[estimatedCost] = 0;
    liveHigh[estimatedCost] = 0;
    for (int moveCount = 0; moveCount < bucketDimension; ++moveCount) {
      frontierBuckets[estimatedCost][moveCount].clear();
    }
  }
  lowestBucketCost = bucketDimension;
}

static void *mapZeroed(size_t bytes) {
  void *region = mmap(nullptr, bytes, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
  if (region == MAP_FAILED) {
    std::fputs("allocation failure\n", stderr);
    std::exit(1);
  }
#ifdef MADV_HUGEPAGE
  (void)madvise(region, bytes, MADV_HUGEPAGE);
#endif
  return region;
}

static void resetHashTable(size_t capacity) {
  if (hashSlots != nullptr) munmap(hashSlots, hashCapacity * sizeof(HashSlot));
  hashSlots = static_cast<HashSlot *>(mapZeroed(capacity * sizeof(HashSlot)));
  hashCapacity = capacity;
  slotMask = uint64_t(capacity - 1);
}

static void growHashTable() {
  size_t oldCapacity = hashCapacity;
  HashSlot *oldSlots = hashSlots;
  size_t newCapacity = oldCapacity * 2;
  HashSlot *newSlots = static_cast<HashSlot *>(mapZeroed(newCapacity * sizeof(HashSlot)));
  uint64_t newMask = uint64_t(newCapacity - 1);
  std::vector<uint32_t> translated(oldCapacity, 0xFFFFFFFFu);
  uint32_t liveCount = 0;
  for (size_t slotIndex = 0; slotIndex < oldCapacity; ++slotIndex) {
    const HashSlot &oldSlot = oldSlots[slotIndex];
    if (oldSlot.generation != generationStamp) continue;
    uint64_t mixed = hashPacked(oldSlot.sigLow, uint64_t(oldSlot.sigHigh), 1ull);
    uint64_t targetSlot = mixed & newMask;
    while (newSlots[targetSlot].generation == generationStamp) targetSlot = (targetSlot + 1) & newMask;
    newSlots[targetSlot] = oldSlot;
    translated[slotIndex] = uint32_t(targetSlot);
    liveCount += 1;
  }
  hashSlots = newSlots;
  hashCapacity = newCapacity;
  slotMask = newMask;
  usedSlotCount = liveCount;
  munmap(oldSlots, oldCapacity * sizeof(HashSlot));
  for (int estimatedCost = 0; estimatedCost < bucketDimension; ++estimatedCost) {
    for (int moveCount = 0; moveCount < bucketDimension; ++moveCount) {
      std::vector<FrontierNode> &bucket = frontierBuckets[estimatedCost][moveCount];
      for (size_t nodeIndex = 0; nodeIndex < bucket.size(); ++nodeIndex) {
        bucket[nodeIndex].slotIndex = translated[bucket[nodeIndex].slotIndex];
      }
    }
  }
}

static int findOrInsertState(const BoardState &board, uint8_t costValue, uint8_t heuristicValue) {
  if ((uint64_t(usedSlotCount) + 1) * 10 >= uint64_t(hashCapacity) * 8) growHashTable();
  uint64_t sigLow = 0;
  uint32_t sigHigh = 0;
  hashPacked96(packBoardWord0(board.columnWords), packBoardWord1(board.columnWords),
               packBoardWord2(board.columnWords), sigLow, sigHigh);
  uint64_t slotIndex = sigLow & slotMask;
  while (true) {
    HashSlot &slot = hashSlots[slotIndex];
    if (slot.generation != generationStamp) {
      slot.generation = generationStamp;
      slot.sigLow = sigLow;
      slot.sigHigh = sigHigh;
      slot.bestCost = costValue;
      slot.info = uint8_t(heuristicValue << 1);
      usedSlotCount += 1;
      return int(slotIndex);
    }
    if (slot.sigLow == sigLow && slot.sigHigh == sigHigh) {
      if (slot.bestCost > costValue) {
        slot.bestCost = costValue;
        slot.info = uint8_t(heuristicValue << 1);
        return int(slotIndex);
      }
      return -1;
    }
    slotIndex = (slotIndex + 1) & slotMask;
  }
}

struct BeamEntry {
  BoardState board;
  uint64_t boardHash;
  int distinctCount;
  int remainingCells;
  int score;
};

static uint32_t *seenMarks = nullptr;
static uint32_t *seenIndices = nullptr;
static const size_t seenCapacity = size_t(1) << seenTableLog;
static uint32_t seenStamp = 0;

static int beamPass(const BoardState &startBoard, int startDistinct, int startRemaining, int lowerBound,
                    int scoringMode, int restart, int limit) {
  const uint32_t seenMask = (1u << seenTableLog) - 1u;
  std::vector<BeamEntry> currentEntries(1);
  currentEntries[0].board = startBoard;
  currentEntries[0].boardHash = hashBoard(startBoard);
  currentEntries[0].distinctCount = startDistinct;
  currentEntries[0].remainingCells = startRemaining;
  currentEntries[0].score = 0;
  int best = bucketDimension;
  std::vector<BeamEntry> nextEntries;
  for (int depth = 0; depth < bucketDimension; ++depth) {
    if (currentEntries.empty()) break;
    if (best <= depth + 1) break;
    if (best <= lowerBound) break;
    nextEntries.clear();
    seenStamp += 1;
    if (seenStamp == 0) {
      std::memset(seenMarks, 0, seenCapacity * sizeof(uint32_t));
      seenStamp = 1;
    }
    int nextCost = depth + 1;
    for (size_t stateIndex = 0; stateIndex < currentEntries.size(); ++stateIndex) {
      uint32_t currentWords[8];
      std::memcpy(currentWords, currentEntries[stateIndex].board.columnWords, sizeof(currentWords));
      int width = boardWidth(currentWords);
      uint64_t colorBitboards[8];
      int colorCounts[8];
      uint32_t colorsInColumn[8];
      int distinctCount = unpackBoard(currentWords, width, colorsInColumn, colorBitboards, colorCounts);
      int totalCells = currentEntries[stateIndex].remainingCells;
      for (int colorIndex = 1; colorIndex <= colorLimit; ++colorIndex) {
        uint64_t remaining = colorBitboards[colorIndex];
        while (remaining != 0) {
          uint64_t component = floodComponent(remaining);
          remaining &= ~component;
          int groupSize = __builtin_popcountll(component);
          if (groupSize < 2) continue;
          if (colorCounts[colorIndex] - groupSize == 1) continue;
          int remainingDistinct = distinctCount - (colorCounts[colorIndex] == groupSize ? 1 : 0);
          if (nextCost + remainingDistinct >= best) continue;
          uint32_t reducedColumns[8];
          int nextWidth = applyRemoval(currentWords, width, component, reducedColumns);
          if (nextWidth == 0) {
            if (nextCost < best) best = nextCost;
            continue;
          }
          BeamEntry entry;
          canonicalizeBoard(reducedColumns, nextWidth, entry.board, remainingDistinct);
          entry.boardHash = hashBoard(entry.board);
          uint32_t probe = uint32_t(entry.boardHash) & seenMask;
          bool duplicate = false;
          while (seenMarks[probe] == seenStamp) {
            const BeamEntry &storedEntry = nextEntries[seenIndices[probe]];
            if (std::memcmp(storedEntry.board.columnWords, entry.board.columnWords, sizeof(entry.board.columnWords)) == 0) {
              duplicate = true;
              break;
            }
            probe = (probe + 1u) & seenMask;
          }
          if (duplicate) continue;
          seenMarks[probe] = seenStamp;
          seenIndices[probe] = uint32_t(nextEntries.size());
          entry.distinctCount = remainingDistinct;
          entry.remainingCells = totalCells - groupSize;
          if (scoringMode == 0) {
            entry.score = remainingDistinct * 64 + entry.remainingCells;
          } else if (scoringMode == 1) {
            uint32_t nextColors[8];
            for (int nextColumn = 0; nextColumn < nextWidth; ++nextColumn) {
              nextColors[nextColumn] = columnColorBits(reducedColumns[nextColumn]);
            }
            int guided = colorSetLowerBound(nextColors, nextWidth, remainingDistinct, 0);
            if (guided < 0) guided = remainingDistinct;
            entry.score = (nextCost + guided) * 128 + remainingDistinct * 16 + entry.remainingCells;
          } else if (scoringMode == 2) {
            entry.score = entry.remainingCells * 16 + remainingDistinct * 64;
          } else {
            int jitter = int(((entry.boardHash ^ (uint64_t(restart + 1) * 0x9E3779B97F4A7C15ull)) >> 58) & 63ull);
            entry.score = remainingDistinct * 96 + entry.remainingCells * 4 + jitter;
          }
          nextEntries.push_back(entry);
        }
      }
    }
    if (nextEntries.size() > size_t(limit)) {
      std::nth_element(nextEntries.begin(), nextEntries.begin() + limit, nextEntries.end(),
                       [](const BeamEntry &left, const BeamEntry &right) {
                         if (left.score != right.score) return left.score < right.score;
                         return std::memcmp(left.board.columnWords, right.board.columnWords,
                                            sizeof(left.board.columnWords)) < 0;
                       });
      nextEntries.resize(limit);
    }
    currentEntries.swap(nextEntries);
  }
  return best;
}

static int beamUpperBound(const BoardState &startBoard, int startDistinct, int startRemaining, int lowerBound) {
  int best = beamPass(startBoard, startDistinct, startRemaining, lowerBound, 0, 0, beamLimitMain);
  if (best <= lowerBound + 2) return best;
  int guidedBest = beamPass(startBoard, startDistinct, startRemaining, lowerBound, 1, 0, beamLimitMain);
  if (guidedBest < best) best = guidedBest;
  if (best <= lowerBound + 2) return best;
  if (best <= lowerBound || best < bucketDimension) return best;
  for (int restart = 0; restart < restartedPassCount; ++restart) {
    int randomBest = beamPass(startBoard, startDistinct, startRemaining, lowerBound, 3, restart, beamLimitRandom);
    if (randomBest < best) best = randomBest;
    if (best < bucketDimension && restart >= 3) break;
  }
  return best;
}

static int solveBoard(const BoardState &initialBoard, int initialWidth) {
  if (generationStamp > generationLimit || hashCapacity > (size_t(1) << peakTableLog)) {
    if (hashCapacity > (size_t(1) << peakTableLog)) resetHashTable(size_t(1) << peakTableLog);
    std::memset(hashSlots, 0, hashCapacity * sizeof(HashSlot));
    generationStamp = 0;
  }
  generationStamp += 1;
  usedSlotCount = 0;
  bestCompletedCost = bucketDimension;
  clearFrontier();
  if (initialWidth == 0) return 0;
  uint64_t initialBitboards[8];
  int initialCounts[8];
  uint32_t initialColorsInColumn[8];
  colorLimit = maximumColors;
  int initialDistinct = unpackBoard(initialBoard.columnWords, initialWidth, initialColorsInColumn,
                                    initialBitboards, initialCounts);
  colorLimit = initialDistinct;
  int initialCells = 0;
  for (int colorIndex = 1; colorIndex <= colorLimit; ++colorIndex) {
    if (initialCounts[colorIndex] == 1) return -1;
    initialCells += initialCounts[colorIndex];
  }
  int initialHeuristic = heuristicCanonical(initialBoard.columnWords, initialWidth, 0, 0);
  if (initialHeuristic < 0) return -1;
  int beamBound = beamUpperBound(initialBoard, initialDistinct, initialCells, initialHeuristic);
  if (beamBound < bestCompletedCost) bestCompletedCost = beamBound;
  if (bestCompletedCost == 0) return 0;
  if (initialHeuristic >= bestCompletedCost) return bestCompletedCost;
  int initialSlot = findOrInsertState(initialBoard, 0, uint8_t(initialHeuristic));
  FrontierNode initialNode;
  initialNode.packed[0] = packBoardWord0(initialBoard.columnWords);
  initialNode.packed[1] = packBoardWord1(initialBoard.columnWords);
  initialNode.packed[2] = packBoardWord2(initialBoard.columnWords);
  initialNode.slotIndex = uint32_t(initialSlot);
  initialNode.pad = 0;
  pushFrontier(initialHeuristic, 0, initialNode);
  lowestBucketCost = initialHeuristic;

  while (true) {
    FrontierNode chosenNode;
    int chosenCost = 0;
    bool haveChosen = false;
    while (lowestBucketCost < bucketDimension) {
      if (lowestBucketCost >= bestCompletedCost) return bestCompletedCost;
      while (true) {
        uint64_t maskLow = liveLow[lowestBucketCost];
        uint64_t maskHigh = liveHigh[lowestBucketCost];
        if (maskLow == 0 && maskHigh == 0) break;
        int moveCount;
        if (maskHigh != 0) {
          moveCount = 63 - __builtin_clzll(maskHigh) + 64;
        } else {
          moveCount = 63 - __builtin_clzll(maskLow);
        }
        std::vector<FrontierNode> &bucket = frontierBuckets[lowestBucketCost][moveCount];
        chosenNode = bucket.back();
        bucket.pop_back();
        if (bucket.empty()) {
          if (moveCount < 64) {
            liveLow[lowestBucketCost] &= ~(1ull << moveCount);
          } else {
            liveHigh[lowestBucketCost] &= ~(1ull << (moveCount - 64));
          }
        } else {
          __builtin_prefetch(&hashSlots[bucket.back().slotIndex], 1, 1);
        }
        HashSlot &candidate = hashSlots[chosenNode.slotIndex];
        if (candidate.bestCost != uint8_t(moveCount)) continue;
        if (slotClosed(candidate) != 0) continue;
        chosenCost = moveCount;
        haveChosen = true;
        break;
      }
      if (haveChosen) break;
      lowestBucketCost += 1;
    }
    if (!haveChosen) break;
    HashSlot &chosenEntry = hashSlots[chosenNode.slotIndex];
    chosenEntry.info = uint8_t((slotHeuristic(chosenEntry) << 1) | 1);
    uint32_t currentWords[8];
    unpackPackedWords(chosenNode.packed, currentWords);
    int width = boardWidth(currentWords);
    uint64_t colorBitboards[8];
    int colorCounts[8];
    uint32_t colorsInColumn[8];
    int distinctCount = unpackBoard(currentWords, width, colorsInColumn, colorBitboards, colorCounts);
    int nextCost = chosenCost + 1;
    PendingChild pending[pendingCapacity];
    int pendingCount = 0;
    for (int colorIndex = 1; colorIndex <= colorLimit; ++colorIndex) {
      uint64_t cells = colorBitboards[colorIndex];
      if (cells == 0) continue;
      uint64_t neighbours = ((cells << 1) & 0xFEFEFEFEFEFEFEFEull) | ((cells >> 1) & 0x7F7F7F7F7F7F7F7Full)
                          | (cells << 8) | (cells >> 8);
      uint64_t remaining = cells & neighbours;
      while (remaining != 0) {
        uint64_t component = floodComponent(remaining);
        remaining &= ~component;
        int groupSize = __builtin_popcountll(component);
        if (groupSize < 2) continue;
        if (colorCounts[colorIndex] - groupSize == 1) continue;
        int nextDistinct = distinctCount - (colorCounts[colorIndex] == groupSize ? 1 : 0);
        if (nextCost + nextDistinct >= bestCompletedCost) continue;
        uint32_t reducedColumns[8];
        int nextWidth = applyRemoval(currentWords, width, component, reducedColumns);
        if (nextWidth == 0) {
          if (nextCost < bestCompletedCost) bestCompletedCost = nextCost;
          continue;
        }
        BoardState nextBoard;
        canonicalizeBoard(reducedColumns, nextWidth, nextBoard, nextDistinct);
        PendingChild &child = pending[pendingCount];
        child.packed[0] = packBoardWord0(nextBoard.columnWords);
        child.packed[1] = packBoardWord1(nextBoard.columnWords);
        child.packed[2] = packBoardWord2(nextBoard.columnWords);
        child.width = uint32_t(nextWidth);
        hashPacked96(child.packed[0], child.packed[1], child.packed[2], child.sigLow, child.sigHigh);
        pendingCount += 1;
        __builtin_prefetch(&hashSlots[child.sigLow & slotMask], 1, 1);
      }
    }
    if (pendingCount != 0
        && (uint64_t(usedSlotCount) + uint64_t(pendingCount) + 1) * 10 >= uint64_t(hashCapacity) * 8) {
      growHashTable();
    }
    for (int childIndex = 0; childIndex < pendingCount; ++childIndex) {
      const PendingChild &child = pending[childIndex];
      uint64_t slotIndex = child.sigLow & slotMask;
      int existingHeuristic = -2;
      bool shouldExpand = false;
      while (true) {
        HashSlot &slot = hashSlots[slotIndex];
        if (slot.generation != generationStamp) break;
        if (slot.sigLow == child.sigLow && slot.sigHigh == child.sigHigh) {
          existingHeuristic = slotHeuristic(slot);
          if (slot.bestCost > uint8_t(nextCost) && existingHeuristic < 127) {
            slot.bestCost = uint8_t(nextCost);
            slot.info = uint8_t(existingHeuristic << 1);
            shouldExpand = true;
          }
          break;
        }
        slotIndex = (slotIndex + 1) & slotMask;
      }
      if (existingHeuristic != -2) {
        if (shouldExpand) {
          int estimatedCost = nextCost + existingHeuristic;
          if (estimatedCost < bestCompletedCost && estimatedCost < bucketDimension) {
            FrontierNode node;
            node.packed[0] = child.packed[0];
            node.packed[1] = child.packed[1];
            node.packed[2] = child.packed[2];
            node.slotIndex = uint32_t(slotIndex);
            node.pad = 0;
            pushFrontier(estimatedCost, nextCost, node);
            if (estimatedCost < lowestBucketCost) lowestBucketCost = estimatedCost;
          }
        }
        continue;
      }
      uint32_t nextWords[8];
      unpackPackedWords(child.packed, nextWords);
      int heuristicValue = heuristicCanonical(nextWords, int(child.width), nextCost, bestCompletedCost);
      HashSlot &newSlot = hashSlots[slotIndex];
      newSlot.generation = generationStamp;
      newSlot.sigLow = child.sigLow;
      newSlot.sigHigh = child.sigHigh;
      newSlot.bestCost = uint8_t(nextCost);
      newSlot.info = uint8_t((heuristicValue < 0 ? 127 : heuristicValue) << 1);
      usedSlotCount += 1;
      if (heuristicValue < 0) continue;
      int estimatedCost = nextCost + heuristicValue;
      if (estimatedCost >= bestCompletedCost || estimatedCost >= bucketDimension) continue;
      FrontierNode node;
      node.packed[0] = child.packed[0];
      node.packed[1] = child.packed[1];
      node.packed[2] = child.packed[2];
      node.slotIndex = uint32_t(slotIndex);
      node.pad = 0;
      pushFrontier(estimatedCost, nextCost, node);
      if (estimatedCost < lowestBucketCost) lowestBucketCost = estimatedCost;
    }
  }
  return bestCompletedCost < bucketDimension ? bestCompletedCost : -1;
}

static std::vector<char> inputBuffer;
static size_t inputLength = 0;
static size_t scanPosition = 0;
static char outputBuffer[1 << 16];
static int outputLength = 0;

static void readWholeInput() {
  char chunk[1 << 16];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputBuffer.insert(inputBuffer.end(), chunk, chunk + got);
  }
  inputLength = inputBuffer.size();
  inputBuffer.push_back(0);
}

static inline int readInteger() {
  while (scanPosition < inputLength && (inputBuffer[scanPosition] < '0' || inputBuffer[scanPosition] > '9')) scanPosition += 1;
  int value = 0;
  while (scanPosition < inputLength && inputBuffer[scanPosition] >= '0' && inputBuffer[scanPosition] <= '9') {
    value = value * 10 + (inputBuffer[scanPosition] - '0');
    scanPosition += 1;
  }
  return value;
}

static inline void readWord(char *destination, int maximumLength) {
  while (scanPosition < inputLength && inputBuffer[scanPosition] <= ' ') scanPosition += 1;
  int length = 0;
  while (scanPosition < inputLength && inputBuffer[scanPosition] > ' ') {
    if (length < maximumLength) destination[length++] = inputBuffer[scanPosition];
    scanPosition += 1;
  }
  destination[length] = 0;
}

static void appendNumber(int value) {
  char digits[16];
  int digitCount = 0;
  if (value < 0) {
    outputBuffer[outputLength++] = '-';
    value = -value;
  }
  do {
    digits[digitCount++] = char('0' + value % 10);
    value /= 10;
  } while (value != 0);
  while (digitCount > 0) outputBuffer[outputLength++] = digits[--digitCount];
  outputBuffer[outputLength++] = '\n';
  if (outputLength > int(sizeof(outputBuffer)) - 16) {
    std::fwrite(outputBuffer, 1, size_t(outputLength), stdout);
    outputLength = 0;
  }
}

int main() {
  buildLookupTables();
  resetHashTable(size_t(1) << initialTableLog);
  seenMarks = static_cast<uint32_t *>(mapZeroed(seenCapacity * sizeof(uint32_t)));
  seenIndices = static_cast<uint32_t *>(mapZeroed(seenCapacity * sizeof(uint32_t)));
  readWholeInput();
  std::vector<std::pair<BoardState, int> > solvedCache;
  int caseCount = readInteger();
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    int rowCount = readInteger();
    int columnCount = readInteger();
    uint8_t colorMap[256];
    std::memset(colorMap, 0, sizeof(colorMap));
    uint8_t nextColor = 1;
    uint32_t columnAccumulators[8] = {0, 0, 0, 0, 0, 0, 0, 0};
    char rowText[64];
    for (int rowIndex = 0; rowIndex < rowCount; ++rowIndex) {
      readWord(rowText, 63);
      int laneIndex = rowCount - 1 - rowIndex;
      for (int columnIndex = 0; columnIndex < columnCount; ++columnIndex) {
        char symbol = rowText[columnIndex];
        if (symbol == 0 || symbol == '.') continue;
        uint8_t symbolIndex = uint8_t(symbol);
        if (colorMap[symbolIndex] == 0) {
          colorMap[symbolIndex] = nextColor;
          nextColor += 1;
        }
        columnAccumulators[columnIndex] |= uint32_t(colorMap[symbolIndex]) << (3 * laneIndex);
      }
    }
    BoardState initialBoard;
    int width = 0;
    for (int columnIndex = 0; columnIndex < columnCount; ++columnIndex) {
      if (columnAccumulators[columnIndex] != 0) initialBoard.columnWords[width++] = columnAccumulators[columnIndex];
    }
    for (int columnIndex = width; columnIndex < 8; ++columnIndex) initialBoard.columnWords[columnIndex] = 0;
    BoardState canonicalInitial;
    colorLimit = maximumColors;
    canonicalizeBoard(initialBoard.columnWords, width, canonicalInitial, int(nextColor) - 1);
    initialBoard = canonicalInitial;
    int answer = -1;
    bool found = false;
    for (size_t cacheIndex = 0; cacheIndex < solvedCache.size(); ++cacheIndex) {
      if (std::memcmp(solvedCache[cacheIndex].first.columnWords, initialBoard.columnWords, sizeof(initialBoard.columnWords)) == 0) {
        answer = solvedCache[cacheIndex].second;
        found = true;
        break;
      }
    }
    if (!found) {
      answer = solveBoard(initialBoard, width);
      solvedCache.push_back(std::make_pair(initialBoard, answer));
    }
    appendNumber(answer);
  }
  if (outputLength > 0) std::fwrite(outputBuffer, 1, size_t(outputLength), stdout);
  return 0;
}
