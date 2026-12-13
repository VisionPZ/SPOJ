#include <cstdio>
#include <functional>
#include <queue>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    long long a;
    long long b;
    long long c;
    int n;
    if (std::scanf("%lld %lld %lld %d", &a, &b, &c, &n) != 4) return 0;
    constexpr long long kMod = 1000000007LL;
    std::vector<int> lowerStorage;
    std::vector<int> upperStorage;
    lowerStorage.reserve(static_cast<std::size_t>(n) + 2);
    upperStorage.reserve(static_cast<std::size_t>(n) + 2);
    std::priority_queue<int> lower(std::less<int>(), std::move(lowerStorage));
    std::priority_queue<int, std::vector<int>, std::greater<int>> upper(
        std::greater<int>(), std::move(upperStorage));
    long long sum = 0;
    long long value = 1;
    for (int index = 1; index <= n; index++) {
      if (index > 1) value = (a * lower.top() + b * index + c) % kMod;
      sum += value;
      int current = static_cast<int>(value);
      if (lower.empty() || current <= lower.top()) {
        lower.push(current);
      } else {
        upper.push(current);
      }
      if (lower.size() > upper.size() + 1) {
        upper.push(lower.top());
        lower.pop();
      } else if (upper.size() > lower.size()) {
        lower.push(upper.top());
        upper.pop();
      }
    }
    std::printf("%lld\n", sum);
  }
  return 0;
}
