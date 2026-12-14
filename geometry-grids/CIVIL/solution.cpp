#include <cstdio>

int main() {
  double h, w, f;
  while (std::scanf("%lf %lf %lf", &h, &w, &f) == 3) {
    if (h == 0.0 && w == 0.0 && f == 0.0) break;
    double height = (f * f - 1.0) * w * w / (16.0 * h);
    if (height < 0.0) height = 0.0;
    if (height > h) height = h;
    std::printf("%.3f\n", height + 1e-9);
  }
  return 0;
}
