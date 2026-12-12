#include <cstdio>

int main() {
  int count;
  if (std::scanf("%d", &count) != 1) return 0;
  unsigned long long basis[64] = {0};
  for (int index = 0; index < count; index++) {
    unsigned long long value;
    if (std::scanf("%llu", &value) != 1) return 0;
    for (int bit = 63; bit >= 0; bit--) {
      if (((value >> bit) & 1ULL) == 0) continue;
      if (basis[bit] == 0) {
        basis[bit] = value;
        break;
      }
      value ^= basis[bit];
    }
  }
  unsigned long long answer = 0;
  for (int bit = 63; bit >= 0; bit--) {
    if ((answer ^ basis[bit]) > answer) answer ^= basis[bit];
  }
  std::printf("%llu\n", answer);
  return 0;
}
