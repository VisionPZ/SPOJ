#include <algorithm>
#include <cstdio>
#include <utility>
#include <vector>

static const int maximumNodes = 100005;
static const int maximumLevels = 17;
static const int infinite = 1000000001;

static int up[maximumLevels][maximumNodes];
static int smallest[maximumLevels][maximumNodes];
static int largest[maximumLevels][maximumNodes];
static int depth[maximumNodes];

int main() {
  int nodeCount;
  if (std::scanf("%d", &nodeCount) != 1) return 0;
  std::vector<std::vector<std::pair<int, int>>> adjacency(nodeCount + 1);
  for (int index = 0; index < nodeCount - 1; index++) {
    int first, second, weight;
    if (std::scanf("%d %d %d", &first, &second, &weight) != 3) return 0;
    adjacency[first].push_back({second, weight});
    adjacency[second].push_back({first, weight});
  }
  std::vector<int> order;
  order.reserve(nodeCount);
  order.push_back(1);
  std::vector<char> visited(nodeCount + 1, 0);
  visited[1] = 1;
  up[0][1] = 1;
  smallest[0][1] = infinite;
  largest[0][1] = 0;
  for (std::size_t position = 0; position < order.size(); position++) {
    const int node = order[position];
    for (const auto &edge : adjacency[node]) {
      if (visited[edge.first]) continue;
      visited[edge.first] = 1;
      depth[edge.first] = depth[node] + 1;
      up[0][edge.first] = node;
      smallest[0][edge.first] = edge.second;
      largest[0][edge.first] = edge.second;
      order.push_back(edge.first);
    }
  }
  for (int level = 1; level < maximumLevels; level++) {
    for (int node = 1; node <= nodeCount; node++) {
      const int middle = up[level - 1][node];
      up[level][node] = up[level - 1][middle];
      smallest[level][node] = std::min(smallest[level - 1][node],
                                      smallest[level - 1][middle]);
      largest[level][node] = std::max(largest[level - 1][node],
                                     largest[level - 1][middle]);
    }
  }
  int queryCount;
  if (std::scanf("%d", &queryCount) != 1) return 0;
  while (queryCount--) {
    int first, second;
    if (std::scanf("%d %d", &first, &second) != 2) return 0;
    if (depth[first] < depth[second]) std::swap(first, second);
    int low = infinite;
    int high = 0;
    int difference = depth[first] - depth[second];
    for (int level = 0; difference; level++, difference >>= 1) {
      if (!(difference & 1)) continue;
      low = std::min(low, smallest[level][first]);
      high = std::max(high, largest[level][first]);
      first = up[level][first];
    }
    if (first != second) {
      for (int level = maximumLevels - 1; level >= 0; level--) {
        if (up[level][first] == up[level][second]) continue;
        low = std::min(low, smallest[level][first]);
        high = std::max(high, largest[level][first]);
        first = up[level][first];
        low = std::min(low, smallest[level][second]);
        high = std::max(high, largest[level][second]);
        second = up[level][second];
      }
      low = std::min(low, smallest[0][first]);
      high = std::max(high, largest[0][first]);
      low = std::min(low, smallest[0][second]);
      high = std::max(high, largest[0][second]);
    }
    std::printf("%d %d\n", low, high);
  }
  return 0;
}
