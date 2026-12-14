#include <cstdio>
#include <vector>

int main() {
  int rows;
  int cols;
  while (std::scanf("%d %d", &rows, &cols) == 2) {
    std::vector<char> initial(static_cast<std::size_t>(rows) * cols);
    for (int index = 0; index < rows * cols; index++) {
      char cell;
      if (std::scanf(" %c", &cell) != 1) return 0;
      initial[static_cast<std::size_t>(index)] = cell;
    }
    int commandCount;
    if (std::scanf("%d", &commandCount) != 1) return 0;
    int stride = cols + 2;
    std::vector<int> tree(static_cast<std::size_t>(rows + 2) * stride, 0);
    auto update = [&](int x, int y, int delta) {
      if (x < 1 || x > rows + 1 || y < 1 || y > cols + 1) return;
      for (int i = x; i <= rows + 1; i += i & -i) {
        for (int j = y; j <= cols + 1; j += j & -j) {
          tree[static_cast<std::size_t>(i) * stride + j] += delta;
        }
      }
    };
    for (int index = 0; index < commandCount; index++) {
      char command;
      if (std::scanf(" %c", &command) != 1) return 0;
      if (command == 'C') {
        int x1;
        int y1;
        int x2;
        int y2;
        int direction;
        if (std::scanf("%d %d %d %d %d", &x1, &y1, &x2, &y2, &direction) != 5) return 0;
        int delta = direction == 0 ? 1 : -1;
        update(x1, y1, delta);
        update(x1, y2 + 1, -delta);
        update(x2 + 1, y1, -delta);
        update(x2 + 1, y2 + 1, delta);
      } else if (command == 'D') {
        int x;
        int y;
        if (std::scanf("%d %d", &x, &y) != 2) return 0;
        if (x < 1 || x > rows || y < 1 || y > cols) continue;
        int shift = 0;
        for (int i = x; i > 0; i -= i & -i) {
          for (int j = y; j > 0; j -= j & -j) {
            shift += tree[static_cast<std::size_t>(i) * stride + j];
          }
        }
        shift %= 4;
        if (shift < 0) shift += 4;
        const char directions[] = "NESW";
        char cell = initial[static_cast<std::size_t>(x - 1) * cols + (y - 1)];
        int base = 0;
        while (directions[base] != cell) base++;
        std::putchar(directions[(base + shift) % 4]);
        std::putchar('\n');
      } else {
        return 0;
      }
    }
  }
  return 0;
}
