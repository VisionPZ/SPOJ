#include <cstdio>

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  static const int unitDigit[4] = {1, 3, 9, 7};
  while (testCount--) {
    long long smallerIndex, largerIndex;
    if (std::scanf("%lld %lld", &smallerIndex, &largerIndex) != 2) return 0;
    long long difference = (largerIndex - smallerIndex) % 4;
    std::printf("%d\n", unitDigit[difference]);
  }
  return 0;
}
