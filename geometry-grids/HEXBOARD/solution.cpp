#include <cstdio>
#include <string>
#include <vector>

int main() {
  int size;
  while (std::scanf("%d", &size) == 1 && size != -1) {
    int side = 4 * size - 1;
    std::vector<std::string> canvas(side, std::string(side, ' '));
    int rowOffset = 2 * size - 2;
    int columnOffset = 2 * size - 1;
    for (int i = -(size - 1); i <= size - 1; i++) {
      for (int j = -(size - 1); j <= size - 1; j++) {
        if (i + j > size - 1 || i + j < -(size - 1)) continue;
        int row = 2 * i + j + rowOffset;
        int center = 2 * j + columnOffset;
        canvas[row][center] = '_';
        canvas[row + 1][center - 1] = '/';
        canvas[row + 1][center + 1] = '\\';
        canvas[row + 2][center - 1] = '\\';
        canvas[row + 2][center] = '_';
        canvas[row + 2][center + 1] = '/';
      }
    }
    for (int row = 0; row < side; row++) {
      std::string line = canvas[row];
      while (!line.empty() && line.back() == ' ') line.pop_back();
      std::printf("%s\n", line.c_str());
    }
    std::printf("***\n");
  }
  return 0;
}
