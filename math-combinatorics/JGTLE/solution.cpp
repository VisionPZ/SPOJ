#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int tc = 1; tc <= caseCount; ++tc) {
    int a, b, c;
    if (std::scanf("%d %d %d", &a, &b, &c) != 3) return 0;
    long long sumB = static_cast<long long>(b) * (b + 1) / 2;
    long long sumC = static_cast<long long>(c) * (c + 1) / 2;
    long long result = static_cast<long long>(a) * sumB * sumC;
    std::printf("Case %d: %lld\n", tc, result);
  }
  return 0;
}
