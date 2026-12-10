#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long third, thirdLast, sum;
    if (std::scanf("%lld %lld %lld", &third, &thirdLast, &sum) != 3) return 0;
    const long long length = static_cast<long long>(
        static_cast<__int128>(2) * sum / (third + thirdLast));
    const long long difference = (thirdLast - third) / (length - 5);
    const long long first = third - 2 * difference;
    std::printf("%lld\n", length);
    for (long long index = 0; index < length; index++) {
      std::printf(index ? " %lld" : "%lld", first + index * difference);
    }
    std::printf("\n");
  }
  return 0;
}
