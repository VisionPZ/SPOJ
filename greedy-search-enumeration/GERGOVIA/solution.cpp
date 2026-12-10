#include <cstdio>

int main() {
  int houseCount;
  while (std::scanf("%d", &houseCount) == 1 && houseCount != 0) {
    long long balance = 0;
    long long work = 0;
    for (int index = 0; index < houseCount; index++) {
      int wine;
      if (std::scanf("%d", &wine) != 1) return 0;
      balance += wine;
      work += balance < 0 ? -balance : balance;
    }
    std::printf("%lld\n", work);
  }
  return 0;
}
