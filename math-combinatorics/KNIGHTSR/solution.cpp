#include <cstdio>

int main() {
  double harmonic[10001];
  harmonic[0] = 0.0;
  for (int knights = 1; knights <= 10000; knights++) {
    harmonic[knights] = harmonic[knights - 1] + 1.0 / knights;
  }
  int competitors;
  while (std::scanf("%d", &competitors) == 1 && competitors != 0) {
    if (competitors < 0 || competitors > 10000) continue;
    std::printf(
        "With %d competitors, a Jedi Knight will be replaced approximately "
        "%.2f times.\n\n",
        competitors, harmonic[competitors] - 1.0);
  }
  return 0;
}
