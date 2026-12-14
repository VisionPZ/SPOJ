#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int n;
  while (std::scanf("%d", &n) == 1 && n != -1) {
    std::vector<long long> x(n), y(n), weight(n);
    for (int i = 0; i < n; i++) {
      if (std::scanf("%lld", &x[i]) != 1) return 0;
    }
    for (int i = 0; i < n; i++) {
      if (std::scanf("%lld", &y[i]) != 1) return 0;
    }
    for (int i = 0; i < n; i++) {
      long long low = x[i > 0 ? i - 1 : i];
      long long high = x[i + 1 < n ? i + 1 : i];
      weight[i] = high - low;
    }
    std::sort(weight.begin(), weight.end());
    std::sort(y.begin(), y.end());
    long long twice = 0;
    for (int i = 0; i < n; i++) {
      twice += weight[i] * y[i];
    }
    std::printf("%lld.%d\n", twice / 2, twice % 2 == 0 ? 0 : 5);
  }
  return 0;
}
