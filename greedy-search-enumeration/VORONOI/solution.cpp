#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

using namespace std;

static constexpr int maxLetters = 26;
static constexpr int maxSide = 32;
static constexpr size_t ioBufferSize = 1 << 17;

static char readBuffer[ioBufferSize];
static size_t readPos = 0;
static size_t readLen = 0;

static inline char nextChar() {
  if (readPos >= readLen) {
    readLen = fread(readBuffer, 1, ioBufferSize, stdin);
    readPos = 0;
    if (readLen == 0) {
      return '\0';
    }
  }
  return readBuffer[readPos++];
}

static inline int nextInt() {
  char ch = nextChar();
  while (ch != '\0' && (ch < '0' || ch > '9')) {
    ch = nextChar();
  }
  int value = 0;
  while (ch >= '0' && ch <= '9') {
    value = value * 10 + (ch - '0');
    ch = nextChar();
  }
  return value;
}

static inline void nextRow(char* dest, int width) {
  char ch = nextChar();
  while (ch != '\0' && ch <= ' ') {
    ch = nextChar();
  }
  for (int col = 0; col < width; ++col) {
    dest[col] = ch;
    if (col + 1 < width) {
      ch = nextChar();
    }
  }
}

static char writeBuffer[ioBufferSize];
static size_t writePos = 0;

static inline void flushOutput() {
  if (writePos > 0) {
    fwrite(writeBuffer, 1, writePos, stdout);
    writePos = 0;
  }
}

static inline void appendStr(const char* text, size_t len) {
  if (writePos + len >= ioBufferSize) {
    flushOutput();
  }
  memcpy(writeBuffer + writePos, text, len);
  writePos += len;
}

static inline void appendInt(int value) {
  char digits[16];
  int count = 0;
  do {
    digits[count++] = static_cast<char>('0' + (value % 10));
    value /= 10;
  } while (value > 0);
  if (writePos + static_cast<size_t>(count) >= ioBufferSize) {
    flushOutput();
  }
  while (count > 0) {
    writeBuffer[writePos++] = digits[--count];
  }
}

static inline void appendChar(char ch) {
  if (writePos + 1 >= ioBufferSize) {
    flushOutput();
  }
  writeBuffer[writePos++] = ch;
}

struct Pixel {
  int16_t x;
  int16_t y;
  int16_t u;
  int16_t v;
};

static int currentWidth = 0;
static int currentHeight = 0;
static uint32_t rowFullMask = 0;
static vector<Pixel> cellLetters[maxLetters];
static vector<int> siteOrder[maxLetters];
static uint32_t candidateMasks[maxLetters][maxSide];
static uint32_t savedMasks[maxLetters][maxLetters][maxSide];
static int savedLetters[maxLetters][maxLetters];
static int chosenSites[maxLetters];
static bool assignedLetter[maxLetters];
static int remainingLetters = 0;

static inline uint32_t rangeMask(int xLo, int xHi) {
  if (xLo > xHi) {
    return 0U;
  }
  return static_cast<uint32_t>(((2ULL << (xHi - xLo)) - 1ULL) << xLo);
}

static void buildSiteOrder() {
  for (int letter = 0; letter < maxLetters; ++letter) {
    siteOrder[letter].clear();
    int count = static_cast<int>(cellLetters[letter].size());
    if (count == 0) {
      continue;
    }
    if (count <= 12 || count > 200) {
      siteOrder[letter].reserve(static_cast<size_t>(count));
      for (const Pixel& px : cellLetters[letter]) {
        siteOrder[letter].push_back(px.y * currentWidth + px.x);
      }
      continue;
    }
    int minU = 1000, maxU = -1000, minV = 1000, maxV = -1000;
    for (const Pixel& px : cellLetters[letter]) {
      if (px.u < minU) minU = px.u;
      if (px.u > maxU) maxU = px.u;
      if (px.v < minV) minV = px.v;
      if (px.v > maxV) maxV = px.v;
    }
    vector<int> scores(static_cast<size_t>(count));
    siteOrder[letter].resize(static_cast<size_t>(count));
    for (int index = 0; index < count; ++index) {
      const Pixel& px = cellLetters[letter][index];
      int worst = max({px.u - minU, maxU - px.u, px.v - minV, maxV - px.v});
      siteOrder[letter][index] = px.y * currentWidth + px.x;
      scores[index] = worst;
    }
    for (int position = 1; position < count; ++position) {
      int currentCell = siteOrder[letter][position];
      int currentScore = scores[position];
      int insertAt = position;
      while (insertAt > 0 && scores[insertAt - 1] > currentScore) {
        siteOrder[letter][insertAt] = siteOrder[letter][insertAt - 1];
        scores[insertAt] = scores[insertAt - 1];
        --insertAt;
      }
      siteOrder[letter][insertAt] = currentCell;
      scores[insertAt] = currentScore;
    }
  }
}

static inline int candidateCount(int letter) {
  int total = 0;
  for (int row = 0; row < currentHeight; ++row) {
    total += __builtin_popcount(candidateMasks[letter][row]);
  }
  return total;
}

static int pickLetter() {
  int bestLetter = -1;
  int bestCount = 1 << 30;
  for (int letter = 0; letter < maxLetters; ++letter) {
    if (assignedLetter[letter]) {
      continue;
    }
    int count = candidateCount(letter);
    if (count < bestCount) {
      bestCount = count;
      bestLetter = letter;
      if (count <= 1) {
        break;
      }
    }
  }
  return bestLetter;
}

static inline void excludeBall(uint32_t* mask, int px, int py, int radius) {
  if (radius < 0) {
    return;
  }
  int yLo = max(0, py - radius);
  int yHi = min(currentHeight - 1, py + radius);
  for (int row = yLo; row <= yHi; ++row) {
    int rem = radius - abs(row - py);
    int xLo = max(0, px - rem);
    int xHi = min(currentWidth - 1, px + rem);
    mask[row] &= ~rangeMask(xLo, xHi);
  }
}

static bool searchSites(int depth) {
  if (remainingLetters == 0) {
    return true;
  }
  int currentLetter = pickLetter();
  if (currentLetter < 0) {
    return false;
  }

  bool hasGreater = false;
  bool hasLesser = false;
  for (int letter = 0; letter < maxLetters; ++letter) {
    if (letter != currentLetter && !assignedLetter[letter]) {
      if (letter > currentLetter) {
        hasGreater = true;
      } else {
        hasLesser = true;
      }
    }
  }

  uint32_t greaterMask[maxSide];
  uint32_t lesserMask[maxSide];

  for (int siteCell : siteOrder[currentLetter]) {
    int sy = siteCell / currentWidth;
    int sx = siteCell % currentWidth;
    if ((candidateMasks[currentLetter][sy] & (1U << sx)) == 0U) {
      continue;
    }

    if (hasGreater) {
      for (int row = 0; row < currentHeight; ++row) {
        greaterMask[row] = rowFullMask;
      }
    }
    if (hasLesser) {
      for (int row = 0; row < currentHeight; ++row) {
        lesserMask[row] = rowFullMask;
      }
    }

    for (const Pixel& px : cellLetters[currentLetter]) {
      int dist = abs(px.x - sx) + abs(px.y - sy);
      if (hasGreater) {
        excludeBall(greaterMask, px.x, px.y, dist - 1);
      }
      if (hasLesser) {
        excludeBall(lesserMask, px.x, px.y, dist);
      }
    }

    bool feasible = true;
    int futureIndex = 0;
    for (int futureLetter = 0; futureLetter < maxLetters; ++futureLetter) {
      if (futureLetter == currentLetter || assignedLetter[futureLetter]) {
        continue;
      }
      int bias = (currentLetter < futureLetter) ? 1 : 0;
      int minU = -1000;
      int maxU = 1000;
      int minV = -1000;
      int maxV = 1000;
      for (const Pixel& px : cellLetters[futureLetter]) {
        int rad = abs(px.x - sx) + abs(px.y - sy) - bias;
        if (rad < 0) {
          minU = 1;
          maxU = 0;
          break;
        }
        int loU = px.u - rad;
        int hiU = px.u + rad;
        int loV = px.v - rad;
        int hiV = px.v + rad;
        if (loU > minU) minU = loU;
        if (hiU < maxU) maxU = hiU;
        if (loV > minV) minV = loV;
        if (hiV < maxV) maxV = hiV;
        if (minU > maxU || minV > maxV) {
          break;
        }
      }

      if (minU > maxU || minV > maxV) {
        feasible = false;
        break;
      }

      const uint32_t* baseMask = (futureLetter > currentLetter) ? greaterMask : lesserMask;
      uint32_t nextMask[maxSide];
      uint32_t anyBit = 0U;
      for (int row = 0; row < currentHeight; ++row) {
        int xLo = max({0, minU - row, minV + row});
        int xHi = min({currentWidth - 1, maxU - row, maxV + row});
        uint32_t bits = candidateMasks[futureLetter][row] & baseMask[row] & rangeMask(xLo, xHi);
        nextMask[row] = bits;
        anyBit |= bits;
      }

      if (anyBit == 0U) {
        feasible = false;
        break;
      }

      savedLetters[depth][futureIndex] = futureLetter;
      for (int row = 0; row < currentHeight; ++row) {
        savedMasks[depth][futureIndex][row] = candidateMasks[futureLetter][row];
        candidateMasks[futureLetter][row] = nextMask[row];
      }
      ++futureIndex;
    }

    if (feasible) {
      chosenSites[currentLetter] = siteCell;
      assignedLetter[currentLetter] = true;
      --remainingLetters;
      if (searchSites(depth + 1)) {
        return true;
      }
      ++remainingLetters;
      assignedLetter[currentLetter] = false;
      chosenSites[currentLetter] = -1;
    }

    for (int undoIndex = 0; undoIndex < futureIndex; ++undoIndex) {
      int undoLetter = savedLetters[depth][undoIndex];
      for (int row = 0; row < currentHeight; ++row) {
        candidateMasks[undoLetter][row] = savedMasks[depth][undoIndex][row];
      }
    }
  }

  return false;
}

int main() {
  int caseNumber = 0;
  char rowChars[maxSide + 4];
  while (true) {
    currentWidth = nextInt();
    currentHeight = nextInt();
    if (currentWidth == 0 && currentHeight == 0) {
      break;
    }
    ++caseNumber;
    rowFullMask = rangeMask(0, currentWidth - 1);
    for (int letter = 0; letter < maxLetters; ++letter) {
      cellLetters[letter].clear();
      chosenSites[letter] = -1;
      for (int row = 0; row < currentHeight; ++row) {
        candidateMasks[letter][row] = 0U;
      }
    }

    for (int row = 0; row < currentHeight; ++row) {
      nextRow(rowChars, currentWidth);
      for (int col = 0; col < currentWidth; ++col) {
        int letter = rowChars[col] - 'a';
        cellLetters[letter].push_back(Pixel{
            static_cast<int16_t>(col),
            static_cast<int16_t>(row),
            static_cast<int16_t>(col + row),
            static_cast<int16_t>(col - row)});
        candidateMasks[letter][row] |= (1U << col);
      }
    }

    remainingLetters = 0;
    for (int letter = 0; letter < maxLetters; ++letter) {
      if (cellLetters[letter].empty()) {
        assignedLetter[letter] = true;
      } else {
        assignedLetter[letter] = false;
        ++remainingLetters;
      }
    }

    buildSiteOrder();
    searchSites(0);

    appendStr("Case ", 5);
    appendInt(caseNumber);
    appendStr(":\n", 2);
    for (int letter = 0; letter < maxLetters; ++letter) {
      if (chosenSites[letter] < 0) {
        continue;
      }
      int siteCell = chosenSites[letter];
      appendChar(static_cast<char>('a' + letter));
      appendChar(' ');
      appendInt(siteCell % currentWidth);
      appendChar(' ');
      appendInt(siteCell / currentWidth);
      appendChar('\n');
    }
    appendChar('\n');
  }

  flushOutput();
  return 0;
}
