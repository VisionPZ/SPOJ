#include <algorithm>
#include <cstdio>
#include <queue>
#include <vector>

struct Arc {
  int to;
  int capacity;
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

static int pushFlow(int node, int sink, int limit) {
  if (node == sink) return limit;
  for (int &index = next[node]; index < static_cast<int>(adjacency[node].size()); index++) {
    Arc &arc = adjacency[node][index];
    if (arc.capacity <= 0 || level[arc.to] != level[node] + 1) continue;
    const int pushed = pushFlow(arc.to, sink, std::min(limit, arc.capacity));
    if (pushed > 0) {
      arc.capacity -= pushed;
      adjacency[arc.to][arc.reverse].capacity += pushed;
      return pushed;
    }
  }
  return 0;
}

int main() {
  int people;
  if (std::scanf("%d", &people) != 1) return 0;
  const int source = people;
  const int sink = people + 1;
  adjacency.assign(people + 2, {});
  for (int index = 0; index < people; index++) {
    int cost;
    if (std::scanf("%d", &cost) != 1) return 0;
    adjacency[source].push_back({index, cost, static_cast<int>(adjacency[index].size())});
    adjacency[index].push_back({source, 0, static_cast<int>(adjacency[source].size()) - 1});
  }
  for (int index = 0; index < people; index++) {
    int cost;
    if (std::scanf("%d", &cost) != 1) return 0;
    adjacency[index].push_back({sink, cost, static_cast<int>(adjacency[sink].size())});
    adjacency[sink].push_back({index, 0, static_cast<int>(adjacency[index].size()) - 1});
  }
  for (int first = 0; first < people; first++) {
    for (int second = 0; second < people; second++) {
      int cost;
      if (std::scanf("%d", &cost) != 1) return 0;
      if (second <= first || cost <= 0) continue;
      adjacency[first].push_back({second, cost, static_cast<int>(adjacency[second].size())});
      adjacency[second].push_back({first, cost, static_cast<int>(adjacency[first].size()) - 1});
    }
  }
  level.assign(people + 2, -1);
  next.assign(people + 2, 0);
  int total = 0;
  while (buildLevels(source, sink)) {
    std::fill(next.begin(), next.end(), 0);
    while (true) {
      const int pushed = pushFlow(source, sink, 1000000000);
      if (pushed == 0) break;
      total += pushed;
    }
  }
  std::printf("%d\n", total);
  return 0;
}
