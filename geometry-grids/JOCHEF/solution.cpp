#include <cstdio>

namespace {
constexpr int kMaxSide = 4000;
constexpr int kInputBuffer = 1 << 20;
int heights[kMaxSide];
int stackPosition[kMaxSide + 1];
int stackLeft[kMaxSide + 1];
char row[kMaxSide + 1];
char inputBuffer[kInputBuffer];
}

int main() {
  std::setvbuf(stdin, inputBuffer, _IOFBF, sizeof inputBuffer);
  int rows = 0;
  int columns = 0;
  while (std::scanf("%d %d", &rows, &columns) == 2) {
    if (rows == 0 && columns == 0) break;
    int factor = 0;
    if (std::scanf("%d", &factor) != 1) break;
    if (rows <= 0 || columns <= 0 || rows > kMaxSide || columns > kMaxSide) return 0;
    for (int index = 0; index < columns; index++) heights[index] = 0;
    int best = 0;
    for (int line = 0; line < rows; line++) {
      if (std::scanf("%4000s", row) != 1) return 0;
      int top = 0;
      for (int index = 0; index < columns; index++) {
        int current = row[index] == 'H' ? heights[index] + 1 : 0;
        heights[index] = current;
        int left = index;
        while (top > 0 && heights[stackPosition[top - 1]] >= current) {
          int position = stackPosition[top - 1];
          int start = stackLeft[top - 1];
          int area = heights[position] * (index - start);
          if (area > best) best = area;
          left = start;
          top--;
        }
        stackPosition[top] = index;
        stackLeft[top] = left;
        top++;
      }
      while (top > 0) {
        int position = stackPosition[top - 1];
        int start = stackLeft[top - 1];
        int area = heights[position] * (columns - start);
        if (area > best) best = area;
        top--;
      }
    }
    std::printf("%lld\n", static_cast<long long>(best) * factor);
  }
  return 0;
}
