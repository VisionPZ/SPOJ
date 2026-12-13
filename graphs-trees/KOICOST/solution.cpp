#include <algorithm>
#include <cstdio>
#include <vector>

constexpr long long MODULUS = 1000000000LL;

struct Edge {
  int first;
  int second;
  int weight;
};

class DisjointSet {
 public:
  explicit DisjointSet(int nodeCount)
      : parent_(nodeCount + 1), size_(nodeCount + 1, 1) {
    for (int node = 0; node <= nodeCount; node++) parent_[node] = node;
  }

  int find(int node) {
    int root = node;
    while (parent_[root] != root) root = parent_[root];
    while (parent_[node] != node) {
      int next = parent_[node];
      parent_[node] = root;
      node = next;
    }
    return root;
  }

  long long unite(int first, int second) {
    int firstRoot = find(first);
    int secondRoot = find(second);
    if (firstRoot == secondRoot) return 0;
    if (size_[firstRoot] < size_[secondRoot]) std::swap(firstRoot, secondRoot);
    long long pairs = static_cast<long long>(size_[firstRoot]) * size_[secondRoot];
    parent_[secondRoot] = firstRoot;
    size_[firstRoot] += size_[secondRoot];
    return pairs;
  }

 private:
  std::vector<int> parent_;
  std::vector<int> size_;
};

int main() {
  int nodeCount;
  int edgeCount;
  if (std::scanf("%d %d", &nodeCount, &edgeCount) != 2) return 0;
  std::vector<Edge> edges(edgeCount);
  for (int index = 0; index < edgeCount; index++) {
    if (std::scanf("%d %d %d", &edges[index].first, &edges[index].second,
                   &edges[index].weight) != 3) {
      return 0;
    }
  }
  std::sort(edges.begin(), edges.end(), [](const Edge &left, const Edge &right) {
    return left.weight < right.weight;
  });
  std::vector<long long> prefix(edgeCount);
  long long running = 0;
  for (int index = 0; index < edgeCount; index++) {
    running = (running + edges[index].weight) % MODULUS;
    prefix[index] = running;
  }
  DisjointSet components(nodeCount);
  long long answer = 0;
  for (int index = edgeCount - 1; index >= 0; index--) {
    long long pairs = components.unite(edges[index].first, edges[index].second);
    answer = (answer + pairs % MODULUS * prefix[index]) % MODULUS;
  }
  std::printf("%lld\n", answer);
  return 0;
}
