#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int sideCount;
    if (std::scanf("%d", &sideCount) != 1) return 0;
    int questions = 1;
    int covered = 1;
    while (covered < sideCount) {
      covered <<= 1;
      questions++;
    }
    std::printf("%d\n", questions);
  }
  return 0;
}
