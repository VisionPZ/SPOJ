#include <algorithm>
#include <cstdio>

static const int limit = 1000000;
static int phi[limit + 1];
static long long prefix[limit + 1];
static long long difference[limit + 2];
static long long answer[limit + 1];

int main() {
  for (int value = 0; value <= limit; value++) phi[value] = value;
  for (int value = 2; value <= limit; value++) {
    if (phi[value] != value) continue;
    for (int multiple = value; multiple <= limit; multiple += value) {
      phi[multiple] -= phi[multiple] / value;
    }
  }
  for (int value = 1; value <= limit; value++) prefix[value] = prefix[value - 1] + phi[value];
  for (int divisor = 1; divisor <= limit; divisor++) {
    for (int quotient = 2; quotient <= limit / divisor; quotient++) {
      const long long contribution = static_cast<long long>(divisor) * (prefix[quotient] - 1);
      const int start = divisor * quotient;
      const int end = std::min(limit, start + divisor - 1);
      difference[start] += contribution;
      difference[end + 1] -= contribution;
    }
  }
  long long running = 0;
  for (int value = 1; value <= limit; value++) {
    running += difference[value];
    answer[value] = running;
  }
  int value;
  while (std::scanf("%d", &value) == 1 && value != 0) {
    std::printf("%lld\n", answer[value]);
  }
  return 0;
}
