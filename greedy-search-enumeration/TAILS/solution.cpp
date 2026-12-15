#include <cstdio>

int main() {
  const int coinCount = 20;
  int coins[coinCount];
  for (int index = 0; index < coinCount; index++) {
    if (std::scanf("%d", &coins[index]) != 1) return 0;
  }
  int best = -1;
  for (int first = 0; first < 2; first++) {
    int state[coinCount];
    for (int index = 0; index < coinCount; index++) {
      state[index] = coins[index];
    }
    int flips = 0;
    if (first == 1) {
      state[0] ^= 1;
      state[1] ^= 1;
      flips = 1;
    }
    for (int index = 1; index < coinCount; index++) {
      if (state[index - 1] == 1) {
        state[index - 1] ^= 1;
        state[index] ^= 1;
        if (index + 1 < coinCount) {
          state[index + 1] ^= 1;
        }
        flips++;
      }
    }
    if (state[coinCount - 1] == 0 && (best < 0 || flips < best)) {
      best = flips;
    }
  }
  std::printf("%d\n", best);
  return 0;
}
