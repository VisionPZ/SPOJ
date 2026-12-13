#include <cstdio>

int main() {
  unsigned long long choose[64][64] = {};
  for (int n = 0; n < 64; n++) {
    choose[n][0] = 1;
    for (int k = 1; k <= n; k++) {
      choose[n][k] = choose[n - 1][k - 1] + choose[n - 1][k];
    }
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    unsigned long long limit;
    if (std::scanf("%llu", &limit) != 1) return 0;
    if (limit == 0) {
      std::printf("0\n");
      continue;
    }
    int length = 0;
    for (unsigned long long value = limit; value > 0; value >>= 1) length++;
    unsigned long long answer = 0;
    for (int bits = 2; bits < length; bits += 2) {
      answer += choose[bits - 1][bits / 2 - 1];
    }
    if (length % 2 == 0) {
      int needed = length / 2 - 1;
      int ones = 0;
      unsigned long long rest = limit ^ (1ULL << (length - 1));
      for (int bit = length - 2; bit >= 0 && ones <= needed; bit--) {
        if ((rest >> bit) & 1ULL) {
          int missing = needed - ones;
          if (missing <= bit) answer += choose[bit][missing];
          ones++;
        }
      }
      if (ones == needed) answer++;
    }
    std::printf("%llu\n", answer);
  }
  return 0;
}
