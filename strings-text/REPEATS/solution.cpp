#include <algorithm>
#include <cstdio>
#include <cstring>
#include <cmath>
using namespace std;

const int maxN = 50010;
int stringLength, suffixArray[maxN], rankArray[maxN], tempArray[maxN];
int lcpArray[maxN], logTable[maxN], stTable[16][maxN];
char inputString[maxN];
int caseCount;

struct SuffixData {
  int index, rank[2];
};

bool suffixCompare(const SuffixData& a, const SuffixData& b) {
  if (a.rank[0] != b.rank[0]) return a.rank[0] < b.rank[0];
  return a.rank[1] < b.rank[1];
}

void buildSuffixArray() {
  SuffixData* suffixData = new SuffixData[stringLength];
  for (int i = 0; i < stringLength; ++i) {
    suffixData[i].index = i;
    suffixData[i].rank[0] = inputString[i];
    suffixData[i].rank[1] = (i + 1 < stringLength) ? inputString[i + 1] : -1;
  }
  sort(suffixData, suffixData + stringLength, suffixCompare);
  for (int step = 2; step < stringLength; step <<= 1) {
    rankArray[suffixData[0].index] = 0;
    for (int i = 1; i < stringLength; ++i)
      rankArray[suffixData[i].index] = rankArray[suffixData[i - 1].index] +
        (suffixData[i].rank[0] != suffixData[i - 1].rank[0] ||
         suffixData[i].rank[1] != suffixData[i - 1].rank[1]);
    for (int i = 0; i < stringLength; ++i) {
      suffixData[i].rank[0] = rankArray[suffixData[i].index];
      suffixData[i].rank[1] = (suffixData[i].index + step < stringLength)
        ? rankArray[suffixData[i].index + step] : -1;
    }
    sort(suffixData, suffixData + stringLength, suffixCompare);
  }
  for (int i = 0; i < stringLength; ++i) {
    suffixArray[i] = suffixData[i].index;
    rankArray[suffixArray[i]] = i;
  }
  delete[] suffixData;
}

void buildLCPArray() {
  int matchedLength = 0;
  for (int i = 0; i < stringLength; ++i) {
    if (rankArray[i] == 0) {
      matchedLength = 0;
      continue;
    }
    int prevSuffix = suffixArray[rankArray[i] - 1];
    while (i + matchedLength < stringLength && prevSuffix + matchedLength < stringLength && inputString[i + matchedLength] == inputString[prevSuffix + matchedLength])
      ++matchedLength;
    lcpArray[rankArray[i]] = matchedLength;
    if (matchedLength > 0) --matchedLength;
  }
}

void buildRMQ() {
  for (int i = 0; i < stringLength; ++i) stTable[0][i] = lcpArray[i];
  for (int k = 1; (1 << k) <= stringLength; ++k)
    for (int i = 0; i + (1 << k) <= stringLength; ++i)
      stTable[k][i] = min(stTable[k - 1][i], stTable[k - 1][i + (1 << (k - 1))]);
}

int queryLCP(int leftPos, int rightPos) {
  if (leftPos == rightPos) return stringLength - leftPos;
  int leftRank = rankArray[leftPos];
  int rightRank = rankArray[rightPos];
  if (leftRank > rightRank) swap(leftRank, rightRank);
  int rangeLength = rightRank - leftRank;
  int logVal = logTable[rangeLength];
  return min(stTable[logVal][leftRank + 1], stTable[logVal][rightRank - (1 << logVal) + 1]);
}

int computeMaxRepeats() {
  if (stringLength <= 1) return 1;
  buildSuffixArray();
  buildLCPArray();
  buildRMQ();
  int maxRepeats = 1;
  for (int periodLength = 1; periodLength <= stringLength / 2; ++periodLength) {
    for (int blockIndex = 0; blockIndex + periodLength < stringLength; blockIndex += periodLength) {
      int forwardMatch = queryLCP(blockIndex, blockIndex + periodLength);
      int currentRepeats = forwardMatch / periodLength + 1;
      int remainder = forwardMatch % periodLength;
      if (remainder > 0) {
        int leftIndex = blockIndex - (periodLength - remainder);
        if (leftIndex >= 0) {
          int backwardMatch = queryLCP(leftIndex, leftIndex + periodLength);
          if (backwardMatch >= periodLength - remainder)
            ++currentRepeats;
        }
      }
      if (currentRepeats > maxRepeats) maxRepeats = currentRepeats;
    }
  }
  return maxRepeats;
}

char inputBuffer[1 << 20];
int bufferPos, bufferSize;

char fastReadChar() {
  if (bufferPos >= bufferSize) {
    bufferSize = fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
    bufferPos = 0;
  }
  return inputBuffer[bufferPos++];
}

void fastReadInt(int& value) {
  value = 0;
  char ch = fastReadChar();
  while (ch < '0' || ch > '9') ch = fastReadChar();
  while (ch >= '0' && ch <= '9') {
    value = value * 10 + (ch - 48);
    ch = fastReadChar();
  }
}

void fastReadCharFiltered(char& ch) {
  ch = fastReadChar();
  while (ch != 'a' && ch != 'b') ch = fastReadChar();
}

int main() {
  for (int i = 2; i < maxN; ++i) logTable[i] = logTable[i / 2] + 1;
  bufferPos = 0;
  bufferSize = 0;
  fastReadInt(caseCount);
  while (caseCount--) {
    fastReadInt(stringLength);
    for (int i = 0; i < stringLength; ++i) fastReadCharFiltered(inputString[i]);
    inputString[stringLength] = 0;
    int answer = computeMaxRepeats();
    char outputBuffer[16];
    int writePos = 0;
    if (answer == 0) {
      outputBuffer[writePos++] = '0';
    } else {
      while (answer > 0) {
        outputBuffer[writePos++] = '0' + (answer % 10);
        answer /= 10;
      }
      for (int i = 0; i < writePos / 2; ++i) swap(outputBuffer[i], outputBuffer[writePos - i - 1]);
    }
    outputBuffer[writePos++] = '\n';
    fwrite(outputBuffer, 1, writePos, stdout);
  }
  return 0;
}