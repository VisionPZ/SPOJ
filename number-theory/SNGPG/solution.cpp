#include <cstdio>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
    int low;
    int high;
    if (std::scanf("%d %d", &low, &high) != 2) return 0;
    int answer = 0;
    for (int value = 0; value <= 3; value++) {
      if (value >= low && value <= high) answer++;
    }
    std::printf("%d\n", answer);
  }
  return 0;
}
