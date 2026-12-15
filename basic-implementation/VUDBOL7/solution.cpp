#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  std::vector<long long> fib;
  fib.push_back(0);
  fib.push_back(1);
  while (fib.back() <= 4000000000LL) {
    std::size_t size = fib.size();
    fib.push_back(fib[size - 1] + fib[size - 2]);
  }
  while (true) {
    int count;
    if (std::scanf("%d", &count) != 1) break;
    if (count == 0) break;
    std::vector<long long> values;
    values.reserve(static_cast<std::size_t>(count));
    for (int index = 0; index < count; index++) {
      long long value;
      if (std::scanf("%lld", &value) != 1) return 0;
      values.push_back(value);
    }
    for (long long &value : values) {
      std::vector<long long>::iterator position =
          std::lower_bound(fib.begin(), fib.end(), value);
      if (position == fib.end()) {
        value = fib.back();
        continue;
      }
      long long best = *position;
      if (position != fib.begin()) {
        long long lower = *(position - 1);
        if (value - lower < best - value) best = lower;
      }
      value = best;
    }
    std::sort(values.begin(), values.end());
    for (int index = 0; index < count; index++) {
      if (index != 0) std::putchar(' ');
      std::printf("%lld", values[index]);
    }
    std::putchar('\n');
  }
  return 0;
}
