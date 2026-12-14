#include <cstdio>

int main() {
  int dataSets;
  if (std::scanf("%d", &dataSets) != 1) return 0;
  for (int index = 0; index < dataSets; index++) {
    int number;
    long long base, x, y;
    if (std::scanf("%d %lld %lld %lld", &number, &base, &x, &y) != 4) return 0;
    long long result = 0;
    long long place = 1;
    while (x > 0 || y > 0) {
      result += ((x % base + y % base) % base) * place;
      place *= base;
      x /= base;
      y /= base;
    }
    std::printf("%d %lld\n", number, result);
  }
  return 0;
}
