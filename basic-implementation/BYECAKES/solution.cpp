#include <cstdio>

int main() {
  while (true) {
    int have[4];
    int need[4];
    if (std::scanf("%d %d %d %d %d %d %d %d", &have[0], &have[1], &have[2], &have[3],
                   &need[0], &need[1], &need[2], &need[3]) != 8) {
      return 0;
    }
    if (have[0] == -1) break;
    int cakes = 0;
    for (int index = 0; index < 4; index++) {
      const int required = (have[index] + need[index] - 1) / need[index];
      if (required > cakes) cakes = required;
    }
    for (int index = 0; index < 4; index++) {
      std::printf(index ? " %d" : "%d", cakes * need[index] - have[index]);
    }
    std::printf("\n");
  }
  return 0;
}
