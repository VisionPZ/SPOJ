#include <cstdio>

int main() {
  int tests;
  if (scanf("%d", &tests) != 1) return 0;
  while (tests-- > 0) {
    int height, width, limit;
    if (scanf("%d %d %d", &height, &width, &limit) != 3) return 0;
    char grid[30][31];
    for (int row = 0; row < height; row++) {
      if (scanf("%30s", grid[row]) != 1) return 0;
    }
    int best = 1 << 30;
    for (int top = 0; top < height; top++) {
      int column[30] = {0};
      for (int bottom = top; bottom < height; bottom++) {
        for (int col = 0; col < width; col++) {
          if (grid[bottom][col] == 'C') column[col]++;
        }
        int left = 0;
        int sum = 0;
        for (int right = 0; right < width; right++) {
          sum += column[right];
          while (sum > limit && left <= right) {
            sum -= column[left];
            left++;
          }
          if (sum == limit && left <= right) {
            int start = left;
            while (start < right && column[start] == 0) start++;
            int area = (bottom - top + 1) * (right - start + 1);
            if (area < best) best = area;
          }
        }
      }
    }
    if (best == (1 << 30)) {
      printf("-1\n");
    } else {
      printf("%d\n", best);
    }
  }
  return 0;
}
