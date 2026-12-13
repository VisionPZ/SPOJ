#include <cstdio>

int main() {
  unsigned long long low, high;
  if (std::scanf("%llu %llu", &low, &high) != 2) return 0;
  unsigned long long first = 1;
  while (first < low) {
    first <<= 1;
  }
  unsigned long long last = first;
  while (last <= high / 2) {
    last <<= 1;
  }
  if (last > high) {
    std::printf("0\n");
    return 0;
  }
  std::printf("%llu\n", (last << 1) - first);
  return 0;
}
