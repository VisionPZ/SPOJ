#include <cstdio>
#include <queue>
#include <vector>

static const int infinite = 1000000000;

struct Connection {
  int target;
  int cost;
};

int main() {
  int cellCount, exitCell, timeLimit, connectionCount;
  if (std::scanf("%d %d %d %d", &cellCount, &exitCell, &timeLimit,
                 &connectionCount) != 4) {
    return 0;
  }
  std::vector<std::vector<Connection>> reversed(cellCount + 1);
  for (int index = 0; index < connectionCount; index++) {
    int from, to, cost;
    if (std::scanf("%d %d %d", &from, &to, &cost) != 3) return 0;
    reversed[to].push_back({from, cost});
  }
  std::vector<int> distance(cellCount + 1, infinite);
  typedef std::pair<int, int> Entry;
  std::priority_queue<Entry, std::vector<Entry>, std::greater<Entry>> pending;
  distance[exitCell] = 0;
  pending.push({0, exitCell});
  while (!pending.empty()) {
    const Entry current = pending.top();
    pending.pop();
    if (current.first != distance[current.second]) continue;
    for (const Connection &connection : reversed[current.second]) {
      const int candidate = current.first + connection.cost;
      if (candidate < distance[connection.target]) {
        distance[connection.target] = candidate;
        pending.push({candidate, connection.target});
      }
    }
  }
  int escaped = 0;
  for (int cell = 1; cell <= cellCount; cell++) {
    if (distance[cell] <= timeLimit) escaped++;
  }
  std::printf("%d\n", escaped);
  return 0;
}
