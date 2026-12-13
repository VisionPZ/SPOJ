#include <cstdio>
#include <utility>
#include <vector>

struct Fenwick {
  int size;
  std::vector<int> tree;
  explicit Fenwick(int n) : size(n), tree(static_cast<size_t>(n) + 1, 0) {}
  void add(int index, int delta) {
    for (; index <= size; index += index & -index) tree[index] += delta;
  }
  int prefix(int index) const {
    int sum = 0;
    for (; index > 0; index -= index & -index) sum += tree[index];
    return sum;
  }
};

int main() {
  int n = 0;
  int m = 0;
  while (std::scanf("%d %d", &n, &m) == 2) {
    if (n < 2) break;
    std::vector<std::vector<int>> adjacency(static_cast<size_t>(n) + 1);
    for (int i = 0; i < n - 1; i++) {
      int a = 0;
      int b = 0;
      if (std::scanf("%d %d", &a, &b) != 2) return 0;
      adjacency[a].push_back(b);
      adjacency[b].push_back(a);
    }
    std::vector<int> parent(n + 1, 0);
    std::vector<int> depth(n + 1, 0);
    std::vector<int> tin(n + 1, 0);
    std::vector<int> tout(n + 1, 0);
    int timer = 0;
    std::vector<std::pair<int, int>> pending;
    pending.reserve(2 * static_cast<size_t>(n));
    pending.push_back(std::make_pair(1, 0));
    while (!pending.empty()) {
      std::pair<int, int> top = pending.back();
      pending.pop_back();
      int node = top.first;
      if (top.second == 0) {
        tin[node] = ++timer;
        pending.push_back(std::make_pair(node, 1));
        for (size_t i = 0; i < adjacency[node].size(); i++) {
          int neighbor = adjacency[node][i];
          if (neighbor != parent[node]) {
            parent[neighbor] = node;
            depth[neighbor] = depth[node] + 1;
            pending.push_back(std::make_pair(neighbor, 0));
          }
        }
      } else {
        tout[node] = timer;
      }
    }
    int levels = 1;
    while ((1 << levels) <= n) levels++;
    std::vector<std::vector<int>> jump(static_cast<size_t>(levels),
                                      std::vector<int>(n + 1, 0));
    for (int v = 1; v <= n; v++) jump[0][v] = parent[v];
    for (int k = 1; k < levels; k++)
      for (int v = 1; v <= n; v++) jump[k][v] = jump[k - 1][jump[k - 1][v]];
    Fenwick fenwick(n);
    for (int i = 0; i < m; i++) {
      char operation = 0;
      int a = 0;
      int b = 0;
      if (std::scanf(" %c %d %d", &operation, &a, &b) != 3) return 0;
      if (operation == 'P') {
        int x = a;
        int y = b;
        if (depth[x] < depth[y]) std::swap(x, y);
        int difference = depth[x] - depth[y];
        for (int k = 0; k < levels; k++)
          if ((difference >> k) & 1) x = jump[k][x];
        int common = x;
        if (x != y) {
          for (int k = levels - 1; k >= 0; k--) {
            if (jump[k][x] != jump[k][y]) {
              x = jump[k][x];
              y = jump[k][y];
            }
          }
          common = parent[x];
        }
        fenwick.add(tin[a], 1);
        fenwick.add(tin[b], 1);
        fenwick.add(tin[common], -2);
      } else {
        int child = depth[a] >= depth[b] ? a : b;
        std::printf("%d\n", fenwick.prefix(tout[child]) - fenwick.prefix(tin[child] - 1));
      }
    }
  }
  return 0;
}
