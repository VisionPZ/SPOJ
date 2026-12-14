#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 1; index <= caseCount; index++) {
    int decrease;
    int badCount;
    if (std::scanf("%d %d", &decrease, &badCount) != 2) return 0;
    const int total = (decrease + 1) * badCount + 1;
    std::printf("Case #%d: %.8f\n", index, 1.0 / static_cast<double>(total));
  }
  return 0;
}
