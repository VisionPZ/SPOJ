#pragma GCC optimize("O3")
#pragma GCC optimize("unroll-loops")
#include <cstdio>
#include <cstring>
#include <vector>

namespace {

std::vector<char> inputBytes;
std::vector<int> evenRadius;
char outputBlock[1 << 17];
size_t outputUsed = 0;

void flushOutput() {
  if (outputUsed > 0) {
    fwrite(outputBlock, 1, outputUsed, stdout);
    outputUsed = 0;
  }
}

void emitVerdict(bool tileable) {
  if (outputUsed + 4 > sizeof(outputBlock)) flushOutput();
  if (tileable) {
    std::memcpy(outputBlock + outputUsed, "YES\n", 4);
    outputUsed += 4;
  } else {
    std::memcpy(outputBlock + outputUsed, "NO\n", 3);
    outputUsed += 3;
  }
}

void readAllInput() {
  const size_t blockBytes = size_t(1) << 22;
  size_t used = 0;
  for (;;) {
    inputBytes.resize(used + blockBytes);
    size_t gained = fread(inputBytes.data() + used, 1, blockBytes, stdin);
    used += gained;
    if (gained < blockBytes) break;
  }
  inputBytes.resize(used);
}

bool tilesIntoEvenPalindromes(const char* text, int textLength) {
  if (textLength == 0 || (textLength & 1) != 0) return false;
  evenRadius.resize(size_t(textLength) + 1);
  int mirrorLeft = 0;
  int mirrorRight = -1;
  int position = 0;
  for (int center = 1; center < textLength; ++center) {
    int reach = 0;
    if (center <= mirrorRight) {
      const int mirroredReach = evenRadius[mirrorLeft + mirrorRight - center + 1];
      const int cappedReach = mirrorRight - center + 1;
      reach = mirroredReach < cappedReach ? mirroredReach : cappedReach;
    }
    while (center + reach < textLength && center - 1 - reach >= 0 &&
           text[center + reach] == text[center - 1 - reach]) {
      ++reach;
    }
    evenRadius[center] = reach;
    if (center + reach - 1 > mirrorRight) {
      mirrorLeft = center - reach;
      mirrorRight = center + reach - 1;
    }
    if (center > position && reach >= center - position) {
      position = 2 * center - position;
      if (position >= textLength) return true;
    }
  }
  return false;
}

}

int main() {
  readAllInput();
  const size_t totalBytes = inputBytes.size();
  size_t cursor = 0;
  while (cursor < totalBytes &&
         (inputBytes[cursor] < '0' || inputBytes[cursor] > '9')) {
    ++cursor;
  }
  long long caseCount = 0;
  while (cursor < totalBytes && inputBytes[cursor] >= '0' &&
         inputBytes[cursor] <= '9') {
    caseCount = caseCount * 10 + (inputBytes[cursor] - '0');
    ++cursor;
  }
  while (cursor < totalBytes && inputBytes[cursor] != '\n') ++cursor;
  if (cursor < totalBytes) ++cursor;
  for (long long caseIndex = 0; caseIndex < caseCount; ++caseIndex) {
    if (cursor >= totalBytes) {
      emitVerdict(false);
      continue;
    }
    size_t lineEnd = cursor;
    while (lineEnd < totalBytes && inputBytes[lineEnd] != '\n') ++lineEnd;
    size_t lineStop = lineEnd;
    if (lineStop > cursor && inputBytes[lineStop - 1] == '\r') --lineStop;
    const int textLength = int(lineStop - cursor);
    emitVerdict(tilesIntoEvenPalindromes(inputBytes.data() + cursor, textLength));
    cursor = lineEnd < totalBytes ? lineEnd + 1 : totalBytes;
  }
  flushOutput();
  return 0;
}
