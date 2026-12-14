#include <algorithm>
#include <cstdio>
#include <vector>

static int parent[1005];

static int findRoot(int node) {
  while (parent[node] != node) {
    parent[node] = parent[parent[node]];
    node = parent[node];
  }
  return node;
}

int main() {
  int n;
  int capacity;
  while (std::scanf("%d %d", &n, &capacity) == 2) {
    if (n == 0 && capacity == 0) break;
    int weight[1005];
    for (int i = 0; i < n; i++) {
      if (std::scanf("%d", &weight[i]) != 1) return 0;
      parent[i] = i;
    }
    for (int i = 0; i < n; i++) {
      int likes;
      if (std::scanf("%d", &likes) != 1) return 0;
      for (int j = 0; j < likes; j++) {
        int other;
        if (std::scanf("%d", &other) != 1) return 0;
        int a = findRoot(i);
        int b = findRoot(other - 1);
        if (a != b) parent[a] = b;
      }
    }
    int componentWeight[1005] = {0};
    int componentSize[1005] = {0};
    for (int i = 0; i < n; i++) {
      int root = findRoot(i);
      componentWeight[root] += weight[i];
      componentSize[root] += 1;
    }
    std::vector<int> best(capacity + 1, -1);
    best[0] = 0;
    for (int i = 0; i < n; i++) {
      if (componentSize[i] == 0) continue;
      int w = componentWeight[i];
      int s = componentSize[i];
      for (int cap = capacity; cap >= w; cap--) {
        if (best[cap - w] >= 0 && best[cap - w] + s > best[cap]) {
          best[cap] = best[cap - w] + s;
        }
      }
    }
    int answer = 0;
    for (int cap = 0; cap <= capacity; cap++) {
      answer = std::max(answer, best[cap]);
    }
    std::printf("%d\n", answer);
  }
  return 0;
}
