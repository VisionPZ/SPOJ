#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int length;
    if (std::scanf("%d", &length) != 1) return 0;
    bool possible = true;
    for (int index = 0; index < length; index++) {
      int tallerBefore;
      if (std::scanf("%d", &tallerBefore) != 1) return 0;
      if (tallerBefore > index) possible = false;
    }
    std::printf("%s\n", possible ? "YES" : "NO");
  }
  return 0;
}
