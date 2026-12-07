#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <cstdlib>

namespace {

constexpr int kMaxHeight = 62;
constexpr int kBuildDegree = 62;
constexpr int kDegreeSpan = kBuildDegree + 2;
constexpr int64_t kModulus = 1000000000;
constexpr int kShapeCount = (kMaxHeight + 1) * kDegreeSpan * 2;
constexpr size_t kFlushBytes = 1 << 17;
constexpr size_t kReadBlock = 1 << 16;

int64_t levelCount[kShapeCount];
int64_t weightSum[kShapeCount];
int64_t levelBase[kMaxHeight + 4];
int64_t powerTotal[kMaxHeight + 2];

int shapeSlot(int height, int degree, int onLastLevel) {
  return (height * kDegreeSpan + degree) * 2 + onLastLevel;
}

void buildShapeTables() {
  for (int height = 0; height <= kMaxHeight; ++height) {
    for (int degree = 0; degree < kDegreeSpan; ++degree) {
      for (int onLastLevel = 0; onLastLevel <= 1; ++onLastLevel) {
        int slot = shapeSlot(height, degree, onLastLevel);
        levelCount[slot] = 1;
        weightSum[slot] = 0;
      }
    }
  }
  for (int height = 1; height <= kMaxHeight; ++height) {
    int highestDegree = kMaxHeight - height + 1;
    for (int degree = 0; degree <= highestDegree; ++degree) {
      for (int onLastLevel = 0; onLastLevel <= 1; ++onLastLevel) {
        int64_t leafTotal = 0;
        for (int child = 1; child <= degree; ++child) {
          int childOnLast = (child == degree && onLastLevel == 1) ? 1 : 0;
          int childDegree = childOnLast == 1 ? child + 1 : child;
          leafTotal += levelCount[shapeSlot(height - 1, childDegree, childOnLast)];
        }
        levelCount[shapeSlot(height, degree, onLastLevel)] = leafTotal;
      }
    }
    for (int degree = 0; degree <= highestDegree; ++degree) {
      for (int onLastLevel = 0; onLastLevel <= 1; ++onLastLevel) {
        int64_t weight = 0;
        int64_t offset = 0;
        for (int child = 1; child <= degree; ++child) {
          int childOnLast = (child == degree && onLastLevel == 1) ? 1 : 0;
          int childDegree = childOnLast == 1 ? child + 1 : child;
          int siblingSlot = shapeSlot(height - 1, childDegree, childOnLast);
          int64_t childLeaves = levelCount[shapeSlot(height, childDegree, childOnLast)];
          weight = (weight + weightSum[siblingSlot] +
                    (offset % kModulus) * (childLeaves % kModulus)) % kModulus;
          offset += levelCount[siblingSlot];
        }
        weightSum[shapeSlot(height, degree, onLastLevel)] = weight;
      }
    }
  }
}

void buildPowerTotals() {
  levelBase[0] = 1;
  levelBase[1] = 0;
  int64_t doubling = 1;
  for (int level = 2; level < kMaxHeight + 4; ++level) {
    levelBase[level] = doubling;
    doubling = (doubling * 2) % kModulus;
  }
  powerTotal[0] = 1;
  int64_t halfCount = 1;
  for (int exponent = 1; exponent <= kMaxHeight + 1; ++exponent) {
    int64_t levelSum =
        (halfCount % kModulus) * ((levelBase[exponent] + 1) % kModulus) % kModulus;
    if (exponent >= 2) {
      levelSum = (levelSum + weightSum[shapeSlot(exponent - 2, 2, 1)]) % kModulus;
    }
    powerTotal[exponent] = (powerTotal[exponent - 1] + levelSum) % kModulus;
    halfCount *= 2;
  }
}

int64_t parentPositionPrefix(int height, int degree, int onLastLevel, int64_t leaves) {
  int64_t parentLevelStart = 0;
  int64_t total = 0;
  for (;;) {
    int64_t leafCount = levelCount[shapeSlot(height, degree, onLastLevel)];
    if (leaves == leafCount) {
      int64_t whole = (parentLevelStart % kModulus) * (leafCount % kModulus) % kModulus;
      if (height > 0) {
        whole = (whole + weightSum[shapeSlot(height - 1, degree, onLastLevel)]) % kModulus;
      }
      return (total + whole) % kModulus;
    }
    if (height <= 1 || degree == 0) {
      return (total + (leaves % kModulus) * (parentLevelStart % kModulus)) % kModulus;
    }
    int64_t consumedLeaves = 0;
    int64_t runningStart = parentLevelStart;
    int cutDegree = 0;
    int cutOnLast = 0;
    int child = 1;
    for (;; ++child) {
      cutOnLast = (child == degree && onLastLevel == 1) ? 1 : 0;
      cutDegree = cutOnLast == 1 ? child + 1 : child;
      int64_t childLeaves = levelCount[shapeSlot(height - 1, cutDegree, cutOnLast)];
      if (consumedLeaves + childLeaves >= leaves) {
        break;
      }
      int siblingSlot = shapeSlot(height - 2, cutDegree, cutOnLast);
      total = (total + (runningStart % kModulus) * (childLeaves % kModulus) +
               weightSum[siblingSlot]) %
              kModulus;
      runningStart += levelCount[siblingSlot];
      consumedLeaves += childLeaves;
    }
    parentLevelStart = runningStart;
    leaves -= consumedLeaves;
    --height;
    degree = cutDegree;
    onLastLevel = cutOnLast;
  }
}

int64_t prefixValueSum(int64_t target) {
  if (target <= 1) {
    return 1;
  }
  int generation = 0;
  int64_t bound = target - 1;
  while (bound > 0) {
    bound >>= 1;
    ++generation;
  }
  int64_t halfCount = static_cast<int64_t>(1) << (generation - 1);
  int64_t leaves = target - halfCount;
  int64_t levelSum =
      (leaves % kModulus) * ((levelBase[generation] + 1) % kModulus) % kModulus;
  return (powerTotal[generation - 1] + levelSum +
          parentPositionPrefix(generation - 1, 2, 1, leaves)) %
         kModulus;
}

char* inputData;
size_t inputLength;
size_t scanPos;

void readAllInput() {
  size_t capacity = 1 << 12;
  char* data = static_cast<char*>(std::malloc(capacity));
  size_t length = 0;
  for (;;) {
    if (length + kReadBlock > capacity) {
      capacity *= 4;
      data = static_cast<char*>(std::realloc(data, capacity));
    }
    size_t got = std::fread(data + length, 1, capacity - length, stdin);
    if (got == 0) {
      break;
    }
    length += got;
  }
  inputData = data;
  inputLength = length;
}

int64_t nextInteger() {
  while (scanPos < inputLength && (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
    ++scanPos;
  }
  int64_t value = 0;
  while (scanPos < inputLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    ++scanPos;
  }
  return value;
}

char outputBuffer[kFlushBytes];
size_t outputFill;

void flushOutput() {
  if (outputFill > 0) {
    std::fwrite(outputBuffer, 1, outputFill, stdout);
    outputFill = 0;
  }
}

void putNumber(int64_t value) {
  if (outputFill + 12 > kFlushBytes) {
    flushOutput();
  }
  char digits[12];
  int digitCount = 0;
  if (value == 0) {
    digits[digitCount++] = '0';
  }
  while (value > 0) {
    digits[digitCount++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
  while (digitCount > 0) {
    outputBuffer[outputFill++] = digits[--digitCount];
  }
  outputBuffer[outputFill++] = '\n';
}

}

int main() {
  readAllInput();
  buildShapeTables();
  buildPowerTotals();
  size_t caseCount = static_cast<size_t>(nextInteger());
  for (size_t index = 0; index < caseCount; ++index) {
    putNumber(prefixValueSum(nextInteger()));
  }
  flushOutput();
  return 0;
}
