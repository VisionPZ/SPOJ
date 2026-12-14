#include <cstdio>

int main() {
  int answer[100] = {0};
  int regions;
  while (std::scanf("%d", &regions) == 1 && regions != 0) {
    if (regions < 13 || regions >= 100) continue;
    if (answer[regions] == 0) {
      for (int step = 1; answer[regions] == 0; step++) {
        int survivor = 0;
        for (int size = 2; size < regions; size++) {
          survivor = (survivor + step) % size;
        }
        if (survivor == 11) answer[regions] = step;
      }
    }
    std::printf("%d\n", answer[regions]);
  }
  return 0;
}
