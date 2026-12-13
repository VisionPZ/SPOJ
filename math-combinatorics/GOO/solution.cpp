#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int bitCount;
    if (std::scanf("%d", &bitCount) != 1) return 0;
    unsigned long long numbers = 1ULL << (bitCount - 1);
    unsigned long long ones =
        numbers + static_cast<unsigned long long>(bitCount - 1) * (numbers / 2);
    std::printf("%llu %llu\n", numbers, ones);
  }
  return 0;
}
