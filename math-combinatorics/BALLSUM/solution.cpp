#include <cstdio>

static long long gcd(long long first, long long second) {
  while (second != 0) {
    long long remainder = first % second;
    first = second;
    second = remainder;
  }
  return first;
}

int main() {
  while (true) {
    long long ballCount;
    long long limit;
    if (std::scanf("%lld %lld", &ballCount, &limit) != 2) return 0;
    if (ballCount == -1 && limit == -1) break;
    long long half = limit >= 2 ? (limit - 1) / 2 : 0;
    long long favorable = half * (limit - half - 1);
    long long total = ballCount * (ballCount - 1) / 2;
    if (favorable == 0) {
      std::printf("0\n");
      continue;
    }
    long long divisor = gcd(favorable, total);
    favorable /= divisor;
    total /= divisor;
    if (favorable == total) {
      std::printf("1\n");
    } else {
      std::printf("%lld/%lld\n", favorable, total);
    }
  }
  return 0;
}
