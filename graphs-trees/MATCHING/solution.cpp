#include <cstdio>
#include <queue>
#include <vector>

static std::vector<std::vector<int>> adjacency;
static std::vector<int> matchLeft;
static std::vector<int> matchRight;
static std::vector<int> distance;

static bool buildLayers(int leftCount) {
  std::queue<int> pending;
  for (int node = 1; node <= leftCount; node++) {
    if (matchLeft[node] == 0) {
      distance[node] = 0;
      pending.push(node);
    } else {
      distance[node] = -1;
    }
  }
  bool found = false;
  while (!pending.empty()) {
    const int node = pending.front();
    pending.pop();
    for (const int other : adjacency[node]) {
      const int partner = matchRight[other];
      if (partner == 0) {
        found = true;
      } else if (distance[partner] == -1) {
        distance[partner] = distance[node] + 1;
        pending.push(partner);
      }
    }
  }
  return found;
}

static bool augment(int node) {
  for (const int other : adjacency[node]) {
    const int partner = matchRight[other];
    if (partner == 0 || (distance[partner] == distance[node] + 1 && augment(partner))) {
      matchLeft[node] = other;
      matchRight[other] = node;
      return true;
    }
  }
  distance[node] = -1;
  return false;
}

int main() {
  int leftCount, rightCount, edgeCount;
  if (std::scanf("%d %d %d", &leftCount, &rightCount, &edgeCount) != 3) return 0;
  adjacency.assign(leftCount + 1, {});
  for (int index = 0; index < edgeCount; index++) {
    int first, second;
    if (std::scanf("%d %d", &first, &second) != 2) return 0;
    adjacency[first].push_back(second);
  }
  matchLeft.assign(leftCount + 1, 0);
  matchRight.assign(rightCount + 1, 0);
  distance.assign(leftCount + 1, -1);
  int matching = 0;
  while (buildLayers(leftCount)) {
    for (int node = 1; node <= leftCount; node++) {
      if (matchLeft[node] == 0 && augment(node)) matching++;
    }
  }
  std::printf("%d\n", matching);
  return 0;
}
