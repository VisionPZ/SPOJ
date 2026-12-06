#include <cstdio>
#include <cstring>
#include <algorithm>
#include <queue>
#include <vector>
using namespace std;

const int firstDigitValue = 48;
const int flushBlockBytes = 1 << 18;
const int INF = 1000000000;

struct Edge {
  int to, rev, cap;
};

class Dinic {
public:
  vector<vector<Edge>> graph;
  vector<int> level, iterator;
  int sink;

  Dinic(int vertexCount) {
    graph.resize(vertexCount);
    level.resize(vertexCount);
    iterator.resize(vertexCount);
  }

  void addEdge(int from, int to, int cap) {
    graph[from].push_back({to, (int)graph[to].size(), cap});
    graph[to].push_back({from, (int)graph[from].size() - 1, 0});
  }

  bool bfs(int source, int sink) {
    fill(level.begin(), level.end(), -1);
    queue<int> q;
    level[source] = 0;
    q.push(source);
    while (!q.empty()) {
      int current = q.front(); q.pop();
      for (Edge &e : graph[current]) {
        if (e.cap > 0 && level[e.to] < 0) {
          level[e.to] = level[current] + 1;
          q.push(e.to);
        }
      }
    }
    return level[sink] >= 0;
  }

  int dfs(int current, int sink, int flow) {
    if (current == sink) return flow;
    for (int &i = iterator[current]; i < (int)graph[current].size(); i++) {
      Edge &e = graph[current][i];
      if (e.cap > 0 && level[current] + 1 == level[e.to]) {
        int pushed = dfs(e.to, sink, min(flow, e.cap));
        if (pushed > 0) {
          e.cap -= pushed;
          graph[e.to][e.rev].cap += pushed;
          return pushed;
        }
      }
    }
    return 0;
  }

  int maxFlow(int source, int sink) {
    int flow = 0;
    while (bfs(source, sink)) {
      fill(iterator.begin(), iterator.end(), 0);
      int pushed;
      while ((pushed = dfs(source, sink, INF)) > 0) {
        flow += pushed;
      }
    }
    return flow;
  }
};

char inputBuffer[500000];
int inputLen;
int scanPos;

int nextInt() {
  while (scanPos < inputLen && (inputBuffer[scanPos] < '0' || inputBuffer[scanPos] > '9')) {
    scanPos++;
  }
  int value = 0;
  while (scanPos < inputLen && inputBuffer[scanPos] >= '0' && inputBuffer[scanPos] <= '9') {
    value = value * 10 + inputBuffer[scanPos] - firstDigitValue;
    scanPos++;
  }
  return value;
}

char outputBuffer[1500000];
int outputLen;

void flushOutput() {
  fwrite(outputBuffer, 1, outputLen, stdout);
  outputLen = 0;
}

void appendInt(int value) {
  char digits[12];
  int digitCount = 0;
  if (value == 0) {
    digits[digitCount++] = '0';
  } else {
    while (value > 0) {
      digits[digitCount++] = '0' + (value % 10);
      value /= 10;
    }
  }
  for (int i = digitCount - 1; i >= 0; i--) {
    outputBuffer[outputLen++] = digits[i];
    if (outputLen >= flushBlockBytes) flushOutput();
  }
}

int cowPreference[1001][21];
int barnCapacity[21];
int cowCount, barnCount;

bool canAssign(int lowRank, int highRank) {
  int nodeCount = 1 + cowCount + barnCount + 1;
  int source = 0;
  int sink = nodeCount - 1;
  Dinic dinic(nodeCount);
  for (int cow = 0; cow < cowCount; cow++) {
    dinic.addEdge(source, 1 + cow, 1);
    for (int rank = lowRank; rank <= highRank; rank++) {
      int barnIndex = cowPreference[cow][rank - 1] - 1;
      dinic.addEdge(1 + cow, 1 + cowCount + barnIndex, 1);
    }
  }
  for (int barn = 0; barn < barnCount; barn++) {
    dinic.addEdge(1 + cowCount + barn, sink, barnCapacity[barn]);
  }
  return dinic.maxFlow(source, sink) == cowCount;
}

int main() {
  inputLen = fread(inputBuffer, 1, sizeof(inputBuffer), stdin);
  scanPos = 0;
  cowCount = nextInt();
  barnCount = nextInt();
  for (int cow = 0; cow < cowCount; cow++) {
    for (int rank = 0; rank < barnCount; rank++) {
      cowPreference[cow][rank] = nextInt();
    }
  }
  for (int barn = 0; barn < barnCount; barn++) {
    barnCapacity[barn] = nextInt();
  }
  int lowRange = 0;
  int highRange = barnCount;
  while (lowRange < highRange) {
    int midRange = (lowRange + highRange) / 2;
    bool feasible = false;
    for (int start = 1; start + midRange - 1 <= barnCount; start++) {
      if (canAssign(start, start + midRange - 1)) {
        feasible = true;
        break;
      }
    }
    if (feasible) {
      highRange = midRange;
    } else {
      lowRange = midRange + 1;
    }
  }
  appendInt(lowRange);
  outputBuffer[outputLen++] = '\n';
  flushOutput();
  return 0;
}