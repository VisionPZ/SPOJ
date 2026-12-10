#include <cstdio>
#include <cstring>
#include <queue>

static int distance[64];

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  static const int dx[8] = {1, 2, 2, 1, -1, -2, -2, -1};
  static const int dy[8] = {2, 1, -1, -2, -2, -1, 1, 2};
  while (caseCount--) {
    char from[8], to[8];
    if (std::scanf("%7s %7s", from, to) != 2) return 0;
    const int start = (from[0] - 'a') + 8 * (from[1] - '1');
    const int goal = (to[0] - 'a') + 8 * (to[1] - '1');
    std::memset(distance, -1, sizeof(distance));
    std::queue<int> pending;
    distance[start] = 0;
    pending.push(start);
    while (!pending.empty() && distance[goal] < 0) {
      const int current = pending.front();
      pending.pop();
      const int x = current % 8;
      const int y = current / 8;
      for (int direction = 0; direction < 8; direction++) {
        const int nx = x + dx[direction];
        const int ny = y + dy[direction];
        if (nx < 0 || nx >= 8 || ny < 0 || ny >= 8) continue;
        const int next = nx + 8 * ny;
        if (distance[next] >= 0) continue;
        distance[next] = distance[current] + 1;
        pending.push(next);
      }
    }
    std::printf("%d\n", distance[goal]);
  }
  return 0;
}
