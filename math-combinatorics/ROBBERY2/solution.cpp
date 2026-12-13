#include <cstdio>

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  while (testCount--) {
    long long coins;
    int bandits;
    if (std::scanf("%lld %d", &coins, &bandits) != 2) return 0;
    long long low = 0;
    long long high = 2000000000LL;
    while (low < high) {
      long long middle = low + (high - low + 1) / 2;
      if (middle * (middle + 1) / 2 <= coins) {
        low = middle;
      } else {
        high = middle - 1;
      }
    }
    long long turns = low;
    long long remainder = coins - turns * (turns + 1) / 2;
    int lastBandit = static_cast<int>(turns % bandits) + 1;
    for (int index = 1; index <= bandits; index++) {
      long long count = 0;
      if (index <= turns) {
        count = (turns - index) / bandits + 1;
      }
      long long amount = count * index + static_cast<long long>(bandits) * count * (count - 1) / 2;
      if (index == lastBandit) {
        amount += remainder;
      }
      if (index > 1) std::printf(" ");
      std::printf("%lld", amount);
    }
    std::printf("\n");
  }
  return 0;
}
