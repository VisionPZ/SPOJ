#include <cstdio>
#include <cstring>
#include <queue>
#include <algorithm>

const int maxNodes = 502;
const int maxEdges = 30010;
const int infinite = 1 << 29;

int nodeCount;
int edgeCount;
int totalArcs;
int firstArc[maxNodes];
int toNode[maxEdges];
int nextArc[maxEdges];
int arcCapacity[maxEdges];
int nodeLevel[maxNodes];
int currentArc[maxNodes];
int edgeFirst[3010];
int edgeSecond[3010];
int knownNode[510];
int knownMark[510];
int finalMark[maxNodes];

void addArc(int source, int target, int capacity) {
  toNode[totalArcs] = target;
  arcCapacity[totalArcs] = capacity;
  nextArc[totalArcs] = firstArc[source];
  firstArc[source] = totalArcs;
  totalArcs += 1;
}

void addUndirectedEdge(int u, int v, int capacity) {
  addArc(u, v, capacity);
  addArc(v, u, capacity);
}

int breadthFirstSearch(int source, int sink) {
  std::queue<int> bfsQueue;
  memset(nodeLevel, -1, sizeof(nodeLevel));
  nodeLevel[source] = 0;
  bfsQueue.push(source);
  while (!bfsQueue.empty()) {
    int current = bfsQueue.front();
    bfsQueue.pop();
    for (int arcIndex = firstArc[current]; arcIndex != -1; arcIndex = nextArc[arcIndex]) {
      int next = toNode[arcIndex];
      if (arcCapacity[arcIndex] > 0 && nodeLevel[next] == -1) {
        nodeLevel[next] = nodeLevel[current] + 1;
        bfsQueue.push(next);
      }
    }
  }
  return nodeLevel[sink] != -1;
}

int depthFirstSearch(int current, int sink, int incomingFlow) {
  if (current == sink) return incomingFlow;
  for (int &arcIndex = currentArc[current]; arcIndex != -1; arcIndex = nextArc[arcIndex]) {
    int next = toNode[arcIndex];
    if (arcCapacity[arcIndex] > 0 && nodeLevel[next] == nodeLevel[current] + 1) {
      int pushed = depthFirstSearch(next, sink, std::min(incomingFlow, arcCapacity[arcIndex]));
      if (pushed > 0) {
        arcCapacity[arcIndex] -= pushed;
        arcCapacity[arcIndex ^ 1] += pushed;
        return pushed;
      }
    }
  }
  return 0;
}

int dinicMaximumFlow(int source, int sink) {
  int totalFlow = 0;
  while (breadthFirstSearch(source, sink)) {
    memcpy(currentArc, firstArc, sizeof(currentArc));
    while (true) {
      int pushed = depthFirstSearch(source, sink, infinite);
      if (pushed == 0) break;
      totalFlow += pushed;
    }
  }
  return totalFlow;
}

void findReachable(int current, int bitValue) {
  if (finalMark[current] & (1 << bitValue)) return;
  finalMark[current] |= (1 << bitValue);
  for (int arcIndex = firstArc[current]; arcIndex != -1; arcIndex = nextArc[arcIndex]) {
    if (arcCapacity[arcIndex] > 0) {
      findReachable(toNode[arcIndex], bitValue);
    }
  }
}

int readInt() {
  int result = 0;
  int character = getchar();
  while (character < '0' || character > '9') character = getchar();
  while (character >= '0' && character <= '9') {
    result = result * 10 + (character - '0');
    character = getchar();
  }
  return result;
}

int main() {
  int testCount = readInt();
  while (testCount--) {
    nodeCount = readInt();
    edgeCount = readInt();
    for (int i = 0; i < edgeCount; ++i) {
      edgeFirst[i] = readInt();
      edgeSecond[i] = readInt();
    }
    int knownCount = readInt();
    for (int i = 0; i < knownCount; ++i) {
      knownNode[i] = readInt();
      knownMark[i] = readInt();
    }
    memset(finalMark, 0, sizeof(finalMark));
    int source = 0;
    int sink = nodeCount + 1;
    for (int bit = 0; bit < 31; ++bit) {
      memset(firstArc, -1, sizeof(firstArc));
      totalArcs = 0;
      for (int i = 0; i < edgeCount; ++i) {
        addUndirectedEdge(edgeFirst[i], edgeSecond[i], 1);
      }
      for (int i = 0; i < knownCount; ++i) {
        int nodeIndex = knownNode[i];
        if (knownMark[i] & (1 << bit)) {
          addArc(source, nodeIndex, infinite);
          addArc(nodeIndex, source, 0);
        } else {
          addArc(nodeIndex, sink, infinite);
          addArc(sink, nodeIndex, 0);
        }
      }
      dinicMaximumFlow(source, sink);
      findReachable(source, bit);
    }
    for (int i = 1; i <= nodeCount; ++i) {
      printf("%d\n", finalMark[i]);
    }
  }
  return 0;
}