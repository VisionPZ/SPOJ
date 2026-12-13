#include <cstdio>

int main() {
  long long equalEnd[31] = {};
  long long differentEnd[31] = {};
  equalEnd[1] = 3;
  for (int length = 1; length < 30; length++) {
    equalEnd[length + 1] = equalEnd[length] + differentEnd[length];
    differentEnd[length + 1] = 2 * equalEnd[length] + differentEnd[length];
  }
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) {
    return 0;
  }
  for (int index = 0; index < caseCount; index++) {
    int length;
    if (std::scanf("%d", &length) != 1) {
      return 0;
    }
    std::printf("%lld\n", equalEnd[length] + differentEnd[length]);
  }
  return 0;
}
