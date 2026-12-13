#include <cmath>
#include <cstdio>

int main() {
  const double gravity = 9.8;
  int speed;
  int height;
  while (std::scanf("%d %d", &speed, &height) == 2) {
    if (speed == -1 && height == -1) break;
    double radius = (speed / gravity) *
                    std::sqrt((double)speed * speed + 2.0 * gravity * height);
    std::printf("%.6f\n", radius);
  }
  return 0;
}
