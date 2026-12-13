#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int elementCount;
    if (std::scanf("%d", &elementCount) != 1) return 0;
    std::vector<int> values(elementCount);
    for (int index = 0; index < elementCount; index++) {
      if (std::scanf("%d", &values[index]) != 1) return 0;
    }
    long long target;
    if (std::scanf("%lld", &target) != 1) return 0;
    std::sort(values.begin(), values.end());
    bool found = false;
    for (int first = 0; first + 2 < elementCount && !found; first++) {
      if (first > 0 && values[first] == values[first - 1]) continue;
      if (static_cast<long long>(values[first]) + values[first + 1] + values[first + 2] > target) break;
      if (static_cast<long long>(values[first]) + values[elementCount - 2] + values[elementCount - 1] < target) continue;
      int left = first + 1;
      int right = elementCount - 1;
      while (left < right) {
        long long sum = static_cast<long long>(values[first]) + values[left] + values[right];
        if (sum == target) {
          found = true;
          break;
        }
        if (sum < target) {
          left++;
        } else {
          right--;
        }
      }
    }
    std::printf("%s\n", found ? "YES" : "NO");
  }
  return 0;
}
