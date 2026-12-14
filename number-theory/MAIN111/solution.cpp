#include <cstdio>
#include <vector>

int main() {
  const int LIMIT = 100000;
  std::vector<bool> composite(LIMIT + 1, false);
  composite[0] = true;
  composite[1] = true;
  for (int p = 2; p * p <= LIMIT; p++) {
    if (composite[p]) continue;
    for (int multiple = p * p; multiple <= LIMIT; multiple += p) {
      composite[multiple] = true;
    }
  }
  std::vector<int> prefix(LIMIT + 1, 0);
  for (int n = 1; n <= LIMIT; n++) {
    int digits[6];
    int length = 0;
    for (int value = n; value > 0; value /= 10) {
      digits[length++] = value % 10;
    }
    bool hasPrime = false;
    for (int mask = 1; mask < (1 << length) && !hasPrime; mask++) {
      int value = 0;
      for (int index = length - 1; index >= 0; index--) {
        if (mask & (1 << index)) value = value * 10 + digits[index];
      }
      if (value >= 2 && !composite[value]) hasPrime = true;
    }
    prefix[n] = prefix[n - 1] + (hasPrime ? 0 : 1);
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int low, high;
    if (std::scanf("%d %d", &low, &high) != 2) return 0;
    if (low > high) {
      int temp = low;
      low = high;
      high = temp;
    }
    std::printf("%d\n", prefix[high] - prefix[low - 1]);
  }
  return 0;
}
