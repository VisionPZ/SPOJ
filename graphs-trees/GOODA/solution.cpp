#include <cstdio>

static const int MAX_N = 1000000;
static const int MAX_M = 1000000;

static char chunk[1 << 16];
static int chunkLength = 0;
static int chunkPosition = 0;

static int nextChar() {
  if (chunkPosition == chunkLength) {
    chunkLength = static_cast<int>(std::fread(chunk, 1, sizeof(chunk), stdin));
    chunkPosition = 0;
    if (chunkLength <= 0) return -1;
  }
  return chunk[chunkPosition++];
}

static int nextInt() {
  int c = nextChar();
  while (c != -1 && (c < '0' || c > '9')) c = nextChar();
  int value = 0;
  while (c >= '0' && c <= '9') {
    value = value * 10 + (c - '0');
    c = nextChar();
  }
  return value;
}

static int head[MAX_N + 1];
static int edgeTo[MAX_M];
static int edgeNext[MAX_M];
static int reverseHead[MAX_N + 1];
static int reverseTo[MAX_M];
static int reverseNext[MAX_M];
static int funValue[MAX_N + 1];
static int component[MAX_N + 1];
static int finishOrder[MAX_N];
static int currentEdge[MAX_N + 1];
static int stackBuffer[MAX_N + 1];
static int componentHead[MAX_N + 1];
static int componentTo[MAX_M];
static int componentNext[MAX_M];
static long long componentWeight[MAX_N + 1];
static long long distance[MAX_N + 1];
static unsigned char visited[MAX_N + 1];

int main() {
  int n = nextInt();
  int m = nextInt();
  int s = nextInt();
  int e = nextInt();
  if (n <= 0 || m < 0) return 0;
  for (int v = 1; v <= n; v++) funValue[v] = nextInt();
  for (int v = 1; v <= n; v++) {
    head[v] = -1;
    reverseHead[v] = -1;
    component[v] = -1;
    visited[v] = 0;
  }
  for (int i = 0; i < m; i++) {
    int a = nextInt();
    int b = nextInt();
    edgeTo[i] = b;
    edgeNext[i] = head[a];
    head[a] = i;
    reverseTo[i] = a;
    reverseNext[i] = reverseHead[b];
    reverseHead[b] = i;
  }
  int orderLength = 0;
  for (int v = 1; v <= n; v++) {
    if (visited[v]) continue;
    visited[v] = 1;
    int top = 0;
    stackBuffer[top++] = v;
    currentEdge[v] = head[v];
    while (top > 0) {
      int u = stackBuffer[top - 1];
      int edge = currentEdge[u];
      while (edge != -1 && visited[edgeTo[edge]]) edge = edgeNext[edge];
      currentEdge[u] = edge;
      if (edge == -1) {
        finishOrder[orderLength++] = u;
        top--;
      } else {
        int w = edgeTo[edge];
        currentEdge[u] = edgeNext[edge];
        visited[w] = 1;
        stackBuffer[top++] = w;
        currentEdge[w] = head[w];
      }
    }
  }
  int componentCount = 0;
  for (int index = orderLength - 1; index >= 0; index--) {
    int v = finishOrder[index];
    if (component[v] != -1) continue;
    component[v] = componentCount;
    int top = 0;
    stackBuffer[top++] = v;
    long long total = 0;
    while (top > 0) {
      int u = stackBuffer[--top];
      total += funValue[u];
      for (int edge = reverseHead[u]; edge != -1; edge = reverseNext[edge]) {
        int w = reverseTo[edge];
        if (component[w] == -1) {
          component[w] = componentCount;
          stackBuffer[top++] = w;
        }
      }
    }
    componentWeight[componentCount] = total;
    componentCount++;
  }
  for (int c = 0; c < componentCount; c++) {
    componentHead[c] = -1;
    distance[c] = -1;
  }
  int componentEdgeCount = 0;
  for (int v = 1; v <= n; v++) {
    int fromComponent = component[v];
    for (int edge = head[v]; edge != -1; edge = edgeNext[edge]) {
      int toComponent = component[edgeTo[edge]];
      if (toComponent == fromComponent) continue;
      componentTo[componentEdgeCount] = toComponent;
      componentNext[componentEdgeCount] = componentHead[fromComponent];
      componentHead[fromComponent] = componentEdgeCount;
      componentEdgeCount++;
    }
  }
  int startComponent = component[s];
  int endComponent = component[e];
  distance[startComponent] = componentWeight[startComponent];
  for (int c = 0; c < componentCount; c++) {
    if (distance[c] < 0) continue;
    for (int edge = componentHead[c]; edge != -1; edge = componentNext[edge]) {
      int d = componentTo[edge];
      long long candidate = distance[c] + componentWeight[d];
      if (candidate > distance[d]) distance[d] = candidate;
    }
  }
  std::printf("%lld\n", distance[endComponent]);
  return 0;
}
