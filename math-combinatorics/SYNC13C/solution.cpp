#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int first;
    int second;
    if (std::scanf("%d %d", &first, &second) != 2) return 0;
    bool bothOdd = first % 2 != 0 && second % 2 != 0;
    std::printf("%s\n", bothOdd ? "Ramesh" : "Suresh");
  }
  return 0;
}
