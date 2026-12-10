#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdlib>
#include <cstring>

namespace {

constexpr int boardCellCount = 9;
constexpr int stateCount = 1 << boardCellCount;
constexpr int winningLines[8] = {7, 56, 448, 73, 146, 292, 273, 84};
constexpr std::size_t outputBlockBytes = 1u << 17;
constexpr std::size_t initialReadBytes = 1u << 20;

constexpr bool hasWinningLine(int boardMask) {
  for (int lineIndex = 0; lineIndex < 8; ++lineIndex) {
    int lineMask = winningLines[lineIndex];
    if ((boardMask & lineMask) == lineMask) return true;
  }
  return false;
}

struct GrundyTable {
  int values[stateCount];
  constexpr GrundyTable() : values{} {
    for (int boardMask = stateCount - 1; boardMask >= 0; --boardMask) {
      if (hasWinningLine(boardMask)) {
        values[boardMask] = 0;
        continue;
      }
      unsigned seenValues = 0;
      for (int cellIndex = 0; cellIndex < boardCellCount; ++cellIndex) {
        int cellBit = 1 << cellIndex;
        if (boardMask & cellBit) continue;
        seenValues |= 1u << static_cast<unsigned>(values[boardMask | cellBit]);
      }
      int mexValue = 0;
      while (seenValues & (1u << static_cast<unsigned>(mexValue))) ++mexValue;
      values[boardMask] = mexValue;
    }
  }
};

constexpr GrundyTable grundyTable{};

std::size_t readAllInput(char **inputData) {
  std::size_t capacity = initialReadBytes;
  char *buffer = static_cast<char *>(std::malloc(capacity));
  std::size_t length = 0;
  while (true) {
    if (length == capacity) {
      capacity *= 2;
      buffer = static_cast<char *>(std::realloc(buffer, capacity));
    }
    std::size_t bytesRead = std::fread(buffer + length, 1, capacity - length, stdin);
    length += bytesRead;
    if (bytesRead == 0) break;
  }
  *inputData = buffer;
  return length;
}

}

int main() {
  char *inputData = nullptr;
  std::size_t inputLength = readAllInput(&inputData);
  const char *scanPos = inputData;
  const char *inputEnd = inputData + inputLength;

  auto nextInteger = [&]() -> int {
    int value = 0;
    while (scanPos < inputEnd && (*scanPos < '0' || *scanPos > '9')) ++scanPos;
    while (scanPos < inputEnd && *scanPos >= '0' && *scanPos <= '9') {
      value = value * 10 + (*scanPos - '0');
      ++scanPos;
    }
    return value;
  };

  auto nextBoardMask = [&]() -> int {
    while (scanPos < inputEnd && *scanPos != '0' && *scanPos != '1') ++scanPos;
    int maskValue = 0;
    if (inputEnd - scanPos >= boardCellCount) {
      for (int cellIndex = 0; cellIndex < boardCellCount; ++cellIndex) {
        maskValue = (maskValue << 1) | (*scanPos - '0');
        ++scanPos;
      }
    } else {
      while (scanPos < inputEnd && (*scanPos == '0' || *scanPos == '1')) {
        maskValue = (maskValue << 1) | (*scanPos - '0');
        ++scanPos;
      }
    }
    return maskValue;
  };

  char outputBuffer[outputBlockBytes];
  std::size_t outputLength = 0;

  auto flushOutput = [&]() {
    if (outputLength > 0) {
      std::fwrite(outputBuffer, 1, outputLength, stdout);
      outputLength = 0;
    }
  };

  auto appendName = [&](const char *name, std::size_t nameLength) {
    if (outputLength + nameLength + 1 > outputBlockBytes) flushOutput();
    std::memcpy(outputBuffer + outputLength, name, nameLength);
    outputLength += nameLength;
    outputBuffer[outputLength++] = '\n';
  };

  int gameCount = nextInteger();
  for (int gameIndex = 0; gameIndex < gameCount; ++gameIndex) {
    int boardCount = nextInteger();
    int combinedValue = 0;
    for (int boardIndex = 0; boardIndex < boardCount; ++boardIndex) {
      combinedValue ^= grundyTable.values[nextBoardMask()];
    }
    if (combinedValue != 0) {
      appendName("Kang", 4);
    } else {
      appendName("Kung", 4);
    }
  }
  flushOutput();
  std::free(inputData);
  return 0;
}
