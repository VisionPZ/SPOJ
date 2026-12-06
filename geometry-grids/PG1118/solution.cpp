#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>

static const int firstDigitValue = 48;
static const std::size_t flushBlockBytes = 1u << 17;

static long long nextInteger(const std::string &data, std::size_t &pos) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9')) {
    ++pos;
  }
  long long value = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    value = value * 10 + (data[pos] - firstDigitValue);
    ++pos;
  }
  return value;
}

static std::string outputBuffer;

static void flushOutput() {
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}

static void appendNumber(long long value) {
  char digits[24];
  int count = 0;
  if (value == 0) {
    outputBuffer.push_back('0');
    return;
  }
  if (value < 0) {
    outputBuffer.push_back('-');
    value = -value;
  }
  while (value > 0) {
    digits[count] = static_cast<char>('0' + static_cast<int>(value % 10));
    ++count;
    value /= 10;
  }
  while (count > 0) {
    --count;
    outputBuffer.push_back(digits[count]);
  }
}

int main() {
  std::string inputData;
  char chunk[1 << 16];
  std::size_t got = 0;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.append(chunk, got);
  }

  std::size_t scanPos = 0;
  long long order = nextInteger(inputData, scanPos);
  if (order < 0) {
    order = 0;
  }

  long long magicConstant = order * (order * order + 1) / 2;
  appendNumber(magicConstant);
  outputBuffer.push_back('\n');

  long long totalCells = order * order;
  std::vector<long long> cells(static_cast<std::size_t>(totalCells), 0);

  long long currentRow = order / 2;
  long long currentCol = order - 1;
  for (long long placedValue = 1; placedValue <= totalCells; ++placedValue) {
    cells[static_cast<std::size_t>(currentRow * order + currentCol)] = placedValue;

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
        outputBuffer.push_back(' ');
      }
      appendNumber(cells[static_cast<std::size_t>(rowIndex * order + colIndex)]);
      if (outputBuffer.size() >= flushBlockBytes) {
        flushOutput();
      }
    }
    outputBuffer.push_back('\n');
  }
  flushOutput();
  return 0;
}
