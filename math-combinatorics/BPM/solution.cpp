#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int index = 1; index <= caseCount; index++) {
    long long value;
    if (std::scanf("%lld", &value) != 1) return 0;
    long long remainder = value % 4;
    std::printf("Case %d: %d\n", index, (remainder == 0 || remainder == 3) ? 0 : 1);
  }
  return 0;
}
