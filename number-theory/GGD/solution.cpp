#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; caseIndex++) {
    int n;
    if (std::scanf("%d", &n) != 1) return 0;
    int a;
    int b;
    if (n == 3) {
      a = 2;
      b = 3;
    } else if (n % 2 == 0) {
      a = n / 2;
      b = n;
    } else {
      a = (n - 1) / 2;
      b = n - 1;
    }
    std::printf("Case %d: %d %d\n", caseIndex, a, b);
  }
  return 0;
}
