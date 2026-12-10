#pragma GCC optimize("O3")
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fcntl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

static constexpr int flushBlockBytes = 1 << 17;
static constexpr int initialCapacityBytes = 1 << 20;
static constexpr int maximumDegree = 90;
static constexpr double degreesToRadians = 0.017453292519943295;
static constexpr double spinCoefficient = 2.5;

static double sineTable[maximumDegree + 1];
static double cosineTable[maximumDegree + 1];

static inline double nextDouble(const char *&cursor, const char *endPtr) {
  while (cursor < endPtr && *cursor <= ' ') {
    ++cursor;
  }
  bool negative = false;
  if (cursor < endPtr && (*cursor == '-' || *cursor == '+')) {
    negative = *cursor == '-';
    ++cursor;
  }
  double value = 0.0;
  while (cursor < endPtr && *cursor >= '0' && *cursor <= '9') {
    value = value * 10.0 + double(*cursor - '0');
    ++cursor;
  }
  if (cursor < endPtr && *cursor == '.') {
    ++cursor;
    double place = 0.1;
    while (cursor < endPtr && *cursor >= '0' && *cursor <= '9') {
      value += double(*cursor - '0') * place;
      place *= 0.1;
      ++cursor;
    }
  }
  return negative ? -value : value;
}

static char *readStreamBytes(size_t &collectedBytes) {
  size_t capacity = initialCapacityBytes;
  char *buffer = static_cast<char *>(std::malloc(capacity));
  collectedBytes = 0;
  for (;;) {
    if (collectedBytes == capacity) {
      capacity *= 2;
      buffer = static_cast<char *>(std::realloc(buffer, capacity));
    }
    const size_t gotBytes =
        std::fread(buffer + collectedBytes, 1, capacity - collectedBytes, stdin);
    if (gotBytes == 0) {
      break;
    }
    collectedBytes += gotBytes;
  }
  return buffer;
}

int main() {
  for (int degree = 0; degree <= maximumDegree; ++degree) {
    const double angle = double(degree) * degreesToRadians;
    sineTable[degree] = std::sin(angle);
    cosineTable[degree] = std::cos(angle);
  }

  struct stat status;
  const char *cursor = nullptr;
  const char *endPtr = nullptr;
  char *mappedRegion = nullptr;
  char *heapBuffer = nullptr;
  if (fstat(0, &status) == 0 && S_ISREG(status.st_mode) && status.st_size > 0) {
    const size_t fileSize = size_t(status.st_size);
    void *mapped = mmap(nullptr, fileSize, PROT_READ, MAP_PRIVATE, 0, 0);
    if (mapped != MAP_FAILED) {
      mappedRegion = static_cast<char *>(mapped);
      cursor = mappedRegion;
      endPtr = mappedRegion + fileSize;
    }
  }
  if (cursor == nullptr) {
    size_t collectedBytes = 0;
    heapBuffer = readStreamBytes(collectedBytes);
    cursor = heapBuffer;
    endPtr = heapBuffer + collectedBytes;
  }

  char *outputBuffer = static_cast<char *>(std::malloc(flushBlockBytes + 32));
  size_t outputPos = 0;

  for (;;) {
    while (cursor < endPtr && *cursor <= ' ') {
      ++cursor;
    }
    if (cursor >= endPtr) {
      break;
    }
    const double centerRadius = nextDouble(cursor, endPtr);
    const double ballRadius = nextDouble(cursor, endPtr);
    const double coneDegrees = nextDouble(cursor, endPtr);
    double sineValue;
    double cosineValue;
    const int wholeDegrees = int(coneDegrees);
    if (coneDegrees == double(wholeDegrees) && wholeDegrees >= 0 &&
        wholeDegrees <= maximumDegree) {
      sineValue = sineTable[wholeDegrees];
      cosineValue = cosineTable[wholeDegrees];
    } else {
      const double angle = coneDegrees * degreesToRadians;
      sineValue = std::sin(angle);
      cosineValue = std::cos(angle);
    }
    const double radialComponent =
        spinCoefficient * centerRadius * sineValue * cosineValue;
    const double axialComponent =
        -centerRadius * (1.0 + spinCoefficient * sineValue * sineValue) -
        cosineValue;
    const double vectorLength = std::sqrt(radialComponent * radialComponent +
                                          axialComponent * axialComponent);
    const double cosineTheta =
        (radialComponent * cosineValue - axialComponent * sineValue) /
        vectorLength;
    double sineThetaSquared = 1.0 - cosineTheta * cosineTheta;
    if (sineThetaSquared < 0.0) {
      sineThetaSquared = 0.0;
    }
    const int answer = int(ballRadius * std::sqrt(sineThetaSquared) + 0.5);
    char reversedDigits[12];
    int digitCount = 0;
    int remaining = answer;
    if (remaining == 0) {
      reversedDigits[digitCount] = '0';
      digitCount = 1;
    } else {
      while (remaining > 0) {
        reversedDigits[digitCount] = char('0' + remaining % 10);
        remaining /= 10;
        ++digitCount;
      }
    }
    while (digitCount > 0) {
      --digitCount;
      outputBuffer[outputPos] = reversedDigits[digitCount];
      ++outputPos;
    }
    outputBuffer[outputPos] = '\n';
    ++outputPos;
    if (outputPos >= size_t(flushBlockBytes)) {
      std::fwrite(outputBuffer, 1, outputPos, stdout);
      outputPos = 0;
    }
  }

  if (outputPos > 0) {
    std::fwrite(outputBuffer, 1, outputPos, stdout);
  }

  std::free(outputBuffer);
  if (heapBuffer != nullptr) {
    std::free(heapBuffer);
  }
  if (mappedRegion != nullptr) {
    munmap(mappedRegion, size_t(status.st_size));
  }
  return 0;
}
