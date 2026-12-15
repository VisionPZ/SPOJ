#include <cstdio>

int main() {
  int testCount;
  if (std::scanf("%d", &testCount) != 1) return 0;
  while (testCount-- > 0) {
    int semester;
    double cgpa;
    if (std::scanf("%d %lf", &semester, &cgpa) != 2) return 0;
    double finalCgpa = ((semester - 1) * cgpa + (9 - semester) * 4.0) / 8.0;
    std::printf("%.2f\n", finalCgpa);
  }
  return 0;
}
