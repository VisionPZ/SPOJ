#include <cstdio>
#include <queue>
#include <vector>

const int flushBufferSize = 1 << 17;
const int maxValue = 100000;

int testCount, carCount, floorCapacity, requestCount;
int requests[500001];
int nextPosition[500001];
int positionBuffer[100001];
bool onFloor[100001];
char outputBuf[flushBufferSize];
int outputPos;
std::priority_queue<std::pair<int, int> > evictionHeap;

void flushOutput() {
  fwrite(outputBuf, 1, outputPos, stdout);
  outputPos = 0;
}

void writeInt(int value) {
  char tmp[12];
  int pos = 11;
  tmp[11] = 0;
  if (value == 0) tmp[--pos] = '0';
  else while (value) { tmp[--pos] = '0' + (value % 10); value /= 10; }
  int len = 11 - pos;
  if (outputPos + len >= flushBufferSize) flushOutput();
  for (int i = 0; i < len; i++) outputBuf[outputPos++] = tmp[pos + i];
}

void writeNewline() {
  if (outputPos + 1 >= flushBufferSize) flushOutput();
  outputBuf[outputPos++] = '\n';
}

int readInt() {
  int c = getchar();
  while (c < '0' || c > '9') c = getchar();
  int value = 0;
  while (c >= '0' && c <= '9') {
    value = value * 10 + (c - '0');
    c = getchar();
  }
  return value;
}

int main() {
  testCount = readInt();
  for (int caseIndex = 0; caseIndex < testCount; caseIndex++) {
    carCount = readInt();
    floorCapacity = readInt();
    requestCount = readInt();
    for (int i = 1; i <= requestCount; i++) requests[i] = readInt();
    for (int i = 1; i <= carCount; i++) {
      positionBuffer[i] = requestCount + 1;
      onFloor[i] = false;
    }
    nextPosition[requestCount + 1] = requestCount + 1;
    for (int i = requestCount; i >= 1; i--) {
      int car = requests[i];
      nextPosition[i] = positionBuffer[car];
      positionBuffer[car] = i;
    }
    while (!evictionHeap.empty()) evictionHeap.pop();
    int onFloorCount = 0;
    int fetchCount = 0;
    for (int i = 1; i <= requestCount; i++) {
      int car = requests[i];
      if (onFloor[car]) {
        evictionHeap.push(std::make_pair(nextPosition[i], car));
        continue;
      }
      fetchCount++;
      if (onFloorCount == floorCapacity) {
        while (true) {
          int evictTarget = evictionHeap.top().second;
          evictionHeap.pop();
          if (!onFloor[evictTarget]) continue;
          onFloor[evictTarget] = false;
          break;
        }
      } else {
        onFloorCount++;
      }
      onFloor[car] = true;
      evictionHeap.push(std::make_pair(nextPosition[i], car));
    }
    writeInt(fetchCount);
    writeNewline();
  }
  flushOutput();
  return 0;
}