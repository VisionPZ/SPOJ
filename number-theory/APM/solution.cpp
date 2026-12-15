#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long primeValue;
    if (std::scanf("%lld", &primeValue) != 1) return 0;
    if (primeValue % 2 == 0) {
      std::printf("-1\n");
    } else {
      long long largerRoot = (primeValue + 1) / 2;
      long long smallerRoot = (primeValue - 1) / 2;
      std::printf("%lld %lld\n", largerRoot, smallerRoot);
    }
  }
  return 0;
}
