#include <iostream>
#include <vector>
#include <algorithm>
#include <deque>
#include <climits>
using namespace std;

static const int firstDigitValue = 48;
static const int MAXF = 11200;
static const int INF = INT_MAX / 3;

struct Scanner {
  char* data;
  int position;
  int length;
  Scanner(char* buffer, int size): data(buffer), position(0), length(size) {}
  int nextInt() {
    while (position < length && (data[position] < '0' || data[position] > '9'))
      position++;
    int value = 0;
    while (position < length && data[position] >= '0' && data[position] <= '9') {
      value = value * 10 + data[position] - firstDigitValue;
      position++;
    }
    return value;
  }
};

struct Writer {
  char buffer[1 << 18];
  int position;
  Writer(): position(0) {}
  void flush() {
    fwrite(buffer, 1, position, stdout);
    position = 0;
  }
  void addInt(int v) {
    if (position + 12 > (1 << 18)) flush();
    char temp[12];
    int idx = 0;
    if (v == 0) temp[idx++] = '0';
    else {
      while (v > 0) {
        temp[idx++] = '0' + (v % 10);
        v /= 10;
      }
    }
    while (idx > 0) buffer[position++] = temp[--idx];
  }
  void addChar(char c) {
    if (position + 1 > (1 << 18)) flush();
    buffer[position++] = c;
  }
};

char globalBuffer[1 << 20];

int main() {
  size_t bytesRead = fread(globalBuffer, 1, sizeof(globalBuffer), stdin);
  globalBuffer[bytesRead] = 0;
  Scanner sc(globalBuffer, (int)bytesRead);
  Writer wr;

  int caseCount = sc.nextInt();
  vector<int> agentCounts(caseCount);
  vector<int> maxDists(caseCount);
  vector<vector<int>> allPositions(caseCount);

  for (int ci = 0; ci < caseCount; ci++) {
    int agentCount = sc.nextInt();
    int maxDist = sc.nextInt();
    agentCounts[ci] = agentCount;
    maxDists[ci] = maxDist;
    allPositions[ci].resize(agentCount);
    for (int i = 0; i < agentCount; i++)
      allPositions[ci][i] = sc.nextInt();
  }

  for (int ci = 0; ci < caseCount; ci++) {
    int agentCount = agentCounts[ci];
    int maxDist = maxDists[ci];
    vector<int> positions = allPositions[ci];
    sort(positions.begin(), positions.end());

    int independentAnswer = 0;
    if (agentCount > 1) {
      int lowBound = 0;
      int highBound = 11000;
      while (lowBound < highBound) {
        int midBound = (lowBound + highBound) / 2;
        vector<int> lo(agentCount);
        vector<int> hi(agentCount);
        for (int i = 0; i < agentCount; i++) {
          lo[i] = max(0, positions[i] - midBound);
          hi[i] = positions[i] + midBound;
        }
        vector<int> rlo(agentCount);
        vector<int> rhi(agentCount);
        rlo[agentCount - 1] = lo[agentCount - 1];
        rhi[agentCount - 1] = hi[agentCount - 1];
        bool feasible = true;
        for (int i = agentCount - 2; i >= 0; i--) {
          int candidateLo = max(lo[i], rlo[i + 1] - maxDist);
          int candidateHi = min(hi[i], rhi[i + 1]);
          if (candidateLo > candidateHi) { feasible = false; break; }
          rlo[i] = candidateLo;
          rhi[i] = candidateHi;
        }
        if (feasible)
          highBound = midBound;
        else
          lowBound = midBound + 1;
      }
      independentAnswer = lowBound;
    }

    int sequentialAnswer = 0;
    if (agentCount > 1) {
      int maxPos = 0;
      for (int i = 0; i < agentCount; i++)
        if (positions[i] > maxPos) maxPos = positions[i];
      int limit = maxPos + (agentCount - 1) * maxDist;
      if (limit > MAXF) limit = MAXF;

      vector<int> prev(limit + 1, INF);
      for (int x = 0; x <= limit; x++)
        prev[x] = abs(x - positions[0]);

      for (int i = 1; i < agentCount; i++) {
        vector<int> cur(limit + 1, INF);
        deque<pair<int, int>> dq;
        int windowStart = 0;
        for (int x = 0; x <= limit; x++) {
          while (!dq.empty() && dq.front().second < x - maxDist)
            dq.pop_front();
          while (windowStart <= x && windowStart <= limit) {
            int val = prev[windowStart];
            while (!dq.empty() && dq.back().first >= val) dq.pop_back();
            dq.push_back({val, windowStart});
            windowStart++;
          }
          if (!dq.empty()) {
            cur[x] = abs(x - positions[i]) + dq.front().first;
          }
        }
        prev.swap(cur);
      }

      sequentialAnswer = INF;
      for (int x = 0; x <= limit; x++)
        if (prev[x] < sequentialAnswer) sequentialAnswer = prev[x];
    }

    wr.addInt(independentAnswer);
    wr.addChar(' ');
    wr.addInt(sequentialAnswer);
    wr.addChar('\n');
  }
  wr.flush();
  return 0;
}