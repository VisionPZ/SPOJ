#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <utility>
#include <vector>

int main() {
  int n = 0;
  int m = 0;
  if (std::scanf("%d %d", &n, &m) != 2) return 0;
  if (n <= 0) return 0;
  std::vector<std::vector<int>> adj(static_cast<size_t>(n));
  std::vector<std::vector<int>> radj(static_cast<size_t>(n));
  for (int i = 0; i < m; i++) {
    int a = 0;
    int b = 0;
    if (std::scanf("%d %d", &a, &b) != 2) return 0;
    adj[static_cast<size_t>(a - 1)].push_back(b - 1);
    radj[static_cast<size_t>(b - 1)].push_back(a - 1);
  }
  std::vector<char> seen(static_cast<size_t>(n), 0);
  std::vector<int> order;
  order.reserve(static_cast<size_t>(n));
  for (int start = 0; start < n; start++) {
    if (seen[static_cast<size_t>(start)]) continue;
    seen[static_cast<size_t>(start)] = 1;
    std::vector<std::pair<int, size_t>> stack;
    stack.push_back(std::make_pair(start, size_t{0}));
    while (!stack.empty()) {
      int v = stack.back().first;
      size_t &edge = stack.back().second;
      if (edge < adj[static_cast<size_t>(v)].size()) {
        int next = adj[static_cast<size_t>(v)][edge++];
        if (!seen[static_cast<size_t>(next)]) {
          seen[static_cast<size_t>(next)] = 1;
          stack.push_back(std::make_pair(next, size_t{0}));
        }
      } else {
        order.push_back(v);
        stack.pop_back();
      }
    }
  }
  std::vector<int> comp(static_cast<size_t>(n), -1);
  int compCount = 0;
  for (int index = n - 1; index >= 0; index--) {
    int start = order[static_cast<size_t>(index)];
    if (comp[static_cast<size_t>(start)] != -1) continue;
    comp[static_cast<size_t>(start)] = compCount;
    std::vector<int> stack;
    stack.push_back(start);
    while (!stack.empty()) {
      int v = stack.back();
      stack.pop_back();
      for (int next : radj[static_cast<size_t>(v)]) {
        if (comp[static_cast<size_t>(next)] == -1) {
          comp[static_cast<size_t>(next)] = compCount;
          stack.push_back(next);
        }
      }
    }
    compCount++;
  }
  std::vector<std::vector<int>> dag(static_cast<size_t>(compCount));
  for (int v = 0; v < n; v++) {
    for (int next : adj[static_cast<size_t>(v)]) {
      int from = comp[static_cast<size_t>(v)];
      int to = comp[static_cast<size_t>(next)];
      if (from != to) dag[static_cast<size_t>(from)].push_back(to);
    }
  }
  for (std::vector<int> &succ : dag) {
    std::sort(succ.begin(), succ.end());
    succ.erase(std::unique(succ.begin(), succ.end()), succ.end());
  }
  int words = (n + 63) / 64;
  std::vector<std::vector<uint64_t>> reach(
      static_cast<size_t>(compCount),
      std::vector<uint64_t>(static_cast<size_t>(words), 0));
  for (int v = 0; v < n; v++) {
    reach[static_cast<size_t>(comp[static_cast<size_t>(v)])]
         [static_cast<size_t>(v / 64)] |= uint64_t{1} << (v % 64);
  }
  int best = 0;
  for (int c = compCount - 1; c >= 0; c--) {
    for (int succ : dag[static_cast<size_t>(c)]) {
      for (int w = 0; w < words; w++) {
        reach[static_cast<size_t>(c)][static_cast<size_t>(w)] |=
            reach[static_cast<size_t>(succ)][static_cast<size_t>(w)];
      }
    }
    int count = 0;
    for (uint64_t word : reach[static_cast<size_t>(c)]) {
      count += __builtin_popcountll(word);
    }
    if (count > best) best = count;
  }
  std::printf("%d\n", best);
  return 0;
}
