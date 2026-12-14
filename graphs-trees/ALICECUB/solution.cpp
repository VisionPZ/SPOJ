#include <cstdio>
#include <cstring>

int main() {
  static int distance[1 << 16];
  static int queue[1 << 16];
  std::memset(distance, -1, sizeof distance);
  int target = 0;
  for (int vertex = 8; vertex < 16; vertex++) target |= 1 << vertex;
  int head = 0;
  int tail = 0;
  distance[target] = 0;
  queue[tail++] = target;
  while (head < tail) {
    int state = queue[head++];
    if (distance[state] == 3) continue;
    for (int vertex = 0; vertex < 16; vertex++) {
      for (int bit = 0; bit < 4; bit++) {
        int other = vertex ^ (1 << bit);
        if (other < vertex) continue;
        if (((state >> vertex) & 1) == ((state >> other) & 1)) continue;
        int next = state ^ (1 << vertex) ^ (1 << other);
        if (distance[next] != -1) continue;
        distance[next] = distance[state] + 1;
        queue[tail++] = next;
      }
    }
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int state = 0;
    for (int vertex = 0; vertex < 16; vertex++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      if (value != 0) state |= 1 << vertex;
    }
    int steps = distance[state];
    if (steps >= 0 && steps <= 3)
      std::printf("Case #%d: %d\n", caseIndex, steps);
    else
      std::printf("Case #%d: more\n", caseIndex);
  }
  return 0;
}
