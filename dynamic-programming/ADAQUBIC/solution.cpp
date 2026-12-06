#include <cstdint>
#include <cstdio>
#include <string>

static constexpr int cellCount = 27;
static constexpr int lineCount = 49;
static constexpr int tableBits = 21;
static constexpr uint32_t tableSize = 1U << tableBits;
static constexpr uint32_t tableMask = tableSize - 1U;
static constexpr uint32_t fullBoardMask = (1U << cellCount) - 1U;
static constexpr uint64_t stateKeyMask = (1ULL << 54) - 1ULL;
static constexpr uint64_t hashMultiplier = 0x9E3779B97F4A7C15ULL;

static uint32_t winningLines[lineCount];
static int moveOrder[cellCount];
static uint64_t transpositionTable[tableSize];

static inline int cellIndex(int layerIndex, int rowIndex, int colIndex) {
  return layerIndex * 9 + rowIndex * 3 + colIndex;
}

static void buildTables() {
  int linePos = 0;
  for (int firstCoord = 0; firstCoord < 3; ++firstCoord) {
    for (int secondCoord = 0; secondCoord < 3; ++secondCoord) {
      uint32_t maskA = 0U;
      uint32_t maskB = 0U;
      uint32_t maskC = 0U;
      for (int thirdCoord = 0; thirdCoord < 3; ++thirdCoord) {
        maskA |= 1U << cellIndex(firstCoord, secondCoord, thirdCoord);
        maskB |= 1U << cellIndex(firstCoord, thirdCoord, secondCoord);
        maskC |= 1U << cellIndex(thirdCoord, firstCoord, secondCoord);
      }
      winningLines[linePos++] = maskA;
      winningLines[linePos++] = maskB;
      winningLines[linePos++] = maskC;
    }
  }
  for (int fixedCoord = 0; fixedCoord < 3; ++fixedCoord) {
    winningLines[linePos++] =
        (1U << cellIndex(fixedCoord, 0, 0)) | (1U << cellIndex(fixedCoord, 1, 1)) | (1U << cellIndex(fixedCoord, 2, 2));
    winningLines[linePos++] =
        (1U << cellIndex(fixedCoord, 0, 2)) | (1U << cellIndex(fixedCoord, 1, 1)) | (1U << cellIndex(fixedCoord, 2, 0));
    winningLines[linePos++] =
        (1U << cellIndex(0, fixedCoord, 0)) | (1U << cellIndex(1, fixedCoord, 1)) | (1U << cellIndex(2, fixedCoord, 2));
    winningLines[linePos++] =
        (1U << cellIndex(0, fixedCoord, 2)) | (1U << cellIndex(1, fixedCoord, 1)) | (1U << cellIndex(2, fixedCoord, 0));
    winningLines[linePos++] =
        (1U << cellIndex(0, 0, fixedCoord)) | (1U << cellIndex(1, 1, fixedCoord)) | (1U << cellIndex(2, 2, fixedCoord));
    winningLines[linePos++] =
        (1U << cellIndex(0, 2, fixedCoord)) | (1U << cellIndex(1, 1, fixedCoord)) | (1U << cellIndex(2, 0, fixedCoord));
  }
  for (int firstDiag : {0, 2}) {
    for (int secondDiag : {0, 2}) {
      winningLines[linePos++] = (1U << cellIndex(0, firstDiag, secondDiag)) | (1U << cellIndex(1, 1, 1)) |
                                (1U << cellIndex(2, 2 - firstDiag, 2 - secondDiag));
    }
  }
  int lineDegree[cellCount] = {};
  for (int lineIdx = 0; lineIdx < lineCount; ++lineIdx) {
    for (int cellNum = 0; cellNum < cellCount; ++cellNum) {
      if ((winningLines[lineIdx] & (1U << cellNum)) != 0U) {
        lineDegree[cellNum] += 1;
      }
    }
  }
  for (int cellNum = 0; cellNum < cellCount; ++cellNum) {
    moveOrder[cellNum] = cellNum;
  }
  for (int orderIdx = 1; orderIdx < cellCount; ++orderIdx) {
    int heldCell = moveOrder[orderIdx];
    int compareIdx = orderIdx - 1;
    while (compareIdx >= 0 && lineDegree[moveOrder[compareIdx]] < lineDegree[heldCell]) {
      moveOrder[compareIdx + 1] = moveOrder[compareIdx];
      compareIdx -= 1;
    }
    moveOrder[compareIdx + 1] = heldCell;
  }
}

static bool moverCanWin(uint32_t moverMask, uint32_t rivalMask) {
  uint32_t occupiedMask = moverMask | rivalMask;
  if (occupiedMask == fullBoardMask) {
    return false;
  }

  uint32_t blockMask = 0U;
  uint32_t threatMask = 0U;
  for (int lineIdx = 0; lineIdx < lineCount; ++lineIdx) {
    uint32_t lineMask = winningLines[lineIdx];
    if ((lineMask & rivalMask) == 0U) {
      uint32_t missingBits = lineMask & ~moverMask;
      if ((missingBits & (missingBits - 1U)) == 0U) {
        return true;
      }
      if (missingBits != lineMask) {
        threatMask |= missingBits;
      }
    } else if ((lineMask & moverMask) == 0U) {
      uint32_t missingBits = lineMask & ~rivalMask;
      if ((missingBits & (missingBits - 1U)) == 0U) {
        blockMask |= missingBits;
      }
    }
  }

  if (blockMask != 0U) {
    if ((blockMask & (blockMask - 1U)) != 0U) {
      return false;
    }
    return !moverCanWin(rivalMask, moverMask | blockMask);
  }

  uint64_t stateKey = static_cast<uint64_t>(moverMask) | (static_cast<uint64_t>(rivalMask) << cellCount);
  uint32_t slotIndex = static_cast<uint32_t>((stateKey * hashMultiplier) >> (64 - tableBits)) & tableMask;
  uint64_t cachedEntry = transpositionTable[slotIndex];
  if ((cachedEntry & stateKeyMask) == stateKey && (cachedEntry >> 54) != 0ULL) {
    return (cachedEntry >> 54) == 2ULL;
  }

  bool moverWins = false;
  uint32_t emptyMask = fullBoardMask & ~occupiedMask;
  uint32_t forcingCells = threatMask & emptyMask;
  if (forcingCells != 0U) {
    for (int orderIdx = 0; orderIdx < cellCount; ++orderIdx) {
      uint32_t cellBit = 1U << moveOrder[orderIdx];
      if ((forcingCells & cellBit) != 0U) {
        if (!moverCanWin(rivalMask, moverMask | cellBit)) {
          moverWins = true;
          break;
        }
      }
    }
  }
  if (!moverWins) {
    uint32_t quietCells = emptyMask & ~forcingCells;
    for (int orderIdx = 0; orderIdx < cellCount; ++orderIdx) {
      uint32_t cellBit = 1U << moveOrder[orderIdx];
      if ((quietCells & cellBit) != 0U) {
        if (!moverCanWin(rivalMask, moverMask | cellBit)) {
          moverWins = true;
          break;
        }
      }
    }
  }

  transpositionTable[slotIndex] = stateKey | ((moverWins ? 2ULL : 1ULL) << 54);
  return moverWins;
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

static int nextInt(const std::string &data, size_t &pos) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9')) {
    pos += 1;
  }
  int value = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    value = value * 10 + (data[pos] - '0');
    pos += 1;
  }
  return value;
}

static char nextBoardChar(const std::string &data, size_t &pos) {
  while (pos < data.size() && data[pos] != 'x' && data[pos] != 'o' && data[pos] != '.') {
    pos += 1;
  }
  char cellChar = data[pos];
  pos += 1;
  return cellChar;
}

int main() {
  buildTables();
  std::string inputData = readAllInput();
  size_t scanPos = 0;
  int testCount = nextInt(inputData, scanPos);
  std::string outputBuffer;
  outputBuffer.reserve(static_cast<size_t>(testCount) * 6);
  for (int testIndex = 0; testIndex < testCount; ++testIndex) {
    uint32_t crossMask = 0U;
    uint32_t circleMask = 0U;
    int crossCount = 0;
    int circleCount = 0;
    for (int cellNum = 0; cellNum < cellCount; ++cellNum) {
      char boardChar = nextBoardChar(inputData, scanPos);
      if (boardChar == 'x') {
        crossMask |= 1U << cellNum;
        crossCount += 1;
      } else if (boardChar == 'o') {
        circleMask |= 1U << cellNum;
        circleCount += 1;
      }
    }
    bool crossToMove = (crossCount == circleCount);
    bool adaWins = true;
    if ((crossMask | circleMask) != 0U) {
      bool currentWins = crossToMove ? moverCanWin(crossMask, circleMask) : moverCanWin(circleMask, crossMask);
      adaWins = crossToMove ? currentWins : !currentWins;
    }
    outputBuffer.append(adaWins ? "Ada\n" : "Vinit\n");
  }
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  }
  return 0;
}
