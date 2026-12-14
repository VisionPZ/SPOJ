#include <cstdio>
#include <vector>

int main() {
  int n = 0;
  int m = 0;
  if (std::scanf("%d %d", &n, &m) != 2) return 0;
  std::vector<int> head(n + 1, -1);
  std::vector<int> to(2 * m);
  std::vector<int> next(2 * m);
  int edgeCount = 0;
  for (int index = 0; index < m; index++) {
    int a = 0;
    int b = 0;
    if (std::scanf("%d %d", &a, &b) != 2) return 0;
    to[edgeCount] = b;
    next[edgeCount] = head[a];
    head[a] = edgeCount++;
    to[edgeCount] = a;
    next[edgeCount] = head[b];
    head[b] = edgeCount++;
  }
  std::vector<int> tin(n + 1, -1);
  std::vector<int> low(n + 1, 0);
  std::vector<int> parent(n + 1, 0);
  std::vector<int> parentEdge(n + 1, -1);
  std::vector<int> cursor(n + 1, 0);
  std::vector<unsigned char> bridge(static_cast<size_t>(2 * m), 0);
  std::vector<int> stack;
  stack.reserve(n);
  int timer = 0;
  for (int start = 1; start <= n; start++) {
    if (tin[start] != -1) continue;
    tin[start] = timer;
    low[start] = timer;
    timer++;
    cursor[start] = head[start];
    stack.push_back(start);
    while (!stack.empty()) {
      int v = stack.back();
      int e = cursor[v];
      if (e != -1) {
        cursor[v] = next[e];
        if (e == (parentEdge[v] ^ 1)) continue;
        int u = to[e];
        if (tin[u] == -1) {
          parent[u] = v;
          parentEdge[u] = e;
          tin[u] = timer;
          low[u] = timer;
          timer++;
          cursor[u] = head[u];
          stack.push_back(u);
        } else if (tin[u] < low[v]) {
          low[v] = tin[u];
        }
      } else {
        stack.pop_back();
        int p = parent[v];
        if (p != 0) {
          if (low[v] > tin[p]) bridge[parentEdge[v]] = 1;
          if (low[v] < low[p]) low[p] = low[v];
        }
      }
    }
  }
  std::vector<int> dsu(n + 1, -1);
  for (int index = 0; index < m; index++) {
    if (bridge[2 * index] || bridge[2 * index + 1]) continue;
    int a = to[2 * index];
    int b = to[2 * index + 1];
    while (dsu[a] >= 0) {
      if (dsu[dsu[a]] >= 0) dsu[a] = dsu[dsu[a]];
      a = dsu[a];
    }
    while (dsu[b] >= 0) {
      if (dsu[dsu[b]] >= 0) dsu[b] = dsu[dsu[b]];
      b = dsu[b];
    }
    if (a == b) continue;
    if (dsu[a] > dsu[b]) {
      int temporary = a;
      a = b;
      b = temporary;
    }
    dsu[a] += dsu[b];
    dsu[b] = a;
  }
  long long totalPairs = static_cast<long long>(n) * (n - 1) / 2;
  long long samePairs = 0;
  for (int v = 1; v <= n; v++) {
    if (dsu[v] < 0) {
      long long size = -static_cast<long long>(dsu[v]);
      samePairs += size * (size - 1) / 2;
    }
  }
  if (totalPairs == 0) {
    std::printf("0.00000\n");
    return 0;
  }
  double answer = static_cast<double>(totalPairs - samePairs) /
                  static_cast<double>(totalPairs);
  std::printf("%.5f\n", answer);
  return 0;
}
