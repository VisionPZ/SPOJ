#include <algorithm>
#include <cstdio>
#include <map>
#include <queue>
#include <vector>

namespace {

std::vector<int> centers(const std::vector<std::vector<int>>& adjacency) {
  const int n = static_cast<int>(adjacency.size());
  std::vector<int> degree(n);
  std::queue<int> leaves;
  for (int node = 0; node < n; node++) {
    degree[node] = static_cast<int>(adjacency[node].size());
    if (degree[node] <= 1) leaves.push(node);
  }
  int remaining = n;
  while (remaining > 2) {
    const int layer = static_cast<int>(leaves.size());
    remaining -= layer;
    for (int index = 0; index < layer; index++) {
      const int leaf = leaves.front();
      leaves.pop();
      for (int next : adjacency[leaf]) {
        if (--degree[next] == 1) leaves.push(next);
      }
    }
  }
  std::vector<int> result;
  while (!leaves.empty()) {
    result.push_back(leaves.front());
    leaves.pop();
  }
  return result;
}

int rootedId(const std::vector<std::vector<int>>& adjacency, int root,
             std::map<std::vector<int>, int>& ids) {
  const int n = static_cast<int>(adjacency.size());
  std::vector<int> parent(n, -1);
  std::vector<int> order;
  order.reserve(n);
  order.push_back(root);
  parent[root] = root;
  for (int head = 0; head < static_cast<int>(order.size()); head++) {
    const int node = order[head];
    for (int next : adjacency[node]) {
      if (parent[next] == -1) {
        parent[next] = node;
        order.push_back(next);
      }
    }
  }
  std::vector<int> label(n);
  for (int index = n - 1; index >= 0; index--) {
    const int node = order[index];
    std::vector<int> children;
    for (int next : adjacency[node]) {
      if (parent[next] == node) children.push_back(label[next]);
    }
    std::sort(children.begin(), children.end());
    label[node] = ids.emplace(children, static_cast<int>(ids.size())).first->second;
  }
  return label[root];
}

std::vector<int> signature(const std::vector<std::vector<int>>& adjacency,
                           std::map<std::vector<int>, int>& ids) {
  std::vector<int> result;
  for (int center : centers(adjacency)) {
    result.push_back(rootedId(adjacency, center, ids));
  }
  std::sort(result.begin(), result.end());
  return result;
}

}

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  for (int test = 0; test < testCount; test++) {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    std::vector<std::vector<int>> first(n);
    std::vector<std::vector<int>> second(n);
    for (int edge = 0; edge < n - 1; edge++) {
      int a, b;
      if (std::scanf("%d %d", &a, &b) != 2) return 0;
      first[a - 1].push_back(b - 1);
      first[b - 1].push_back(a - 1);
    }
    for (int edge = 0; edge < n - 1; edge++) {
      int a, b;
      if (std::scanf("%d %d", &a, &b) != 2) return 0;
      second[a - 1].push_back(b - 1);
      second[b - 1].push_back(a - 1);
    }
    std::map<std::vector<int>, int> ids;
    std::vector<int> firstLabels = signature(first, ids);
    std::vector<int> secondLabels = signature(second, ids);
    std::printf("%s\n", firstLabels == secondLabels ? "YES" : "NO");
  }
  return 0;
}
