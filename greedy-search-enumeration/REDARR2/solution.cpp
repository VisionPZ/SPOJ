#include <cstdio>
#include <cstring>
#include <vector>

namespace {

char inputBuffer[1 << 16];
int inputLength = 0;
int inputPosition = 0;

int readChar() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, sizeof(inputBuffer), stdin));
    inputPosition = 0;
    if (inputLength <= 0) {
      return -1;
    }
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

bool readInt(int& value) {
  int current = readChar();
  while (current != -1 && (current < '0' || current > '9')) {
    current = readChar();
  }
  if (current == -1) {
    return false;
  }
  int result = 0;
  while (current >= '0' && current <= '9') {
    result = result * 10 + (current - '0');
    current = readChar();
  }
  value = result;
  return true;
}

}

int main() {
  const int maxValue = 1000000;
  int caseCount;
  if (!readInt(caseCount)) {
    return 0;
  }
  std::vector<int> counts(maxValue + 1, 0);
  std::vector<int> values;
  std::vector<long long> merged;
  while (caseCount-- > 0) {
    int elementCount;
    if (!readInt(elementCount)) {
      return 0;
    }
    std::memset(counts.data(), 0, counts.size() * sizeof(int));
    for (int index = 0; index < elementCount; index++) {
      int value;
      if (!readInt(value)) {
        return 0;
      }
      if (value < 0 || value > maxValue) {
        return 0;
      }
      counts[value]++;
    }
    values.clear();
    values.reserve(elementCount);
    for (int value = 0; value <= maxValue; value++) {
      int amount = counts[value];
      for (int repeat = 0; repeat < amount; repeat++) {
        values.push_back(value);
      }
    }
    merged.clear();
    merged.reserve(elementCount);
    int firstHead = 0;
    int secondHead = 0;
    long long cost = 0;
    for (int remaining = elementCount; remaining > 1; remaining--) {
      long long picked[2];
      for (int slot = 0; slot < 2; slot++) {
        bool hasFirst = firstHead < elementCount;
        bool hasSecond = secondHead < static_cast<int>(merged.size());
        if (hasFirst && (!hasSecond || values[firstHead] <= merged[secondHead])) {
          picked[slot] = values[firstHead];
          firstHead++;
        } else {
          picked[slot] = merged[secondHead];
          secondHead++;
        }
      }
      long long sum = picked[0] + picked[1];
      cost += sum;
      merged.push_back(sum);
    }
    std::printf("%lld\n", cost);
  }
  return 0;
}
