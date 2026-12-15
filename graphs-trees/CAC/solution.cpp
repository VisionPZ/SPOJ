#include <cstdio>
#include <vector>

static std::vector<int> adjacency[82];
static int edgeFirst[121];
static int edgeSecond[121];
static int depthOf[82];
static int parentEdgeOf[82];
static bool seen[82];
static unsigned int limbs[8];
static int limbCount;
static int reached;

static void multiply(int factor) {
  unsigned long long carry = 0;
  for (int index = 0; index < limbCount; index++) {
    unsigned long long value =
        static_cast<unsigned long long>(limbs[index]) * static_cast<unsigned int>(factor) + carry;
    limbs[index] = static_cast<unsigned int>(value % 1000000000ULL);
    carry = value / 1000000000ULL;
  }
  while (carry > 0) {
    limbs[limbCount++] = static_cast<unsigned int>(carry % 1000000000ULL);
    carry /= 1000000000ULL;
  }
}

static void dfs(int u) {
  seen[u] = true;
  reached++;
  for (int id : adjacency[u]) {
    int v = edgeFirst[id] == u ? edgeSecond[id] : edgeFirst[id];
    if (!seen[v]) {
      depthOf[v] = depthOf[u] + 1;
      parentEdgeOf[v] = id;
      dfs(v);
    } else if (id != parentEdgeOf[u] && depthOf[v] < depthOf[u]) {
      multiply(depthOf[u] - depthOf[v] + 1);
    }
  }
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int vertexCount, edgeCount;
    if (std::scanf("%d %d", &vertexCount, &edgeCount) != 2) return 0;
    for (int vertex = 1; vertex <= vertexCount; vertex++) {
      adjacency[vertex].clear();
      seen[vertex] = false;
      depthOf[vertex] = 0;
      parentEdgeOf[vertex] = -1;
    }
    for (int index = 0; index < edgeCount; index++) {
      int first, second;
      if (std::scanf("%d %d", &first, &second) != 2) return 0;
      edgeFirst[index] = first;
      edgeSecond[index] = second;
      adjacency[first].push_back(index);
      adjacency[second].push_back(index);
    }
    limbCount = 1;
    limbs[0] = 1;
    reached = 0;
    dfs(1);
    std::printf("Case %d: ", caseIndex);
    if (reached != vertexCount) {
      std::printf("0\n");
    } else {
      std::printf("%u", limbs[limbCount - 1]);
      for (int index = limbCount - 2; index >= 0; index--) {
        std::printf("%09u", limbs[index]);
      }
      std::printf("\n");
    }
  }
  return 0;
}
