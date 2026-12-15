#include <cstdio>
#include <cstring>
#include <utility>
#include <vector>

int main() {
  const int dr[6] = {-1, -1, 0, 0, 1, 1};
  const int dc[6] = {0, 1, -1, 1, -1, 0};
  while (true) {
    int rows = 0;
    int cols = 0;
    if (std::scanf("%d %d", &rows, &cols) != 2) break;
    if (rows == 0 && cols == 0) break;
    char grid[100][101];
    for (int r = 0; r < rows; r++) {
      if (std::scanf("%100s", grid[r]) != 1) return 0;
    }
    int parity[100][100];
    int comp[100][100];
    std::memset(parity, -1, sizeof(parity));
    std::memset(comp, -1, sizeof(comp));
    std::vector<char> blocked;
    std::vector<int> initialParity;
    for (int sr = 0; sr < rows; sr++) {
      for (int sc = 0; sc < cols; sc++) {
        if (grid[sr][sc] == '.' || parity[sr][sc] != -1) continue;
        int id = static_cast<int>(blocked.size());
        blocked.push_back(0);
        initialParity.push_back(-1);
        parity[sr][sc] = 0;
        comp[sr][sc] = id;
        std::vector<std::pair<int, int> > pending;
        pending.push_back(std::make_pair(sr, sc));
        while (!pending.empty()) {
          int r = pending.back().first;
          int c = pending.back().second;
          pending.pop_back();
          if (grid[r][c] == 'I') {
            if (initialParity[id] == -1) {
              initialParity[id] = parity[r][c];
            } else if (initialParity[id] != parity[r][c]) {
              blocked[id] = 1;
            }
          }
          for (int k = 0; k < 6; k++) {
            int nr = r + dr[k];
            int nc = c + dc[k];
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
            if (grid[nr][nc] == '.') continue;
            if (parity[nr][nc] == -1) {
              parity[nr][nc] = parity[r][c] ^ 1;
              comp[nr][nc] = id;
              pending.push_back(std::make_pair(nr, nc));
            } else if (parity[nr][nc] == parity[r][c]) {
              blocked[id] = 1;
            }
          }
        }
      }
    }
    std::printf("\n");
    for (int r = 0; r < rows; r++) {
      for (int c = 0; c < cols; c++) {
        if (grid[r][c] == '.') {
          std::putchar('.');
          continue;
        }
        int id = comp[r][c];
        if (initialParity[id] == -1) {
          std::putchar('F');
        } else if (blocked[id]) {
          std::putchar('B');
        } else {
          std::putchar(parity[r][c] == initialParity[id] ? '(' : ')');
        }
      }
      std::putchar('\n');
    }
  }
  return 0;
}
