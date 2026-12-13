#include <cstdio>

int main() {
  long long factorial[13];
  factorial[0] = 1;
  for (int value = 1; value <= 12; value++) {
    factorial[value] = factorial[value - 1] * value;
  }
  int n;
  int k;
  while (std::scanf("%d %d", &n, &k) == 2) {
    long long coefficient = factorial[n];
    for (int index = 0; index < k; index++) {
      int count;
      if (std::scanf("%d", &count) != 1) return 0;
      coefficient /= factorial[count];
    }
    std::printf("%lld\n", coefficient);
  }
  return 0;
}
