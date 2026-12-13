#include <algorithm>
#include <cstdio>

int main() {
  int tests;
  if (scanf("%d", &tests) != 1) return 0;
  while (tests-- > 0) {
    int count;
    if (scanf("%d", &count) != 1) return 0;
    static int heights[1000];
    static int rising[1000];
    static int falling[1000];
    for (int index = 0; index < count; index++) {
      if (scanf("%d", &heights[index]) != 1) return 0;
    }
    for (int index = 0; index < count; index++) {
      rising[index] = 1;
      for (int earlier = 0; earlier < index; earlier++) {
        if (heights[earlier] < heights[index]) {
          rising[index] = std::max(rising[index], rising[earlier] + 1);
        }
      }
    }
    for (int index = count - 1; index >= 0; index--) {
      falling[index] = 1;
      for (int later = count - 1; later > index; later--) {
        if (heights[later] < heights[index]) {
          falling[index] = std::max(falling[index], falling[later] + 1);
        }
      }
    }
    int best = 0;
    for (int index = 0; index < count; index++) {
      best = std::max(best, rising[index] + falling[index] - 1);
    }
    printf("%d\n", best);
  }
  return 0;
}
