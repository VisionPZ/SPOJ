#include <cstdio>

long long gcd64(long long a, long long b) {
  while (b != 0) {
    long long r = a % b;
    a = b;
    b = r;
  }
  return a < 0 ? -a : a;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; index++) {
    long long k, n, x1, y1, x2, y2;
    if (std::scanf("%lld %lld %lld %lld %lld %lld", &k, &n, &x1, &y1, &x2, &y2) != 6) return 0;
    long long dx = x2 - x1;
    long long dy = y2 - y1;
    long long d = gcd64(k, n);
    bool reachable;
    if (dx % d != 0 || dy % d != 0) {
      reachable = false;
    } else {
      long long a = k / d;
      long long b = n / d;
      if ((a + b) % 2 != 0) {
        reachable = true;
      } else {
        reachable = (dx / d - dy / d) % 2 == 0;
      }
    }
    std::printf("%s\n", reachable ? "TAK" : "NIE");
  }
  return 0;
}
