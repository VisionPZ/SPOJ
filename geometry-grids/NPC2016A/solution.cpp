#include <cmath>
#include <cstdio>

int main() {
  int x = 0;
  int y = 0;
  int n = 0;
  if (std::scanf("%d %d %d", &x, &y, &n) != 3) return 0;
  (void)x;
  (void)y;
  std::printf("%.6f\n", 2.0 * std::sqrt(2.0) * static_cast<double>(n));
  return 0;
}
