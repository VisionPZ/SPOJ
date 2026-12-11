#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

struct Query {
  int left;
  int right;
  int extra;
  int index;
};

static std::vector<int> weight;
static std::vector<std::vector<int>> adjacency;
static std::vector<int> euler;
static std::vector<int> firstPosition;
static std::vector<int> secondPosition;
static std::vector<int> depth;
static std::vector<int> parent;
static std::vector<std::vector<int>> up;
static int levels;

static int lift(int node, int steps) {
  for (int level = 0; steps; level++, steps >>= 1) {
    if (steps & 1) node = up[level][node];
  }
  return node;
}

static int lowestCommonAncestor(int first, int second) {
  if (depth[first] < depth[second]) std::swap(first, second);
  first = lift(first, depth[first] - depth[second]);
  if (first == second) return first;
  for (int level = levels - 1; level >= 0; level--) {
    if (up[level][first] != up[level][second]) {
      first = up[level][first];
      second = up[level][second];
    }
  }
  return up[0][first];
}

int main() {
  int nodeCount, queryCount;
  if (std::scanf("%d %d", &nodeCount, &queryCount) != 2) return 0;
  weight.resize(nodeCount + 1);
  std::vector<int> compressed;
  for (int node = 1; node <= nodeCount; node++) {
    if (std::scanf("%d", &weight[node]) != 1) return 0;
    compressed.push_back(weight[node]);
  }
  std::sort(compressed.begin(), compressed.end());
  compressed.erase(std::unique(compressed.begin(), compressed.end()), compressed.end());
  for (int node = 1; node <= nodeCount; node++) {
    weight[node] = static_cast<int>(
        std::lower_bound(compressed.begin(), compressed.end(), weight[node]) - compressed.begin());
  }
  adjacency.assign(nodeCount + 1, {});
  for (int index = 0; index < nodeCount - 1; index++) {
    int first, second;
    if (std::scanf("%d %d", &first, &second) != 2) return 0;
    adjacency[first].push_back(second);
    adjacency[second].push_back(first);
  }
  parent.assign(nodeCount + 1, 1);
  depth.assign(nodeCount + 1, 0);
  std::vector<int> pending = {1};
  parent[1] = 1;
  while (!pending.empty()) {
    const int node = pending.back();
    pending.pop_back();
    for (const int next : adjacency[node]) {
      if (next == parent[node]) continue;
      parent[next] = node;
      depth[next] = depth[node] + 1;
      pending.push_back(next);
    }
  }
  levels = 1;
  while ((1 << levels) <= nodeCount) levels++;
  up.assign(levels, std::vector<int>(nodeCount + 1, 1));
  for (int node = 1; node <= nodeCount; node++) up[0][node] = parent[node];
  for (int level = 1; level < levels; level++) {
    for (int node = 1; node <= nodeCount; node++) {
      up[level][node] = up[level - 1][up[level - 1][node]];
    }
  }
  euler.reserve(2 * nodeCount);
  firstPosition.assign(nodeCount + 1, 0);
  secondPosition.assign(nodeCount + 1, 0);
  std::vector<int> edgeIndex(nodeCount + 1, 0);
  std::vector<int> stack = {1};
  firstPosition[1] = 0;
  euler.push_back(1);
  while (!stack.empty()) {
    const int node = stack.back();
    if (edgeIndex[node] < static_cast<int>(adjacency[node].size())) {
      const int next = adjacency[node][edgeIndex[node]++];
      if (next == parent[node]) continue;
      firstPosition[next] = static_cast<int>(euler.size());
      euler.push_back(next);
      stack.push_back(next);
    } else {
      secondPosition[node] = static_cast<int>(euler.size());
      euler.push_back(node);
      stack.pop_back();
    }
  }
  std::vector<Query> queries(queryCount);
  for (int index = 0; index < queryCount; index++) {
    int first, second;
    if (std::scanf("%d %d", &first, &second) != 2) return 0;
    if (firstPosition[first] > firstPosition[second]) std::swap(first, second);
    const int ancestor = lowestCommonAncestor(first, second);
    Query &query = queries[index];
    query.index = index;
    if (ancestor == first) {
      query.left = firstPosition[first];
      query.right = firstPosition[second];
      query.extra = -1;
    } else {
      query.left = secondPosition[first];
      query.right = firstPosition[second];
      query.extra = ancestor;
    }
  }
  const int tourLength = static_cast<int>(euler.size());
  const int blockSize = std::max(1, static_cast<int>(tourLength / std::sqrt(queryCount)));
  std::sort(queries.begin(), queries.end(), [blockSize](const Query &first, const Query &second) {
    const int firstBlock = first.left / blockSize;
    const int secondBlock = second.left / blockSize;
    if (firstBlock != secondBlock) return firstBlock < secondBlock;
    return (firstBlock & 1) ? first.right > second.right : first.right < second.right;
  });
  std::vector<int> frequency(compressed.size(), 0);
  std::vector<char> present(nodeCount + 1, 0);
  std::vector<int> answer(queryCount);
  int distinct = 0;
  int currentLeft = 0;
  int currentRight = -1;
  for (const Query &query : queries) {
    while (currentLeft > query.left) {
      const int node = euler[--currentLeft];
      if (present[node]) {
        if (--frequency[weight[node]] == 0) distinct--;
        present[node] = 0;
      } else {
        if (frequency[weight[node]]++ == 0) distinct++;
        present[node] = 1;
      }
    }
    while (currentRight < query.right) {
      const int node = euler[++currentRight];
      if (present[node]) {
        if (--frequency[weight[node]] == 0) distinct--;
        present[node] = 0;
      } else {
        if (frequency[weight[node]]++ == 0) distinct++;
        present[node] = 1;
      }
    }
    while (currentLeft < query.left) {
      const int node = euler[currentLeft++];
      if (present[node]) {
        if (--frequency[weight[node]] == 0) distinct--;
        present[node] = 0;
      } else {
        if (frequency[weight[node]]++ == 0) distinct++;
        present[node] = 1;
      }
    }
    while (currentRight > query.right) {
      const int node = euler[currentRight--];
      if (present[node]) {
        if (--frequency[weight[node]] == 0) distinct--;
        present[node] = 0;
      } else {
        if (frequency[weight[node]]++ == 0) distinct++;
        present[node] = 1;
      }
    }
    int total = distinct;
    if (query.extra >= 0 && frequency[weight[query.extra]] == 0) total++;
    answer[query.index] = total;
  }
  for (int index = 0; index < queryCount; index++) std::printf("%d\n", answer[index]);
  return 0;
}
