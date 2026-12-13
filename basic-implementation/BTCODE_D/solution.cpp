#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int restaurants, slots;
    if (std::scanf("%d %d", &restaurants, &slots) != 2) return 0;
    static int waiters[100][100];
    static int customers[100][100];
    for (int i = 0; i < restaurants; i++)
      for (int j = 0; j < slots; j++)
        if (std::scanf("%d", &waiters[i][j]) != 1) return 0;
    for (int i = 0; i < restaurants; i++)
      for (int j = 0; j < slots; j++)
        if (std::scanf("%d", &customers[i][j]) != 1) return 0;
    long long profit = 0;
    for (int i = 0; i < restaurants; i++) {
      long long best = 0;
      for (int j = 0; j < slots; j++) {
        int price;
        if (std::scanf("%d", &price) != 1) return 0;
        int served = waiters[i][j] < customers[i][j] ? waiters[i][j] : customers[i][j];
        long long earned = 1LL * served * price;
        if (earned > best) best = earned;
      }
      profit += best;
    }
    std::printf("%lld\n", profit);
  }
  return 0;
}
