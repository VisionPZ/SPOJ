#include <cstdio>

int main() {
  int n, w;
  while (std::scanf("%d %d", &n, &w) == 2 && (n != 0 || w != 0)) {
    int counts[12] = {0};
    int maximum = 0;
    for (int index = 0; index < n; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      counts[value / w]++;
      if (value > maximum) maximum = value;
    }
    int intervals = maximum / w + 1;
    int peak = 0;
    for (int index = 0; index < intervals; index++) {
      if (counts[index] > peak) peak = counts[index];
    }
    double ink = 0.01;
    for (int index = 0; index < intervals; index++) {
      ink += (double)counts[index] / peak * (intervals - 1 - index) / (intervals - 1);
    }
    std::printf("%.6f\n", ink);
  }
  return 0;
}
