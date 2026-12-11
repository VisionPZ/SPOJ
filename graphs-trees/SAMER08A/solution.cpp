#include <cstdio>
#include <functional>
#include <queue>
#include <utility>
#include <vector>

static const long long infinite = 1000000000000000LL;

struct Arc {
  int target;
  int length;
};

static std::vector<long long> shortestPaths(const std::vector<std::vector<Arc>> &adjacency,
                                            int source) {
  std::vector<long long> distance(adjacency.size(), infinite);
  typedef std::pair<long long, int> Entry;
  std::priority_queue<Entry, std::vector<Entry>, std::greater<Entry>> pending;
  distance[source] = 0;
  pending.push({0, source});
  while (!pending.empty()) {
    const Entry current = pending.top();
    pending.pop();
    if (current.first != distance[current.second]) continue;
    for (const Arc &arc : adjacency[current.second]) {
      const long long candidate = current.first + arc.length;
      if (candidate < distance[arc.target]) {
        distance[arc.target] = candidate;
        pending.push({candidate, arc.target});
      }
    }
  }
  return distance;
}

int main() {
  while (true) {
    int nodeCount, roadCount;
    if (std::scanf("%d %d", &nodeCount, &roadCount) != 2) return 0;
    if (nodeCount == 0 && roadCount == 0) return 0;
    if (nodeCount <= 0 || roadCount < 0) return 0;
    int source, target;
    if (std::scanf("%d %d", &source, &target) != 2) return 0;
    std::vector<int> from(roadCount), to(roadCount), length(roadCount);
    std::vector<std::vector<Arc>> forward(nodeCount), backward(nodeCount);
    for (int index = 0; index < roadCount; index++) {
      if (std::scanf("%d %d %d", &from[index], &to[index], &length[index]) != 3) return 0;
      forward[from[index]].push_back({to[index], length[index]});
      backward[to[index]].push_back({from[index], length[index]});
    }
    const std::vector<long long> fromSource = shortestPaths(forward, source);
    const std::vector<long long> toTarget = shortestPaths(backward, target);
    const long long best = fromSource[target];
    std::vector<std::vector<Arc>> remaining(nodeCount);
    for (int index = 0; index < roadCount; index++) {
      if (fromSource[from[index]] < infinite && toTarget[to[index]] < infinite &&
          fromSource[from[index]] + length[index] + toTarget[to[index]] == best) {
        continue;
      }
      remaining[from[index]].push_back({to[index], length[index]});
    }
    const std::vector<long long> answer = shortestPaths(remaining, source);
    std::printf("%lld\n", answer[target] >= infinite ? -1LL : answer[target]);
  }
}
