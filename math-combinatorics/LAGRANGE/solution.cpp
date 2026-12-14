#include <cstdio>

int main() {
  const int limit = 1 << 15;
  static int counts[1 << 15];
  for (int a = 1; a * a < limit; a++) {
    const int squareA = a * a;
    counts[squareA]++;
    for (int b = a; squareA + b * b < limit; b++) {
      const int sumB = squareA + b * b;
      counts[sumB]++;
      for (int c = b; sumB + c * c < limit; c++) {
        const int sumC = sumB + c * c;
        counts[sumC]++;
        for (int d = c; sumC + d * d < limit; d++) {
          counts[sumC + d * d]++;
        }
      }
    }
  }
  int n;
  while (std::scanf("%d", &n) == 1 && n > 0) {
    std::printf("%d\n", counts[n]);
  }
  return 0;
}
