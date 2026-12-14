#include <algorithm>
#include <cstdio>
#include <queue>
#include <vector>

struct Arc {
  int to;
  int capacity;
  int reverse;
};

static std::vector<std::vector<Arc>> adjacency;
static std::vector<int> level;
static std::vector<int> next;

static void addArc(int from, int to, int capacity) {
  adjacency[from].push_back({to, capacity, static_cast<int>(adjacency[to].size())});
  adjacency[to].push_back({from, 0, static_cast<int>(adjacency[from].size()) - 1});
}

static bool buildLevels(int source, int sink) {
  std::fill(level.begin(), level.end(), -1);
  level[source] = 0;
  std::queue<int> pending;
  pending.push(source);
  while (!pending.empty()) {
    const int node = pending.front();
    pending.pop();
    for (const Arc &arc : adjacency[node]) {
      if (arc.capacity <= 0 || level[arc.to] != -1) continue;
      level[arc.to] = level[node] + 1;
      pending.push(arc.to);
    }
  }
  return level[sink] != -1;
}

static int pushFlow(int node, int sink, int limit) {
  if (node == sink) return limit;
  for (int &index = next[node]; index < static_cast<int>(adjacency[node].size()); index++) {
    Arc &arc = adjacency[node][index];
    if (arc.capacity <= 0 || level[arc.to] != level[node] + 1) continue;
    const int pushed = pushFlow(arc.to, sink, std::min(limit, arc.capacity));
    if (pushed > 0) {
      arc.capacity -= pushed;
      adjacency[arc.to][arc.reverse].capacity += pushed;
      return pushed;
    }
  }
  return 0;
}

int main() {
  int houseCount, customerCount;
  if (std::scanf("%d %d", &houseCount, &customerCount) != 2) return 0;
  const int source = 0;
  const int sink = customerCount + 1;
  adjacency.assign(customerCount + 2, {});
  level.assign(customerCount + 2, -1);
  next.assign(customerCount + 2, 0);
  std::vector<int> pigs(houseCount + 1);
  for (int house = 1; house <= houseCount; house++) {
    if (std::scanf("%d", &pigs[house]) != 1) return 0;
  }
  std::vector<int> lastOpened(houseCount + 1, 0);
  const int unbounded = 1 << 30;
  for (int customer = 1; customer <= customerCount; customer++) {
    int keyCount;
    if (std::scanf("%d", &keyCount) != 1) return 0;
    for (int index = 0; index < keyCount; index++) {
      int house;
      if (std::scanf("%d", &house) != 1) return 0;
      if (lastOpened[house] == 0) {
        addArc(source, customer, pigs[house]);
      } else {
        addArc(lastOpened[house], customer, unbounded);
      }
      lastOpened[house] = customer;
    }
    int wants;
    if (std::scanf("%d", &wants) != 1) return 0;
    addArc(customer, sink, wants);
  }
  int total = 0;
  while (buildLevels(source, sink)) {
    std::fill(next.begin(), next.end(), 0);
    while (true) {
      const int pushed = pushFlow(source, sink, unbounded);
      if (pushed == 0) break;
      total += pushed;
    }
  }
  std::printf("%d\n", total);
  return 0;
}
