#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

int main() {
  int houseCount;
  while (std::scanf("%d", &houseCount) == 1 && houseCount > 0) {
    std::vector<double> xs(houseCount), ys(houseCount);
    for (int index = 0; index < houseCount; index++) {
      if (std::scanf("%lf %lf", &xs[index], &ys[index]) != 2) return 0;
    }
    double low = 0.0;
    double high = 0.0;
    for (int index = 0; index < houseCount; index++) {
      high = std::max(high, std::sqrt(xs[index] * xs[index] + ys[index] * ys[index]));
    }
    for (int iteration = 0; iteration < 100; iteration++) {
      const double middle = 0.5 * (low + high);
      double lower = -1e300;
      double upper = 1e300;
      bool possible = true;
      for (int index = 0; index < houseCount; index++) {
        const double remaining = middle * middle - ys[index] * ys[index];
        if (remaining < 0.0) {
          possible = false;
          break;
        }
        const double reach = std::sqrt(remaining);
        lower = std::max(lower, xs[index] - reach);
        upper = std::min(upper, xs[index] + reach);
      }
      if (possible && lower <= upper) high = middle; else low = middle;
    }
    double lower = -1e300;
    double upper = 1e300;
    for (int index = 0; index < houseCount; index++) {
      const double remaining = high * high - ys[index] * ys[index];
      const double reach = std::sqrt(remaining > 0.0 ? remaining : 0.0);
      lower = std::max(lower, xs[index] - reach);
      upper = std::min(upper, xs[index] + reach);
    }
    const double meeting = 0.5 * (lower + upper);
    double slowest = 0.0;
    for (int index = 0; index < houseCount; index++) {
      const double dx = xs[index] - meeting;
      slowest = std::max(slowest, std::sqrt(dx * dx + ys[index] * ys[index]));
    }
    std::printf("%.9f %.9f\n", meeting, slowest);
  }
  return 0;
}
