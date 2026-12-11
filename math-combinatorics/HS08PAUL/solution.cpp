#include <cmath>
#include <cstdio>
#include <vector>

int main() {
  const int limit = 10000000;
  std::vector<char> composite(limit + 1, 0);
  composite[0] = 1;
  composite[1] = 1;
  for (int value = 2; static_cast<long long>(value) * value <= limit; value++) {
    if (composite[value]) continue;
    for (long long multiple = static_cast<long long>(value) * value;
         multiple <= limit; multiple += value) {
      composite[multiple] = 1;
    }
  }
  std::vector<char> good(limit + 1, 0);
  for (int y = 0;; y++) {
    const long long y4 = static_cast<long long>(y) * y * y * y;
    if (y4 > limit) break;
    for (int x = 0;; x++) {
      const long long value = static_cast<long long>(x) * x + y4;
      if (value > limit) break;
      if (!composite[value]) good[value] = 1;
    }
  }
  std::vector<int> prefix(limit + 1, 0);
  for (int value = 2; value <= limit; value++) {
    prefix[value] = prefix[value - 1] + good[value];
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    if (n > limit) n = limit;
    std::printf("%d\n", prefix[n]);
  }
  return 0;
}
