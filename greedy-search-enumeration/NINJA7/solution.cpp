#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <functional>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int elementCount;
    if (std::scanf("%d", &elementCount) != 1) return 0;
    std::vector<long long> difference;
    difference.reserve(static_cast<std::size_t>(elementCount));
    for (int index = 0; index < elementCount; index++) {
      long long value;
      if (std::scanf("%lld", &value) != 1) return 0;
      difference.push_back(value);
    }
    for (long long& slot : difference) {
      long long value;
      if (std::scanf("%lld", &value) != 1) return 0;
      slot -= value;
    }
    std::sort(difference.begin(), difference.end(), std::greater<long long>());
    long long running = 0;
    int taken = 0;
    for (long long value : difference) {
      running += value;
      if (running < 0) break;
      taken++;
    }
    std::printf("%d\n", taken);
  }
  return 0;
}
