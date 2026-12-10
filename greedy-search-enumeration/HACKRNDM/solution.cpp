#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int elementCount;
  long long target;
  if (std::scanf("%d %lld", &elementCount, &target) != 2) return 0;
  std::vector<int> values(elementCount);
  for (int index = 0; index < elementCount; index++) {
    if (std::scanf("%d", &values[index]) != 1) return 0;
  }
  std::sort(values.begin(), values.end());
  long long pairCount = 0;
  int left = 0;
  for (int right = 0; right < elementCount; right++) {
    while (left < right && static_cast<long long>(values[right]) - values[left] > target) {
      left++;
    }
    if (left < right && static_cast<long long>(values[right]) - values[left] == target) {
      pairCount++;
    }
  }
  std::printf("%lld\n", pairCount);
  return 0;
}
