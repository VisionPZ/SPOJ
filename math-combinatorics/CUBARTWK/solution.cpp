#include <cstdio>

int main() {
  while (true) {
    int w, d;
    if (std::scanf("%d %d", &w, &d) != 2) break;
    if (w == 0 && d == 0) break;
    int frontCount[21] = {};
    int sideCount[21] = {};
    long long total = 0;
    for (int i = 0; i < w; i++) {
      int h;
      if (std::scanf("%d", &h) != 1) return 0;
      frontCount[h]++;
      total += h;
    }
    for (int j = 0; j < d; j++) {
      int h;
      if (std::scanf("%d", &h) != 1) return 0;
      sideCount[h]++;
      total += h;
    }
    for (int v = 1; v <= 20; v++) {
      int pairs = frontCount[v] < sideCount[v] ? frontCount[v] : sideCount[v];
      total -= (long long)v * pairs;
    }
    std::printf("%lld\n", total);
  }
  return 0;
}
