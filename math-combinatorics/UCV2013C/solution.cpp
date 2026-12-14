#include <cstdio>

int main() {
  long long d = 0;
  long long f = 0;
  long long b = 0;
  long long m = 0;
  while (std::scanf("%lld %lld %lld %lld", &d, &f, &b, &m) == 4) {
    if (d == 0 && f == 0 && b == 0 && m == 0) break;
    long long plots = f * (f + 1) / 2 + 1;
    long long total = b * plots;
    if (total + m > d) {
      std::printf("The firm is trying to bankrupt Farmer Cream by %lld Bsf.\n",
                  total + m - d);
    } else {
      std::printf("Farmer Cream will have %lld Bsf to spend.\n", d - total);
    }
  }
  return 0;
}
