#pragma GCC optimize("O3")
#include <cerrno>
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
static constexpr int maximumAnswer = 1000;
static constexpr int maximumBallRadius = 1000;
static constexpr double degreesToRadians = 0.017453292519943295;
static constexpr double spinFactor = 2.5;
static constexpr double largeSpinFactor = 11.25;

static double cosineTable[maximumDegree + 1];
static double linearTermTable[maximumDegree + 1];
static double quadraticTermTable[maximumDegree + 1];
static double inverseBallRadius[maximumBallRadius + 1];
static char answerText[maximumAnswer + 1][6];
static int answerLength[maximumAnswer + 1];

static inline int nextInt(const char *&cursor, const char *endPtr) {
  while (cursor < endPtr && *cursor <= ' ') {
    ++cursor;
  }
  int value = 0;
  while (cursor < endPtr && *cursor >= '0' && *cursor <= '9') {
    value = value * 10 + (*cursor - '0');
    ++cursor;
  }
  return value;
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
    const double sineValue = std::sin(angle);
    const double cosineValue = std::cos(angle);
    const double sineSquared = sineValue * sineValue;
    cosineTable[degree] = cosineValue;
    linearTermTable[degree] = 2.0 * cosineValue * (1.0 + spinFactor * sineSquared);
    quadraticTermTable[degree] = 1.0 + largeSpinFactor * sineSquared;
  }

  for (int ballRadius = 1; ballRadius <= maximumBallRadius; ++ballRadius) {
    inverseBallRadius[ballRadius] = 1.0 / double(ballRadius);
  }

  for (int answer = 0; answer <= maximumAnswer; ++answer) {
    char reversedDigits[5];
    int digitCount = 0;
    int remaining = answer;
    if (remaining == 0) {
      reversedDigits[0] = '0';
      digitCount = 1;
    } else {
      while (remaining > 0) {
        reversedDigits[digitCount] = char('0' + remaining % 10);
        remaining /= 10;
        ++digitCount;
      }
    }
    int writePos = 0;
    while (digitCount > 0) {
      --digitCount;
      answerText[answer][writePos] = reversedDigits[digitCount];
      ++writePos;
    }
    answerText[answer][writePos] = '\n';
    answerLength[answer] = writePos + 1;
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

  char *outputBuffer = static_cast<char *>(std::malloc(flushBlockBytes + 8));
  size_t outputPos = 0;

  for (;;) {
    while (cursor < endPtr && *cursor <= ' ') {
      ++cursor;
    }
    if (cursor >= endPtr) {
      break;
    }
    const int centerRadius = nextInt(cursor, endPtr);
    const int ballRadius = nextInt(cursor, endPtr);
    const int coneDegrees = nextInt(cursor, endPtr);
    const double radiusRatio = double(centerRadius) * inverseBallRadius[ballRadius];
    const double cosineValue = cosineTable[coneDegrees];
    const double denominatorSquared =
        cosineValue * cosineValue +
        linearTermTable[coneDegrees] * radiusRatio +
        quadraticTermTable[coneDegrees] * radiusRatio * radiusRatio;
    const double contactRadius = double(ballRadius) * cosineValue *
                                 (radiusRatio + cosineValue) /
                                 std::sqrt(denominatorSquared);
    const int answer = int(contactRadius + 0.5);
    const int answerBytes = answerLength[answer];
    std::memcpy(outputBuffer + outputPos, answerText[answer], answerBytes);
    outputPos += answerBytes;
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
