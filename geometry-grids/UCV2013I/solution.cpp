#include <cmath>
#include <cstdio>

int main() {
  const double pi = std::acos(-1.0);
  while (true) {
    int r;
    int n;
    if (std::scanf("%d %d", &r, &n) != 2) return 0;
    if (r == 0 && n == 0) break;
    std::printf("%.2f\n", r / std::sin(pi / (2.0 * n)));
  }
  return 0;
}
