#include <cstdio>
#include <functional>
#include <queue>
#include <utility>
#include <vector>

constexpr int kNodeCount = 501;
constexpr int kInfinity = 1000000000;

int main() {
  int edgeCount;
  if (std::scanf("%d", &edgeCount) != 1) return 0;
  std::vector<std::vector<std::pair<int, int>>> adjacency(kNodeCount);
  for (int index = 0; index < edgeCount; index++) {
    int first = 0;
    int second = 0;
    int cost = 0;
    if (std::scanf("%d %d %d", &first, &second, &cost) != 3) return 0;
    adjacency[first].push_back({second, cost});
    adjacency[second].push_back({first, cost});
  }
  int source = 0;
  if (std::scanf("%d", &source) != 1) return 0;
  std::vector<int> distance(kNodeCount, kInfinity);
  distance[source] = 0;
  using Entry = std::pair<int, int>;
  std::priority_queue<Entry, std::vector<Entry>, std::greater<Entry>> pending;
  pending.push({0, source});
  while (!pending.empty()) {
    Entry current = pending.top();
    pending.pop();
    if (current.first > distance[current.second]) continue;
    for (const Entry &edge : adjacency[current.second]) {
      int candidate = current.first + edge.second;
      if (candidate < distance[edge.first]) {
        distance[edge.first] = candidate;
        pending.push({candidate, edge.first});
      }
    }
  }
  int queryCount;
  if (std::scanf("%d", &queryCount) != 1) return 0;
  for (int index = 0; index < queryCount; index++) {
    int target = 0;
    if (std::scanf("%d", &target) != 1) return 0;
    if (distance[target] == kInfinity) {
      std::printf("NO PATH\n");
    } else {
      std::printf("%d\n", distance[target]);
    }
  }
  return 0;
}
