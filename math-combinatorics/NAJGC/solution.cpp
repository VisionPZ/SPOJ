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
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 1; index <= caseCount; index++) {
    long long x1, y1, x2, y2;
    if (std::scanf("%lld %lld %lld %lld", &x1, &y1, &x2, &y2) != 4) return 0;
    long long wins = x1 * (x2 + 1) + y1 * (y2 + 1);
    long long total = (x1 + y1) * (x2 + y2 + 1);
    if (wins == 0) {
      std::printf("Case %d: 0\n", index);
      continue;
    }
    long long divisor = gcd(wins, total);
    std::printf("Case %d: %lld/%lld\n", index, wins / divisor, total / divisor);
  }
  return 0;
}
