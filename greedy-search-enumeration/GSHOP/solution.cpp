#include <algorithm>
#include <cstdio>
#include <vector>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int elementCount;
    int operationCount;
    if (std::scanf("%d %d", &elementCount, &operationCount) != 2) return 0;
    std::vector<int> values(elementCount);
    long long total = 0;
    for (int index = 0; index < elementCount; index++) {
      if (std::scanf("%d", &values[index]) != 1) return 0;
      total += values[index];
    }
    std::sort(values.begin(), values.end());
    long long gain = 0;
    int negatives = 0;
    int zeros = 0;
    long long smallest = -1;
    for (int value : values) {
      if (value < 0) {
        if (negatives < operationCount) gain -= value;
        negatives++;
      } else if (value == 0) {
        zeros++;
      }
      long long magnitude = value < 0 ? -static_cast<long long>(value) : value;
      if (magnitude != 0 && (smallest < 0 || magnitude < smallest)) smallest = magnitude;
    }
    int flipped = std::min(negatives, operationCount);
    int leftover = operationCount - flipped;
    long long penalty = 0;
    if (zeros == 0 && leftover % 2 == 1) penalty = 2 * smallest;
    std::printf("%lld\n", total + 2 * gain - penalty);
  }
  return 0;
}
