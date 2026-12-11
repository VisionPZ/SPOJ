#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int stationCount;
    long long limit;
    if (std::scanf("%d %lld", &stationCount, &limit) != 2) return 0;
    std::vector<long long> people(stationCount);
    for (int index = 0; index < stationCount; index++) {
      if (std::scanf("%lld", &people[index]) != 1) return 0;
    }
    int left = 0;
    long long sum = 0;
    int bestLength = 0;
    long long bestSum = 0;
    for (int right = 0; right < stationCount; right++) {
      sum += people[right];
      while (sum > limit && left <= right) {
        sum -= people[left];
        left++;
      }
      const int length = right - left + 1;
      if (length > bestLength) {
        bestLength = length;
        bestSum = sum;
      } else if (length == bestLength && sum < bestSum) {
        bestSum = sum;
      }
    }
    std::printf("%lld %d\n", bestSum, bestLength);
  }
  return 0;
}
