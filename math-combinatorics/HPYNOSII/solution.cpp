#include <cstddef>
#include <cstdio>

namespace {

int steps[1000];
char inputBuffer[1 << 25];
char outputBuffer[1 << 23];
std::size_t outputLength = 0;

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

void writeInt(int value) {
  if (outputLength + 16 > sizeof(outputBuffer)) {
    flushOutput();
  }
  if (value < 0) {
    outputBuffer[outputLength++] = '-';
    value = -value;
  }
  char digits[12];
  int length = 0;
  do {
    digits[length++] = static_cast<char>('0' + value % 10);
    value /= 10;
  } while (value != 0);
  while (length > 0) {
    outputBuffer[outputLength++] = digits[--length];
  }
  outputBuffer[outputLength++] = '\n';
}

int readInt(std::size_t limit, std::size_t &position, int &value) {
  while (position < limit &&
         (inputBuffer[position] < '0' || inputBuffer[position] > '9')) {
    ++position;
  }
  if (position >= limit) {
    return 0;
  }
  int result = 0;
  while (position < limit && inputBuffer[position] >= '0' &&
         inputBuffer[position] <= '9') {
    result = result * 10 + (inputBuffer[position] - '0');
    ++position;
  }
  value = result;
  return 1;
}

}

int main() {
  for (int index = 0; index < 1000; ++index) {
    steps[index] = -2;
  }
  steps[1] = 0;
  for (int start = 0; start < 1000; ++start) {
    if (steps[start] != -2) {
      continue;
    }
    int path[1000];
    int length = 0;
    int current = start;
    while (steps[current] == -2) {
      int repeated = 0;
      for (int index = 0; index < length; ++index) {
        if (path[index] == current) {
          repeated = 1;
          break;
        }
      }
      if (repeated) {
        break;
      }
      path[length++] = current;
      int next = 0;
      for (int rest = current; rest > 0; rest /= 10) {
        const int digit = rest % 10;
        next += digit * digit;
      }
      current = next;
    }
    if (steps[current] == -2 || steps[current] < 0) {
      for (int index = 0; index < length; ++index) {
        steps[path[index]] = -1;
      }
    } else {
      int base = steps[current];
      for (int index = length - 1; index >= 0; --index) {
        steps[path[index]] = ++base;
      }
    }
  }

  std::size_t inputLength = 0;
  while (inputLength < sizeof(inputBuffer)) {
    const std::size_t got = std::fread(inputBuffer + inputLength, 1,
                                      sizeof(inputBuffer) - inputLength, stdin);
    if (got == 0) {
      break;
    }
    inputLength += got;
  }
  std::size_t position = 0;
  int caseCount = 0;
  if (!readInt(inputLength, position, caseCount)) {
    return 0;
  }
  for (int index = 0; index < caseCount; ++index) {
    int value = 0;
    if (!readInt(inputLength, position, value)) {
      break;
    }
    int sum = 0;
    for (int rest = value; rest > 0; rest /= 10) {
      const int digit = rest % 10;
      sum += digit * digit;
    }
    writeInt(steps[sum] >= 0 ? steps[sum] + 1 : -1);
  }
  flushOutput();
  return 0;
}
