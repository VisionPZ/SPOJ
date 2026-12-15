#include <algorithm>
#include <cstdio>
#include <queue>
#include <vector>

constexpr int kInfinity = 1000000000;

struct Dinic {
  struct Edge {
    int to;
    int capacity;
    int reverse;
  };

  explicit Dinic(int nodeCount)
      : adjacency(nodeCount), level(nodeCount), nextEdge(nodeCount) {}

  void addEdge(int from, int to, int capacity) {
    adjacency[from].push_back(
        {to, capacity, static_cast<int>(adjacency[to].size())});
    adjacency[to].push_back(
        {from, 0, static_cast<int>(adjacency[from].size()) - 1});
  }

  int maxFlow(int source, int sink) {
    int total = 0;
    while (buildLevels(source, sink)) {
      std::fill(nextEdge.begin(), nextEdge.end(), 0);
      int pushed = 0;
      while ((pushed = push(source, sink, kInfinity)) > 0) {
        total += pushed;
      }
    }
    return total;
  }

 private:
  std::vector<std::vector<Edge>> adjacency;
  std::vector<int> level;
  std::vector<int> nextEdge;

  bool buildLevels(int source, int sink) {
    std::fill(level.begin(), level.end(), -1);
    std::queue<int> pending;
    level[source] = 0;
    pending.push(source);
    while (!pending.empty()) {
      int node = pending.front();
      pending.pop();
      for (const Edge& edge : adjacency[node]) {
        if (edge.capacity > 0 && level[edge.to] < 0) {
          level[edge.to] = level[node] + 1;
          pending.push(edge.to);
        }
      }
    }
    return level[sink] >= 0;
  }

  int push(int node, int sink, int flow) {
    if (node == sink) {
      return flow;
    }
    for (int& index = nextEdge[node];
         index < static_cast<int>(adjacency[node].size()); index++) {
      Edge& edge = adjacency[node][index];
      if (edge.capacity > 0 && level[edge.to] == level[node] + 1) {
        int sent = push(edge.to, sink, std::min(flow, edge.capacity));
        if (sent > 0) {
          edge.capacity -= sent;
          adjacency[edge.to][edge.reverse].capacity += sent;
          return sent;
        }
      }
    }
    return 0;
  }
};

int main() {
  int crossroads = 0;
  int streets = 0;
  if (std::scanf("%d %d", &crossroads, &streets) != 2) {
    return 0;
  }
  int source = 0;
  int target = 0;
  if (std::scanf("%d %d", &source, &target) != 2) {
    return 0;
  }
  Dinic flow(2 * crossroads);
  auto inNode = [](int vertex) { return 2 * (vertex - 1); };
  auto outNode = [](int vertex) { return 2 * (vertex - 1) + 1; };
  for (int vertex = 1; vertex <= crossroads; vertex++) {
    if (vertex == source || vertex == target) {
      flow.addEdge(inNode(vertex), outNode(vertex), kInfinity);
    } else {
      flow.addEdge(inNode(vertex), outNode(vertex), 1);
    }
  }
  for (int index = 0; index < streets; index++) {
    int first = 0;
    int second = 0;
    if (std::scanf("%d %d", &first, &second) != 2) {
      return 0;
    }
    flow.addEdge(outNode(first), inNode(second), kInfinity);
    flow.addEdge(outNode(second), inNode(first), kInfinity);
  }
  std::printf("%d\n", flow.maxFlow(outNode(source), inNode(target)));
  return 0;
}
