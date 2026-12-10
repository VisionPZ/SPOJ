#include <cstdio>
#include <vector>

static std::vector<int> parent;
static std::vector<int> size;

static int find(int node) {
  while (parent[node] != node) {
    parent[node] = parent[parent[node]];
    node = parent[node];
  }
  return node;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int peerCount, edgeCount;
    if (std::scanf("%d %d", &peerCount, &edgeCount) != 2) return 0;
    parent.resize(peerCount);
    size.assign(peerCount, 1);
    for (int index = 0; index < peerCount; index++) parent[index] = index;
    int components = peerCount;
    for (int index = 0; index < edgeCount; index++) {
      int first, second;
      if (std::scanf("%d %d", &first, &second) != 2) return 0;
      int firstRoot = find(first);
      int secondRoot = find(second);
      if (firstRoot == secondRoot) continue;
      if (size[firstRoot] < size[secondRoot]) {
        int swap = firstRoot;
        firstRoot = secondRoot;
        secondRoot = swap;
      }
      parent[secondRoot] = firstRoot;
      size[firstRoot] += size[secondRoot];
      components--;
    }
    std::printf("%d\n", components);
  }
  return 0;
}
