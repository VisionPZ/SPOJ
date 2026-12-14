#include <cstdio>

static long long gcdValue(long long a, long long b) {
  if (a < 0) a = -a;
  if (b < 0) b = -b;
  while (b != 0) {
    long long remainder = a % b;
    a = b;
    b = remainder;
  }
  return a;
}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long xs, ys, xd, yd;
    if (std::scanf("%lld %lld %lld %lld", &xs, &ys, &xd, &yd) != 4) return 0;
    long long sourceGcd = gcdValue(xs, ys);
    long long targetGcd = gcdValue(xd, yd);
    bool reachable;
    if (sourceGcd == 0) {
      reachable = targetGcd == 0;
    } else if (targetGcd == 0 || targetGcd % sourceGcd != 0) {
      reachable = false;
    } else {
      long long ratio = targetGcd / sourceGcd;
      reachable = (ratio & (ratio - 1)) == 0;
    }
    std::printf("%s\n", reachable ? "YES" : "NO");
  }
  return 0;
}
