#include <algorithm>
#include <cstdio>

namespace {

constexpr int MaxElements = 100000;
constexpr int MaxValue = 100000;
constexpr int InputBufferSize = (1 << 23) + 1;
constexpr int OutputBufferSize = (1 << 22) + 1;

struct Query {
  int left;
  int right;
  int index;
  unsigned long long order;
};

int values[MaxElements];
int valueFrequency[MaxValue + 1];
int frequencyFrequency[MaxElements + 2];
Query queries[MaxElements];
int answers[MaxElements];
char inputBuffer[InputBufferSize];
char outputBuffer[OutputBufferSize];

int inputLength;
int inputPosition;
int outputLength;

unsigned long long hilbertOrder(int x, int y, int power, int rotation) {
  if (power == 0) return 0;
  int half = 1 << (power - 1);
  int segment;
  if (x < half) {
    segment = y < half ? 0 : 3;
  } else {
    segment = y < half ? 1 : 2;
  }
  segment = (segment + rotation) & 3;
  const int rotationDelta[4] = {3, 0, 0, 1};
  int nextRotation = (rotation + rotationDelta[segment]) & 3;
  unsigned long long subSquare = 1ULL << (2 * power - 2);
  unsigned long long inner =
      hilbertOrder(x & (half - 1), y & (half - 1), power - 1, nextRotation);
  unsigned long long result = static_cast<unsigned long long>(segment) * subSquare;
  if (segment == 1 || segment == 2) {
    result += inner;
  } else {
    result += subSquare - inner - 1;
  }
  return result;
}

void readInput() {
  size_t total = 0;
  size_t got = 0;
  while (total < sizeof(inputBuffer) - 1 &&
         (got = std::fread(inputBuffer + total, 1, sizeof(inputBuffer) - 1 - total, stdin)) >
             0) {
    total += got;
  }
  inputLength = static_cast<int>(total);
}

bool hasInput() {
  int position = inputPosition;
  while (position < inputLength &&
         (inputBuffer[position] < '0' || inputBuffer[position] > '9')) {
    position++;
  }
  return position < inputLength;
}

int nextInt() {
  int position = inputPosition;
  while (position < inputLength &&
         (inputBuffer[position] < '0' || inputBuffer[position] > '9')) {
    position++;
  }
  int value = 0;
  while (position < inputLength && inputBuffer[position] >= '0' &&
         inputBuffer[position] <= '9') {
    value = value * 10 + (inputBuffer[position] - '0');
    position++;
  }
  inputPosition = position;
  return value;
}

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void writeInt(int value) {
  if (outputLength > OutputBufferSize - 16) flushOutput();
  char digits[12];
  int length = 0;
  if (value == 0) {
    digits[length++] = '0';
  } else {
    while (value > 0) {
      digits[length++] = static_cast<char>('0' + value % 10);
      value /= 10;
    }
  }
  while (length > 0) {
    outputBuffer[outputLength++] = digits[--length];
  }
  outputBuffer[outputLength++] = '\n';
}

void solveCase(int elementCount, int queryCount) {
  int maxValue = 0;
  for (int index = 0; index < elementCount; index++) {
    values[index] = nextInt();
    if (values[index] > maxValue) maxValue = values[index];
  }
  for (int index = 0; index < queryCount; index++) {
    int left = nextInt();
    int right = nextInt();
    if (left > right) std::swap(left, right);
    queries[index].left = left;
    queries[index].right = right;
    queries[index].index = index;
    queries[index].order = hilbertOrder(left, right, 17, 0);
  }
  std::sort(queries, queries + queryCount, [](const Query& first, const Query& second) {
    return first.order < second.order;
  });
  std::fill(valueFrequency, valueFrequency + maxValue + 1, 0);
  std::fill(frequencyFrequency, frequencyFrequency + elementCount + 2, 0);
  int currentLeft = 0;
  int currentRight = -1;
  int best = 0;
  for (int index = 0; index < queryCount; index++) {
    int left = queries[index].left;
    int right = queries[index].right;
    while (currentRight < right) {
      currentRight++;
      int value = values[currentRight];
      int count = valueFrequency[value];
      valueFrequency[value] = count + 1;
      if (count > 0) frequencyFrequency[count]--;
      frequencyFrequency[count + 1]++;
      if (count + 1 > best) best = count + 1;
    }
    while (currentLeft > left) {
      currentLeft--;
      int value = values[currentLeft];
      int count = valueFrequency[value];
      valueFrequency[value] = count + 1;
      if (count > 0) frequencyFrequency[count]--;
      frequencyFrequency[count + 1]++;
      if (count + 1 > best) best = count + 1;
    }
    while (currentRight > right) {
      int value = values[currentRight];
      int count = valueFrequency[value];
      valueFrequency[value] = count - 1;
      frequencyFrequency[count]--;
      if (count > 1) frequencyFrequency[count - 1]++;
      if (count == best && frequencyFrequency[count] == 0) best--;
      currentRight--;
    }
    while (currentLeft < left) {
      int value = values[currentLeft];
      int count = valueFrequency[value];
      valueFrequency[value] = count - 1;
      frequencyFrequency[count]--;
      if (count > 1) frequencyFrequency[count - 1]++;
      if (count == best && frequencyFrequency[count] == 0) best--;
      currentLeft++;
    }
    answers[queries[index].index] = best;
  }
  for (int index = 0; index < queryCount; index++) {
    writeInt(answers[index]);
  }
}

}

int main() {
  readInput();
  inputPosition = 0;
  while (hasInput()) {
    int elementCount = nextInt();
    int queryCount = nextInt();
    if (elementCount <= 0 || queryCount <= 0) break;
    solveCase(elementCount, queryCount);
  }
  flushOutput();
  return 0;
}
