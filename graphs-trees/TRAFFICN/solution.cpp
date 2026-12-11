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
  int datasetCount;
  if (std::scanf("%d", &datasetCount) != 1) return 0;
  while (datasetCount--) {
    int nodeCount, roadCount, proposalCount, source, target;
    if (std::scanf("%d %d %d %d %d", &nodeCount, &roadCount, &proposalCount,
                   &source, &target) != 5) return 0;
    std::vector<std::vector<Arc>> forward(nodeCount + 1);
    std::vector<std::vector<Arc>> backward(nodeCount + 1);
    for (int index = 0; index < roadCount; index++) {
      int from, to, length;
      if (std::scanf("%d %d %d", &from, &to, &length) != 3) return 0;
      forward[from].push_back({to, length});
      backward[to].push_back({from, length});
    }
    const std::vector<long long> fromSource = shortestPaths(forward, source);
    const std::vector<long long> toTarget = shortestPaths(backward, target);
    long long answer = fromSource[target];
    for (int index = 0; index < proposalCount; index++) {
      int first, second, length;
      if (std::scanf("%d %d %d", &first, &second, &length) != 3) return 0;
      if (fromSource[first] < infinite && toTarget[second] < infinite) {
        const long long candidate = fromSource[first] + length + toTarget[second];
        if (candidate < answer) answer = candidate;
      }
      if (fromSource[second] < infinite && toTarget[first] < infinite) {
        const long long candidate = fromSource[second] + length + toTarget[first];
        if (candidate < answer) answer = candidate;
      }
    }
    std::printf("%lld\n", answer >= infinite ? -1 : answer);
  }
  return 0;
}
