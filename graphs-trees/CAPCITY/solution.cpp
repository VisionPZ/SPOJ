#include <cstdio>
#include <vector>

int main() {
  int nodeCount, edgeCount;
  if (std::scanf("%d %d", &nodeCount, &edgeCount) != 2) return 0;
  std::vector<std::vector<int>> adjacency(nodeCount + 1);
  std::vector<std::vector<int>> reversed(nodeCount + 1);
  for (int index = 0; index < edgeCount; index++) {
    int from, to;
    if (std::scanf("%d %d", &from, &to) != 2) return 0;
    adjacency[from].push_back(to);
    reversed[to].push_back(from);
  }
  std::vector<int> order;
  order.reserve(nodeCount);
  std::vector<char> visited(nodeCount + 1, 0);
  std::vector<int> stack;
  std::vector<std::size_t> edgePosition;
  for (int start = 1; start <= nodeCount; start++) {
    if (visited[start]) continue;
    visited[start] = 1;
    stack.push_back(start);
    edgePosition.push_back(0);
    while (!stack.empty()) {
      const int node = stack.back();
      if (edgePosition.back() < adjacency[node].size()) {
        const int next = adjacency[node][edgePosition.back()++];
        if (visited[next]) continue;
        visited[next] = 1;
        stack.push_back(next);
        edgePosition.push_back(0);
      } else {
        order.push_back(node);
        stack.pop_back();
        edgePosition.pop_back();
      }
    }
  }
  std::vector<int> component(nodeCount + 1, -1);
  int componentCount = 0;
  std::vector<int> pending;
  for (int index = nodeCount - 1; index >= 0; index--) {
    const int start = order[index];
    if (component[start] != -1) continue;
    pending.clear();
    pending.push_back(start);
    component[start] = componentCount;
    while (!pending.empty()) {
      const int node = pending.back();
      pending.pop_back();
      for (const int next : reversed[node]) {
        if (component[next] != -1) continue;
        component[next] = componentCount;
        pending.push_back(next);
      }
    }
    componentCount++;
  }
  std::vector<int> outDegree(componentCount, 0);
  for (int node = 1; node <= nodeCount; node++) {
    for (const int next : adjacency[node]) {
      if (component[node] != component[next]) outDegree[component[node]]++;
    }
  }
  int sink = -1;
  int sinkCount = 0;
  for (int index = 0; index < componentCount; index++) {
    if (outDegree[index] == 0) {
      sink = index;
      sinkCount++;
    }
  }
  if (sinkCount != 1) {
    std::printf("0\n\n");
    return 0;
  }
  std::vector<int> answer;
  for (int node = 1; node <= nodeCount; node++) {
    if (component[node] == sink) answer.push_back(node);
  }
  std::printf("%d\n", static_cast<int>(answer.size()));
  for (std::size_t index = 0; index < answer.size(); index++) {
    std::printf(index ? " %d" : "%d", answer[index]);
  }
  std::printf("\n");
  return 0;
}
