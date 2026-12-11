#include <cstdio>
#include <vector>

int main() {
  int vertexCount;
  while (std::scanf("%d", &vertexCount) == 1 && vertexCount != 0) {
    int edgeCount;
    if (std::scanf("%d", &edgeCount) != 1) return 0;
    std::vector<std::vector<int>> adjacency(vertexCount + 1);
    std::vector<std::vector<int>> reversed(vertexCount + 1);
    for (int index = 0; index < edgeCount; index++) {
      int from, to;
      if (std::scanf("%d %d", &from, &to) != 2) return 0;
      adjacency[from].push_back(to);
      reversed[to].push_back(from);
    }
    std::vector<int> order;
    order.reserve(vertexCount);
    std::vector<char> visited(vertexCount + 1, 0);
    std::vector<int> stack;
    std::vector<std::size_t> edgePosition;
    for (int start = 1; start <= vertexCount; start++) {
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
    std::vector<int> component(vertexCount + 1, -1);
    int componentCount = 0;
    std::vector<int> pending;
    for (int index = static_cast<int>(order.size()) - 1; index >= 0; index--) {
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
    std::vector<char> hasOutgoing(componentCount, 0);
    for (int node = 1; node <= vertexCount; node++) {
      for (const int next : adjacency[node]) {
        if (component[node] != component[next]) hasOutgoing[component[node]] = 1;
      }
    }
    bool first = true;
    for (int node = 1; node <= vertexCount; node++) {
      if (hasOutgoing[component[node]]) continue;
      if (!first) std::printf(" ");
      std::printf("%d", node);
      first = false;
    }
    std::printf("\n");
  }
  return 0;
}
