#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  static unsigned char label[2500];
  static int adjacency[2500][4];
  static unsigned char degree[2500];
  static int seen[2500];
  static int queue[2500];
  int mark = 0;
  while (caseCount--) {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    int cells = n * n;
    for (int index = 0; index < cells; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      label[index] = (unsigned char)value;
    }
    int sx, sy, ex, ey;
    if (std::scanf("%d %d", &sx, &sy) != 2) return 0;
    if (std::scanf("%d %d", &ex, &ey) != 2) return 0;
    for (int row = 0; row < n; row++) {
      for (int column = 0; column < n; column++) {
        int cell = row * n + column;
        int count = 0;
        if (row > 0) adjacency[cell][count++] = cell - n;
        if (row + 1 < n) adjacency[cell][count++] = cell + n;
        if (column > 0) adjacency[cell][count++] = cell - 1;
        if (column + 1 < n) adjacency[cell][count++] = cell + 1;
        degree[cell] = (unsigned char)count;
      }
    }
    int start = sx * n + sy;
    int finish = ex * n + ey;
    int fixed = (1 << label[start]) | (1 << label[finish]);
    int answer = 10;
    bool solved = false;
    for (int wanted = __builtin_popcount((unsigned)fixed);
         wanted <= 10 && !solved; wanted++) {
      for (int mask = fixed; mask < 1024; mask = (mask + 1) | fixed) {
        if (__builtin_popcount((unsigned)mask) != wanted) continue;
        mark++;
        int head = 0;
        int tail = 0;
        queue[tail++] = start;
        seen[start] = mark;
        bool reached = start == finish;
        while (head < tail && !reached) {
          int cell = queue[head++];
          int count = degree[cell];
          for (int index = 0; index < count; index++) {
            int next = adjacency[cell][index];
            if (seen[next] == mark) continue;
            if (((mask >> label[next]) & 1) == 0) continue;
            seen[next] = mark;
            if (next == finish) {
              reached = true;
              break;
            }
            queue[tail++] = next;
          }
        }
        if (reached) {
          answer = wanted;
          solved = true;
          break;
        }
      }
    }
    std::printf("%d\n", answer);
  }
  return 0;
}
