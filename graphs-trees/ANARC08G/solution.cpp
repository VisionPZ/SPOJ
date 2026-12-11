#include <cstdio>
#include <vector>

int main() {
  int bankCount;
  int caseIndex = 0;
  while (std::scanf("%d", &bankCount) == 1 && bankCount != 0) {
    std::vector<long long> net(bankCount, 0);
    long long total = 0;
    for (int row = 0; row < bankCount; row++) {
      for (int column = 0; column < bankCount; column++) {
        int amount;
        if (std::scanf("%d", &amount) != 1) return 0;
        total += amount;
        net[row] -= amount;
        net[column] += amount;
      }
    }
    long long needed = 0;
    for (int index = 0; index < bankCount; index++) {
      if (net[index] > 0) needed += net[index];
    }
    std::printf("%d. %lld %lld\n", ++caseIndex, total, needed);
  }
  return 0;
}
