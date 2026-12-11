#include <cstdio>
#include <queue>
#include <utility>
#include <vector>

static std::pair<int, int> farthest(const std::vector<std::vector<int>> &adjacency,
                                    int source) {
  std::vector<int> distance(adjacency.size(), -1);
  std::queue<int> pending;
  distance[source] = 0;
  pending.push(source);
  int best = source;
  while (!pending.empty()) {
    const int node = pending.front();
    pending.pop();
    if (distance[node] > distance[best]) best = node;
    for (const int next : adjacency[node]) {
      if (distance[next] != -1) continue;
      distance[next] = distance[node] + 1;
      pending.push(next);
    }
  }
  return {best, distance[best]};
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int nodeCount;
    if (std::scanf("%d", &nodeCount) != 1) return 0;
    std::vector<std::vector<int>> adjacency(nodeCount);
    for (int index = 0; index < nodeCount - 1; index++) {
      int first, second;
      if (std::scanf("%d %d", &first, &second) != 2) return 0;
      adjacency[first].push_back(second);
      adjacency[second].push_back(first);
    }
    const int endpoint = farthest(adjacency, 0).first;
    const int diameter = farthest(adjacency, endpoint).second;
    std::printf("%d\n", (diameter + 1) / 2);
  }
  return 0;
}
