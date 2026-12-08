#pragma GCC optimize("O3")
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

namespace {

constexpr int kMaxPlanets = 6000000;
constexpr size_t kOutputBlockBytes = 1u << 18;

char* inputData = nullptr;
size_t inputLength = 0;
size_t inputCapacity = 0;

void readAllInput() {
  inputCapacity = 1u << 20;
  inputData = static_cast<char*>(malloc(inputCapacity));
  for (;;) {
    if (inputLength == inputCapacity) {
      inputCapacity *= 2;
      inputData = static_cast<char*>(realloc(inputData, inputCapacity));
    }
    const size_t got = fread(inputData + inputLength, 1, inputCapacity - inputLength, stdin);
    if (got == 0) break;
    inputLength += got;
  }
}

int32_t* parentNode = nullptr;

inline int findRoot(int planet) {
  int current = planet;
  for (;;) {
    const int parent = parentNode[current];
    if (parent < 0) return current;
    const int grandparent = parentNode[parent];
    if (grandparent < 0) return parent;
    parentNode[current] = grandparent;
    current = grandparent;
  }
}

inline void uniteNodes(int firstPlanet, int secondPlanet) {
  int firstRoot = findRoot(firstPlanet);
  int secondRoot = findRoot(secondPlanet);
  if (firstRoot == secondRoot) return;
  if (parentNode[firstRoot] > parentNode[secondRoot]) {
    const int swapRoot = firstRoot;
    firstRoot = secondRoot;
    secondRoot = swapRoot;
  }
  parentNode[firstRoot] += parentNode[secondRoot];
  parentNode[secondRoot] = firstRoot;
}

char outputBuffer[kOutputBlockBytes];
size_t outputLength = 0;

void flushOutput() {
  if (outputLength > 0) {
    fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

inline void appendInt(int64_t value) {
  if (outputLength + 24 > kOutputBlockBytes) flushOutput();
  if (value == 0) {
    outputBuffer[outputLength++] = '0';
    return;
  }
  int digitCount = 0;
  int64_t remaining = value;
  while (remaining > 0) {
    ++digitCount;
    remaining /= 10;
  }
  outputLength += size_t(digitCount);
  size_t writePos = outputLength;
  remaining = value;
  while (remaining > 0) {
    --writePos;
    outputBuffer[writePos] = char('0' + int(remaining % 10));
    remaining /= 10;
  }
}

inline bool parseNumber(size_t lineEnd, size_t& cursor, int64_t& out) {
  while (cursor < lineEnd && inputData[cursor] <= ' ') ++cursor;
  if (cursor >= lineEnd) return false;
  int sign = 1;
  if (inputData[cursor] == '-') {
    sign = -1;
    ++cursor;
  }
  if (cursor >= lineEnd || inputData[cursor] < '0' || inputData[cursor] > '9') return false;
  int64_t value = 0;
  while (cursor < lineEnd && inputData[cursor] >= '0' && inputData[cursor] <= '9') {
    value = value * 10 + (inputData[cursor] - '0');
    ++cursor;
  }
  out = value * sign;
  return true;
}

}

int main() {
  readAllInput();
  parentNode = static_cast<int32_t*>(malloc(size_t(kMaxPlanets + 1) * sizeof(int32_t)));
  size_t scanPos = 0;
  int planetLimit = -1;
  bool tableReady = false;

  while (scanPos < inputLength) {
    size_t lineEnd = scanPos;
    while (lineEnd < inputLength && inputData[lineEnd] != '\n') ++lineEnd;
    size_t cursor = scanPos;
    while (cursor < lineEnd && inputData[cursor] <= ' ') ++cursor;
    if (cursor < lineEnd) {
      char command = inputData[cursor++];
      if (command >= 'a' && command <= 'z') command = char(command - 32);
      int64_t numbers[5] = {0, 0, 0, 0, 0};
      int numbersRead = 0;
      while (numbersRead < 5 && parseNumber(lineEnd, cursor, numbers[numbersRead])) ++numbersRead;
      if (command == 'D' && numbersRead >= 1) {
        planetLimit = int(numbers[0] < kMaxPlanets ? numbers[0] : kMaxPlanets);
        memset(parentNode, 0xFF, size_t(planetLimit + 1) * sizeof(int32_t));
        tableReady = true;
      } else if ((command == 'C' || command == 'Q') && numbersRead >= 2) {
        const int64_t sourcePlanet = numbers[0];
        const int64_t destinationPlanet = numbers[1];
        int64_t pairCount = 1;
        int64_t destinationStep = 0;
        int64_t sourceStep = 0;
        if (numbersRead >= 3) {
          pairCount = numbers[2];
          destinationStep = 1;
        }
        if (numbersRead >= 4) destinationStep = numbers[3];
        if (numbersRead >= 5) sourceStep = numbers[4];
        if (command == 'C') {
          if (!tableReady) {
            if (planetLimit < 0) planetLimit = kMaxPlanets;
            memset(parentNode, 0xFF, size_t(planetLimit + 1) * sizeof(int32_t));
            tableReady = true;
          }
          if (sourceStep == 0 && destinationStep == 0) pairCount = 1;
          int64_t first = sourcePlanet;
          int64_t second = destinationPlanet;
          for (int64_t pairIndex = 0; pairIndex < pairCount && first <= planetLimit && second <= planetLimit; ++pairIndex, first += sourceStep, second += destinationStep) {
            if (first >= 0 && second >= 0) uniteNodes(int(first), int(second));
          }
        } else {
          int64_t connectedPairs = 0;
          if (sourceStep == 0 && destinationStep == 0) {
            if (pairCount > 0 && sourcePlanet >= 0 && destinationPlanet >= 0 &&
                sourcePlanet <= planetLimit && destinationPlanet <= planetLimit &&
                findRoot(int(sourcePlanet)) == findRoot(int(destinationPlanet))) {
              connectedPairs = pairCount;
            }
          } else {
            int64_t first = sourcePlanet;
            int64_t second = destinationPlanet;
            for (int64_t pairIndex = 0; pairIndex < pairCount && first <= planetLimit && second <= planetLimit; ++pairIndex, first += sourceStep, second += destinationStep) {
              if (first >= 0 && second >= 0 && findRoot(int(first)) == findRoot(int(second))) ++connectedPairs;
            }
          }
          appendInt(connectedPairs);
          outputBuffer[outputLength++] = ' ';
          appendInt(pairCount - connectedPairs);
          outputBuffer[outputLength++] = '\n';
        }
      }
    }
    scanPos = lineEnd + 1;
  }
  flushOutput();
  return 0;
}
