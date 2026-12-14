#include <cstdio>
#include <queue>
#include <vector>

int main() {
  while (true) {
    int n, k, m;
    if (std::scanf("%d %d %d", &n, &k, &m) != 3) return 0;
    if (n == -1 && k == -1 && m == -1) break;
    std::vector<int> doorOf(n + 1, -1);
    std::vector<int> keyOf(n + 1, -1);
    std::vector<int> doorChamber(k);
    for (int i = 0; i < k; i++) {
      int a, b;
      if (std::scanf("%d %d", &a, &b) != 2) return 0;
      keyOf[a] = i;
      doorOf[b] = i;
      doorChamber[i] = b;
    }
    std::vector<int> head(n + 1, -1);
    std::vector<int> target(2 * m);
    std::vector<int> next(2 * m);
    for (int i = 0; i < m; i++) {
      int c, d;
      if (std::scanf("%d %d", &c, &d) != 2) return 0;
      target[2 * i] = d;
      next[2 * i] = head[c];
      head[c] = 2 * i;
      target[2 * i + 1] = c;
      next[2 * i + 1] = head[d];
      head[d] = 2 * i + 1;
    }
    std::vector<char> visited(n + 1, 0);
    std::vector<char> have(k, 0);
    std::vector<char> pending(k, 0);
    std::queue<int> bfs;
    visited[1] = 1;
    bfs.push(1);
    bool escaped = false;
    while (!bfs.empty()) {
      int v = bfs.front();
      bfs.pop();
      if (v == n) {
        escaped = true;
        break;
      }
      int key = keyOf[v];
      if (key >= 0 && !have[key]) {
        have[key] = 1;
        if (pending[key] && !visited[doorChamber[key]]) {
          visited[doorChamber[key]] = 1;
          bfs.push(doorChamber[key]);
        }
      }
      for (int edge = head[v]; edge != -1; edge = next[edge]) {
        int u = target[edge];
        if (visited[u]) continue;
        int door = doorOf[u];
        if (door >= 0 && !have[door]) {
          pending[door] = 1;
          continue;
        }
        visited[u] = 1;
        bfs.push(u);
      }
    }
    std::printf("%c\n", escaped ? 'Y' : 'N');
  }
  return 0;
}
