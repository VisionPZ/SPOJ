#include <cstdint>
#include <cstdio>
#include <cstdlib>

#pragma GCC optimize("O3", "unroll-loops")

namespace {

const int maximumBloomCount = 5000;
const int inputBlockBytes = 1 << 16;
const long long infiniteCost = 4000000000000000000LL;

int bloomCount = 0;
int separatorCount = 0;
int32_t bloomValues[maximumBloomCount + 2];
long long rowStart[maximumBloomCount + 2];
long long *intervalCost = nullptr;
long long previousBuffer[maximumBloomCount + 2];
long long currentBuffer[maximumBloomCount + 2];
long long *previousCost = previousBuffer;
long long *currentCost = currentBuffer;

char inputBlock[inputBlockBytes];
int inputLength = 0;
int inputPosition = 0;

int readByte() {
  if (inputPosition >= inputLength) {
    inputLength = static_cast<int>(fread(inputBlock, 1, inputBlockBytes, stdin));
    inputPosition = 0;
    if (inputLength <= 0) {
      return -1;
    }
  }
  return static_cast<unsigned char>(inputBlock[inputPosition++]);
}

int readInteger() {
  int byte = readByte();
  while (byte != -1 && (byte < '0' || byte > '9') && byte != '-') {
    byte = readByte();
  }
  bool negative = byte == '-';
  if (negative) {
    byte = readByte();
  }
  int value = 0;
  while (byte >= '0' && byte <= '9') {
    value = value * 10 + (byte - 48);
    byte = readByte();
  }
  return negative ? -value : value;
}

void buildIntervalCosts() {
  rowStart[0] = 0;
  for (int rightIndex = 1; rightIndex <= bloomCount; ++rightIndex) {
    rowStart[rightIndex] = rowStart[rightIndex - 1] + rightIndex + 1;
  }
  long long cellCount = rowStart[bloomCount] + bloomCount + 2;
  intervalCost = static_cast<long long *>(
      calloc(static_cast<size_t>(cellCount), sizeof(long long)));
  for (int rightIndex = 2; rightIndex <= bloomCount; ++rightIndex) {
    long long *row = intervalCost + rowStart[rightIndex];
    const long long *previousRow = intervalCost + rowStart[rightIndex - 1];
    int32_t lastValue = bloomValues[rightIndex - 1];
    for (int leftIndex = rightIndex - 2; leftIndex >= 0; --leftIndex) {
      row[leftIndex] = previousRow[leftIndex] + row[leftIndex + 1]
          - previousRow[leftIndex + 1]
          + static_cast<long long>(bloomValues[leftIndex] ^ lastValue);
    }
  }
}

void computeLayer(int rightLow, int rightHigh, int optLow, int optHigh) {
  if (rightLow > rightHigh) {
    return;
  }
  int middleRight = (rightLow + rightHigh) >> 1;
  int upperSplit = optHigh < middleRight - 1 ? optHigh : middleRight - 1;
  const long long *row = intervalCost + rowStart[middleRight];
  long long bestCost = infiniteCost;
  int bestSplit = optLow;
  for (int splitIndex = optLow; splitIndex <= upperSplit; ++splitIndex) {
    long long candidateCost = previousCost[splitIndex] + row[splitIndex];
    if (candidateCost < bestCost) {
      bestCost = candidateCost;
      bestSplit = splitIndex;
    }
  }
  currentCost[middleRight] = bestCost;
  computeLayer(rightLow, middleRight - 1, optLow, bestSplit);
  computeLayer(middleRight + 1, rightHigh, bestSplit, optHigh);
}

}

int main() {
  bloomCount = readInteger();
  separatorCount = readInteger();
  if (bloomCount <= 1) {
    fputs("0\n", stdout);
    return 0;
  }
  for (int valueIndex = 0; valueIndex < bloomCount; ++valueIndex) {
    bloomValues[valueIndex] = readInteger();
  }
  int changeCount = 0;
  for (int valueIndex = 1; valueIndex < bloomCount; ++valueIndex) {
    if (bloomValues[valueIndex] != bloomValues[valueIndex - 1]) {
      ++changeCount;
    }
  }
  if (separatorCount >= changeCount || separatorCount >= bloomCount - 1) {
    fputs("0\n", stdout);
    return 0;
  }
  buildIntervalCosts();
  for (int rightIndex = 1; rightIndex <= bloomCount; ++rightIndex) {
    previousBuffer[rightIndex] = intervalCost[rowStart[rightIndex]];
  }
  int totalGroups = separatorCount + 1;
  for (int groupCount = 2; groupCount <= totalGroups; ++groupCount) {
    computeLayer(groupCount, bloomCount, groupCount - 1, bloomCount - 1);
    long long *spareCost = previousCost;
    previousCost = currentCost;
    currentCost = spareCost;
    if (previousCost[bloomCount] == 0) {
      break;
    }
  }
  printf("%lld\n", previousCost[bloomCount]);
  return 0;
}
