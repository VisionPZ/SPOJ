#include <cstdio>
#include <numeric>

int main() {
  while (true) {
    int supplierCount;
    if (std::scanf("%d", &supplierCount) != 1) return 0;
    if (supplierCount == 0) break;
    long long volume = 0;
    int side = 0;
    for (int index = 0; index < supplierCount; index++) {
      int width;
      int height;
      int depth;
      if (std::scanf("%d %d %d", &width, &height, &depth) != 3) return 0;
      side = std::gcd(side, std::gcd(width, std::gcd(height, depth)));
      volume += static_cast<long long>(width) * height * depth;
    }
    long long cube = static_cast<long long>(side) * side * side;
    std::printf("%lld\n", volume / cube);
  }
  return 0;
}
