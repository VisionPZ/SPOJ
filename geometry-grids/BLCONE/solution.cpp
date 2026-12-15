#include <cmath>
#include <cstdio>

int main() {
  int partyCount;
  if (std::scanf("%d", &partyCount) != 1) return 0;
  for (int party = 0; party < partyCount; party++) {
    int radius;
    int height;
    if (std::scanf("%d %d", &radius, &height) != 2) return 0;
    const double r = radius;
    const double hMax = height;
    const double slant = std::sqrt(r * r + hMax * hMax);
    const auto surplus = [&](double h) {
      return r * h * h * h / 3.0 + slant * h * h - 2.0 * slant * hMax * hMax;
    };
    double level = hMax;
    if (surplus(hMax) >= 0.0) {
      double low = 0.0;
      double high = hMax;
      for (int step = 0; step < 100; step++) {
        const double mid = (low + high) / 2.0;
        if (surplus(mid) < 0.0) {
          low = mid;
        } else {
          high = mid;
        }
      }
      level = (low + high) / 2.0;
    }
    std::printf("%.6f\n", level);
  }
  return 0;
}
