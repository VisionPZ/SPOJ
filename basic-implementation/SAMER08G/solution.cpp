#include <cstdio>
#include <vector>

int main() {
  int carCount;
  while (std::scanf("%d", &carCount) == 1 && carCount != 0) {
    std::vector<int> placed(carCount + 1, 0);
    bool valid = true;
    for (int position = 1; position <= carCount; position++) {
      int car;
      int delta;
      if (std::scanf("%d %d", &car, &delta) != 2) return 0;
      int start = position + delta;
      if (start < 1 || start > carCount || placed[start] != 0) {
        valid = false;
      } else {
        placed[start] = car;
      }
    }
    if (!valid) {
      std::printf("-1\n");
      continue;
    }
    for (int position = 1; position <= carCount; position++) {
      if (position > 1) std::printf(" ");
      std::printf("%d", placed[position]);
    }
    std::printf("\n");
  }
  return 0;
}
