#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int n;
  if (std::scanf("%d", &n) != 1) return 0;
  std::vector<std::vector<int>> adj(static_cast<std::size_t>(n) + 1);
  for (int i = 0; i < n - 1; i++) {
    int u, v;
    if (std::scanf("%d %d", &u, &v) != 2) return 0;
    adj[u].push_back(v);
    adj[v].push_back(u);
  }
  int root;
  if (std::scanf("%d", &root) != 1) return 0;
  std::vector<int> parent(static_cast<std::size_t>(n) + 1, 0);
  std::vector<int> order;
  order.reserve(static_cast<std::size_t>(n));
  std::vector<int> stack;
  stack.reserve(static_cast<std::size_t>(n));
  parent[root] = -1;
  stack.push_back(root);
  while (!stack.empty()) {
    int v = stack.back();
    stack.pop_back();
    order.push_back(v);
    for (int u : adj[v]) {
      if (u == parent[v]) continue;
      parent[u] = v;
      stack.push_back(u);
    }
  }
  std::vector<int> height(static_cast<std::size_t>(n) + 1, 0);
  std::vector<int> diameter(static_cast<std::size_t>(n) + 1, 0);
  for (int index = static_cast<int>(order.size()) - 1; index >= 0; index--) {
    int v = order[index];
    int best = -1;
    int second = -1;
    int bestDiameter = 0;
    for (int u : adj[v]) {
      if (parent[u] != v) continue;
      bestDiameter = std::max(bestDiameter, diameter[u]);
      int candidate = height[u] + 1;
      if (candidate > best) {
        second = best;
        best = candidate;
      } else if (candidate > second) {
        second = candidate;
      }
    }
    int through = best < 0 ? 0 : best;
    if (second >= 0) through = best + second;
    diameter[v] = std::max(bestDiameter, through);
    height[v] = best < 0 ? 0 : best;
  }
  int q;
  if (std::scanf("%d", &q) != 1) return 0;
  for (int i = 0; i < q; i++) {
    int s;
    if (std::scanf("%d", &s) != 1) return 0;
    std::printf("%d\n", diameter[s]);
  }
  return 0;
}
