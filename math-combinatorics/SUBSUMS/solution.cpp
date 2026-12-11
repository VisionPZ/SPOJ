#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int elementCount;
  long long low, high;
  if (std::scanf("%d %lld %lld", &elementCount, &low, &high) != 3) return 0;
  int values[34];
  for (int index = 0; index < elementCount; index++) {
    if (std::scanf("%d", &values[index]) != 1) return 0;
  }
  const int firstHalf = elementCount / 2;
  const int secondHalf = elementCount - firstHalf;
  std::vector<long long> firstSums(1 << firstHalf, 0);
  for (int mask = 1; mask < (1 << firstHalf); mask++) {
    const int bit = __builtin_ctz(mask);
    firstSums[mask] = firstSums[mask & (mask - 1)] + values[bit];
  }
  std::vector<long long> secondSums(1 << secondHalf, 0);
  for (int mask = 1; mask < (1 << secondHalf); mask++) {
    const int bit = __builtin_ctz(mask);
    secondSums[mask] = secondSums[mask & (mask - 1)] + values[firstHalf + bit];
  }
  std::sort(firstSums.begin(), firstSums.end());
  long long answer = 0;
  for (const long long sum : secondSums) {
    answer += std::upper_bound(firstSums.begin(), firstSums.end(), high - sum) -
              std::lower_bound(firstSums.begin(), firstSums.end(), low - sum);
  }
  std::printf("%lld\n", answer);
  return 0;
}
