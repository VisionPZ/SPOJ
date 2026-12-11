#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int friendCount;
    long long target;
    if (std::scanf("%d %lld", &friendCount, &target) != 2) return 0;
    std::vector<int> money(friendCount);
    for (int index = 0; index < friendCount; index++) {
      if (std::scanf("%d", &money[index]) != 1) return 0;
    }
    std::sort(money.begin(), money.end());
    long long pairs = 0;
    int left = 0;
    int right = friendCount - 1;
    while (left < right) {
      const long long sum = static_cast<long long>(money[left]) + money[right];
      if (sum == target) {
        pairs++;
        left++;
        right--;
      } else if (sum < target) {
        left++;
      } else {
        right--;
      }
    }
    std::printf("%lld\n", pairs);
  }
  return 0;
}
