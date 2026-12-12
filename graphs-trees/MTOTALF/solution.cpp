#include <algorithm>
#include <cstdio>
#include <queue>
#include <vector>

struct Arc {
  int to;
  int reverse;
  long long capacity;
};

static std::vector<std::vector<Arc>> adjacency;
static std::vector<int> level;
static std::vector<int> cursor;

static int nodeIndex(char name) {
  if (name >= 'A' && name <= 'Z') return name - 'A';
  return 26 + (name - 'a');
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

static long long pushFlow(int node, int sink, long long limit) {
  if (node == sink) return limit;
  for (int &index = cursor[node];
       index < static_cast<int>(adjacency[node].size()); index++) {
    Arc &arc = adjacency[node][index];
    if (arc.capacity <= 0 || level[arc.to] != level[node] + 1) continue;
    const long long pushed = pushFlow(arc.to, sink, std::min(limit, arc.capacity));
    if (pushed > 0) {
      arc.capacity -= pushed;
      adjacency[arc.to][arc.reverse].capacity += pushed;
      return pushed;
    }
  }
  return 0;
}

int main() {
  int pipeCount;
  if (std::scanf("%d", &pipeCount) != 1) return 0;
  adjacency.assign(52, {});
  for (int index = 0; index < pipeCount; index++) {
    char first;
    char second;
    long long capacity;
    if (std::scanf(" %c %c %lld", &first, &second, &capacity) != 3) return 0;
    const int from = nodeIndex(first);
    const int to = nodeIndex(second);
    if (from == to) continue;
    adjacency[from].push_back({to, static_cast<int>(adjacency[to].size()), capacity});
    adjacency[to].push_back({from, static_cast<int>(adjacency[from].size()) - 1, capacity});
  }
  level.assign(52, -1);
  cursor.assign(52, 0);
  long long total = 0;
  while (buildLevels(0, 25)) {
    std::fill(cursor.begin(), cursor.end(), 0);
    while (true) {
      const long long pushed = pushFlow(0, 25, 1000000000000000000LL);
      if (pushed == 0) break;
      total += pushed;
    }
  }
  std::printf("%lld\n", total);
  return 0;
}
