#include <algorithm>
#include <cstdio>
#include <vector>

struct Edge {
  int to;
  int id;
};

static std::vector<std::vector<Edge>> adjacency;
static std::vector<int> discovery;
static std::vector<int> low;
static std::vector<char> articulation;
static int timer;

static void search(int node, int parentEdge) {
  discovery[node] = low[node] = ++timer;
  int children = 0;
  for (const Edge &edge : adjacency[node]) {
    if (edge.id == parentEdge) continue;
    if (discovery[edge.to] != 0) {
      low[node] = std::min(low[node], discovery[edge.to]);
      continue;
    }
    search(edge.to, edge.id);
    low[node] = std::min(low[node], low[edge.to]);
    if (parentEdge != -1 && low[edge.to] >= discovery[node]) articulation[node] = 1;
    children++;
  }
  if (parentEdge == -1 && children > 1) articulation[node] = 1;
}

int main() {
  while (true) {
    int islandCount, bridgeCount;
    if (std::scanf("%d %d", &islandCount, &bridgeCount) != 2) return 0;
    if (islandCount == 0 && bridgeCount == 0) break;
    adjacency.assign(islandCount + 1, {});
    for (int index = 0; index < bridgeCount; index++) {
      int first, second;
      if (std::scanf("%d %d", &first, &second) != 2) return 0;
      adjacency[first].push_back({second, index});
      adjacency[second].push_back({first, index});
    }
    discovery.assign(islandCount + 1, 0);
    low.assign(islandCount + 1, 0);
    articulation.assign(islandCount + 1, 0);
    timer = 0;
    for (int node = 1; node <= islandCount; node++) {
      if (discovery[node] == 0) search(node, -1);
    }
    int answer = 0;
    for (int node = 1; node <= islandCount; node++) answer += articulation[node] != 0;
    std::printf("%d\n", answer);
  }
  return 0;
}
