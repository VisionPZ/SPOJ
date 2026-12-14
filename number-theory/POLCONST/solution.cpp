#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  static const int fermat[] = {3, 5, 17, 257, 65537};
  for (int index = 0; index < caseCount; index++) {
    int sides;
    if (std::scanf("%d", &sides) != 1) return 0;
    while (sides > 0 && sides % 2 == 0) sides /= 2;
    for (int prime : fermat) {
      if (sides % prime == 0) sides /= prime;
    }
    std::printf("%s\n", sides == 1 ? "Yes" : "No");
  }
  return 0;
}
