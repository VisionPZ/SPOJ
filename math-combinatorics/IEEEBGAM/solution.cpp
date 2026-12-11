#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    std::printf("%.8f\n", static_cast<double>(n) / (n + 1));
  }
  return 0;
}
