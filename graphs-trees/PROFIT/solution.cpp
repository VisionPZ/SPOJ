#include <algorithm>
#include <cstdio>
#include <queue>
#include <vector>
using namespace std;

const int infiniteCapacity = 1000000000;

struct Edge {
  int to;
  int next;
  int capacity;
};

class Dinic {
 public:
  explicit Dinic(int vertexCount)
      : head(vertexCount, -1), level(vertexCount), current(vertexCount) {}

  void addEdge(int from, int to, int capacity) {
    edges.push_back({to, head[from], capacity});
    head[from] = static_cast<int>(edges.size()) - 1;
    edges.push_back({from, head[to], 0});
    head[to] = static_cast<int>(edges.size()) - 1;
  }

  int maxFlow(int source, int sink) {
    int total = 0;
    while (bfs(source, sink)) {
      current = head;
      int pushed;
      while ((pushed = dfs(source, sink, infiniteCapacity)) > 0) {
        total += pushed;
      }
    }
    return total;
  }

 private:
  vector<int> head;
  vector<Edge> edges;
  vector<int> level;
  vector<int> current;

  bool bfs(int source, int sink) {
    fill(level.begin(), level.end(), -1);
    queue<int> pending;
    level[source] = 0;
    pending.push(source);
    while (!pending.empty()) {
      int vertex = pending.front();
      pending.pop();
      for (int edgeIndex = head[vertex]; edgeIndex != -1;
           edgeIndex = edges[edgeIndex].next) {
        const Edge &edge = edges[edgeIndex];
        if (edge.capacity > 0 && level[edge.to] < 0) {
          level[edge.to] = level[vertex] + 1;
          pending.push(edge.to);
        }
      }
    }
    return level[sink] >= 0;
  }

  int dfs(int vertex, int sink, int flow) {
    if (vertex == sink) return flow;
    for (int &edgeIndex = current[vertex]; edgeIndex != -1;
         edgeIndex = edges[edgeIndex].next) {
      Edge &edge = edges[edgeIndex];
      if (edge.capacity > 0 && level[edge.to] == level[vertex] + 1) {
        int pushed = dfs(edge.to, sink, min(flow, edge.capacity));
        if (pushed > 0) {
          edge.capacity -= pushed;
          edges[edgeIndex ^ 1].capacity += pushed;
          return pushed;
        }
      }
    }
    return 0;
  }
};

int main() {
  int testCount;
  if (scanf("%d", &testCount) != 1) return 0;
  while (testCount-- > 0) {
    int stationCount, groupCount;
    if (scanf("%d %d", &stationCount, &groupCount) != 2) return 0;
    int source = stationCount + groupCount;
    int sink = source + 1;
    Dinic flow(sink + 1);
    for (int station = 0; station < stationCount; station++) {
      int cost;
      if (scanf("%d", &cost) != 1) return 0;
      flow.addEdge(station, sink, cost);
    }
    long long totalProfit = 0;
    for (int group = 0; group < groupCount; group++) {
      int first, second, profit;
      if (scanf("%d %d %d", &first, &second, &profit) != 3) return 0;
      int groupNode = stationCount + group;
      flow.addEdge(source, groupNode, profit);
      flow.addEdge(groupNode, first - 1, infiniteCapacity);
      flow.addEdge(groupNode, second - 1, infiniteCapacity);
      totalProfit += profit;
    }
    printf("%lld\n", totalProfit - flow.maxFlow(source, sink));
  }
  return 0;
}
