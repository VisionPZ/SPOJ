#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int toyCount;
    if (std::scanf("%d", &toyCount) != 1) return 0;
    std::vector<long long> prefix(toyCount + 1, 0);
    for (int index = 0; index < toyCount; index++) {
      long long price;
      if (std::scanf("%lld", &price) != 1) return 0;
      prefix[index + 1] = prefix[index] + price;
    }
    std::vector<long long> best(toyCount + 4, 0);
    for (int index = toyCount - 1; index >= 0; index--) {
      long long value = 0;
      for (int take = 1; take <= 3 && index + take <= toyCount; take++) {
        const long long mine = prefix[index + take] - prefix[index];
        const int next = index + 2 * take;
        value = std::max(value, mine + (next <= toyCount ? best[next] : 0));
      }
      best[index] = value;
    }
    std::printf("%lld\n", best[0]);
  }
  return 0;
}
