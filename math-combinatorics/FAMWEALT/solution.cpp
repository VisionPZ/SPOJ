#include <cstdio>

namespace {

int pathExponent(long long node) {
  int exponent = 0;
  while (node > 1) {
    long long parent = node / 2;
    if (parent % 2 == 1 && node % 2 == 1) {
      exponent += 2;
    } else {
      exponent += 1;
    }
    node = parent;
  }
  return exponent;
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 0; index < caseCount; index++) {
    long long x;
    long long y;
    int wealth;
    if (std::scanf("%lld %lld %d", &x, &y, &wealth) != 3) return 0;
    int shift = pathExponent(x) - pathExponent(y);
    double value = static_cast<double>(wealth);
    if (shift >= 0) {
      value *= static_cast<double>(1LL << shift);
    } else {
      value /= static_cast<double>(1LL << (-shift));
    }
    std::printf("%.6f\n", value);
  }
  return 0;
}
