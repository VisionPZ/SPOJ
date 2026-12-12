#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    int girlCount;
    if (std::scanf("%d", &girlCount) != 1) return 0;
    int survivor = 0;
    for (int size = 2; size <= girlCount; size++) {
      survivor = (survivor + girlCount - size + 1) % size;
    }
    std::printf("%d\n", survivor + 1);
  }
  return 0;
}
