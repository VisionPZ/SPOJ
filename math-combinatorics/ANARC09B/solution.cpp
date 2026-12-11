#include <cstdio>
#include <numeric>

int main() {
  long long width, height;
  while (std::scanf("%lld %lld", &width, &height) == 2) {
    if (width == 0 && height == 0) break;
    const long long common = std::gcd(width, height);
    std::printf("%lld\n", (width / common) * (height / common));
  }
  return 0;
}
