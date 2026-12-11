#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int generation;
    long long position;
    if (std::scanf("%d %lld", &generation, &position) != 2) return 0;
    int flips = 0;
    for (int level = generation; level >= 2; level--) {
      if (position % 2 == 0) flips++;
      position = (position + 1) / 2;
    }
    std::printf("%s\n", flips % 2 ? "Female" : "Male");
  }
  return 0;
}
