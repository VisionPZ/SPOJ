#include <cstdio>

int main() {
  int pentagonCount;
  while (std::scanf("%d", &pentagonCount) == 1 && pentagonCount != 0) {
    const long long marbles = (3LL * pentagonCount + 2) * (pentagonCount + 1) / 2;
    std::printf("%lld\n", marbles);
  }
  return 0;
}
