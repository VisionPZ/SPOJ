#include <algorithm>
#include <cstdio>

namespace fastio {
constexpr int bufferSize = 1 << 20;
char inputBuffer[bufferSize];
int inputPosition = 0;
int inputLength = 0;

int readChar() {
  if (inputPosition == inputLength) {
    inputLength = static_cast<int>(std::fread(inputBuffer, 1, bufferSize, stdin));
    inputPosition = 0;
    if (inputLength <= 0) return -1;
  }
  return static_cast<unsigned char>(inputBuffer[inputPosition++]);
}

int readInt() {
  int c = readChar();
  while (c != -1 && (c < '0' || c > '9')) c = readChar();
  if (c == -1) return -1;
  int value = 0;
  while (c >= '0' && c <= '9') {
    value = value * 10 + (c - '0');
    c = readChar();
  }
  return value;
}

char outputBuffer[bufferSize];
int outputLength = 0;

void flush() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

void writeChar(char c) {
  if (outputLength == bufferSize) flush();
  outputBuffer[outputLength++] = c;
}

void writeText(const char* text) {
  while (*text != '\0') writeChar(*text++);
}

void writeInt(int value) {
  char digits[12];
  int length = 0;
  if (value == 0) digits[length++] = '0';
  while (value > 0) {
    digits[length++] = static_cast<char>('0' + value % 10);
    value /= 10;
  }
  while (length > 0) writeChar(digits[--length]);
}
}

constexpr int maximumNodes = 700;
constexpr int maximumEdges = maximumNodes * (maximumNodes - 1) / 2;

int firstEdge[maximumNodes + 1];
int edgeTo[2 * maximumEdges];
int edgeNext[2 * maximumEdges];
int edgeOrigin[2 * maximumEdges];
int edgeTotal;

int discovery[maximumNodes + 1];
int low[maximumNodes + 1];
int timer;
bool isBridge[maximumEdges];
int edgeFirst[maximumEdges];
int edgeSecond[maximumEdges];
struct Pair {
  int first;
  int second;
};

Pair pairs[maximumEdges];

void addEdge(int from, int to, int id) {
  edgeTo[edgeTotal] = to;
  edgeOrigin[edgeTotal] = id;
  edgeNext[edgeTotal] = firstEdge[from];
  firstEdge[from] = edgeTotal++;
}

void findBridges(int node, int parentEdge) {
  discovery[node] = low[node] = ++timer;
  for (int edge = firstEdge[node]; edge != -1; edge = edgeNext[edge]) {
    int next = edgeTo[edge];
    if (edgeOrigin[edge] == parentEdge) continue;
    if (discovery[next] != 0) {
      if (discovery[next] < low[node]) low[node] = discovery[next];
    } else {
      findBridges(next, edgeOrigin[edge]);
      if (low[next] < low[node]) low[node] = low[next];
      if (low[next] > discovery[node]) isBridge[edgeOrigin[edge]] = true;
    }
  }
}

int main() {
  int caseCount = fastio::readInt();
  if (caseCount < 0) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int nodeCount = fastio::readInt();
    int edgeCount = fastio::readInt();
    for (int node = 1; node <= nodeCount; node++) firstEdge[node] = -1;
    edgeTotal = 0;
    for (int id = 0; id < edgeCount; id++) {
      int first = fastio::readInt();
      int second = fastio::readInt();
      edgeFirst[id] = first;
      edgeSecond[id] = second;
      isBridge[id] = false;
      addEdge(first, second, id);
      addEdge(second, first, id);
    }
    timer = 0;
    for (int node = 1; node <= nodeCount; node++) discovery[node] = 0;
    for (int node = 1; node <= nodeCount; node++)
      if (discovery[node] == 0) findBridges(node, -1);
    int bridgeCount = 0;
    for (int id = 0; id < edgeCount; id++) bridgeCount += isBridge[id] ? 1 : 0;
    fastio::writeText("Caso #");
    fastio::writeInt(caseIndex);
    fastio::writeChar('\n');
    if (bridgeCount == 0) {
      fastio::writeText("Sin bloqueos\n");
      continue;
    }
    int pairCount = 0;
    for (int id = 0; id < edgeCount; id++) {
      if (!isBridge[id]) continue;
      int first = edgeFirst[id];
      int second = edgeSecond[id];
      if (first > second) std::swap(first, second);
      pairs[pairCount].first = first;
      pairs[pairCount].second = second;
      pairCount++;
    }
    std::sort(pairs, pairs + pairCount, [](const Pair& left, const Pair& right) {
      return left.first != right.first ? left.first < right.first : left.second < right.second;
    });
    fastio::writeInt(pairCount);
    fastio::writeChar('\n');
    for (int index = 0; index < pairCount; index++) {
      fastio::writeInt(pairs[index].first);
      fastio::writeChar(' ');
      fastio::writeInt(pairs[index].second);
      fastio::writeChar('\n');
    }
  }
  fastio::flush();
  return 0;
}
