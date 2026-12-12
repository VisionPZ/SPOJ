#include <cmath>
#include <cstdio>

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  while (testCount--) {
    long long first, second, third;
    if (std::scanf("%lld %lld %lld", &first, &second, &third) != 3) return 0;
    long double sideA = first;
    long double sideB = second;
    long double sideC = third;
    long double halfPerimeter = (sideA + sideB + sideC) / 2.0L;
    long double roadArea = std::sqrtl(halfPerimeter * (halfPerimeter - sideA) *
                                     (halfPerimeter - sideB) * (halfPerimeter - sideC));
    long double squareSum = sideA * sideA + sideB * sideB + sideC * sideC;
    long double gardenArea = std::sqrtl(3.0L) / 8.0L * squareSum + 1.5L * roadArea;
    std::printf("%.2Lf\n", gardenArea + 1e-9L);
  }
  return 0;
}
