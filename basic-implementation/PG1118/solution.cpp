#include <cstdio>
#include <string>
#include <vector>

static const std::size_t flushBlockBytes = 1u << 17;

static bool readNextInteger(const std::string &data, std::size_t &position,
                            long long &value) {
  while (position < data.size() &&
         !(data[position] == '-' ||
           (data[position] >= '0' && data[position] <= '9'))) {
    ++position;
  }
  if (position >= data.size()) {
    return false;
  }
  bool negative = false;
  if (data[position] == '-') {
    negative = true;
    ++position;
  }
  value = 0;
  while (position < data.size() && data[position] >= '0' &&
         data[position] <= '9') {
    value = value * 10 + (data[position] - '0');
    ++position;
  }
  if (negative) {
    value = -value;
  }
  return true;
}

static char outputChunk[1u << 17];
static std::size_t chunkLength = 0;

static void flushOutput() {
  if (chunkLength > 0) {
    std::fwrite(outputChunk, 1, chunkLength, stdout);
    chunkLength = 0;
  }
}

static void appendCharacter(char character) {
  if (chunkLength == flushBlockBytes) {
    flushOutput();
  }
  outputChunk[chunkLength] = character;
  ++chunkLength;
}

static void appendNumber(long long value) {
  if (flushBlockBytes - chunkLength < 32) {
    flushOutput();
  }
  if (value == 0) {
    outputChunk[chunkLength] = '0';
    ++chunkLength;
    return;
  }
  bool negative = value < 0;
  if (negative) {
    value = -value;
  }
  char digits[24];
  int count = 0;
  while (value > 0) {
    digits[count] = static_cast<char>('0' + static_cast<int>(value % 10));
    ++count;
    value /= 10;
  }
  if (negative) {
    outputChunk[chunkLength] = '-';
    ++chunkLength;
  }
  while (count > 0) {
    --count;
    outputChunk[chunkLength] = digits[count];
    ++chunkLength;
  }
}

static void appendSquare(long long order) {
  long long magicConstant = order * (order * order + 1) / 2;
  appendNumber(magicConstant);
  appendCharacter('\n');

  long long totalCells = order * order;
  std::vector<long long> cells(static_cast<std::size_t>(totalCells), 0);

  long long currentRow = order / 2;
  long long currentCol = order - 1;
  for (long long placedValue = 1; placedValue <= totalCells; ++placedValue) {
    cells[static_cast<std::size_t>(currentRow * order + currentCol)] =
        placedValue;

    long long nextRow = currentRow - 1;
    if (nextRow < 0) {
      nextRow = order - 1;
    }
    long long nextCol = currentCol + 1;
    if (nextCol == order) {
      nextCol = 0;
    }

    if (cells[static_cast<std::size_t>(nextRow * order + nextCol)] != 0) {
      currentCol = currentCol - 1;
      if (currentCol < 0) {
        currentCol = order - 1;
      }
    } else {
      currentRow = nextRow;
      currentCol = nextCol;
    }
  }

  for (long long rowIndex = 0; rowIndex < order; ++rowIndex) {
    for (long long colIndex = 0; colIndex < order; ++colIndex) {
      if (colIndex > 0) {
        appendCharacter(' ');
      }
      appendNumber(cells[static_cast<std::size_t>(rowIndex * order + colIndex)]);
    }
    appendCharacter('\n');
  }
}

int main() {
  std::string inputData;
  char chunk[1 << 16];
  std::size_t got = 0;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.append(chunk, got);
  }

  std::size_t scanPosition = 0;
  long long order = 0;
  while (readNextInteger(inputData, scanPosition, order)) {
    if (order <= 0) {
      break;
    }
    appendSquare(order);
  }

  flushOutput();
  return 0;
}
