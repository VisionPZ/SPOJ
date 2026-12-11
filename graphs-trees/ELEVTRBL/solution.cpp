#include <cstdio>
#include <queue>
#include <vector>

int main() {
  int floors, start, goal, up, down;
  if (std::scanf("%d %d %d %d %d", &floors, &start, &goal, &up, &down) != 5) return 0;
  std::vector<int> distance(floors + 1, -1);
  std::queue<int> pending;
  distance[start] = 0;
  pending.push(start);
  while (!pending.empty()) {
    const int floor = pending.front();
    pending.pop();
    if (floor == goal) break;
    const int nexts[2] = {floor + up, floor - down};
    for (const int next : nexts) {
      if (next < 1 || next > floors || distance[next] >= 0) continue;
      distance[next] = distance[floor] + 1;
      pending.push(next);
    }
  }
  if (distance[goal] < 0) {
    std::printf("use the stairs\n");
  } else {
    std::printf("%d\n", distance[goal]);
  }
  return 0;
}
