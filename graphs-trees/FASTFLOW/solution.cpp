#include <algorithm>
#include <cstdio>
#include <queue>
#include <vector>

struct Arc {
  int to;
  long long capacity;
  int reverse;
};

static std::vector<std::vector<Arc>> adjacency;
static std::vector<int> level;
static std::vector<int> next;

static bool buildLevels(int source, int sink) {
  std::fill(level.begin(), level.end(), -1);
  level[source] = 0;
  std::queue<int> pending;
  pending.push(source);
  while (!pending.empty()) {
    const int node = pending.front();
    pending.pop();
    for (const Arc &arc : adjacency[node]) {
      if (arc.capacity <= 0 || level[arc.to] != -1) continue;
      level[arc.to] = level[node] + 1;
      pending.push(arc.to);
    }
  }
  return level[sink] != -1;
}

static long long pushFlow(int node, int sink, long long limit) {
  if (node == sink) return limit;
  for (int &index = next[node]; index < static_cast<int>(adjacency[node].size()); index++) {
    Arc &arc = adjacency[node][index];
    if (arc.capacity <= 0 || level[arc.to] != level[node] + 1) continue;
    const long long pushed = pushFlow(arc.to, sink, std::min(limit, arc.capacity));
    if (pushed > 0) {
      arc.capacity -= pushed;
      adjacency[arc.to][arc.reverse].capacity += pushed;
      return pushed;
    }
  }
  return 0;
}

int main() {
  int nodeCount, edgeCount;
  if (std::scanf("%d %d", &nodeCount, &edgeCount) != 2) return 0;
  adjacency.assign(nodeCount + 1, {});
  for (int index = 0; index < edgeCount; index++) {
    int first, second;
    long long capacity;
    if (std::scanf("%d %d %lld", &first, &second, &capacity) != 3) return 0;
    if (first == second) continue;
    adjacency[first].push_back({second, capacity,
                               static_cast<int>(adjacency[second].size())});
    adjacency[second].push_back({first, capacity,
                                static_cast<int>(adjacency[first].size()) - 1});
  }
  level.assign(nodeCount + 1, -1);
  next.assign(nodeCount + 1, 0);
  long long total = 0;
  while (buildLevels(1, nodeCount)) {
    std::fill(next.begin(), next.end(), 0);
    while (true) {
      const long long pushed = pushFlow(1, nodeCount, 1000000000000000000LL);
      if (pushed == 0) break;
      total += pushed;
    }
  }
  std::printf("%lld\n", total);
  return 0;
}
