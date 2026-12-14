#include <cstdio>

int main() {
  const int dx[4] = {1, 0, -1, 0};
  const int dy[4] = {0, 1, 0, -1};
  char token[256];
  while (std::scanf("%255s", token) == 1) {
    int x = 300;
    int y = 420;
    int direction = 0;
    std::printf("%d %d moveto\n", x, y);
    x += 10;
    std::printf("%d %d lineto\n", x, y);
    for (const char *p = token; *p; ++p) {
      if (*p == 'V') {
        direction = (direction + 1) % 4;
      } else {
        direction = (direction + 3) % 4;
      }
      x += 10 * dx[direction];
      y += 10 * dy[direction];
      std::printf("%d %d lineto\n", x, y);
    }
    std::printf("stroke\nshowpage\n");
  }
  return 0;
}
