#include <cmath>
#include <cstdio>

int main() {
  int cases = 0;
  if (std::scanf("%d", &cases) != 1) {
    return 0;
  }
  const double gravity = 9.806;
  const double pi = 2.0 * std::acos(0.0);
  for (int index = 1; index <= cases; ++index) {
    int target = 0;
    int speed = 0;
    if (std::scanf("%d %d", &target, &speed) != 2) {
      return 0;
    }
    const double ratio = static_cast<double>(target) * gravity /
                         static_cast<double>(speed * speed);
    if (ratio > 1.0) {
      std::printf("Scenario #%d: -1\n", index);
    } else {
      const double angle = std::asin(ratio) * 180.0 / pi / 2.0;
      std::printf("Scenario #%d: %.2f\n", index, angle);
    }
  }
  return 0;
}
