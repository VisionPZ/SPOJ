#include <algorithm>
#include <cstdio>

static const int readBlockBytes = 1 << 16;
static const int writeBlockBytes = 1 << 16;
static const int maximumSpots = 2300;
static const int slopeTableSize = 1 << 14;
static const int slopeTableMask = slopeTableSize - 1;

struct InputScanner {
  unsigned char block[readBlockBytes];
  int blockLength;
  int scanPos;

  InputScanner() : blockLength(0), scanPos(0) {}

  int nextByte() {
    if (scanPos == blockLength) {
      blockLength = static_cast<int>(std::fread(block, 1, readBlockBytes, stdin));
      scanPos = 0;
      if (blockLength <= 0) {
        return -1;
      }
    }
    return block[scanPos++];
  }

  long long nextInteger() {
    int current = nextByte();
    while (current != -1 && (current < '0' || current > '9') && current != '-') {
      current = nextByte();
    }
    int sign = 1;
    if (current == '-') {
      sign = -1;
      current = nextByte();
    }
    long long value = 0;
    while (current >= '0' && current <= '9') {
      value = value * 10 + (current - '0');
      current = nextByte();
    }
    return sign * value;
  }
};

struct OutputBuffer {
  char block[writeBlockBytes];
  int length;

  OutputBuffer() : length(0) {}

  void flushBlock() {
    if (length > 0) {
      std::fwrite(block, 1, length, stdout);
      length = 0;
    }
  }

  void putByte(char value) {
    if (length == writeBlockBytes) {
      flushBlock();
    }
    block[length++] = value;
  }

  void putInteger(long long value) {
    if (value == 0) {
      putByte('0');
      putByte('\n');
      return;
    }
    if (value < 0) {
      putByte('-');
      value = -value;
    }
    char digits[24];
    int digitCount = 0;
    while (value > 0) {
      digits[digitCount++] = static_cast<char>('0' + value % 10);
      value /= 10;
    }
    while (digitCount > 0) {
      putByte(digits[--digitCount]);
    }
    putByte('\n');
  }
};

struct Spot {
  long long x;
  long long y;
};

static Spot spots[maximumSpots];
static long long slopeKeyX[slopeTableSize];
static long long slopeKeyY[slopeTableSize];
static int slopeCount[slopeTableSize];
static int slopeStamp[slopeTableSize];
static int activeStamp = 0;

static bool compareSpots(const Spot &left, const Spot &right) {
  if (left.x != right.x) {
    return left.x < right.x;
  }
  return left.y < right.y;
}

static long long absoluteValue(long long value) {
  return value < 0 ? -value : value;
}

static long long greatestCommonDivisor(long long left, long long right) {
  while (right != 0) {
    long long remainder = left % right;
    left = right;
    right = remainder;
  }
  return left;
}

static unsigned long long mixDirection(long long deltaX, long long deltaY) {
  unsigned long long hashValue =
      static_cast<unsigned long long>(deltaX) * 0x9E3779B97F4A7C15ULL;
  hashValue ^=
      static_cast<unsigned long long>(deltaY) * 0xC2B2AE3D27D4EB4FULL;
  hashValue ^= hashValue >> 33;
  hashValue *= 0xFF51AFD7ED558CCDULL;
  hashValue ^= hashValue >> 29;
  return hashValue;
}

static int countLargestLine(int spotCount) {
  if (spotCount <= 1) {
    return spotCount;
  }
  int largestLine = 2;
  for (int anchor = 0; anchor < spotCount; ++anchor) {
    ++activeStamp;
    int largestDirection = 0;
    for (int other = 0; other < spotCount; ++other) {
      if (other == anchor) {
        continue;
      }
      long long deltaX = spots[other].x - spots[anchor].x;
      long long deltaY = spots[other].y - spots[anchor].y;
      long long divisor =
          greatestCommonDivisor(absoluteValue(deltaX), absoluteValue(deltaY));
      deltaX /= divisor;
      deltaY /= divisor;
      if (deltaX < 0 || (deltaX == 0 && deltaY < 0)) {
        deltaX = -deltaX;
        deltaY = -deltaY;
      }
      int slot =
          static_cast<int>(mixDirection(deltaX, deltaY) & slopeTableMask);
      while (slopeStamp[slot] == activeStamp &&
             (slopeKeyX[slot] != deltaX || slopeKeyY[slot] != deltaY)) {
        slot = (slot + 1) & slopeTableMask;
      }
      if (slopeStamp[slot] != activeStamp) {
        slopeStamp[slot] = activeStamp;
        slopeKeyX[slot] = deltaX;
        slopeKeyY[slot] = deltaY;
        slopeCount[slot] = 1;
      } else {
        ++slopeCount[slot];
      }
      if (slopeCount[slot] > largestDirection) {
        largestDirection = slopeCount[slot];
      }
    }
    if (largestDirection + 1 > largestLine) {
      largestLine = largestDirection + 1;
    }
  }
  return largestLine;
}

int main() {
  InputScanner scanner;
  OutputBuffer output;
  int caseCount = static_cast<int>(scanner.nextInteger());
  for (int caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    int givenCount = static_cast<int>(scanner.nextInteger());
    for (int i = 0; i < givenCount; ++i) {
      spots[i].x = scanner.nextInteger();
      spots[i].y = scanner.nextInteger();
    }
    std::sort(spots, spots + givenCount, compareSpots);
    int uniqueCount = 0;
    for (int i = 0; i < givenCount; ++i) {
      if (i == 0 || spots[i].x != spots[i - 1].x ||
          spots[i].y != spots[i - 1].y) {
        spots[uniqueCount++] = spots[i];
      }
    }
    int largestLine = countLargestLine(uniqueCount);
    output.putInteger(largestLine >= 1 ? largestLine - 1 : 0);
  }
  output.flushBlock();
  return 0;
}
