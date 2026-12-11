#include <cstdio>

static const int limit = 1000000;
static int phi[limit + 1];
static long long weighted[limit + 1];
static long long answer[limit + 1];

int main() {
  for (int value = 0; value <= limit; value++) phi[value] = value;
  for (int value = 2; value <= limit; value++) {
    if (phi[value] != value) continue;
    for (int multiple = value; multiple <= limit; multiple += value) {
      phi[multiple] -= phi[multiple] / value;
    }
  }
  for (int divisor = 2; divisor <= limit; divisor++) {
    const long long contribution = static_cast<long long>(divisor) * phi[divisor];
    for (int multiple = divisor; multiple <= limit; multiple += divisor) {
      weighted[multiple] += contribution;
    }
  }
  for (int value = 1; value <= limit; value++) {
    answer[value] = value * (1 + weighted[value] / 2);
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int value;
    if (std::scanf("%d", &value) != 1) return 0;
    std::printf("%lld\n", answer[value]);
  }
  return 0;
}
