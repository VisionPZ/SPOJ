#include <cstdio>
#include <vector>

static const int limit = 1000000;
static int sigma[limit + 1];
static int prefix[limit + 1];

int main() {
  for (int divisor = 1; divisor <= limit; divisor++) {
    for (int multiple = divisor; multiple <= limit; multiple += divisor) {
      sigma[multiple] += divisor;
    }
  }
  int highest = 0;
  for (int value = 1; value <= limit; value++) {
    if (sigma[value] > highest) highest = sigma[value];
  }
  std::vector<char> composite(highest + 1, 0);
  if (highest >= 0) composite[0] = 1;
  if (highest >= 1) composite[1] = 1;
  for (int value = 2; static_cast<long long>(value) * value <= highest; value++) {
    if (composite[value]) continue;
    for (long long multiple = static_cast<long long>(value) * value;
         multiple <= highest; multiple += value) {
      composite[multiple] = 1;
    }
  }
  for (int value = 1; value <= limit; value++) {
    prefix[value] = prefix[value - 1] + (composite[sigma[value]] ? 0 : 1);
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int first, second;
    if (std::scanf("%d %d", &first, &second) != 2) return 0;
    std::printf("%d\n", prefix[second] - prefix[first - 1]);
  }
  return 0;
}
