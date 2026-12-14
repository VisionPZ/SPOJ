#include <cstdio>
#include <vector>

int main() {
  const int kMaxN = 40;
  int ways[kMaxN + 1];
  ways[0] = 1;
  ways[1] = 1;
  ways[2] = 1;
  ways[3] = 1;
  for (int n = 4; n <= kMaxN; n++) {
    ways[n] = ways[n - 1] + ways[n - 4];
  }
  const int limit = ways[kMaxN];
  std::vector<char> composite(limit + 1, 0);
  composite[0] = 1;
  composite[1] = 1;
  for (int value = 2; value <= limit; value++) {
    if (composite[value]) continue;
    for (int multiple = value * 2; multiple <= limit; multiple += value) {
      composite[multiple] = 1;
    }
  }
  std::vector<int> primeCount(limit + 1, 0);
  for (int value = 1; value <= limit; value++) {
    primeCount[value] = primeCount[value - 1] + (composite[value] ? 0 : 1);
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    std::printf("%d\n", primeCount[ways[n]]);
  }
  return 0;
}
