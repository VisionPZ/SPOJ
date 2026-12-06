#include <cstdio>
#include <algorithm>

const int maxContestantCount = 100000;

int secondRank[maxContestantCount + 2];
int bitTree[maxContestantCount + 2];

void bitUpdate(int pos, int value, int maxIdx) {
  while (pos <= maxIdx) {
    if (value < bitTree[pos]) bitTree[pos] = value;
    pos += pos & -pos;
  }
}

int bitQuery(int pos) {
  int minimum = 1 << 30;
  while (pos > 0) {
    if (bitTree[pos] < minimum) minimum = bitTree[pos];
    pos -= pos & -pos;
  }
  return minimum;
}

struct Contestant {
  int first;
  int second;
  int third;
};

bool contestantOrder(const Contestant &a, const Contestant &b) {
  return a.first < b.first;
}

Contestant contestants[maxContestantCount + 2];

char readBuffer[1 << 21];
int readPos;
int readSize;

int readChar() {
  while (readPos >= readSize) {
    readSize = fread(readBuffer, 1, sizeof(readBuffer), stdin);
    readPos = 0;
    if (readSize == 0) return -1;
  }
  return readBuffer[readPos++];
}

int readInt() {
  int c;
  while ((c = readChar()) != -1 && c <= ' ');
  int value = 0;
  while (c != -1 && c > ' ') {
    value = value * 10 + (c - '0');
    c = readChar();
  }
  return value;
}

char writeBuffer[1 << 20];
int writePos;

void writeInt(int value) {
  if (value == 0) {
    writeBuffer[writePos++] = '0';
  } else {
    char temp[12];
    int tempPos = 0;
    while (value > 0) {
      temp[tempPos++] = '0' + (value % 10);
      value /= 10;
    }
    while (tempPos > 0) writeBuffer[writePos++] = temp[--tempPos];
  }
  writeBuffer[writePos++] = '\n';
}

int main() {
  readSize = 0;
  readPos = 0;

  int caseCount = readInt();
  while (caseCount--) {
    int contestantCount = readInt();
    for (int idx = 0; idx < contestantCount; ++idx) {
      contestants[idx].first = readInt();
      contestants[idx].second = readInt();
      contestants[idx].third = readInt();
    }
    std::sort(contestants, contestants + contestantCount, contestantOrder);
    for (int idx = 1; idx <= contestantCount; ++idx) {
      bitTree[idx] = 1 << 30;
    }
    int excellentCount = 0;
    for (int idx = 0; idx < contestantCount; ++idx) {
      int secondPos = contestants[idx].second;
      int thirdPos = contestants[idx].third;
      int minimumThird = bitQuery(secondPos);
      if (thirdPos < minimumThird) {
        excellentCount += 1;
      }
      bitUpdate(secondPos, thirdPos, contestantCount);
    }
    writeInt(excellentCount);
  }
  if (writePos) fwrite(writeBuffer, 1, writePos, stdout);
  return 0;
}