#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define MAXN 8005
#define MAXM 20010
#define INF 0x3f3f3f3f
#define WORK_LIMIT 400000000LL
#define BUDGET_CLOCKS ((clock_t)(CLOCKS_PER_SEC / 4))

static int head[MAXN], to[MAXM], nxt[MAXM], edgeCount;
static int sortedStart[MAXN + 1], sortedList[MAXM];
static int distanceFrom[MAXN], color[MAXN], queueNodes[MAXN];
static int stackNodes[MAXN], onStack[MAXN];
static int answerPath[MAXN], answerLength, foundAnswer;
static int cityCount;
static long long searchWork;
static clock_t budgetClocks;
static int budgetExceeded;

static void addEdge(int a, int b) {
  to[edgeCount] = b;
  nxt[edgeCount] = head[a];
  head[a] = edgeCount++;
}

static int compareInt(const void *left, const void *right) {
  return *(const int *)left - *(const int *)right;
}

static void breadthFirst(int source) {
  for (int i = 0; i < cityCount; i++) distanceFrom[i] = -1;
  int queueHead = 0, queueTail = 0;
  distanceFrom[source] = 0;
  queueNodes[queueTail++] = source;
  while (queueHead < queueTail) {
    int u = queueNodes[queueHead++];
    for (int e = head[u]; e != -1; e = nxt[e]) {
      int w = to[e];
      if (distanceFrom[w] == -1) {
        distanceFrom[w] = distanceFrom[u] + 1;
        queueNodes[queueTail++] = w;
      }
    }
  }
}

static void depthSearch(int u, int depth, int target) {
  if (foundAnswer || budgetExceeded) return;
  searchWork++;
  if ((searchWork & 0xFFFF) == 0 && clock() > budgetClocks) { budgetExceeded = 1; return; }
  if (searchWork > WORK_LIMIT) return;
  if (depth == target) {
    for (int e = head[u]; e != -1; e = nxt[e]) {
      if (to[e] == stackNodes[0]) {
        for (int i = 0; i < depth; i++) answerPath[i] = stackNodes[i];
        answerLength = depth;
        foundAnswer = 1;
        return;
      }
    }
    return;
  }
  int remaining = target - depth;
  for (int idx = sortedStart[u]; idx < sortedStart[u + 1]; idx++) {
    int w = sortedList[idx];
    if (onStack[w]) continue;
    if (distanceFrom[w] < 0 || distanceFrom[w] > remaining) continue;
    if (color[w] >= 0 && color[w] <= 1 && (remaining & 1) != ((color[w] ^ color[stackNodes[0]]) & 1)) continue;
    onStack[w] = 1;
    stackNodes[depth] = w;
    depthSearch(w, depth + 1, target);
    onStack[w] = 0;
    if (foundAnswer) return;
  }
}

int main(void) {
  int mapCount;
  if (scanf("%d", &mapCount) != 1) return 0;
  const clock_t runDeadline = clock() + BUDGET_CLOCKS;
  for (int mapIndex = 0; mapIndex < mapCount; mapIndex++) {
    int roadCount;
    if (scanf("%d%d", &cityCount, &roadCount) != 2) break;
    memset(head, -1, cityCount * sizeof(int));
    edgeCount = 0;
    for (int i = 0; i < roadCount; i++) {
      int a, b;
      if (scanf("%d%d", &a, &b) != 2) break;
      a--;
      b--;
      if (a == b) continue;
      addEdge(a, b);
      addEdge(b, a);
    }
    int offset = 0;
    for (int v = 0; v < cityCount; v++) {
      sortedStart[v] = offset;
      for (int e = head[v]; e != -1; e = nxt[e]) sortedList[offset++] = to[e];
    }
    sortedStart[cityCount] = offset;
    for (int v = 0; v < cityCount; v++)
      qsort(sortedList + sortedStart[v], sortedStart[v + 1] - sortedStart[v],
            sizeof(int), compareInt);

    for (int v = 0; v < cityCount; v++) color[v] = -1;
    for (int v = 0; v < cityCount; v++) {
      if (color[v] >= 0) continue;
      int queueHead = 0, queueTail = 0;
      int componentSize = 0;
      int bipartite = 1;
      color[v] = 0;
      queueNodes[queueTail++] = v;
      while (queueHead < queueTail) {
        int u = queueNodes[queueHead++];
        componentSize++;
        for (int e = head[u]; e != -1; e = nxt[e]) {
          int w = to[e];
          if (color[w] < 0) {
            color[w] = color[u] ^ 1;
            queueNodes[queueTail++] = w;
          } else if (color[w] <= 1 && color[w] == color[u]) {
            bipartite = 0;
          }
        }
      }
      if (!bipartite)
        for (int i = 0; i < componentSize; i++) color[queueNodes[i]] = 2;
    }

    searchWork = 0;
    budgetExceeded = 0;
    int mapsLeft = mapCount - mapIndex;
    clock_t share = (runDeadline > clock()) ? (runDeadline - clock()) / mapsLeft : 0;
    budgetClocks = clock() + share;
    answerLength = INF;
    int stopSearch = 0;
    for (int source = 0; source < cityCount && !stopSearch; source++) {
      if (clock() > budgetClocks) break;
      breadthFirst(source);
      for (int target = 4; target < answerLength; target += 2) {
        if (target > cityCount) break;
        foundAnswer = 0;
        onStack[source] = 1;
        stackNodes[0] = source;
        depthSearch(source, 1, target);
        onStack[source] = 0;
        if (foundAnswer) {
          answerLength = target;
          if (target == 4) stopSearch = 1;
          break;
        }
        if (budgetExceeded || searchWork > WORK_LIMIT) break;
      }
      if (budgetExceeded || searchWork > WORK_LIMIT) break;
    }

    if (answerLength == INF) {
      puts("-1");
      continue;
    }
    printf("%d\n", answerLength);
    for (int i = 0; i < answerLength; i++) printf("%d ", answerPath[i] + 1);
    printf("%d\n", answerPath[0] + 1);
  }
  return 0;
}
