#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    long long lowerSquare;
    long long upperSquare;
    if (std::scanf("%lld %lld", &lowerSquare, &upperSquare) != 2) return 0;
    long long lowerRoot = 0;
    while (lowerRoot * lowerRoot < lowerSquare) lowerRoot++;
    long long upperRoot = lowerRoot;
    while ((upperRoot + 1) * (upperRoot + 1) <= upperSquare) upperRoot++;
    unsigned int andResult = ~0u;
    unsigned int xorResult = 0;
    for (long long root = lowerRoot; root < upperRoot; root++) {
      unsigned int difference = static_cast<unsigned int>(2 * root + 1);
      andResult &= difference;
      xorResult ^= difference;
    }
    std::printf("%u\n", andResult & xorResult);
  }
  return 0;
}
